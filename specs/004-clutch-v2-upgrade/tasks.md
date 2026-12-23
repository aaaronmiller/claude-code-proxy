---
description: "Executable task list for Clutch Gateway v2 minimal upgrade and masterplan alignment"
---

# Tasks: Clutch Gateway v2 Minimal Upgrade & Masterplan Alignment

**Input**: Design documents from `specs/004-clutch-v2-upgrade/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`)  
**Prerequisites**: All tasks stay unchecked until implementation runs in a fresh session (preparation-only stop gate).

## Format
Every task states `Serves:`, `Depends on:`, Files:, Gate:, and `Recovery:`.

---

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Verify offline pytest harness baseline and fixture directory structure. Serves: FR-010; Depends on: none; Files: `tests/conftest.py`, `tests/fixtures/`; Gate: `pytest -q` runs offline baseline with exit 0 and records current pass count; Recovery: `git checkout -- tests/conftest.py` (no runtime mutation).
- [x] T002 [P] Add optional `litellm` extra dependency declaration in `pyproject.toml` (leaf transport only, off by default). Serves: FR-005; Depends on: none; Files: `pyproject.toml`; Gate: `python3 -c "import tomllib; d=tomllib.load(open('pyproject.toml','rb')); assert 'litellm' in str(d['project']['optional-dependencies'])"`; Recovery: `git checkout -- pyproject.toml`.

---

## Phase 2: Foundational (Config Single Source of Truth & Shared Contracts)

- [x] T003 Register all new v2 settings (`HEADROOM_CACHE_PREFIX_LOCK`, `HEADROOM_MIN_FREE_VRAM_MB`, `CONTRACT_EVENTS_PATH`, `GATEWAY_VOCABULARY_FILE`, `RESPONSE_STORE_TTL_S`, `LITELLM_LEAF_ENABLED`) in `src/core/config_manifest.py` and `ConfigResolver`. Serves: FR-008; Depends on: T001; Files: `src/core/config_manifest.py`, `src/core/config_resolver.py`; Gate: `pytest -q tests/test_config_resolver.py` passes with 100% manifest parity; Recovery: `git checkout -- src/core/config_manifest.py src/core/config_resolver.py`.
- [x] T004 Migrate direct `os.environ.get` calls in `src/services/logging/event_logger.py` (`LOGS_DIR`, `EVENTS_LOG_MAX_MB`) to `ConfigResolver` to satisfy Constitution Principle VI. Serves: FR-008; Depends on: T003; Files: `src/services/logging/event_logger.py`, `tests/test_contract_events.py`; Gate: static grep finds zero `os.environ` references in `src/services/logging/event_logger.py` and unit tests pass; Recovery: `git checkout -- src/services/logging/event_logger.py`.
- [x] T005 [P] Add secret-and-path scrubber utility matching `zero-secret scrubbing contract` (strips API keys, bearer tokens, and home directory paths from event payloads and error messages). Serves: FR-016; Depends on: T003; Files: `src/services/logging/scrub.py`, `tests/test_contract_events.py`; Gate: planted-secret and home-path test vectors yield zero matches (`EVAL-016`); Recovery: remove `src/services/logging/scrub.py`.

---

## Phase 3: User Story 1 - Modern Coding-Agent Protocol Parity (Priority: P1)

- [ ] T006 [US1] Implement Anthropic `thinking.type: "adaptive"`, `output_config.effort`, `output_config.format`, and `anthropic-beta` header filtering for non-Anthropic lanes in `request_converter.py` and `endpoints.py`. Serves: FR-001; Depends on: T003; Files: `src/services/conversion/request_converter.py`, `src/api/endpoints.py`; Gate: `pytest -q tests/test_protocol_parity_v2.py -k "effort or adaptive or structured or beta"` passes (`EVAL-001`); Recovery: `git checkout -- src/services/conversion/request_converter.py src/api/endpoints.py`.
- [ ] T007 [US1] Emit `thinking_delta` and `signature_delta` SSE blocks accurately in `response_converter.py` and pass `ultrareview` native requests cleanly. Serves: FR-001; Depends on: T006; Files: `src/services/conversion/response_converter.py`, `src/api/endpoints.py`; Gate: `pytest -q tests/test_protocol_parity_v2.py -k "signature_delta or thinking_delta"` passes (`EVAL-001`); Recovery: `git checkout -- src/services/conversion/response_converter.py`.
- [ ] T008 [US1] Preserve `cache_control` breakpoints for supporting upstreams and handle `server_tool_use` (`web_search`, `web_fetch`, `memory`, `code_execution`) without silent truncation. Serves: FR-002; Depends on: T006; Files: `src/services/conversion/request_converter.py`, `src/services/conversion/response_converter.py`, `tests/test_protocol_parity_v2.py`; Gate: `pytest -q tests/test_protocol_parity_v2.py -k "cache_control or server_tool"` passes (`EVAL-002`); Recovery: `git checkout -- src/services/conversion/`.
- [ ] T009 [US1] Create bounded local `ResponseChainStore` (`src/core/response_store.py`) keyed by `response_id` with TTL/size eviction to hydrate `previous_response_id` across providers. Serves: FR-003; Depends on: T003; Files: `src/core/response_store.py`, `tests/test_responses_and_gemini.py`; Gate: `pytest -q tests/test_responses_and_gemini.py -k "response_store"` passes; Recovery: remove `src/core/response_store.py`.
- [ ] T010 [US1] Add `POST /v1/responses` and `/p/{profile}/v1/responses` (HTTP SSE + non-streaming + clean WebSocket fallback response) in `src/api/openai_endpoints.py` wired to `ResponseChainStore`. Serves: FR-003; Depends on: T009; Files: `src/api/openai_endpoints.py`, `tests/test_responses_and_gemini.py`; Gate: `pytest -q tests/test_responses_and_gemini.py -k "responses_endpoint"` passes (`EVAL-003`); Recovery: `git checkout -- src/api/openai_endpoints.py`.

---

## Phase 4: User Story 2 - Reliable Compact Launcher & Cache-Safe GPU Compression (Priority: P1)

- [ ] T011 [US2] Fix `scripts/xx` startup crashes (`set +e` guard around `crash-guard.sh` `unalias cgr`, `if [ -n "$_v" ]` config guards, `headroom_url` key alignment), route `p` -> `:8787` (Headroom) vs `b` -> `:8082` (bypass) vs `d` -> direct, fix `g)` -> `agy`, and fix headless Codex to invoke `codex exec` + `-c model_provider=clutch`. Serves: FR-012; Depends on: T001; Files: `scripts/xx`, `tests/test_xx_launcher.py`; Gate: `pytest -q tests/test_xx_launcher.py` and `xx doctor` exit 0 (`EVAL-012`); Recovery: `git checkout -- scripts/xx`.
- [ ] T012 [US2] Add `m)` (`omp` via `--config` overlay), `j)` (`jcode` via `-p` / `run`), and `e)` (`gemini` via `GOOGLE_GEMINI_BASE_URL`) to `scripts/xx` and add matching routing/bypass profiles in `profiles/profiles.json`. Serves: FR-012; Depends on: T011; Files: `scripts/xx`, `profiles/profiles.json`, `tests/test_xx_launcher.py`; Gate: dry-run (`-n`) across all 12 harness/route codes exits 0 (`EVAL-012`); Recovery: `git checkout -- scripts/xx profiles/profiles.json`.
- [ ] T013 [US2] Implement byte-immutable prompt-cache prefix locking in Headroom (`compression/scripts/patch-headroom-kompress.py`) so blocks at or before the last `cache_control` / auto-cache watermark are never mutated and `/v1/responses` + `/v1beta/models/*` pass through untouched. Serves: FR-013; Depends on: T003; Files: `compression/scripts/patch-headroom-kompress.py`, `tests/test_cache_prefix_lock.py`; Gate: `pytest -q tests/test_cache_prefix_lock.py -k "prefix_hash"` confirms identical SHA-256 across turns (`EVAL-013`); Recovery: `git checkout -- compression/scripts/patch-headroom-kompress.py`.
- [ ] T014 [US2] Add `HEADROOM_MIN_FREE_VRAM_MB` accelerator guard and LLM-shaping toggle to `scripts/headroom-start.sh` so GPU hosts run Kompress/LLM shaping on uncached tails and non-GPU/low-VRAM hosts fall back cleanly to CPU or LAN `headroom-relay.py`. Serves: FR-013; Depends on: T013; Files: `scripts/headroom-start.sh`, `tests/test_cache_prefix_lock.py`; Gate: `pytest -q tests/test_cache_prefix_lock.py -k "gpu_guard"` passes on mocked GPU, low-VRAM, and CPU-only hosts (`EVAL-013`); Recovery: `git checkout -- scripts/headroom-start.sh`.

---

## Phase 5: User Story 3 - Masterplan-Compatible Observability Integration (Priority: P1)

- [ ] T015 [US3] Implement `src/services/logging/contract_events.py` emitting flock-safe, monotonic-`seq`, strict RFC 3339 `ContractEvent` JSON lines (`events.ndjson`) backed by `GATEWAY_VOCABULARY_FILE` and `scrub.py`, validating against `contracts/contract-events.schema.json`. Serves: FR-014, FR-016; Depends on: T004, T005; Files: `src/services/logging/contract_events.py`, `src/api/endpoints.py`, `src/api/openai_endpoints.py`; Gate: `pytest -q tests/test_contract_events.py -k "schema or concurrent"` passes 12-writer flock test and schema validation (`EVAL-016`); Recovery: remove `src/services/logging/contract_events.py` and revert caller hooks.
- [ ] T016 [US3] Implement read-only `src/api/routing_read_api.py` exposing all 6 `stack 6-kind routing-read contract` views (`route-decisions`, `snapshots`, `forecasts`, `period-reviews` with >10% failure alert, `call-records`, `alerts`) mounted in `src/main.py` with zero state mutation. Serves: FR-014, FR-016; Depends on: T015; Files: `src/api/routing_read_api.py`, `src/main.py`, `tests/test_contract_events.py`; Gate: `pytest -q tests/test_contract_events.py -k "routing_read"` verifies all 6 views and state invariance (`EVAL-014`, `EVAL-016`); Recovery: remove `src/api/routing_read_api.py` and router mount in `src/main.py`.
- [ ] T017 [US3] Verify cross-schema compatibility against `~/code/stack/observability/views/current/readers/events-adapter.ts` `adaptEvent()` using a read-only fixture test (without mutating the sibling repo). Serves: FR-014, FR-016; Depends on: T015, T016; Files: `tests/test_contract_events.py`; Gate: fixture events emitted by Clutch parse cleanly under `adaptEvent()` regex and field checks (`EVAL-014`, `EVAL-016`); Recovery: Recovery does not apply (read-only test).

---

## Phase 6: User Story 4 - Bidirectional Multi-Harness Translation, Signatures & Provider Reach (Priority: P2)

- [ ] T018 [US4] Implement Gemini AI Studio ingress (`src/api/gemini_endpoints.py`: `/v1beta/models/{model}:generateContent` and `:streamGenerateContent`) with effort <-> `thinkingConfig` mapping and register in `src/main.py`. Serves: FR-011; Depends on: T006; Files: `src/api/gemini_endpoints.py`, `src/main.py`, `tests/test_responses_and_gemini.py`; Gate: `pytest -q tests/test_responses_and_gemini.py -k "gemini_ingress"` passes (`EVAL-011`); Recovery: remove `src/api/gemini_endpoints.py` and router mount.
- [ ] T019 [US4] Implement `thoughtSignature` verbatim round-trip on Gemini-to-Gemini tool turns (`extra_content.google.thought_signature` <-> `part.thoughtSignature`) and foreign-signature stripping on cross-provider failover. Serves: FR-011, FR-015; Depends on: T018; Files: `src/services/conversion/request_converter.py`, `src/services/conversion/response_converter.py`, `tests/test_responses_and_gemini.py`; Gate: `pytest -q tests/test_responses_and_gemini.py -k "thought_signature"` passes (`EVAL-015`); Recovery: `git checkout -- src/services/conversion/`.
- [ ] T020 [US4] Add Gemma `system`-role folding into initial `user` turn and structured HTTP `400`/`422` graceful capability refusal (never HTTP `500`) for unsupported tools/features. Serves: FR-015; Depends on: T006; Files: `src/services/conversion/request_converter.py`, `tests/test_responses_and_gemini.py`; Gate: `pytest -q tests/test_responses_and_gemini.py -k "gemma or graceful_degradation"` passes (`EVAL-015`); Recovery: `git checkout -- src/services/conversion/request_converter.py`.
- [ ] T021 [P] [US4] Wire the reserved `subagent_model` slot in `src/core/profiles.py` and `src/core/model_router.py` under `ACTIVE_PROFILE` `contextvars` isolation with header/body effort hints. Serves: FR-004; Depends on: T003; Files: `src/core/profiles.py`, `src/core/model_router.py`, `tests/test_protocol_parity_v2.py`; Gate: concurrent async test verifies zero cross-session profile leakage (`EVAL-004`); Recovery: `git checkout -- src/core/profiles.py src/core/model_router.py`.
- [ ] T022 [P] [US4] Add optional leaf `litellm.acompletion` transport branch inside `src/core/client.py` triggered only for non-OpenAI provider prefixes (`bedrock/`, `vertex_ai/`, `cohere/`) beneath Clutch's cascade, circuit breaker, and quota accounting. Serves: FR-005; Depends on: T002, T003; Files: `src/core/client.py`, `tests/test_protocol_parity_v2.py`; Gate: mocked non-OpenAI prefix routes via leaf adapter and trips circuit breaker on simulated 429/5xx (`EVAL-005`); Recovery: `git checkout -- src/core/client.py`.
- [ ] T023 [P] [US4] Harden `CLIProxyAPI` upstream lane health check and 401/429 fast-failover in `src/core/circuit_breaker.py` and `src/core/rotation.py`. Serves: FR-006; Depends on: T003; Files: `src/core/circuit_breaker.py`, `src/core/rotation.py`, `tests/test_protocol_parity_v2.py`; Gate: simulated 401/429 on `CLIProxyAPI` lane trips breaker and completes on standby API/free lane (`EVAL-006`); Recovery: `git checkout -- src/core/circuit_breaker.py src/core/rotation.py`.

---

## Phase 7: User Story 5 - Accurate Token Counting, Cleanup & Final Regression (Priority: P3)

- [ ] T024 [P] [US5] Upgrade `/v1/messages/count_tokens` in `src/api/endpoints.py` from `char/4` to `tiktoken` + model-family tool/thinking estimator within 5% accuracy. Serves: FR-007; Depends on: T006; Files: `src/api/endpoints.py`, `tests/test_protocol_parity_v2.py`; Gate: fixture prompts with tool schemas and thinking blocks stay within 5% of reference counts (`EVAL-007`); Recovery: `git checkout -- src/api/endpoints.py`.
- [ ] T025 [US5] Remove unused `strawberry-graphql` optional dependency from `pyproject.toml` and verify no active import references it. Serves: FR-009; Depends on: T001; Files: `pyproject.toml`; Gate: grep confirms zero `strawberry` imports and `pytest -q` passes (`EVAL-009`); Recovery: `git checkout -- pyproject.toml`.
- [ ] T026 [US5] Mark `specs/002-profile-routing/` and superseded v1 `plan/` sketches as archived/superseded with pointer banners to `specs/004-clutch-v2-upgrade/` (leaving `crosstalk`/`fusion` and `web-ui` intact until OQ-1/OQ-2 are decided). Serves: FR-009; Depends on: T021; Files: `specs/002-profile-routing/audit-gap-analysis.md`, `plan/README.md`; Gate: archival banners present and zero broken links or test regressions (`EVAL-009`); Recovery: `git checkout -- specs/002-profile-routing/audit-gap-analysis.md plan/README.md`.
- [ ] T027 [US5] Update `CHANGELOG.md` `[Unreleased]` section (Constitution Principle IV) with all added, fixed, changed, and removed items. Serves: FR-009, FR-010; Depends on: T006, T010, T012, T014, T016, T019, T024, T025; Files: `CHANGELOG.md`; Gate: `CHANGELOG.md` `[Unreleased]` lists every completed task group; Recovery: `git checkout -- CHANGELOG.md`.
- [ ] T028 [US5] Run full offline regression suite, reference-router (CCR) fixture diff, and `quickstart.md` verification commands with zero live paid upstream traffic. Serves: FR-010; Depends on: T027; Files: `tests/`; Gate: `pytest -q` exits 0 with 0 failures and all 16 evals (`EVAL-001`..`EVAL-016`) verified offline; Recovery: Recovery does not apply (verification only).
