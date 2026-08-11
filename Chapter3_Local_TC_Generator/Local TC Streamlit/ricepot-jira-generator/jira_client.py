"""
jira_client.py

Responsible only for:
- Jira authentication
- Jira REST calls
- Issue retrieval
- Jira response parsing

No LLM logic, no Streamlit imports, no prompt assembly lives here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

import requests

from config_store import JiraConfig

# Generic Jira issue-key pattern: one or more uppercase letters/digits
# (project key, starting with a letter) + "-" + a numeric id.
# This is NOT tied to any specific project (SCRUM, ABC, PROJ, QA, ...).
ISSUE_KEY_PATTERN = re.compile(r"\b([A-Z][A-Z0-9]{1,9}-\d+)\b")

REQUEST_TIMEOUT_SECONDS = 15


class JiraError(Exception):
    """Base class for Jira-related errors."""


class JiraAuthError(JiraError):
    """401/403 from Jira."""


class JiraNotFoundError(JiraError):
    """Issue not found (404)."""


class JiraConnectionError(JiraError):
    """Network-level failure reaching Jira."""


@dataclass
class JiraIssue:
    key: str
    summary: str
    description: str
    acceptance_criteria: str
    issue_type: Optional[str] = None
    status: Optional[str] = None


def extract_issue_key(text: str) -> Optional[str]:
    """Dynamically extract a Jira issue key from free-form user text.

    Generic pattern matching only — no hardcoded issue keys, no
    per-project special-casing.
    """
    if not text:
        return None
    match = ISSUE_KEY_PATTERN.search(text.upper())
    return match.group(1) if match else None


def _adf_to_text(node) -> str:
    """Best-effort conversion of Jira's Atlassian Document Format (ADF)
    description field into plain text. Falls back gracefully for
    non-ADF (plain string) descriptions.
    """
    if node is None:
        return ""
    if isinstance(node, str):
        return node

    if isinstance(node, dict):
        node_type = node.get("type")
        content = node.get("content", [])

        if node_type == "text":
            return node.get("text", "")

        pieces = [_adf_to_text(child) for child in content]
        text = "".join(pieces) if node_type in ("text",) else "\n".join(
            p for p in pieces if p is not None
        )

        if node_type == "paragraph":
            return "".join(pieces)
        if node_type in ("bulletList", "orderedList"):
            return "\n".join(f"- {p}" for p in pieces if p)
        if node_type == "listItem":
            return "".join(pieces)
        if node_type == "heading":
            return "".join(pieces)
        return text

    if isinstance(node, list):
        return "\n".join(_adf_to_text(child) for child in node)

    return ""


def _extract_acceptance_criteria(fields: dict, ac_field_id: str) -> str:
    if ac_field_id:
        raw = fields.get(ac_field_id)
        if raw:
            text = _adf_to_text(raw).strip()
            if text:
                return text
    return "Not provided"


def get_issue(issue_key: str, config: JiraConfig) -> JiraIssue:
    """Fetch a Jira issue by key and return only the fields that are
    actually available. Never fabricates missing data.
    """
    url = f"{config.base_url}/rest/api/3/issue/{issue_key}"

    try:
        response = requests.get(
            url,
            auth=(config.email, config.api_token),
            headers={"Accept": "application/json"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.exceptions.ConnectionError as exc:
        raise JiraConnectionError(
            f"Could not connect to Jira at {config.base_url}. "
            "Check JIRA_BASE_URL and your network connection."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise JiraConnectionError("Jira request timed out.") from exc
    except requests.exceptions.RequestException as exc:
        raise JiraConnectionError(f"Jira request failed: {exc}") from exc

    if response.status_code in (401, 403):
        raise JiraAuthError(
            "Jira authentication failed (401/403). Check JIRA_EMAIL and "
            "JIRA_API_TOKEN."
        )
    if response.status_code == 404:
        raise JiraNotFoundError(f"Jira issue '{issue_key}' was not found.")
    if response.status_code >= 500:
        raise JiraConnectionError(
            f"Jira server error (status {response.status_code}). Try again later."
        )
    if not response.ok:
        raise JiraError(f"Unexpected Jira response (status {response.status_code}).")

    data = response.json()
    fields = data.get("fields", {}) or {}

    summary = fields.get("summary") or "Not provided"
    description = _adf_to_text(fields.get("description")).strip() or "Not provided"
    acceptance_criteria = _extract_acceptance_criteria(
        fields, config.acceptance_criteria_field
    )

    issue_type = None
    if isinstance(fields.get("issuetype"), dict):
        issue_type = fields["issuetype"].get("name")

    status = None
    if isinstance(fields.get("status"), dict):
        status = fields["status"].get("name")

    return JiraIssue(
        key=data.get("key", issue_key),
        summary=summary,
        description=description,
        acceptance_criteria=acceptance_criteria,
        issue_type=issue_type,
        status=status,
    )
