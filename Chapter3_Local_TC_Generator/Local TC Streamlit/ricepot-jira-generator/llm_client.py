"""
llm_client.py

Responsible only for:
- Ollama calls
- Groq calls
- Provider selection
- Ollama -> Groq fallback handling
- LLM error normalization

No Jira logic, no Streamlit imports, no prompt-building logic live here
(prompt assembly happens in app.py so this module stays a thin transport
layer).
"""

from __future__ import annotations

from dataclasses import dataclass

import requests

from config_store import LLMConfig

REQUEST_TIMEOUT_SECONDS = 600


class LLMError(Exception):
    """Base class for LLM-related errors."""


class OllamaError(LLMError):
    pass


class GroqError(LLMError):
    pass


@dataclass
class GenerationResult:
    text: str
    provider_used: str


def _call_ollama(prompt: str, config: LLMConfig) -> str:
    url = f"{config.ollama_base_url.rstrip('/')}/api/generate"
    payload = {
        "model": config.ollama_model,
        "prompt": prompt,
        "stream": False,
    }
    try:
        response = requests.post(url, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
    except requests.exceptions.ConnectionError as exc:
        raise OllamaError(
            f"Could not connect to Ollama at {config.ollama_base_url}. "
            "Is Ollama running?"
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise OllamaError("Ollama request timed out.") from exc
    except requests.exceptions.RequestException as exc:
        raise OllamaError(f"Ollama request failed: {exc}") from exc

    if response.status_code == 404:
        raise OllamaError(
            f"Ollama model '{config.ollama_model}' was not found. "
            "This app does not pull models automatically — please make sure "
            "it is already installed."
        )
    if not response.ok:
        raise OllamaError(f"Ollama returned an error (status {response.status_code}).")

    try:
        data = response.json()
    except ValueError as exc:
        raise OllamaError("Ollama returned a non-JSON response.") from exc

    text = data.get("response")
    if not text:
        raise OllamaError("Ollama returned an empty response.")
    return text


def _call_groq(prompt: str, config: LLMConfig) -> str:
    if not config.groq_api_key:
        raise GroqError("GROQ_API_KEY is not configured.")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.groq_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
       "model": config.ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_ctx": 8192,
                "num_predict": -1,
    },
    }

    try:
        response = requests.post(
            url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT_SECONDS
        )
    except requests.exceptions.ConnectionError as exc:
        raise GroqError("Could not connect to Groq API.") from exc
    except requests.exceptions.Timeout as exc:
        raise GroqError("Groq request timed out.") from exc
    except requests.exceptions.RequestException as exc:
        raise GroqError(f"Groq request failed: {exc}") from exc

    if response.status_code in (401, 403):
        raise GroqError("Groq authentication failed. Check GROQ_API_KEY.")
    if response.status_code == 429:
        raise GroqError("Groq rate limit exceeded. Please try again later.")
    if not response.ok:
        raise GroqError(f"Groq returned an error (status {response.status_code}).")

    try:
        data = response.json()
        text = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError) as exc:
        raise GroqError("Groq returned an unexpected response format.") from exc

    if not text:
        raise GroqError("Groq returned an empty response.")
    return text


def generate(prompt: str, config: LLMConfig) -> GenerationResult:
    """Route the prompt to the selected provider, applying the fallback
    rules:

    - selected == "ollama": try Ollama. On failure, fall back to Groq
      only if enable_groq_fallback is True. Never call both when Ollama
      succeeds.
    - selected == "groq": call Groq directly. No fallback to Ollama.
    """
    if config.provider == "ollama":
        try:
            text = _call_ollama(prompt, config)
            return GenerationResult(text=text, provider_used="ollama")
        except OllamaError as ollama_exc:
            if config.enable_groq_fallback:
                try:
                    text = _call_groq(prompt, config)
                    return GenerationResult(text=text, provider_used="groq (fallback)")
                except GroqError as groq_exc:
                    raise LLMError(
                        f"Ollama failed ({ollama_exc}) and Groq fallback also "
                        f"failed ({groq_exc})."
                    ) from groq_exc
            raise LLMError(str(ollama_exc)) from ollama_exc

    elif config.provider == "groq":
        text = _call_groq(prompt, config)
        return GenerationResult(text=text, provider_used="groq")

    else:
        raise LLMError(f"Unknown LLM provider '{config.provider}'.")
