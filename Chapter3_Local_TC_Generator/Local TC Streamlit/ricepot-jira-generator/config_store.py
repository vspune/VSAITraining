"""
config_store.py

Responsible for:
- Loading .env
- Reading configuration
- Providing safe configuration values to the rest of the application

This module never logs or prints secret values (JIRA_API_TOKEN,
GROQ_API_KEY). Only non-secret runtime settings are ever echoed back
to the UI, and secrets are always masked when a display value is needed.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

# Load .env once at import time. If it's missing, python-dotenv simply
# no-ops here — callers are responsible for checking required fields
# via validate_jira_config() / validate_llm_config().
load_dotenv(dotenv_path=ENV_PATH)


class ConfigError(Exception):
    """Raised when required configuration is missing or invalid."""


@dataclass
class JiraConfig:
    base_url: str = ""
    email: str = ""
    api_token: str = ""
    acceptance_criteria_field: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.base_url and self.email and self.api_token)


@dataclass
class LLMConfig:
    provider: str = "ollama"
    ollama_base_url: str = "http://localhost:8080"
    ollama_model: str = "qwen2.5:latest"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-70b-versatile"
    enable_groq_fallback: bool = False


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def load_jira_config() -> JiraConfig:
    """Load Jira settings strictly from environment variables."""
    return JiraConfig(
        base_url=_env("JIRA_BASE_URL").rstrip("/"),
        email=_env("JIRA_EMAIL"),
        api_token=_env("JIRA_API_TOKEN"),
        acceptance_criteria_field=_env("JIRA_ACCEPTANCE_CRITERIA_FIELD"),
    )


def load_llm_config() -> LLMConfig:
    """Load LLM settings from environment variables.

    Values here act as the defaults; the Settings screen may override
    provider/endpoint/model/fallback for the current session only —
    it never writes secrets anywhere.
    """
    return LLMConfig(
        provider=_env("LLM_PROVIDER", "ollama").lower(),
        ollama_base_url=_env("OLLAMA_BASE_URL", "http://localhost:8080"),
        ollama_model=_env("OLLAMA_MODEL", "qwen2.5:latest"),
        groq_api_key=_env("GROQ_API_KEY"),
        groq_model=_env("GROQ_MODEL", "llama-3.1-70b-versatile"),
        enable_groq_fallback=_env_bool("ENABLE_GROQ_FALLBACK", False),
    )


def validate_jira_config(cfg: JiraConfig) -> None:
    missing = []
    if not cfg.base_url:
        missing.append("JIRA_BASE_URL")
    if not cfg.email:
        missing.append("JIRA_EMAIL")
    if not cfg.api_token:
        missing.append("JIRA_API_TOKEN")
    if missing:
        raise ConfigError(
            "Missing required Jira configuration: " + ", ".join(missing) +
            ". Please set these in your .env file (see .env.example)."
        )


def validate_llm_config(cfg: LLMConfig) -> None:
    if cfg.provider not in ("ollama", "groq"):
        raise ConfigError(f"Unknown LLM_PROVIDER '{cfg.provider}'. Use 'ollama' or 'groq'.")
    if cfg.provider == "groq" and not cfg.groq_api_key:
        raise ConfigError("GROQ_API_KEY is not set, but Groq is the selected provider.")
    if cfg.provider == "ollama" and not cfg.ollama_base_url:
        raise ConfigError("OLLAMA_BASE_URL is not set.")


def mask_secret(value: str) -> str:
    """Return a masked representation of a secret, safe for display."""
    if not value:
        return "(not set)"
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


def env_file_exists() -> bool:
    return ENV_PATH.exists()
