# Data Model: Clutch Gateway v2 Minimal Upgrade

## 1. ContractEvent (`events.ndjson`)
Matches `~/code/stack/observability/views/current/readers/events-adapter.ts` (`FR-014`, `FR-016`):

| Field | Type | Constraints |
|---|---|---|
| `envelope_version` | string | `"1.0"` |
| `producer_id` | string | `"clutch-gateway"` |
| `producer_epoch` | integer | Monotonic start counter persisted in state dir |
| `seq` | integer | Monotonic per-epoch sequence under `fcntl.flock` |
| `source` | string | `"clutch-gateway"` |
| `machine_id` | string | Local hostname (sanitized) |
| `occurred_at` | string | Strict RFC 3339 UTC timestamp (`YYYY-MM-DDTHH:MM:SS.sssZ`) |
| `kind` | string | Vocabulary-backed kind from `GATEWAY_VOCABULARY_FILE` (else `"unknown"`) |
| `name` | string | Event action (`call.completed`, `route.selected`, `breaker.opened`, `alert.failure_rate`) |
| `payload` | object | Secret-scrubbed & home-path-scrubbed JSON object |
| `rebuilt` | boolean | `false` for live emission |
| `harness` / `session_id` / `project_id` / `task_id` | optional string | Propagated from profile/headers when present (else omitted or `"unattributed"`) |

## 2. ResponseChainEntry (Local `/v1/responses` State Ring)
Supports `FR-003` (`previous_response_id` hydration across providers):

| Field | Type | Notes |
|---|---|---|
| `response_id` | string (PK) | `resp_<uuid>` returned to Codex/OpenAI client |
| `previous_response_id` | optional string | Parent link in chain |
| `profile` | string | Active routing profile |
| `model` | string | Resolved upstream model |
| `normalized_messages_json` | text | Canonical history snapshot (provider-neutral + provider-tagged signatures) |
| `created_at` | integer | Unix epoch seconds; TTL eviction (default 24h, max 500 entries) |

## 3. CachePrefixBoundary
Supports `FR-013` (Headroom `:8787` byte-immutable prefix locking):

| Field | Type | Notes |
|---|---|---|
| `locked_index` | integer | Index of last message/block carrying `cache_control` or auto-cache watermark |
| `prefix_sha256` | string | SHA-256 of serialized bytes `[0..locked_index]` before and after Headroom pass (must match) |
| `compressible_tail_tokens` | integer | Estimated tokens after `locked_index` eligible for GPU/CPU Kompress shaping |

## 4. RoutingReadSnapshot (`stack 6-kind routing-read contract` Read-Only Interface)
Supports `FR-014`, `FR-016`:
- `route_decisions`: Recent route answers (`outcome`, `model_asked`, `model_ran`, `effort`, `provider`, `profile`, `occurred_at`)
- `snapshots`: Current quota/breaker/pool headroom snapshot
- `forecasts`: Exhaustion forecast entries (or `unavailable` with reason when quota feed absent)
- `period_reviews`: Rolling 24h success rate, failure rate (>10% alert flag), p95 latency
- `call_records`: Per-call token/cost/cache-hit records scrubbed of secrets
- `alerts`: Active circuit-breaker trips and >10% failure-rate alerts
