# AGENTS.md — Clutch Gateway (`claude-code-proxy`)

**Boundary:** Preparation only — implementation is not authorized until the operator explicitly initiates work in a fresh session.

## Required Fresh-Session Read Order

1. Read this file (`AGENTS.md`).
2. Read `.specify/memory/constitution.md` before any design, planning, or code change.
3. Read `reset-handoff.md` before taking any task.
4. Read `specs/004-clutch-v2-upgrade/intent.md`, `specs/004-clutch-v2-upgrade/spec.md`, `specs/004-clutch-v2-upgrade/plan.md`, and `specs/004-clutch-v2-upgrade/tasks.md` for your assigned task.

## Authoritative Constitution Principles

Mirrored from `.specify/memory/constitution.md` (do not edit here; `.specify/memory/constitution.md` is authoritative):

- `I. Existing Research Before Building (NON-NEGOTIABLE)`
- `II. Synthesis Verification`
- `III. Safe Destructive Operations (NON-NEGOTIABLE)`
- `IV. Changelog Discipline`
- `V. Progressive Disclosure`
- `VI. Single Source of Truth for Configuration`

## Task Gate & Initiation Rules

- Every task in `specs/004-clutch-v2-upgrade/tasks.md` stays unchecked until its declared `Gate:` command is executed and passes with recorded evidence.
- Never read environment variables directly outside `ConfigResolver`; never commit literal secrets (`REQ-128`/`REQ-129`).
- Keep `AGENTS.md` and `CLAUDE.md` under 300 lines (Principle V).
- **Stop before implementation:** A preparation session never implements tasks or writes `fresh-session-ack.md`.
