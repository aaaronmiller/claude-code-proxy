"""Tests for ConfigResolver <-> config_manifest parity (FR-008, T003)."""

from src.core import config_manifest as M
from src.core.config import Config
from src.core.config_resolver import ConfigLayer, ConfigResolver

V2_SETTINGS = (
    "HEADROOM_CACHE_PREFIX_LOCK",
    "HEADROOM_MIN_FREE_VRAM_MB",
    "CONTRACT_EVENTS_PATH",
    "GATEWAY_VOCABULARY_FILE",
    "RESPONSE_STORE_TTL_S",
    "LITELLM_LEAF_ENABLED",
    "LOGS_DIR",
    "EVENTS_LOG_MAX_MB",
)


def test_manifest_100_percent_parity_with_config_resolver(clean_env):
    """Every Setting in config_manifest.SETTINGS must resolve through ConfigResolver."""
    resolver = ConfigResolver()
    resolver._ensure_initialized()

    missing = []
    for s in M.SETTINGS:
        fp = s.env_var.lower()
        try:
            rv = resolver.resolve(fp)
            assert rv is not None
        except KeyError:
            missing.append(s.env_var)

    assert not missing, f"Manifest settings missing from ConfigResolver: {missing}"


def test_v2_settings_registered_and_resolvable(monkeypatch):
    """All v2 settings exist in manifest, resolve via ConfigResolver, and honor env overrides."""
    for name in V2_SETTINGS:
        setting = M.get_by_env_var(name)
        assert setting is not None, f"{name} missing from config_manifest.SETTINGS"

    monkeypatch.setenv("HEADROOM_CACHE_PREFIX_LOCK", "false")
    monkeypatch.setenv("HEADROOM_MIN_FREE_VRAM_MB", "4096")
    monkeypatch.setenv("CONTRACT_EVENTS_PATH", "/tmp/test-events.ndjson")
    monkeypatch.setenv("GATEWAY_VOCABULARY_FILE", "/tmp/vocab.json")
    monkeypatch.setenv("RESPONSE_STORE_TTL_S", "3600")
    monkeypatch.setenv("LITELLM_LEAF_ENABLED", "true")
    monkeypatch.setenv("LOGS_DIR", "/tmp/test-logs")
    monkeypatch.setenv("EVENTS_LOG_MAX_MB", "42")

    resolver = ConfigResolver()
    assert resolver.resolve("headroom_cache_prefix_lock").value is False
    assert resolver.resolve("headroom_cache_prefix_lock").source_layer == ConfigLayer.SHELL_ENV
    assert resolver.resolve("headroom_min_free_vram_mb").value == 4096
    assert resolver.resolve("contract_events_path").value == "/tmp/test-events.ndjson"
    assert resolver.resolve("gateway_vocabulary_file").value == "/tmp/vocab.json"
    assert resolver.resolve("response_store_ttl_s").value == 3600
    assert resolver.resolve("litellm_leaf_enabled").value is True
    assert resolver.resolve("logs_dir").value == "/tmp/test-logs"
    assert resolver.resolve("events_log_max_mb").value == 42


def test_v2_config_descriptor_defaults():
    """Config descriptors expose expected defaults when unset."""
    assert isinstance(Config.headroom_cache_prefix_lock, bool)
    assert isinstance(Config.headroom_min_free_vram_mb, int)
    assert isinstance(Config.response_store_ttl_s, int)
    assert isinstance(Config.litellm_leaf_enabled, bool)
    assert isinstance(Config.events_log_max_mb, int)
