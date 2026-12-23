"""Tests for event_logger ConfigResolver migration (T004) and zero-secret scrubbing (T005, EVAL-016)."""

import json
from pathlib import Path

from src.core.config_resolver import ConfigLayer, get_resolver
from src.services.logging import event_logger as event_logger_mod
from src.services.logging.scrub import scrub_payload, scrub_text


def test_event_logger_has_zero_os_environ_references():
    """T004 Gate: static check finds zero os.environ references in event_logger.py."""
    src = Path("src/services/logging/event_logger.py").read_text(encoding="utf-8")
    assert "os.environ" not in src


def test_event_logger_uses_config_resolver_paths(tmp_path, monkeypatch):
    """T004 Gate: event_logger resolves logs_dir and events_log_max_mb via ConfigResolver."""
    resolver = get_resolver()
    log_dir = tmp_path / "custom_logs"
    orig_dir = resolver.layers[ConfigLayer.CLI].get("logs_dir")
    orig_max = resolver.layers[ConfigLayer.CLI].get("events_log_max_mb")

    try:
        resolver.layers[ConfigLayer.CLI]["logs_dir"] = str(log_dir)
        resolver.layers[ConfigLayer.CLI]["events_log_max_mb"] = 10

        el = event_logger_mod.EventLogger()
        el.record(request_id="req-12345678", model_attempted="gpt-4o", latency_ms=12.3)

        events_file = log_dir / "events.jsonl"
        assert events_file.exists()
        line = events_file.read_text(encoding="utf-8").strip().splitlines()[-1]
        data = json.loads(line)
        assert data["rid"] == "req-1234"
        assert data["model"] == "gpt-4o"

        score = el.compute_reliability_score(hours=24)
        assert score["total_requests"] == 1
        assert score["score"] is not None
    finally:
        if orig_dir is None:
            resolver.layers[ConfigLayer.CLI].pop("logs_dir", None)
        else:
            resolver.layers[ConfigLayer.CLI]["logs_dir"] = orig_dir
        if orig_max is None:
            resolver.layers[ConfigLayer.CLI].pop("events_log_max_mb", None)
        else:
            resolver.layers[ConfigLayer.CLI]["events_log_max_mb"] = orig_max
        if event_logger_mod._file_handle is not None:
            event_logger_mod._file_handle.close()
            event_logger_mod._file_handle = None
            event_logger_mod._file_handle_path = None


def test_scrub_text_strips_planted_secrets_and_home_paths():
    """T005 Gate (EVAL-016): planted secrets and home paths yield zero matches."""
    planted = [
        "sk-ant-api03-abcdefghijklmnop1234567890",
        "sk-or-v1-" + "a" * 64,
        "sk-proj-1234567890abcdefghij",
        "AIzaSyDummyKeyValue1234567890abcdef",
        "ya29.a0AfH6SMB_dummy_oauth_token_12345",
        "ghp_1234567890abcdefghijklmnopqrstuv",
        "AKIAIOSFODNN7EXAMPLE",
        "Bearer supersecretbearertoken12345",
        "/home/cheta/code/claude-code-proxy/.env",
        "/Users/alice/projects/secret",
        "C:\\Users\\bob\\AppData\\Local\\key.json",
        str(Path.home() / "private" / "token.txt"),
    ]
    sample = "Error calling upstream: " + " | ".join(planted)
    scrubbed = scrub_text(sample)

    for vector in planted:
        assert vector not in scrubbed, f"Planted vector leaked: {vector}"
    assert "cheta" not in scrubbed
    assert "alice" not in scrubbed
    assert "bob" not in scrubbed


def test_scrub_payload_recursive_dict_and_list():
    """T005 Gate (EVAL-016): nested dicts/lists scrub sensitive keys and values."""
    payload = {
        "api_key": "raw-secret-value-12345",
        "headers": {"Authorization": "Bearer tok_abc123456789"},
        "nested": [
            {"error": "Failed reading /home/cheta/secrets.json with key sk-test-1234567890abcdef"},
        ],
        "ok_count": 3,
    }
    cleaned = scrub_payload(payload)
    serialized = json.dumps(cleaned)

    assert "raw-secret-value-12345" not in serialized
    assert "tok_abc123456789" not in serialized
    assert "/home/cheta" not in serialized
    assert "sk-test-1234567890abcdef" not in serialized
    assert cleaned["ok_count"] == 3
