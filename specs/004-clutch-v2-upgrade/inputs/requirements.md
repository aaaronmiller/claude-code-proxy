---
date: 2026-11-30 23:20:00 PST
ver: 1.0.0
author: cheta
model: Gemini 4 Hydrogen
tags: [spec-prep, requirements, clutch-gateway, upgrade]
---

# Clutch Gateway v2 Upgrade Specification v1.0

## 1. Contract clauses

### 1.1 Modern Agent Protocol Fidelity

**SPEC-001** [EVAL-001] WHEN a client request includes reasoning-effort parameters, adaptive thinking blocks, or structured output schema constraints THE system SHALL preserve and translate those parameters to capable upstreams and emit corresponding thinking-signature deltas in streaming responses.
- Eval: Multi-turn fixture with effort, thinking signature deltas, and structured output constraints passes without field loss.
- Traces to: intent section 8 (`US-1`)

**SPEC-002** [EVAL-002] WHEN a client request includes prompt cache-control markers or server-declared tool blocks (web search, web fetch, memory, code execution) THE system SHALL preserve cache markers for supporting upstreams and route or adapt server-declared tools without silent truncation.
- Eval: Fixture with cache-control markers and server-declared tool blocks routes cleanly to a capability-verified upstream or returns an explicit unsupported-capability error.
- Traces to: intent section 8 (`US-1`), intent section 6

**SPEC-003** [EVAL-003] WHEN a client sends a request using the stateful response-stream protocol THE system SHALL accept, translate or passthrough, and stream responses with tool calls and accurate token usage accounting.
- Eval: Stateful response-stream fixture (streaming and non-streaming) completes with valid tool calls and usage records.
- Traces to: intent section 8 (`US-1`)

### 1.2 Subagent and Profile Routing

**SPEC-004** [EVAL-004] WHEN a request specifies a routing profile prefix or subagent model/effort selector THE system SHALL resolve the target model and effort under per-request isolation without leaking state across concurrent sessions.
- Eval: Concurrent subagent-routed requests with distinct profiles and effort levels resolve to their respective targets with zero cross-request leakage.
- Traces to: intent section 8 (`US-2`)

### 1.3 Provider Adapters and Chained Multiplexer Reliability

**SPEC-005** [EVAL-005] WHEN a request targets a non-standard provider prefix THE system SHALL dispatch it through a leaf transport adapter while still enforcing the gateway's cascade, circuit breaker, and quota-ledger accounting.
- Eval: Non-standard-provider fixture routes through the leaf adapter and triggers circuit-breaker/cascade fallback on simulated 429/5xx.
- Traces to: intent section 8 (`US-3`), intent section 3

**SPEC-006** [EVAL-006] WHILE the chained external OAuth multiplexer lane is active THE system SHALL monitor its health and isolate failed or rate-limited OAuth lanes via the circuit breaker so traffic cascades cleanly to API-key or free standby lanes.
- Eval: Simulated 401/429 on the chained OAuth lane trips its breaker and completes the request via a fallback lane.
- Traces to: intent section 8 (`US-3`), intent section 6

### 1.4 Token Counting, Config Parity, and Cleanup

**SPEC-007** [EVAL-007] WHEN a client calls the token-counting endpoint with system prompts, tool schemas, and thinking blocks THE system SHALL return a token count within 5% of the target model family's tokenizer rather than a naive character ratio.
- Eval: Token-count fixture with complex tool schemas stays within 5% of reference tokenizer output.
- Traces to: intent section 8 (`US-4`), intent section 4

**SPEC-008** [EVAL-008] THE system SHALL maintain a single authoritative configuration manifest and resolver across all CLI, TUI, and Web interfaces with zero direct environment-variable reads outside the config layer.
- Eval: Parity and static-grep checks confirm every manifest setting is unified and no bypasses exist.
- Traces to: intent section 3, intent section 8 (`US-5`)

**SPEC-009** [EVAL-009] WHEN deprecated or unimplemented platform components are retired THE system SHALL remove or archive them from active code and specs while preserving existing interactive launch workflows.
- Eval: Audit against the removal list shows retired endpoints/specs are absent from active paths and existing launch tests pass.
- Traces to: intent section 8 (`US-5`), intent section 9

**SPEC-010** [EVAL-010] THE system SHALL pass all existing tool-call continuation, streaming, and reference-router regression fixtures before any live upstream traffic is enabled.
- Eval: Full offline regression suite and reference-router diff pass with zero regressions.
- Traces to: intent section 3, intent section 8 (`US-5`)

### 1.5 Bidirectional Multi-Harness Agnosticism

**SPEC-011** [EVAL-011] WHEN any supported coding harness sends requests through the gateway or is targeted as a downstream/upstream runtime THE system SHALL translate bidirectionally across each harness's native message, tool, and streaming protocol so every harness can use any configured model family and subscription lane.
- Eval: Bidirectional protocol fixture converts requests and streaming responses across all three harness wire formats with tool-call and usage fidelity.
- Traces to: intent section 8 (`US-6`)

### 1.6 Unified Launcher, Cache-Safe GPU Compression & Observability

**SPEC-012** [EVAL-012] WHEN the operator invokes the compact key-combination launcher with any valid agent, run-mode, route (proxy, bypass, direct), and model selector THE system SHALL resolve the target command cleanly without silent exit failures.
- Eval: Dry-run and health-check invocations across all supported agents and route codes exit zero and emit valid target commands.
- Traces to: intent section 8 (`US-7`)

**SPEC-013** [EVAL-013] WHILE context compression and terminal-output reduction are active THE system SHALL preserve prompt-cache prefixes without invalidating upstream caches and SHALL utilize local accelerators when present for intelligent routing and shaping, falling back cleanly when absent.
- Eval: Cache-prefix fixture verifies zero prefix mutation on cached segments, and accelerator-detection fixture selects GPU/CPU shaping without failing when no GPU is present.
- Traces to: intent section 8 (`US-7`)

**SPEC-014** [EVAL-014] THE system SHALL emit structured routing, failure-rate, circuit-breaker, and usage records consumable by the unified observability layer.
- Eval: Observability reader fixture ingests gateway usage/breaker/event outputs with zero schema errors or missing required fields.
- Traces to: intent section 8 (`US-8`)

## 2. Acceptance scenarios

- **Scenario 1 (US-1):** Given a client sending reasoning effort, cache markers, and server-declared tools, when routed through the gateway, then `EVAL-001` and `EVAL-002` pass without silent parameter stripping.
- **Scenario 2 (US-1):** Given a modern CLI sending a stateful response-stream request, when handled by the gateway, then `EVAL-003` passes for both streaming and non-streaming responses.
- **Scenario 3 (US-2):** Given two concurrent subagent requests with different profile/model/effort selections, when processed simultaneously, then `EVAL-004` confirms isolated routing and accurate usage attribution.
- **Scenario 4 (US-3):** Given a failing chained OAuth lane and a non-standard fallback lane, when a request arrives, then `EVAL-005` and `EVAL-006` confirm circuit-breaker isolation and leaf-adapter fallback.
- **Scenario 5 (US-4, US-5):** Given the upgraded configuration and pruned codebase, when offline validation runs, then `EVAL-007`, `EVAL-008`, `EVAL-009`, and `EVAL-010` all pass.
- **Scenario 6 (US-6):** Given any of the three coding harnesses targeting a model from another harness's native family or subscription pool, when routed through the gateway, then `EVAL-011` passes bidirectionally.
- **Scenario 7 (US-7, US-8):** Given the compact launcher, cache-safe GPU compression, and observability output stream, when verified on fixtures, then `EVAL-012`, `EVAL-013`, and `EVAL-014` all pass.

## 3. Eval index

| EVAL-ID | Asserts | Bound clause | Stored at |
|---|---|---|---|
| EVAL-001 | Effort, thinking signatures, structured output fidelity | SPEC-001 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-002 | Prompt cache markers and server-declared tools | SPEC-002 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-003 | Stateful response-stream protocol round-trip | SPEC-003 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-004 | Per-request subagent model/effort routing isolation | SPEC-004 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-005 | Leaf transport adapter under cascade and breaker | SPEC-005 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-006 | Chained OAuth multiplexer isolation and fallback | SPEC-006 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-007 | Tokenizer-accurate `count_tokens` within 5% | SPEC-007 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-008 | Single-source config parity across interfaces | SPEC-008 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-009 | Deprecated bloat removed without launch regression | SPEC-009 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-010 | Full offline regression and reference diff pass | SPEC-010 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-011 | Bidirectional multi-harness protocol translation | SPEC-011 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-012 | Compact key-combo launcher reliability across routes | SPEC-012 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-013 | Cache-prefix-safe compression & GPU LLM shaping | SPEC-013 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
| EVAL-014 | Gateway output integration into observability layer | SPEC-014 | `~/.spec-prep/evals/claude-code-proxy/evals.md` |
