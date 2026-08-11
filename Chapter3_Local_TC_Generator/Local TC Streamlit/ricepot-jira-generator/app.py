"""
app.py

Responsible for:
- Streamlit Chat UI (Screen 1)
- Reading the user's request
- Dynamic Jira issue-key extraction
- Parsing optional user-supplied test-generation context
- Calling jira_client to retrieve the issue
- Loading prompts/ and templates/
- Assembling the final controlled prompt
- Calling llm_client to generate test cases
- Rendering results / errors in the chat
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

import config_store
import jira_client
import llm_client

BASE_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = BASE_DIR / "prompts"
TEMPLATES_DIR = BASE_DIR / "templates"

st.set_page_config(page_title="RICE-POT Jira Test Case Generator", page_icon="🧪", layout="wide")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_text_file(path: Path) -> str:
    if not path.exists():
        raise config_store.ConfigError(f"Required file not found: {path}")
    return path.read_text(encoding="utf-8")


def _parse_user_context(text: str, issue_key: str) -> str:
    """Extract only the lines that are explicit user-supplied context
    (e.g. "Environment: QA"). The line that contains the issue-key
    request itself is excluded. Nothing is invented here — if the user
    supplied nothing beyond the request line, this returns an empty
    string.
    """
    context_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if issue_key in stripped.upper():
            # This is the line that names the issue — treat it as the
            # request, not test context.
            continue
        context_lines.append(stripped)
    return "\n".join(context_lines)


def _build_prompt(
    rice_pot: str,
    anti_hallucination: str,
    template: str,
    issue: jira_client.JiraIssue,
    user_context: str,
) -> str:
    """Assemble the final LLM prompt. Sections are kept clearly
    separated. No credentials or API configuration are ever included.
    """
    context_section = user_context.strip() if user_context.strip() else (
        "None supplied. Do not assume any environment, browser, or "
        "test-type details."
    )

    return f"""SYSTEM / QA ROLE
You are a senior QA engineer. Generate structured software test cases
strictly according to the instructions below. Follow the RICE-POT
framework and the Anti-Hallucination rules exactly. Output must follow
the Test Case Template structure.

RICE-POT INSTRUCTIONS
{rice_pot}

ANTI-HALLUCINATION RULES
{anti_hallucination}

TEST CASE TEMPLATE
{template}

JIRA ISSUE DATA
Issue Key: {issue.key}
Issue Type: {issue.issue_type or "Not provided"}
Status: {issue.status or "Not provided"}
Summary: {issue.summary}
Description: {issue.description}
Acceptance Criteria: {issue.acceptance_criteria}

USER-PROVIDED TEST CONTEXT
{context_section}

Generate the structured test cases now, following the template exactly.
"""


def _load_llm_config_with_session_overrides() -> config_store.LLMConfig:
    """Base config comes from .env; the Settings screen may override
    non-secret runtime values for the current session only.
    """
    cfg = config_store.load_llm_config()
    overrides = st.session_state.get("llm_overrides", {})
    if "provider" in overrides:
        cfg.provider = overrides["provider"]
    if "ollama_base_url" in overrides:
        cfg.ollama_base_url = overrides["ollama_base_url"]
    if "ollama_model" in overrides:
        cfg.ollama_model = overrides["ollama_model"]
    if "enable_groq_fallback" in overrides:
        cfg.enable_groq_fallback = overrides["enable_groq_fallback"]
    return cfg


# ---------------------------------------------------------------------------
# Chat state
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {"role": "user"/"assistant", "content": str}


def add_message(role: str, content: str) -> None:
    st.session_state.messages.append({"role": role, "content": content})


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

st.title("🧪 RICE-POT Jira Test Case Generator")
st.caption(
    "Enter a request like `create test cases for PROJ-123`. "
    "Add optional context on the next lines, e.g. `Environment: QA`."
)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input(
    "e.g. create test cases for PROJ-123\nEnvironment: QA"
)

if user_input:
    add_message("user", user_input)
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        status = st.empty()
        try:
            # Step 1: Extract issue key dynamically (no hardcoded keys)
            status.info("Extracting Jira issue key...")
            issue_key = jira_client.extract_issue_key(user_input)
            if not issue_key:
                msg = (
                    "I couldn't find a valid Jira issue key in your request. "
                    "Please include one, e.g. `create test cases for PROJ-123`."
                )
                status.empty()
                st.warning(msg)
                add_message("assistant", msg)
                st.stop()

            # Step 2: Load Jira config + fetch issue
            status.info(f"Retrieving Jira issue **{issue_key}**...")
            jira_cfg = config_store.load_jira_config()
            config_store.validate_jira_config(jira_cfg)
            issue = jira_client.get_issue(issue_key, jira_cfg)

            # Step 3: Parse optional user-supplied context
            user_context = _parse_user_context(user_input, issue_key)

            # Step 4: Load RICE-POT + Anti-Hallucination + Template
            status.info("Loading RICE-POT and Anti-Hallucination instructions...")
            rice_pot_text = _read_text_file(PROMPTS_DIR / "rice_pot_prompt.md")
            anti_hallucination_text = _read_text_file(
                PROMPTS_DIR / "anti_hallucination_prompt.md"
            )
            template_text = _read_text_file(TEMPLATES_DIR / "test_case_template.md")

            # Step 5: Assemble prompt
            prompt = _build_prompt(
                rice_pot_text, anti_hallucination_text, template_text, issue, user_context
            )

            # Step 6: Call LLM (with fallback logic)
            status.info("Generating test cases...")
            llm_cfg = _load_llm_config_with_session_overrides()
            config_store.validate_llm_config(llm_cfg)
            result = llm_client.generate(prompt, llm_cfg)

            status.empty()
            header = f"**Issue:** {issue.key} — {issue.summary}  \n**Provider used:** {result.provider_used}"
            st.markdown(header)
            st.markdown(result.text)
            add_message("assistant", header + "\n\n" + result.text)

        except config_store.ConfigError as exc:
            status.empty()
            msg = f"⚠️ Configuration error: {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except jira_client.JiraNotFoundError as exc:
            status.empty()
            msg = f"⚠️ {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except jira_client.JiraAuthError as exc:
            status.empty()
            msg = f"⚠️ Jira authentication error: {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except jira_client.JiraConnectionError as exc:
            status.empty()
            msg = f"⚠️ Jira connection error: {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except jira_client.JiraError as exc:
            status.empty()
            msg = f"⚠️ Jira error: {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except llm_client.LLMError as exc:
            status.empty()
            msg = f"⚠️ LLM error: {exc}"
            st.error(msg)
            add_message("assistant", msg)

        except Exception as exc:  # noqa: BLE001 - final safety net, no secrets leaked
            status.empty()
            msg = f"⚠️ Unexpected error: {type(exc).__name__}: {exc}"
            st.error(msg)
            add_message("assistant", msg)
