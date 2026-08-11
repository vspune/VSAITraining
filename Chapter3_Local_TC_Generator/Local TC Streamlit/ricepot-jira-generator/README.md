# RICE-POT Jira Test Case Generator

A lightweight internal QA tool that takes any Jira issue key, retrieves
the requirement from Jira, applies the RICE-POT test-design framework
and Anti-Hallucination rules, and generates structured test cases using
a local LLM (Ollama) or Groq.

## Features

- Chat-style Streamlit UI: `create test cases for PROJ-123`
- Dynamic Jira issue-key extraction (no hardcoded keys — works for any
  project: `SCRUM-7`, `ABC-123`, `PROJ-456`, `QA-1024`, ...)
- Pulls summary, description, and (if configured) acceptance criteria
  directly from Jira — never fabricates missing fields
- RICE-POT framework and Anti-Hallucination rules loaded from editable
  Markdown files in `/prompts`, not hardcoded in Python
- Test case output structure defined in `/templates`
- Ollama by default; optional Groq fallback
- Settings screen to change provider/model/endpoint for the session

## Project Structure

```text
ricepot-jira-generator/
│
├── app.py                     # Streamlit Chat screen (Screen 1)
├── config_store.py            # .env loading, safe config access
├── jira_client.py             # Jira REST API client
├── llm_client.py               # Ollama / Groq client + fallback logic
│
├── pages/
│   └── settings.py            # Settings screen (Screen 2)
│
├── prompts/
│   ├── rice_pot_prompt.md
│   └── anti_hallucination_prompt.md
│
├── templates/
│   └── test_case_template.md
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

1. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Then edit `.env` and fill in:

   - `JIRA_BASE_URL` — your Jira site root, e.g.
     `https://your-domain.atlassian.net` (no `/browse/...`)
   - `JIRA_EMAIL` — the email associated with your Jira API token
   - `JIRA_API_TOKEN` — create one at
     https://id.atlassian.com/manage-profile/security/api-tokens
   - `JIRA_ACCEPTANCE_CRITERIA_FIELD` — (optional) the custom field id
     that holds Acceptance Criteria in your Jira project, e.g.
     `customfield_10050`. Leave blank if unknown — the app will simply
     report "Not provided".
   - `OLLAMA_BASE_URL` / `OLLAMA_MODEL` — point at your already-running
     Ollama instance and an already-installed model. This app never
     installs Ollama or pulls models for you.
   - `GROQ_API_KEY` — optional, only needed if you plan to use Groq or
     enable fallback.

   **Never commit `.env`.** It's already excluded via `.gitignore`.

4. **Make sure Ollama is running** (if using the default provider)

   The app assumes Ollama is already installed and serving at the
   configured `OLLAMA_BASE_URL`, with the configured model already
   pulled. It will not attempt to install or pull anything.

5. **Run the app**

   ```bash
   streamlit run app.py
   ```

   Streamlit will open the Chat screen. Use the sidebar to navigate to
   **Settings**.

## Usage

In the Chat screen, type a request naming any Jira issue key, e.g.:

```text
create test cases for PROJ-123
```

Optionally add test-generation context on following lines:

```text
create test cases for PROJ-123
Environment: QA
Test Type: Functional
Browser: Chrome
Additional instructions: Focus on negative scenarios
```

Only context you explicitly type is used — the app never assumes an
environment, browser, or test type on your behalf.

## Customizing RICE-POT / Anti-Hallucination Rules

Edit `prompts/rice_pot_prompt.md` and
`prompts/anti_hallucination_prompt.md` directly — no code changes
required. The app reloads these files on every request.

## Customizing the Test Case Template

Edit `templates/test_case_template.md` to change the structure of
generated test cases.

## Security Notes

- Credentials are read only from `.env` via `config_store.py`.
- Secrets are never logged, printed, or displayed in plain text (see
  `config_store.mask_secret`).
- The Settings screen only lets you change non-secret runtime values
  (provider, endpoint, model, fallback toggle) for the current session;
  it never persists secrets anywhere new.

## Known Limitations

- Acceptance Criteria extraction depends on knowing your Jira project's
  custom field id; without it, the app correctly reports "Not
  provided" rather than guessing.
- Conversation history is kept only for the current Streamlit session
  (in-memory), not persisted across restarts.
