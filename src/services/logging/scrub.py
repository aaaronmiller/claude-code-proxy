"""Zero-secret and private-path scrubber for ContractEvent payloads and errors (FR-016)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_REDACTED = "[REDACTED]"
_HOME_TOKEN = "<HOME>"

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    # Bearer tokens
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*"), f"Bearer {_REDACTED}"),
    # OpenAI / Anthropic / OpenRouter keys (sk-..., sk-proj-..., sk-ant-..., sk-or-v1-...)
    (re.compile(r"\bsk-[A-Za-z0-9\-_]{10,}"), _REDACTED),
    # Google / Gemini API keys
    (re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}"), _REDACTED),
    # Google OAuth access tokens
    (re.compile(r"\bya29\.[0-9A-Za-z\-_.]{10,}"), _REDACTED),
    # GitHub tokens
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{16,}"), _REDACTED),
    # Slack tokens
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"), _REDACTED),
    # AWS Access Key IDs
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), _REDACTED),
    # Generic key=value / header: value patterns
    (
        re.compile(
            r"(?i)(\b(?:api[_-]?key|x-api-key|authorization|access[_-]?token|refresh[_-]?token|secret|password)\b\s*[:=]\s*[\"']?)([^\s\"',;}]{8,})([\"']?)"
        ),
        rf"\1{_REDACTED}\3",
    ),
)

_HOME_PATH_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"/home/[A-Za-z0-9._-]+"),
    re.compile(r"/Users/[A-Za-z0-9._-]+"),
    re.compile(r"[A-Za-z]:[/\\]Users[/\\][A-Za-z0-9._-]+"),
)

_SENSITIVE_KEY_NAMES = frozenset(
    {
        "api_key",
        "apikey",
        "x-api-key",
        "authorization",
        "bearer",
        "token",
        "access_token",
        "refresh_token",
        "secret",
        "password",
        "proxy_auth_key",
    }
)


def scrub_text(text: str) -> str:
    """Strip API keys, bearer tokens, and home directory paths from a string."""
    if not text:
        return text

    out = text
    home_str = str(Path.home())
    if home_str and home_str != "/":
        out = out.replace(home_str, _HOME_TOKEN)

    for pattern in _HOME_PATH_PATTERNS:
        out = pattern.sub(_HOME_TOKEN, out)

    for pattern, repl in _SECRET_PATTERNS:
        out = pattern.sub(repl, out)

    return out


def scrub_payload(obj: Any) -> Any:
    """Recursively scrub secrets and home paths from dicts, lists, and strings."""
    if isinstance(obj, str):
        return scrub_text(obj)
    if isinstance(obj, dict):
        cleaned: dict[Any, Any] = {}
        for k, v in obj.items():
            key_lower = str(k).lower()
            if key_lower in _SENSITIVE_KEY_NAMES and isinstance(v, str) and v:
                cleaned[k] = _REDACTED
            else:
                cleaned[k] = scrub_payload(v)
        return cleaned
    if isinstance(obj, list):
        return [scrub_payload(item) for item in obj]
    if isinstance(obj, tuple):
        return tuple(scrub_payload(item) for item in obj)
    return obj
