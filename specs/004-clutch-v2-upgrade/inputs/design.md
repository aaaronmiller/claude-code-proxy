---
date: 2026-11-30 23:20:00 PST
ver: 1.0.0
author: cheta
model: Gemini 4 Hydrogen
tags: [spec-prep, design, clutch-gateway, upgrade, triage]
---

# Clutch Gateway v2 Upgrade Design v1.0

## 1. Architecture Summary

Clutch Gateway (`~/code/claude-code-proxy`) remains a focused Python/FastAPI middleware gateway. Rather than replacing its hand-built converter, 4-layer cascade, circuit breakers, RTK/Headroom compression, or `model-scan` snapshot boundary, this upgrade:
1. Closes the **modern Claude Code & Codex protocol gaps** using `musistudio/claude-code-router` (CCR) as a reference benchmark for SSE delta fidelity and token counting.
2. Adds **LiteLLM (`litellm.acompletion`) strictly as a leaf transport adapter** inside `src/core/client.py` for non-OpenAI-compatible backends (e.g., Bedrock, Vertex AI), preserving Clutch's cascade and quota accounting above it.
3. Hardens the **existing chained `CLIProxyAPI` lane** behind circuit breakers and health checks (borrowing operational patterns from `kaitranntt/ccs`) without reimplementing OAuth flows in Python.
4. Audits and prunes stale specs (`specs/000..003`) and dead platform weight.

---

## 2. Feature Triage (with Sources)

### 2.1 Features We WANT (Incorporate / Complete)

| Feature | Why we want it | Source |
|---|---|---|
| **Adaptive thinking (`signature_delta`, `thinking_delta`) & `effort` passthrough** | Required by modern Claude Code (`--effort`, Claude 5.x/Fable 5.2); currently missing or partial | `specs/000` `final-report.md`; `plan/01-CURRENT-STATE-AND-GAPS.md` (F01); reference: `musistudio/claude-code-router` `anthropic.transformer.ts` |
| **Prompt caching (`cache_control` / automatic caching) preservation** | Prevents blowing through token quotas on repeated system/tool prompts | `specs/000` `final-report.md`; `plan/01-CURRENT-STATE-AND-GAPS.md` (F01); reference: CCR PR #1220 |
| **Structured outputs (`output_config.format`)** | Modeled only today; needed by modern agent tool/schema workflows | `specs/000` `final-report.md`; `plan/01-CURRENT-STATE-AND-GAPS.md` (F01) |
| **Server-declared tools (`web_search`, `web_fetch`, `memory`, `code_execution`)** | Claude Code increasingly emits `server_tool_use`; currently unmapped in `request_converter.py` | `specs/000` `final-report.md`; `plan/01-CURRENT-STATE-AND-GAPS.md` (F01); reference: CCR PR #1230 |
| **OpenAI `/v1/responses` endpoint (stateful response-stream)** | Required by Codex CLI (`0.145.0+`) and modern OpenAI agent workflows; `openai_endpoints.py` only has `/v1/chat/completions` and `/v1/models` | `src/api/openai_endpoints.py` inspection; Codex CLI `0.145.0` behavior |
| **Subagent model & effort routing (`subagent_model` + inline selectors)** | `subagent_model` is already reserved in `src/core/profiles.py:36` but unimplemented; unlocks cheap/fast subagent delegation | `specs/002` `audit-gap-analysis.md` Part 2 item 5; `src/core/profiles.py` |
| **Tokenizer-accurate `/v1/messages/count_tokens`** | Current endpoint uses naive `char/4` heuristic; causes inaccurate compaction/budgeting | `plan/01-CURRENT-STATE-AND-GAPS.md` (F01); reference: CCR `server.ts` |
| **LiteLLM leaf transport adapter (`litellm.acompletion`)** | Adds Bedrock, Vertex AI, Cohere, and 100+ non-OpenAI backends with minimal code while keeping Clutch's cascade/compression above it | User prompt; `src/core/client.py` inspection (currently `AsyncOpenAI` only) |
| **Chained `CLIProxyAPI` lane health & circuit-breaker isolation** | Already chaining `CLIProxyAPI`, but 401/429/stalls on OAuth lanes need clean breaker isolation + multi-CLI launcher parity | User prompt; `kaitranntt/ccs` health/proxy patterns; `src/core/circuit_breaker.py` |
| **Multi-meter `QuotaMeter` + failure-rate (>10%) surfacing** | Surfaces provider failure rates and quota headroom across Groq/Cerebras/OpenRouter/Zen/Go | Living Documents `intent-archaeology.md` (2026-10-30); `plan/01-CURRENT-STATE-AND-GAPS.md` (F06) |
| **Multi-CLI launcher extension (`xx` for `codex`, `omp`, and `agy`, not just `claude`)** | Unifies `OPENAI_BASE_URL` / `ANTHROPIC_BASE_URL` / `agy` profile switching without alias sprawl | `scripts/xx`; `kaitranntt/ccs` multi-target CLI ergonomics |
| **Bidirectional `agy` / Gemini protocol adapter (`generateContent` <-> Anthropic/OpenAI)** | Makes `agy`, `codex`, and `claude` model- and provider-agnostic in both directions (including routing `claude`/`codex` into Gemini/Google AI Ultra lanes via `CLIProxyAPI` and exposing an `agy` profile in `profiles/profiles.json`) | `agy --help` inspection; `SPEC-011` (note: `agy` currently lacks a `--base-url` flag, so outbound `agy` -> Clutch needs either proxy interception or worker delegation, while inbound/upstream Gemini support is direct) |

### 2.2 Features We DO NOT WANT (Reject)

| Feature | Why we reject it | Source |
|---|---|---|
| **Full replacement of Clutch converter/router with LiteLLM** | Throws away hand-tuned tool-call recovery, RTK/Headroom compression, F18 allocator, and `model-scan` bindings | `specs/000` `final-report.md` ("Do not fully replace the gateway with LiteLLM"); `plan/01-CURRENT-STATE-AND-GAPS.md` §1.1 |
| **Multi-tenant SaaS governance (Postgres, virtual keys, team RBAC, billing)** | Overkill for a single-operator local/LAN fleet; adds heavy operational overhead | `specs/000` `final-report.md`; `BerriAI/litellm` enterprise features |
| **Reimplementing OAuth PKCE/refresh flows inside Clutch** | High-churn maintenance across 6+ consumer CLIs; `CLIProxyAPI` already handles this as a chained upstream | `kaitranntt/ccs` (`CLIProxyAPI` delegation); user prompt |
| **A2A protocol / MCP Gateway inside the proxy** | Out of scope for a message-routing middleware gateway | `BerriAI/litellm` README |

### 2.3 Features to CONSIDER REMOVING or ARCHIVING (Cleanup)

| Item | Current state | Recommendation & Source |
|---|---|---|
| **GraphQL (`strawberry-graphql`) optional dependency & unused platform stubs** | Non-core platform weight noted in `specs/000` pivot | **Remove** (`pyproject.toml`, `specs/000` `final-report.md`) |
| **Unimplemented `specs/002` `proxies profile` CLI drift & stale `specs/002/tasks.md`** | Code (`src/core/profiles.py`, `profiles/profiles.json`) already built 9 features differently from `specs/002` | **Archive `specs/002`**, fold remaining `subagent_model` + `proxies profile` parity into `004` (`specs/002/audit-gap-analysis.md`) |
| **Superseded `plan/` brainstorms (`F17` browser aggregator, duplicate `00-MASTER-PLAN.md` v1 docs)** | Unimplemented sketches cluttering root `plan/` | **Archive** (`plan/01-CURRENT-STATE-AND-GAPS.md` §2; Living Documents `what-to-do.md`) |
| **Broken/half-wired `web-ui/` SvelteKit surface** | User previously called it "totally broken"; analytics under-surfaced | **Decide:** either strip to a minimal config/breaker/failure-rate view or remove in favor of Textual TUI + Grafana (`plan/01-CURRENT-STATE-AND-GAPS.md` F15; `intent.md` OQ-2) |
| **`crosstalk.py` & `fusion.py` inside gateway core** | Working (`F10`/`F12`) but orthogonal to protocol middleware | **Consider extracting** to a sibling orchestration package (`specs/000` `final-report.md`; `intent.md` OQ-1) |
| **Legacy `scripts/install-aliases.sh` sprawl** | Superseded by `scripts/xx` launcher | **Deprecate/remove** once `xx` covers `codex`/`omp` (`current_features_recreate.md` §10) |

---

## 3. Technical Design for Upgrade

### 3.1 Protocol & Converter (`src/api/` & `src/services/conversion/`)
- **`endpoints.py` + `request_converter.py` + `response_converter.py`:**
  - (`SPEC-001`) Map `thinking` (`adaptive` / `enabled`), `output_config.effort`, and `output_config.format` cleanly to OpenAI `reasoning_effort` / `response_format` (or passthrough on native Anthropic lanes), and emit `thinking_delta` / `signature_delta` SSE blocks.
  - (`SPEC-002`) Preserve `cache_control` where upstream supports it and route/adapt server-declared tools (`web_search`, `web_fetch`, `memory`, `code_execution`).
  - (`SPEC-003`) Add `/v1/responses` in `openai_endpoints.py` for Codex CLI `0.145.0+` compatibility.
  - (`SPEC-007`) Upgrade `/v1/messages/count_tokens` to use `tiktoken` / model-family tokenizers instead of `char/4`.

### 3.2 Leaf LiteLLM Adapter & Chained `CLIProxyAPI` (`src/core/client.py` & `rotation.py`)
- (`SPEC-005`) Keep `AsyncOpenAI` as the default fast path; add an optional `litellm` transport branch in `client.py` triggered only by non-OpenAI provider prefixes (`bedrock/`, `vertex_ai/`, `cohere/`, etc.), returning normalized chunks into `response_converter.py`.
- (`SPEC-006`) Treat the chained `CLIProxyAPI` lane as a first-class registered upstream in `rotation.py` with dedicated circuit-breaker thresholds and 401/429 fast-failover to API-key / free lanes.

### 3.3 Subagent Routing, Config Parity, Multi-Harness & Cleanup
- (`SPEC-004`) Wire the reserved `subagent_model` field in `ProfileContext` and allow request-header or body-level model/effort hints to override tier selection within `ACTIVE_PROFILE` `contextvars`.
- (`SPEC-008`) Preserve `ConfigResolver` single-source parity across CLI/TUI/Web UI (`specs/001`).
- (`SPEC-009`, `SPEC-010`) Execute the removal/archival list above and validate against the offline regression suite plus CCR reference fixtures.
- (`SPEC-011`) Add bidirectional Gemini (`generateContent` / `streamGenerateContent`) <-> Anthropic/OpenAI translation, an `agy` routing profile in `profiles/profiles.json`, `CLIProxyAPI` Gemini/Antigravity upstream lane wiring, and resolve `agy` outbound interception (since `agy --help` exposes no `--base-url` flag).

### 3.4 `xx` Launcher Fixes, Cache-Safe GPU Headroom & Observability Wiring
- (`SPEC-012`) Fix `scripts/xx` (`~/.local/bin/xx`): currently aborts silently (`exit=1`) under `set -euo pipefail` when `crash-guard.sh` runs `unalias cgr` or when `_cfg` returns empty (`[ -n "$_v" ] && ...`). Also fix `g)` mapping `AGENT_NAME=antigravity` -> `agy` (matching `/home/cheta/.local/bin/agy`), and ensure `b` (bypass) works consistently for `c`/`x`/`g` without silent proxy-only errors.
- (`SPEC-013`) Standardize Headroom + RTK with **cache-prefix preservation**: never mutate system/tool/message blocks up to the last `cache_control` breakpoint (only compress uncached suffixes or non-cached turns), and auto-enable Headroom's local GPU LLM routing/shaping (`headroom-start.sh` NVIDIA/Intel detection + `headroom-relay.py` when running on a non-GPU laptop).
- (`SPEC-014`) Wire Clutch's `usage_tracking.db`, `/api/breakers`, and `event_logger` JSONL into `~/code/stack/observability/views/current/readers/routing.ts` and `events-adapter.ts` so `:7432` (and unified `:4173/observability/`) replaces its `absentOwner("routing")` stub with live Clutch telemetry.
