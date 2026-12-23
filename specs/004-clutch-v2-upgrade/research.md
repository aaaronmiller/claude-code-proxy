# Research & Deliberative Refinement Findings: Clutch Gateway v2 Upgrade

**Date**: 2026-12-01  
**Methods**: Live host binary inspection (10 harnesses), local codebase/masterplan audit (`ai-gateway`, `observability/views/current`, `build-dashboard`, `claude-code-proxy`), primary web verification probes, and two in-context Deliberative Refinement passes (`deliberative-refinement` v1.1.0).

## 1. Installed Harness Audit (Verified 2026-11-30)

| Harness | Installed Path & Version | Wire Protocol / Custom Endpoint | Gaps Caught in Current Clutch / `xx` |
|---|---|---|---|
| **Claude Code** | `/home/cheta/.npm-global/bin/claude` (`2.1.333`) | Anthropic Messages (`ANTHROPIC_BASE_URL`), `--effort`, `--agents`, `ultrareview` | Missing adaptive thinking, `signature_delta`, `output_config.format`, `cache_control`, `server_tool_use`, accurate `count_tokens`, `anthropic-beta` filtering |
| **Codex CLI** | `/home/cheta/.npm-global/bin/codex` (`0.172.0`) | OpenAI Responses API (`/v1/responses`, `previous_response_id`), `codex exec`, `-c model_provider=...` | Missing `/v1/responses` endpoint & local `previous_response_id` state hydration; `scripts/xx:295` omits `exec` for headless runs and relies on `OPENAI_BASE_URL` alone |
| **Antigravity (`agy`)** | `/home/cheta/.local/bin/agy` | `--model`; no `--base-url` flag exposed | `scripts/xx:221` names `antigravity` instead of `agy`; outbound requires proxy interception or worker delegation (OQ-3) |
| **OMP** | `/home/cheta/.local/bin/omp` (`19.3.0`) | Multi-provider (`--model`, `--smol`, `--slow`, `--plan`, `--config=<overlay>`, `-p`) | Missing from `scripts/xx` and `profiles/profiles.json` |
| **jcode** | `/home/cheta/.local/bin/jcode` (`v1.1.8`) | Daemon + `jcode provider add` (OpenAI-compatible) + `jcode run` | Missing from `scripts/xx` and `profiles/profiles.json` |
| **Gemini CLI** | `/home/cheta/.npm-global/bin/gemini` | Gemini API (`GOOGLE_GEMINI_BASE_URL`, `GOOGLE_VERTEX_BASE_URL`, `thoughtSignature`) | Missing Gemini ingress (`/v1beta/models/*`), `thoughtSignature` preservation, and `scripts/xx` entry |
| **OpenCode / Hermes / Pi / Qwen** | `1.19.6` / venv / `1.7.0` / `0.29.1` | OpenAI-compatible (`/p/<profile>/v1`) | Already profiled; benefit from `xx` `set -e` crash fix and bypass profiles |

## 2. Live Defects Discovered in `scripts/xx` and `event_logger.py`

1. **`scripts/xx` silent startup abort (`exit=1`):** Traced via `bash -x /home/cheta/.local/bin/xx doctor`: `source ~/.config/crash-guard/crash-guard.sh` executes `unalias cgr` which fails under `set -euo pipefail`, AND `~/.xx/config.json` uses `headroom_url` while `scripts/xx:91` queries `headroom_health_url` (empty `_v` fails `[ -n "$_v" ] && ...` under `set -e`).
2. **Headroom bypassed on `p` route:** `~/.xx/config.json` sets `base_url: http://127.0.0.1:8082`, so `xx` starts Headroom on `:8787`, waits for `:8787/health`, and then sends traffic straight to `:8082`. Fix: `p` routes through `:8787` (Headroom -> `:8082`), `b` routes directly to `:8082` (bypassing Headroom), `d` unsets proxy vars.
3. **Constitution Principle VI violation in `src/services/logging/event_logger.py`:** Lines 38–40 call `os.environ.get("LOGS_DIR")` and `os.environ.get("EVENTS_LOG_MAX_MB")` directly instead of `ConfigResolver`.

## 3. Masterplan & `ai-gateway` Live Reconciliation

- Inspected `/home/cheta/code/ai-gateway` (`86e91f6`) and `build-dashboard/components/routing-and-capacity-gateway.md`: **`ai-gateway` is already built (117/127 tasks, 92%, review accepted)**, correcting the stale Nov 27 `routing-and-capacity/spec/design.md` note.
- `ai-gateway` is a thin configuration/evidence wrapper around a pinned LiteLLM release, currently **held on H-08** (release form/checksum `unknown`) and operator cutover probes (`T041`, `T043`, `T095`).
- Clutch `004-clutch-v2-upgrade` therefore acts as the **minimal live bridge** today, emitting the exact `ContractEvent` schema expected by `~/code/stack/observability/views/current/readers/events-adapter.ts` (`envelope_version`, `producer_id`, `producer_epoch`, `seq`, `source`, `machine_id`, strict RFC 3339 `occurred_at`, `kind`, `name`, `payload`, `rebuilt`) and `stack 6-kind routing-read contract` read views so Observability transitions seamlessly on `ai-gateway` cutover.

## 4. Deliberative Refinement Outcomes (2 Passes)

### Pass 1: Protocol, Harness & Cache-Safe Compression (`V(5,3,1)` Structured Review)
- **Gemini `thoughtSignature` (verified via web probe):** Gemini 2.5/3/4 returns `400 INVALID_ARGUMENT` if `thoughtSignature` is omitted on multi-turn `functionCall` turns. Decision: echo verbatim within Gemini family; strip foreign signatures cleanly during cross-provider failover; fold `system` into initial `user` turn for Gemma checkpoints lacking system-role support.
- **Codex `/v1/responses` statefulness (verified via web probe):** `previous_response_id` breaks under `store: false` or cross-provider translation. Decision: add a bounded local `ResponseChainStore` (`src/core/response_store.py`) to hydrate history automatically.
- **Headroom/RTK cache-prefix lock (adversarial audit):** Re-compressing historical turns before a `cache_control` breakpoint causes a 100% cache miss (5–10x cost spike). Decision: RTK runs pre-context (cache-safe -> standardize); Headroom (`:8787`) locks all bytes up to the last `cache_control` / auto-cache watermark verbatim, compresses only uncached tails using GPU Kompress/LLM shaping (`HEADROOM_MIN_FREE_VRAM_MB` guard + LAN `headroom-relay.py`), and passes `/v1/responses` + `/v1beta/models/*` untouched.

### Pass 2: Masterplan Coexistence & Observability (`V(7,3,1)` Expert Council)
- **Unanimous (7/7):** Do not touch `ai-gateway` or `stack/manifest.json`; add `ContractEvent` (`events.ndjson`) + read-only `/api/v1/routing-read/*` in Clutch; enforce `ConfigResolver` in `event_logger.py`; keep `crosstalk`/`fusion` and `web-ui` gated on OQ-1/OQ-2; enforce strict loopback (`127.0.0.1`) binding when `xx` passes placeholder `pass` keys.
