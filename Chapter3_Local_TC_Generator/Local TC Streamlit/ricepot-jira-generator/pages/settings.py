"""
pages/settings.py

Responsible for:
- Provider selection (Ollama / Groq)
- Ollama endpoint / model configuration
- Groq fallback toggle
- Runtime settings for the current session

Secrets (JIRA_API_TOKEN, GROQ_API_KEY) always come from .env and are
never displayed in plain text or duplicated into another persistence
layer. Overrides made here are session-only (st.session_state) and are
picked up by app.py via _load_llm_config_with_session_overrides().
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Allow importing config_store from the project root when Streamlit
# runs this file as a multipage app entry.
sys.path.append(str(Path(__file__).resolve().parent.parent))

import config_store  # noqa: E402

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

st.title("⚙️ Settings")

if "llm_overrides" not in st.session_state:
    st.session_state.llm_overrides = {}

env_llm_cfg = config_store.load_llm_config()
env_jira_cfg = config_store.load_jira_config()

st.subheader("LLM Provider")

current_provider = st.session_state.llm_overrides.get("provider", env_llm_cfg.provider)
provider = st.selectbox(
    "Provider",
    options=["ollama", "groq"],
    index=["ollama", "groq"].index(current_provider) if current_provider in ("ollama", "groq") else 0,
    help="Choose which LLM backend to use for test-case generation.",
)
st.session_state.llm_overrides["provider"] = provider

st.markdown("---")
st.subheader("Ollama")

ollama_base_url = st.text_input(
    "Ollama endpoint",
    value=st.session_state.llm_overrides.get("ollama_base_url", env_llm_cfg.ollama_base_url),
    help="Base URL of your already-running Ollama instance. This app never installs "
         "Ollama or pulls models — it assumes the model is already available.",
)
st.session_state.llm_overrides["ollama_base_url"] = ollama_base_url

ollama_model = st.text_input(
    "Ollama model",
    value=st.session_state.llm_overrides.get("ollama_model", env_llm_cfg.ollama_model),
    help="Name of the model already installed in Ollama (e.g. qwen2.5:latest).",
)
st.session_state.llm_overrides["ollama_model"] = ollama_model

st.markdown("---")
st.subheader("Groq Fallback")

enable_fallback = st.toggle(
    "Enable automatic fallback to Groq if Ollama fails",
    value=st.session_state.llm_overrides.get(
        "enable_groq_fallback", env_llm_cfg.enable_groq_fallback
    ),
    help="If Ollama is unavailable or a request fails, retry with Groq. "
         "Groq is never called automatically when Ollama succeeds.",
)
st.session_state.llm_overrides["enable_groq_fallback"] = enable_fallback

groq_key_status = "Configured" if env_llm_cfg.groq_api_key else "Not configured"
st.caption(f"Groq API key (from `.env`): **{groq_key_status}**")
if env_llm_cfg.groq_api_key:
    st.caption(f"Masked value: `{config_store.mask_secret(env_llm_cfg.groq_api_key)}`")

st.markdown("---")
st.subheader("Jira Connection (read-only, from `.env`)")

if env_jira_cfg.is_configured:
    st.success("Jira configuration detected.")
else:
    st.warning(
        "Jira configuration is incomplete. Set JIRA_BASE_URL, JIRA_EMAIL, and "
        "JIRA_API_TOKEN in your `.env` file."
    )

col1, col2 = st.columns(2)
with col1:
    st.text_input("Jira base URL", value=env_jira_cfg.base_url, disabled=True)
    st.text_input("Jira email", value=env_jira_cfg.email, disabled=True)
with col2:
    st.text_input(
        "Jira API token", value=config_store.mask_secret(env_jira_cfg.api_token), disabled=True
    )
    st.text_input(
        "Acceptance Criteria field id",
        value=env_jira_cfg.acceptance_criteria_field or "(not set — will report 'Not provided')",
        disabled=True,
    )

st.caption(
    "Jira and Groq credentials are read directly from `.env` and are never "
    "duplicated into session state, files, or logs."
)
