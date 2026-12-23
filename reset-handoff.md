# Reset Handoff: Clutch Gateway v2 Upgrade (`004-clutch-v2-upgrade`)

**Boundary:** Preparation only — implementation is not authorized in the authoring session. Stop before implementation and start a fresh session with no parent linkage to begin `T001`.

## Authority & Paths

- **Build root:** `/home/cheta/code/claude-code-proxy`
- **Authoritative constitution:** `.specify/memory/constitution.md`
- **Feature root:** `specs/004-clutch-v2-upgrade/`
- **Canonical artifacts:**
  - Intent: `specs/004-clutch-v2-upgrade/intent.md`
  - Specification: `specs/004-clutch-v2-upgrade/spec.md`
  - Plan: `specs/004-clutch-v2-upgrade/plan.md`
  - Tasks: `specs/004-clutch-v2-upgrade/tasks.md` (`T001`..`T028`, all unchecked)
  - Receipt: `preparation.json`
  - External eval store: `/home/cheta/.spec-prep/evals/claude-code-proxy/evals.md` (`Isolation: not established`)
- **Adjacent masterplan component (do not disturb):** `/home/cheta/code/ai-gateway` (117/127 built, `86e91f6`, held on H-08)

## Fresh-Session Read Order

1. `AGENTS.md`
2. `.specify/memory/constitution.md`
3. `reset-handoff.md` (this file)
4. `specs/004-clutch-v2-upgrade/intent.md`, `spec.md`, `plan.md`, `tasks.md`

## Unresolved Open Questions (Non-Blocking for P1)

- **OQ-1:** Keep `crosstalk.py` / `fusion.py` inside Clutch or extract to a sibling repo? (Does not block P1/P2; `T026` leaves them intact.)
- **OQ-2:** Strip `web-ui/` to a minimal breaker/analytics view or retire it in favor of Textual TUI + unified observability (`:7432`/`:4173`)? (Does not block P1/P2; `T026` leaves it intact.)
- **OQ-3:** Outbound interception mechanism for `agy` (`agy --help` currently exposes `--model` with no `--base-url`). Does not block `T001`–`T028` (`gi` launches `agy`; Gemini ingress + upstream lanes are direct).

## Next Authorized Task (Fresh Session Only)

- **Next task:** `T001` (`specs/004-clutch-v2-upgrade/tasks.md`) — verify offline pytest baseline and fixture structure.
- **Expected acknowledgement (`fresh-session-ack.md`, written by the new session only):** Must record `session_id` (distinct from authoring session, no parent linkage), `handoff_hash` (SHA-256 of `reset-handoff.md`), `next_task: T001`, and `written_by`.

## Pasteable Fresh-Session Launch Prompt

```text
Work in /home/cheta/code/claude-code-proxy. Read AGENTS.md, .specify/memory/constitution.md, and reset-handoff.md first, verify preparation.json hashes, write fresh-session-ack.md acknowledging this handoff and next task T001, then execute Phase 1 (T001–T002) and Phase 2 (T003–T005) of specs/004-clutch-v2-upgrade/tasks.md, passing each task's declared Gate before ticking it.
```
