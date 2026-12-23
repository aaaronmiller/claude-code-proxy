# Implementation Plan: Clutch Gateway v2 Minimal Upgrade & Masterplan Alignment

**Branch**: `004-clutch-v2-upgrade` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/004-clutch-v2-upgrade/spec.md`, preserved intent from `specs/004-clutch-v2-upgrade/intent.md`, and `specs/004-clutch-v2-upgrade/inputs/`.

## Summary

Upgrade Clutch Gateway (`~/code/claude-code-proxy`) minimally and surgically to serve as a reliable live bridge until `/home/cheta/code/ai-gateway` (117/127 built, held on H-08) completes cutover: fix `scripts/xx` startup and multi-harness routing (`claude`, `codex`, `agy`, `omp`, `jcode`, `gemini`, `hermes`), close critical protocol/conversion gaps (Anthropic adaptive thinking/`signature_delta`/`cache_control`/`server_tool_use`, OpenAI `/v1/responses` + local `previous_response_id` state, Gemini `thoughtSignature` + Gemma system folding), enforce byte-immutable prompt-cache prefix locking in Headroom (`:8787`) with GPU/LAN LLM shaping, add leaf `litellm.acompletion` transport for non-OpenAI prefixes, harden `CLIProxyAPI` circuit-breaker failover, emit `ai-gateway`-compatible `ContractEvent` (`events.ndjson`) + `stack 6-kind routing-read contract` read-only views for `observability/views/current` (`:7432`), and prune dead platform bloat.

## Technical Context

**Language/Version**: Python 3.11+ (FastAPI gateway, Headroom patches, pytest suite) + Bash (`scripts/xx`, `scripts/headroom-start.sh`) + TypeScript/Bun consumer interface (`~/code/stack/observability/views/current`)  
**Primary Dependencies**: `fastapi`, `uvicorn`, `pydantic`, `openai`, `httpx`, `tiktoken`, `prometheus-client`, optional leaf `litellm` (`[project.optional-dependencies]`), `headroom` + `rtk`  
**Storage**: Local SQLite (`usage_tracking.db`, bounded response-chain ring) + append-only flock-locked `events.ndjson` (`GATEWAY_STATE_DIR` / `logs/`)  
**Testing**: `pytest` + `hypothesis` (offline fixtures only; zero live paid provider traffic in CI)  
**Target Platform**: Linux (WSL2 laptop + LAN Linux GPU workstations `big-surface` / `omarchy`)  
**Project Type**: Local HTTP middleware gateway + CLI launcher + telemetry producer  
**Performance Goals**: Zero hot-path scoring (`model-scan` snapshot boundary preserved); <15ms proxy translation overhead; `count_tokens` within 5% of target tokenizer  
**Constraints**: Loopback-only binding (`127.0.0.1`) by default; zero literal secrets in git or telemetry (`zero-secret scrubbing contract`/`global key-store contract`); strict byte-immutable prompt-cache prefixes; all config via `ConfigResolver`  
**Scale/Scope**: Single operator running concurrent multi-harness sessions across 3 mesh machines; ~15–20 focused files modified across `src/`, `scripts/`, `profiles/`, `tests/`

## Constitution Check

*GATE: Evaluated against `.specify/memory/constitution.md` Core Principles (mechanically extracted headings).*

- **I. Existing Research Before Building (NON-NEGOTIABLE)**: **PASS.** Surveyed local repos (`ai-gateway` 117/127 built `86e91f6`, `observability/views/current`, `claude-code-proxy` `specs/000..003`) and public prior art (`BerriAI/litellm`, `kaitranntt/ccs`, `musistudio/claude-code-router`, `fuergaosi233/claude-code-proxy`, `1rgs/claude-code-proxy`). Reuses `CLIProxyAPI` for OAuth and `litellm` as a leaf transport rather than rebuilding either.
- **II. Synthesis Verification**: **PASS.** Verified installed binary versions (`claude 2.1.333`, `codex 0.172.0`, `omp 19.3.0`, `jcode v1.1.8`, `gemini`, `agy`), confirmed `ai-gateway` live build state (correcting stale Nov 27 doc), and verified Gemini `thoughtSignature`, `GOOGLE_GEMINI_BASE_URL`, and Codex `/v1/responses` `previous_response_id` via primary web probes.
- **III. Safe Destructive Operations (NON-NEGOTIABLE)**: **PASS.** No destructive file deletions or git history rewrites in this preparation phase; optional removals (`strawberry-graphql`, `specs/002` archival, `web-ui`/`crosstalk` disposition) require explicit operator authorization or clean archival with recovery notes.
- **IV. Changelog Discipline**: **PASS.** Dedicated task (`T027`) updates root `CHANGELOG.md` `[Unreleased]` before completion.
- **V. Progressive Disclosure**: **PASS.** Root `AGENTS.md` (<100 lines) and existing `CLAUDE.md` (221 lines) both remain strictly under the 300-line ceiling, pointing to `.specify/memory/constitution.md` and `specs/004-clutch-v2-upgrade/` for deep details.
- **VI. Single Source of Truth for Configuration**: **PASS.** Explicitly fixes existing `os.environ.get` violations in `src/services/logging/event_logger.py` and routes every new knob (Headroom prefix-lock, VRAM guard, `ContractEvent` path, `GATEWAY_VOCABULARY_FILE`, leaf `litellm`, `/v1/responses` store) through `ConfigResolver` + `src/core/config_manifest.py` (`FR-008`).

## Project Structure

### Documentation (this feature)

```text
specs/004-clutch-v2-upgrade/
├── intent.md                # Canonical feature intent (US-1..US-8, PROMPT-1..4)
├── spec.md                  # Operational contract (FR-001..FR-016, EVAL-001..016)
├── plan.md                  # This file (architecture, constitution check, derivations)
├── research.md              # Deliberative refinement passes & live binary audit
├── data-model.md            # ContractEvent, ResponseChain, PrefixBoundary schemas
├── quickstart.md            # Offline verification & dry-run validation playbook
├── traceability.md          # PROMPT -> US -> FR -> EVAL -> Task matrix
├── substrate.md             # Honesty & pre-lock vs live-resolve declaration
├── tasks.md                 # Executable, gate-backed task list (T001..T028)
├── contracts/               # JSON Schema & HTTP API contracts
│   ├── contract-events.schema.json
│   ├── routing-read-api.md
│   └── protocol-adapters.md
├── inputs/                  # Preserved input-handoff snapshot + conversion README
├── sources/                 # Verbatim operator prompts (prompt-1..4.txt)
└── evidence/                # Captured preparation gate outputs
```

### Source Code (repository root)

```text
scripts/
├── xx                                     # Compact multi-harness launcher (FR-012)
└── headroom-start.sh                      # GPU/VRAM-guarded Headroom startup (FR-013)
compression/scripts/
└── patch-headroom-kompress.py             # Cache-prefix-locked Headroom patch (FR-013)
profiles/
└── profiles.json                          # Add agy, omp, jcode, gemini, bypass profiles (FR-004, FR-012)
src/
├── api/
│   ├── endpoints.py                       # Anthropic adaptive thinking, count_tokens, server tools (FR-001, FR-002, FR-007)
│   ├── openai_endpoints.py                # OpenAI /v1/responses + previous_response_id (FR-003)
│   ├── gemini_endpoints.py                # NEW: Gemini AI Studio ingress + thoughtSignature (FR-011, FR-015)
│   └── routing_read_api.py                # NEW: Read-only stack 6-kind routing-read contract 6-kind routing API (FR-014, FR-016)
├── core/
│   ├── client.py                          # Leaf litellm transport + CLIProxyAPI failover (FR-005, FR-006)
│   ├── config_manifest.py                 # Manifest entries for all new knobs (FR-008)
│   ├── profiles.py                        # Wire reserved subagent_model slot (FR-004)
│   ├── response_store.py                  # NEW: Bounded local previous_response_id hydration (FR-003)
│   └── circuit_breaker.py                 # Hardened CLIProxyAPI 401/429 isolation (FR-006)
└── services/
    ├── conversion/
    │   ├── request_converter.py           # Effort/thinking/cache_control/Gemma folding/signature stripping (FR-001, FR-002, FR-015)
    │   └── response_converter.py          # thinking_delta, signature_delta, thoughtSignature echo (FR-001, FR-011, FR-015)
    └── logging/
        ├── event_logger.py                # Migrate env reads to ConfigResolver (FR-008)
        └── contract_events.py             # NEW: Flock-safe ContractEvent (events.ndjson) + secret scrubbing (FR-014, FR-016)
tests/
├── test_xx_launcher.py                    # NEW: EVAL-012 launcher tests
├── test_cache_prefix_lock.py              # NEW: EVAL-013 prefix-immutability & GPU guard tests
├── test_contract_events.py                # NEW: EVAL-014, EVAL-016 ContractEvent & stack 6-kind routing-read contract tests
├── test_responses_and_gemini.py           # NEW: EVAL-003, EVAL-011, EVAL-015 protocol tests
└── test_protocol_parity_v2.py             # NEW: EVAL-001, EVAL-002, EVAL-004..010 tests
```

## Architecture & Derivation Decisions

Every derived choice traces directly to `spec.md` clauses and `research.md`:

1. **Launcher Repair & Multi-Harness Support (`FR-012`):** Fix `scripts/xx` silent exits under `set -euo pipefail` (`source crash-guard.sh` guard, `if [ -n "$_v" ]` config guards, `headroom_url` key alignment), route `p` -> `:8787` (Headroom -> Clutch `:8082`), `b` -> `:8082` (Clutch bypass without Headroom), `d` -> direct unset; fix `g)` -> `agy` and headless Codex -> `codex exec` + `-c model_provider=clutch`; add `m)` (`omp` via `--config` overlay), `j)` (`jcode` via `-p` / `run`), and `e)` (`gemini` via `GOOGLE_GEMINI_BASE_URL`).
2. **Cache-Prefix-Locked Compression & GPU Shaping (`FR-013`):** Keep RTK standardized on `p` route (runs before context caching). Patch/configure Headroom (`:8787`) so every system/tool/message block at or before the last `cache_control` breakpoint (or auto-cache watermark) is locked byte-for-byte; run GPU Kompress/LLM shaping only on uncached tails with `HEADROOM_MIN_FREE_VRAM_MB` fallback to CPU/LAN relay; pass `/v1/responses` and `/v1beta/models/*` through untouched.
3. **Anthropic, Codex `/v1/responses`, and Gemini/Gemma Fidelity (`FR-001`, `FR-002`, `FR-003`, `FR-007`, `FR-011`, `FR-015`):** Extend `request_converter.py` and `response_converter.py` for adaptive thinking, `effort` <-> `reasoning_effort` <-> `thinkingConfig`, `thinking_delta`/`signature_delta`, `output_config.format`, `cache_control`, `server_tool_use`, `tiktoken` `count_tokens`, bounded local `previous_response_id` hydration (`response_store.py`), Gemini `/v1beta/models/*` ingress (`gemini_endpoints.py`), verbatim `thoughtSignature` echo on Gemini-to-Gemini turns, foreign signature stripping on cross-provider failover, and Gemma `system`-role folding into initial `user` turn.
4. **Subagent Routing, Leaf `litellm`, and Chained `CLIProxyAPI` (`FR-004`, `FR-005`, `FR-006`):** Wire `subagent_model` in `src/core/profiles.py` under `ACTIVE_PROFILE` `contextvars`; add optional leaf `litellm.acompletion` dispatch inside `src/core/client.py` solely for non-OpenAI provider prefixes (`bedrock/`, `vertex_ai/`, `cohere/`) beneath Clutch's cascade/breaker/quota layers; harden `CLIProxyAPI` 401/429 breaker thresholds.
5. **Masterplan Observability & Config Parity (`FR-008`, `FR-014`, `FR-016`):** Add `src/services/logging/contract_events.py` emitting strict RFC 3339 `ContractEvent` JSON lines (`events.ndjson`, flock-locked monotonic `seq`, `GATEWAY_VOCABULARY_FILE` kinds, secret/home-path scrubbing) matching `~/code/stack/observability/views/current/readers/events-adapter.ts` and `~/code/ai-gateway`; add read-only `/api/v1/routing-read/*` covering all 6 `stack 6-kind routing-read contract` views (`route_decisions`, `snapshots`, `forecasts`, `period_reviews`, `call_records`, `alerts`); migrate `event_logger.py` to `ConfigResolver`.
6. **Cleanup & Offline Regression Gate (`FR-009`, `FR-010`):** Remove `strawberry-graphql` optional dep and unused stubs, archive `specs/002-profile-routing/` and stale `plan/` sketches (leaving `crosstalk`/`fusion` and `web-ui` gated on OQ-1/OQ-2), and validate the full `pytest` suite plus CCR reference fixture diffs before live traffic.
