# Quickstart & Verification Playbook: Clutch Gateway v2 Upgrade

All verification steps below run **offline against local fixtures** (zero paid upstream traffic).

## 1. Compact Launcher (`xx`) Dry-Run & Health Checks (`EVAL-012`)
```bash
PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH" xx doctor
for code in ci cib cid cI xi xib xid xI gi mi ji ei; do
  PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH" xx "$code" -n "test" || exit 1
done
```
Expected: exit code `0` on every invocation; `p` routes target `:8787` (Headroom), `b` routes target `:8082` (Clutch bypass), `d` unsets proxy vars, `xI` invokes `codex exec`, and `gi` invokes `agy`.

## 2. Cache-Prefix Immutability & GPU Guard (`EVAL-013`)
```bash
pytest -q tests/test_cache_prefix_lock.py
```
Expected: multi-turn `cache_control` prefix SHA-256 is identical before and after Headroom shaping; VRAM guard falls back to CPU/relay when free VRAM < `HEADROOM_MIN_FREE_VRAM_MB`; `/v1/responses` and `/v1beta/models/*` pass through untouched.

## 3. Bidirectional Protocol, Signatures & `/v1/responses` (`EVAL-001`..`007`, `011`, `015`)
```bash
pytest -q tests/test_responses_and_gemini.py tests/test_protocol_parity_v2.py
```
Expected: Anthropic effort/`thinking_delta`/`signature_delta`/`cache_control`/`server_tool_use`, Codex `/v1/responses` + `previous_response_id` hydration, Gemini `thoughtSignature` echo + cross-provider stripping, Gemma `system` folding, leaf `litellm` fallback, and `count_tokens` (<5% error) all pass.

## 4. Observability Contract Events & Single-Source Config (`EVAL-008`, `014`, `016`)
```bash
pytest -q tests/test_contract_events.py
```
Expected: every emitted `events.ndjson` line passes `contracts/contract-events.schema.json` (strict RFC 3339, monotonic flock `seq`, zero secrets/home paths); `/api/v1/routing-read/*` returns all 6 `stack 6-kind routing-read contract` views without mutating state; static grep confirms zero `os.environ.get` in `src/services/logging/event_logger.py`.
