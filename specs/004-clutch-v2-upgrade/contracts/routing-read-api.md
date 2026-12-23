# Contract: Read-Only Routing Interface (`stack 6-kind routing-read contract` / `FR-014`, `FR-016`)

All endpoints MUST be strictly read-only (`GET` only, zero mutation of breakers, quotas, or config) and scrub secrets and private home paths (`zero-secret scrubbing contract`).

| Endpoint | Kind | Response Shape |
|---|---|---|
| `GET /api/v1/routing-read/route-decisions` | `route_decisions` | `{version, items: [{request_id, outcome, model_asked, model_ran, effort, provider, profile, occurred_at}]}` |
| `GET /api/v1/routing-read/snapshots` | `snapshots` | `{version, captured_at, pools: [...], breakers: [...]}` |
| `GET /api/v1/routing-read/forecasts` | `forecasts` | `{version, status, items: [...]}` (`status: "unavailable"` with reason if quota feed absent) |
| `GET /api/v1/routing-read/period-reviews` | `period_reviews` | `{version, window_hours: 24, total_calls, failure_rate, exceeds_10pct_threshold, p95_latency_ms, by_provider}` |
| `GET /api/v1/routing-read/call-records` | `call_records` | `{version, items: [{request_id, model_attempted, model_succeeded, cascade_depth, input_tokens, output_tokens, cached_tokens, cost_usd, latency_ms, occurred_at}]}` |
| `GET /api/v1/routing-read/alerts` | `alerts` | `{version, items: [{kind, severity, provider, reason, occurred_at}]}` (includes breaker trips and >10% failure-rate breaches) |
