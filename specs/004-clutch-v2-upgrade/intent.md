---
date: 2026-12-01 00:05:00 PST
ver: 1.1.0
author: cheta
model: Gemini 4 Neon
tags: [spec-prep, intent, clutch-gateway, upgrade]
---

# Clutch Gateway v2 Upgrade Intent v1.1

## 1. Goal
Deliver a minimal, focused upgrade of the local AI gateway so current coding harnesses run reliably across quota-constrained providers with cache-safe compression, working key-combo launching, and strict observability compatibility until the masterplan gateway completes cutover.

## 2. Intent level
- **Product outcome:** A reliable local gateway bridge supporting modern coding-agent wire protocols (reasoning effort, thinking signatures, structured outputs, prompt caching, server tools, stateful response streams, and multi-harness bidirectional translation), cache-prefix-safe local-GPU compression, working compact launcher routing, and schema-identical observability telemetry.
- **Engineering workflow outcome:** Consolidate fragmented specifications, eliminate silent launcher and configuration-bypass defects, retire dead platform weight, and produce a verified Spec Kit preparation package ready for fresh-session implementation.

## 3. Constraints
- **Single local operator:** Designed for one operator running concurrent local and LAN coding-agent sessions, not multi-tenant commercial billing.
- **Minimal bridge, masterplan-compatible:** Must coexist cleanly with the stack's built gateway-control component without disturbing its repository or stack dashboard task tracking, and must emit compatible event and read-interface schemas so observability transitions smoothly on cutover.
- **No silent credential or routing mutation:** Never overwrite live credentials, active logins, or committed records with literal secrets; read provider keys from the global key store at runtime.
- **Cache-prefix immutability:** Context compression and terminal-output reduction must never invalidate upstream prompt caches; if a segment is inside a cached prefix, leave it byte-identical.
- **Offline verification first:** Every protocol, caching, launcher, and observability requirement must be verified on offline fixtures before any live paid provider traffic is sent.

## 4. Scale and quality expectations
- Support concurrent multi-session agent fleets across local and LAN hosts without cascading 429 failures or duplicate-request storms.
- Token-count estimates must stay within 5% of target model-family tokenizers.
- API call failure rate across routed sessions must remain below the operator's 10% threshold (Living Documents intent archaeology, 2026-10-30), surfacing alternatives when breached.
- Zero uncaught 500 crashes when a requested feature is unsupported on a chosen fallback lane (degrade gracefully or return an explicit capability error).

## 5. Success conditions
- All installed coding harnesses (Claude, Codex, Antigravity, OMP, jcode, Gemini, Hermes) launch cleanly via the compact key-combo launcher across proxy (compression on), bypass (compression off), and direct routes.
- Modern protocol features (effort, thinking signatures, structured outputs, prompt cache markers, server tools, stateful response streams, and multi-turn tool signatures) translate bidirectionally or degrade safely without breaking multi-turn tool loops.
- Compression preserves prompt-cache prefixes byte-for-byte and leverages local GPUs (or LAN GPU relay) for intelligent routing and shaping when available, with clean CPU fallback.
- Gateway telemetry emits valid contract events and read-only routing views consumable directly by the unified observability layer.

## 6. Failure conditions
- If a requested protocol feature (server tools, strict schema, tool signature) is unsupported by a fallback lane, the gateway must route to a capable lane, strip incompatible foreign provider signatures cleanly on cross-provider failover, or return an explicit capability refusal instead of silently truncating or crashing.
- If the chained OAuth multiplexer lane returns 401/429/5xx or stalls, the circuit breaker must isolate it immediately and cascade to API-key or free standby lanes.
- If a local GPU lacks free memory or is absent, compression must fall back cleanly to CPU/relay without OOM-crashing concurrent jobs.
- If a provider lane exceeds 10% failure rate, diagnostics must surface it in the observability feed.

## 7. Personas
- **Solo Agent-Fleet Operator:** Runs multiple concurrent coding agents across laptop and LAN workstations, juggling subscriptions, free-tier pools, and API credits. Needs reliable one-alias launches, zero cache-busting surprises, and one unified observability surface.

## 8. User stories
- **US-1 (Modern Agent Protocol Parity):** As a solo agent-fleet operator, I want the gateway to support current coding-agent protocol features (reasoning effort, thinking signatures, structured outputs, cache control, server tools, and stateful response streams) so new CLI workflows work through the proxy without errors. (PROMPT-1) -> `FR-001`, `FR-002`, `FR-003`
- **US-2 (Subagent & Profile Routing):** As a solo agent-fleet operator, I want the gateway to honor per-subagent model and effort routing under per-request isolation so multi-agent workflows delegate cheap steps to fast models and hard steps to frontier models. (PROMPT-1) -> `FR-004`
- **US-3 (Broad Provider Reach Without Losing Core):** As a solo agent-fleet operator, I want thin leaf-level support for non-standard provider APIs alongside our existing chained OAuth multiplexer so I gain broad provider reach without sacrificing compression, circuit breakers, or quota allocation. (PROMPT-1) -> `FR-005`, `FR-006`
- **US-4 (Accurate Token Counting & Observability):** As a solo agent-fleet operator, I want accurate token counting and failure-rate visibility across routes so I know when a provider exceeds 10% failure rate and can switch lanes immediately. (PROMPT-1) -> `FR-007`
- **US-5 (Codebase, Config & Spec Cleanup):** As a solo agent-fleet operator, I want single-source config parity enforced (zero direct env bypasses) and dead platform bloat pruned so the repository stays minimal and maintainable. (PROMPT-1) -> `FR-008`, `FR-009`, `FR-010`
- **US-6 (Bidirectional Multi-Harness Agnosticism & Safe Degradation):** As a solo agent-fleet operator, I want all primary coding harnesses to be provider- and model-agnostic in both directions, preserving multi-turn tool signatures where required and degrading missing features safely without crashes. (PROMPT-2, PROMPT-4) -> `FR-011`, `FR-015`
- **US-7 (Reliable Unified Launcher & Cache-Safe Local-GPU Compression):** As a solo agent-fleet operator, I want the compact key-combo launcher to work reliably across all installed harnesses and routes (proxy/compression-on, bypass/compression-off, direct) and want compression to preserve prompt-cache prefixes while utilizing local GPUs for intelligent shaping when available. (PROMPT-3, PROMPT-4) -> `FR-012`, `FR-013`
- **US-8 (Masterplan-Compatible Observability Integration):** As a solo agent-fleet operator, I want gateway usage, failure-rate, breaker, and routing telemetry to emit the exact contract event envelope and read-only views consumed by the unified observability layer. (PROMPT-3, PROMPT-4) -> `FR-014`, `FR-016`

## 9. Scope boundaries
| In scope | Out of scope | Rationale |
|---|---|---|
| Minimal functional upgrade of the live gateway bridge for current harnesses | Multi-tenant billing, team access control, virtual-key governance | Single-operator local/LAN fleet; multi-tenant billing is unnecessary weight |
| Thin leaf transport adapter for non-standard provider APIs inside existing cascade | Replacing the live converter or fighting the masterplan gateway-control component | Preserves hand-tuned tool-call fidelity, compression, and smooth future cutover |
| Composing the existing chained OAuth multiplexer behind circuit breakers | Reimplementing OAuth login/refresh flows from scratch inside the gateway | Avoids high-churn auth maintenance while keeping reliability isolation |
| Contract-aligned observability events and read views | Implementing source code in this preparation session | Specification preparation stops before implementation |

## 10. Prior art
| Solution | Strength | Weakness | Gap this fills |
|---|---|---|---|
| **LiteLLM** (`BerriAI/litellm`) | 100+ provider adapters (Bedrock, Vertex, Cohere, etc.), virtual keys, budgets | Heavy enterprise governance; lacks RTK/Headroom compression, F18 quota allocator, and `model-scan` capability binding | Borrow leaf transport adapter pattern for non-OpenAI providers; reject full replacement or multi-tenant governance |
| **CCS** (`kaitranntt/ccs`) | Clean multi-CLI profile switching (`claude`, `codex`, `droid`) and OAuth multiplexing via `CLIProxyAPI` | No 4-layer quota cascade, no context compression, no capability-snapshot binding | Already chaining `CLIProxyAPI`; adopt clean multi-CLI launcher ergonomics and health/breaker checks |
| **Claude Code Router / CCR** (`musistudio/claude-code-router`) | High-fidelity Anthropic SSE streaming (`signature_delta`, `thinking_delta`, `server_tool_use`), tokenizer-aware `count_tokens`, Codex desktop support | Standalone router without Clutch's compression stack, circuit-breaker FSM, or quota allocator | Use as reference benchmark for SSE delta fidelity, `count_tokens`, and Codex protocol handling |
| **Stack `ai-gateway`** (`~/code/ai-gateway`, 117/127 built, `86e91f6`) | Clean evidence/event envelope (`events.ndjson`), strict vocabulary, fail-closed quota limits | Thin config wrapper around pinned LiteLLM, currently held on H-08 release pin and operator cutover probes; no Headroom/RTK or `xx` | Coexist cleanly: Clutch serves as the minimal live bridge today while emitting identical `ContractEvent` and `REQ-119` read views |
| **Upstream `claude-code-proxy`** (`fuergaosi233` / `1rgs`) | Simple initial Anthropic-to-OpenAI bridge | `fuergaosi233` dormant since Oct 2025; `1rgs` relies on raw LiteLLM without Clutch's custom features | Verdict: **extend** Clutch Gateway (`~/code/claude-code-proxy`) as a minimal masterplan-aligned bridge |

## 11. Assumptions and dependencies
- The external OAuth multiplexer remains a chained upstream lane rather than embedded auth code.
- The model-capability scanner remains decoupled behind its snapshot boundary.
- Living Documents (`/home/cheta/LIVING_DOCUMENTS/projects/claude-code-proxy/`) remains the canonical continuity record (noting `intent-archaeology` corpus coverage limit: 2 prompts from 2026-10-30, supplemented by executive summary, queue, and recovered notes).

## 12. Open intent questions
- [NEEDS CLARIFICATION: Confirm whether multi-agent crosstalk and parallel judge-fusion stay inside the gateway or extract to a separate orchestration package.]
- [NEEDS CLARIFICATION: Confirm whether the web interface should be stripped to a minimal breaker/analytics view or retired in favor of the terminal UI plus unified observability.]
- [NEEDS CLARIFICATION: Confirm the outbound interception mechanism for the third coding harness, as its current CLI exposes no custom base-endpoint flag (proxy interception, future endpoint flag, or worker delegation).]

## 13. Outcomes for users
- A minimal, reliable, cache-safe gateway bridge that works across every installed coding harness via one compact launcher and feeds live data directly into the unified observability layer while staying cutover-ready for the masterplan.

## 14. Process intent
- This preparation run executes native specification preparation and stops before implementation.
- Implementation requires a separate explicit operator instruction in a fresh session.

## Sources
- PROMPT-1: sources/prompt-1.txt sha256:b947103e363efad419229632ece9432d16cee815cee9ac5b4c94734622220a34
- PROMPT-2: sources/prompt-2.txt sha256:b746a7b49a89edafc574adb9d89332ded732224c3d703e90fbb318e630db7153
- PROMPT-3: sources/prompt-3.txt sha256:d041eb36a03356345c065884449d2bd11fd2b9a2b613697b5792fff719246532
- PROMPT-4: sources/prompt-4.txt sha256:f9bf523ef3627315def8936e1b60cb9e2031747eddd4182ca192399924faa306
- Living Documents dossier: `/home/cheta/LIVING_DOCUMENTS/projects/claude-code-proxy/` (intent archaeology run 2026-08-29, rendered 2026-11-07)
- Existing repo specs and audits: `specs/000-claude-code-middleware-gateway/`, `specs/001-unified-config-system/`, `specs/002-profile-routing/`, `specs/003` (capability-scanner integration), `plan/`

## Kept obligations
- `OBL-1`: intent; Living Documents intent archaeology (2026-10-30): Track API call failure frequency and surface alternatives when failures exceed 10%.
- `OBL-2`: proposal; Deliberative Refinement Pass 2 (2026-11-30): Keep the web interface and crosstalk/fusion removal held behind operator answers to open questions before deleting working code.

## Source disposition
- `prior-art: done; #prior-art` — Verdict: `extend` `claude-code-proxy` (Clutch Gateway)
- `specs/000-claude-code-middleware-gateway/` | architecture-prd | incorporated (pivot scope, protocol gaps, rejection of full router replacement) -> feature specification and plan
- `specs/001-unified-config-system/` | completed-spec | preserved (85/85 tasks complete; single-source config parity invariant) -> `FR-008`
- `specs/002-profile-routing/` | partial-spec | incorporated-with-reconciliation (code built ahead of spec; 22 tasks open, subagent slot reserved) -> `FR-004`
- `specs/003` | completed-spec | preserved (48/48 tasks complete; snapshot boundary preserved) -> feature plan
- `plan/` | gap-audit | incorporated (module status and missing protocol surface) -> feature plan
- `data/` | project-specific | existing runtime state, model limits, and benchmark snapshots in build root -> feature plan
- `inputs/` | preserved-input | preserved input-handoff trio and conversion guide -> feature specification and plan
- `evidence/` | evidence | captured preparation check outputs (constitution, prerequisites, analysis, validation) -> receipt
- `/home/cheta/LIVING_DOCUMENTS/projects/claude-code-proxy/` | intent-archaeology | incorporated (10% failure-rate threshold, quota-aware routing core) -> feature specification
- `sources/prompt-1.txt` | operator-prompt | preserved (`PROMPT-1`) -> feature specification
- `sources/prompt-2.txt` | operator-prompt | preserved (`PROMPT-2`) -> `FR-011`
- `sources/prompt-3.txt` | operator-prompt | preserved (`PROMPT-3`) -> `FR-012`, `FR-013`, `FR-014`
- `sources/prompt-4.txt` | operator-prompt | preserved (`PROMPT-4`) -> `FR-015`, `FR-016`
