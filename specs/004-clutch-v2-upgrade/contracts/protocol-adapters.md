# Contract: Bidirectional Protocol Adapters (`FR-001`..`FR-003`, `FR-011`, `FR-015`)

## 1. Effort & Thinking Normalization Matrix

| Canonical Effort | Anthropic Messages | OpenAI Chat / Responses | Gemini / Vertex (`thinkingConfig`) |
|---|---|---|---|
| `low` | `output_config.effort: "low"` | `reasoning.effort: "low"` | `thinkingLevel: "LOW"` / `thinkingBudget: 1024` |
| `medium` | `output_config.effort: "medium"` | `reasoning.effort: "medium"` | `thinkingLevel: "MEDIUM"` / `thinkingBudget: 8192` |
| `high` | `output_config.effort: "high"` | `reasoning.effort: "high"` | `thinkingLevel: "HIGH"` / `thinkingBudget: 24576` |
| `xhigh` / `max` | `output_config.effort: "max"` + `thinking.type: "adaptive"` | `reasoning.effort: "xhigh"` (clamp to `"high"` if unsupported) | `thinkingLevel: "HIGH"` / `thinkingBudget: 32768` |

## 2. Signature & Role Safety Rules
- **Anthropic `signature` / `signature_delta`:** Preserved verbatim on native Anthropic lanes; stripped cleanly when cascading to non-Anthropic lanes.
- **Gemini `thoughtSignature` (`extra_content.google.thought_signature`):** Preserved verbatim on Gemini-to-Gemini tool turns; stripped cleanly when cascading to non-Gemini lanes.
- **Gemma models without `system` role:** Concatenate system content with a clear delimiter onto the first `user` message.
- **Missing capability fallback:** Never emit unhandled `500`; either route to a capability-verified lane or return structured HTTP `400`/`422` naming the unsupported feature.

## 3. Endpoints Added / Upgraded
- `POST /v1/messages` & `/p/{profile}/v1/messages`: adaptive thinking, `output_config.format`, `cache_control`, `server_tool_use`, filtered `anthropic-beta`.
- `POST /v1/messages/count_tokens`: `tiktoken` + model-family estimator (<5% delta).
- `POST /v1/responses` & `/p/{profile}/v1/responses`: HTTP SSE + non-streaming + local `previous_response_id` state hydration (`response_store.py`).
- `POST /v1beta/models/{model}:generateContent` & `:streamGenerateContent`: Gemini AI Studio ingress.
