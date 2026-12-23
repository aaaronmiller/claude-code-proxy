# Feature Specification: Clutch Gateway v2 Minimal Upgrade & Masterplan Alignment

**Feature Branch**: `004-clutch-v2-upgrade`  
**Created**: 2026-12-01  
**Status**: Draft  
**Input**: Preserved operator prompts `PROMPT-1` through `PROMPT-4` (`sources/`), Living Documents intent archaeology, and Deliberative Refinement Passes 1–2.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Modern Coding-Agent Protocol Parity (Priority: P1)

A solo operator runs current coding harnesses through the local gateway using reasoning effort, adaptive thinking, structured outputs, prompt cache markers, server-declared tools, and stateful response streams without silent stripping or crashes.

**Why this priority**: Core daily usability; broken protocol handling blocks every modern agent session.

**Independent Test**: Run offline protocol fixtures covering effort, thinking signatures, cache control, server tools, and stateful response streams; verify all pass without upstream errors.

**Acceptance Scenarios**:

1. **Given** a multi-turn client request with reasoning effort, adaptive thinking, and structured output constraints, **When** routed through the gateway, **Then** effort parameters, thinking-signature deltas, and schema constraints round-trip cleanly (`EVAL-001`).
2. **Given** a request with prompt cache-control markers and server-declared tool blocks, **When** routed through the gateway, **Then** cache markers are preserved on supporting upstreams and server tools route to a capable upstream or return an explicit capability refusal (`EVAL-002`).
3. **Given** a modern CLI sending a stateful response-stream request with response-ID chaining, **When** routed to either native or cross-provider upstreams, **Then** history hydrates cleanly and streaming/non-streaming tool turns complete with accurate token usage (`EVAL-003`).

---

### User Story 2 - Reliable Compact Launcher & Cache-Safe Local-GPU Compression (Priority: P1)

A solo operator launches any installed coding harness with one compact key-combination command selecting proxy (compression on), bypass (compression off), or direct routes, while compression strictly preserves prompt-cache prefixes and uses local GPUs when available.

**Why this priority**: Directly requested as mandatory baseline ergonomics and cost protection; the current launcher exits silently on startup.

**Independent Test**: Run launcher health and dry-run checks across every installed harness and route code, plus prefix-hash stability and GPU/CPU fallback tests for compression.

**Acceptance Scenarios**:

1. **Given** any valid agent, run-mode, route (proxy, bypass, direct), and model selector, **When** invoked via the compact launcher, **Then** dry-run and health checks exit zero and target the exact expected compression/gateway/direct path (`EVAL-012`).
2. **Given** multi-turn requests with prompt-cache breakpoints, **When** compression and terminal-output reduction run, **Then** every byte at or before the cache breakpoint stays identical while uncached tails use local GPU shaping when VRAM permits and fall back cleanly when absent (`EVAL-013`).

---

### User Story 3 - Masterplan-Compatible Observability & Clean Config Parity (Priority: P1)

A solo operator views gateway usage, failure rates (>10% alerts), circuit-breaker states, and routing decisions inside the unified observability layer using the exact same contract event and read-only interfaces as the stack's masterplan gateway, with zero config bypasses.

**Why this priority**: Enables immediate visibility in the unified observability UI and guarantees clean future cutover.

**Independent Test**: Validate emitted event records against the strict contract event schema, query all 6 read-only routing views, and run the single-source config parity check.

**Acceptance Scenarios**:

1. **Given** routed gateway traffic including failures and fallbacks, **When** events are emitted and read by the observability adapter, **Then** every event validates against the strict timestamp/sequence/secret-scrubbed contract and all 6 read-only routing views return data without mutating state (`EVAL-014`, `EVAL-016`).
2. **Given** the unified configuration manifest and resolver, **When** checked statically and at runtime, **Then** zero feature or logging modules read environment variables directly outside the config layer (`EVAL-008`).

---

### User Story 4 - Bidirectional Multi-Harness Translation, Signatures & Broad Provider Reach (Priority: P2)

A solo operator routes any installed coding harness to any configured model family (including non-standard provider APIs and the chained OAuth multiplexer) in both directions, preserving provider-specific multi-turn tool signatures where needed and degrading unsupported capabilities safely.

**Why this priority**: Unlocks cross-harness model freedom and prevents 400 errors during cross-provider fallback.

**Independent Test**: Run bidirectional conversion fixtures, multi-turn tool-signature round-trips, cross-provider failover signature stripping, system-role folding, leaf adapter fallback, and OAuth breaker tests.

**Acceptance Scenarios**:

1. **Given** any supported harness targeting a model from another family, **When** routed bidirectionally, **Then** messages, tools, effort levels, and multi-turn tool signatures round-trip cleanly, foreign signatures strip cleanly on cross-provider failover, and models without system-role support fold system text safely (`EVAL-011`, `EVAL-015`).
2. **Given** a non-standard provider prefix or a failing chained OAuth lane, **When** dispatched through the leaf transport adapter or OAuth multiplexer, **Then** cascade fallback, circuit-breaker isolation, and quota accounting remain enforced (`EVAL-005`, `EVAL-006`).
3. **Given** concurrent subagent-routed requests with distinct profiles and effort levels, **When** processed simultaneously, **Then** each resolves under isolated per-request context (`EVAL-004`).

---

### User Story 5 - Accurate Token Counting & Repository Cleanup (Priority: P3)

A solo operator receives accurate token counts within 5% of model-family tokenizers, and dead platform weight and stale specs are cleanly retired without regressing existing workflows.

**Why this priority**: Improves compaction accuracy and keeps the codebase lean ahead of masterplan cutover.

**Independent Test**: Run token-count accuracy fixtures, removal audit, and the full offline regression + reference-router diff suite.

**Acceptance Scenarios**:

1. **Given** complex prompts with system instructions, tools, and thinking blocks, **When** sent to the token-count endpoint, **Then** returned counts stay within 5% of target tokenizers (`EVAL-007`).
2. **Given** retired optional dependencies and archived stale specs, **When** audited and tested offline, **Then** zero regressions occur on existing tool-call continuation, streaming, or interactive launch paths (`EVAL-009`, `EVAL-010`).

### Edge Cases

- What happens when a multi-turn tool conversation starts on one provider that requires opaque tool-call signatures and falls back mid-conversation to a different provider? Foreign signatures MUST be stripped before dispatch to the fallback provider while preserved verbatim when staying on the originating family.
- What happens when a target model rejects system-role messages or native tool schemas? System content MUST fold into the first user turn and unsupported tool schemas MUST route to a capable lane or return an explicit capability error instead of HTTP 500.
- What happens when a stateful response-ID chain references an unknown or expired response ID (e.g., after proxy restart or under zero-retention)? The gateway MUST return a clear client-recoverable error or reconstruct from supplied input items without crashing.
- What happens when a GPU host has insufficient free accelerator memory during concurrent workloads? Compression MUST skip model preload and fall back cleanly to CPU/programmatic or remote relay without OOM.
- What happens when the compact launcher runs in a shell where an alias does not exist or a config key is omitted? The launcher MUST guard optional cleanups and config lookups so strict shell error mode never aborts silently.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** [EVAL-001]: WHEN a client request includes reasoning-effort parameters, adaptive thinking blocks, or structured output schema constraints THE system SHALL preserve and translate those parameters to capable upstreams, emit thinking-signature deltas in streaming responses, and filter unsupported beta headers on non-native lanes.
- **FR-002** [EVAL-002]: WHEN a client request includes prompt cache-control markers or server-declared tool blocks (web search, web fetch, memory, code execution) THE system SHALL preserve cache markers for supporting upstreams and route or adapt server-declared tools without silent truncation.
- **FR-003** [EVAL-003]: WHEN a client sends a request using the stateful response-stream protocol THE system SHALL accept, hydrate local response-ID chains for cross-provider turns, and stream responses with tool calls and accurate token usage accounting.
- **FR-004** [EVAL-004]: WHEN a request specifies a routing profile prefix or subagent model/effort selector THE system SHALL resolve the target model and effort under per-request isolation without leaking state across concurrent sessions.
- **FR-005** [EVAL-005]: WHEN a request targets a non-standard provider prefix THE system SHALL dispatch it through a leaf transport adapter while still enforcing the gateway's cascade, circuit breaker, and quota-ledger accounting.
- **FR-006** [EVAL-006]: WHILE the chained external OAuth multiplexer lane is active THE system SHALL monitor its health and isolate failed or rate-limited OAuth lanes via the circuit breaker so traffic cascades cleanly to API-key or free standby lanes.
- **FR-007** [EVAL-007]: WHEN a client calls the token-counting endpoint with system prompts, tool schemas, and thinking blocks THE system SHALL return a token count within 5% of the target model family's tokenizer rather than a naive character ratio.
- **FR-008** [EVAL-008]: THE system SHALL maintain a single authoritative configuration manifest and resolver across all CLI, TUI, and Web interfaces with zero direct environment-variable reads outside the config layer (including event logging).
- **FR-009** [EVAL-009]: WHEN deprecated or unimplemented platform components are retired THE system SHALL remove or archive them from active code and specs while preserving existing interactive launch workflows.
- **FR-010** [EVAL-010]: THE system SHALL pass all existing tool-call continuation, streaming, and reference-router regression fixtures before any live upstream traffic is enabled.
- **FR-011** [EVAL-011]: WHEN any supported coding harness sends requests through the gateway or is targeted as a downstream/upstream runtime THE system SHALL translate bidirectionally across each harness's native message, tool, and streaming protocol so every harness can use any configured model family and subscription lane.
- **FR-012** [EVAL-012]: WHEN the operator invokes the compact key-combination launcher with any valid agent, run-mode, route (proxy with compression, bypass without compression, or direct), and model selector THE system SHALL resolve the target command and routing endpoint cleanly without silent exit failures.
- **FR-013** [EVAL-013]: WHILE context compression and terminal-output reduction are active THE system SHALL preserve prompt-cache prefixes byte-for-byte without invalidating upstream caches, pass unsupported wire paths through untouched, and utilize local accelerators with memory guards when present for intelligent routing and shaping, falling back cleanly when absent.
- **FR-014** [EVAL-014]: THE system SHALL emit structured routing, failure-rate (>10% alert), circuit-breaker, and usage records consumable by the unified observability layer.
- **FR-015** [EVAL-015]: WHEN multi-turn tool calls carry provider-specific opaque signatures or target models lacking system-role support THE system SHALL echo required signatures verbatim within the same provider family, strip foreign signatures cleanly during cross-provider failover, and fold system instructions into the initial user turn when required, never returning an unhandled 500 crash.
- **FR-016** [EVAL-016]: THE system SHALL emit contract-compliant event records (strict RFC 3339 timestamps, producer epoch, monotonic file-locked sequence numbers, vocabulary-backed kinds, and scrubbed secrets/private paths) and expose read-only routing views covering route decisions, snapshots, forecasts, period reviews, call records, and alerts without mutating gateway state.

### Key Entities

- **Contract Event**: Schema-validated, secret-scrubbed telemetry envelope emitted per request/route/breaker event for the unified observability layer.
- **Response Chain Entry**: Bounded local record mapping a stateful response identifier to its normalized conversation history for cross-provider continuation.
- **Cache Prefix Boundary**: Byte-immutable prefix watermark separating cached prompt segments from compressible tail content.
- **Routing Profile**: Per-harness, per-request isolated rule set covering subagent model selection, bypass behavior, and tool-call fallbacks.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 16 external evaluations (`EVAL-001` through `EVAL-016`) pass on offline fixtures before any live provider traffic is routed.
- **SC-002**: 100% of installed coding harnesses pass compact launcher dry-run and health verification with exit status `0`.
- **SC-003**: Multi-turn prompt-cache prefix hash remains 100% identical across turns when compression is enabled on cached lanes.
- **SC-004**: Zero secret values or private home paths appear in emitted contract events or read-only observability endpoints.
