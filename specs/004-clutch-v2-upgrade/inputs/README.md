# Conversion & Read-Order Guide: Clutch Gateway v2 Upgrade

**Boundary:** Preparation only — do not implement code from this guide or authoring session.

## Inputs Preserved (`specs/004-clutch-v2-upgrade/inputs/`)
- `intent.md` — Goals, constraints, stories (`US-1`..`US-8`), prior art, and source disposition
- `requirements.md` — EARS behavioral clauses (`SPEC-001`..`SPEC-014`) with external eval bindings
- `design.md` — Derived mechanisms and 26-feature triage table

## Native Spec Kit Pipeline Mapping
1. **Constitution:** `.specify/memory/constitution.md` (Core Principles I–VI; verified before specification).
2. **Specify (`specify`):** `inputs/requirements.md` + `inputs/intent.md` -> `specs/004-clutch-v2-upgrade/spec.md` (`FR-001`..`FR-016` + `EVAL-001`..`EVAL-016`).
3. **Plan (`plan`):** `spec.md` + `.specify/memory/constitution.md` + `inputs/design.md` + `intent.md` -> `specs/004-clutch-v2-upgrade/plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`, `traceability.md`.
4. **Tasks (`tasks`):** `spec.md` + `plan.md` + `contracts/` -> `specs/004-clutch-v2-upgrade/tasks.md` (`T001`..`T028`, unchecked).
5. **Analyze (`analyze`):** Cross-artifact consistency, constitution heading cross-check, prerequisite check, and `spec-prep-validate.py`.
6. **Stop boundary:** Specification preparation ends at `reset-handoff.md` and `preparation.json`. Implementation is not authorized in the authoring session.
