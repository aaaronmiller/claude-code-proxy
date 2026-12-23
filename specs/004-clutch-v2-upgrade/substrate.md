---
date: 2026-12-01 00:05:00 PST
ver: 1.0.0
author: cheta
model: Gemini 4 Neon
tags: [spec-prep, substrate, clutch-gateway]
---

# Substrate Self-Location: Clutch Gateway v2 Upgrade

## Declared level
S2 — Existing Active Repository Bridge (human-owned declaration; drafted by agent for operator review).
- **Build root:** `/home/cheta/code/claude-code-proxy` (302 commits, Python 3.11+ FastAPI gateway, existing pytest suite).
- **Adjacent stack sibling:** `/home/cheta/code/ai-gateway` (117/127 tasks built, accepted review, held on H-08 release pin; untouched by this feature).

## Pre-Lock vs. Live-Resolve Boundary
- **Fixed in advance (pre-lock):**
  - Spec Kit toolchain: `github/spec-kit` CLI `1.4.5` (`.specify/`).
  - Protocol contracts: Anthropic Messages, OpenAI `/v1/responses`, Gemini `/v1beta/models/*`, `ContractEvent` (`events-adapter.ts`), `REQ-119` 6-kind read API.
  - Hard invariants: `ConfigResolver` single source of truth, byte-immutable prompt-cache prefix locking, zero literal secrets in git/telemetry, loopback-only default binding.
- **Resolved live at runtime (live-resolve):**
  - Active model selections and fallback lists from `~/.config/model-scan/routing_snapshot.json` and `~/.xx/config.json`.
  - Available local GPU / VRAM headroom (`nvidia-smi`, Intel OpenVINO `GPU.0`, or LAN `HEADROOM_REMOTE_URL`).
  - Provider API keys read from `~/.cuddle-bucket` / environment at request time.
  - Optional `GATEWAY_VOCABULARY_FILE` event-kind names (falling back to `"unknown"` with reason when absent).

## Uncertainties Disclosed
- `agy` outbound interception mechanism remains unresolved (`OQ-3`: `agy --help` currently exposes `--model` with no `--base-url`).
- External evaluator isolation is **not established** (`Isolation: not established` in `~/.spec-prep/evals/claude-code-proxy/evals.md`).
- `crosstalk`/`fusion` extraction (`OQ-1`) and `web-ui/` disposition (`OQ-2`) remain held pending operator confirmation.
