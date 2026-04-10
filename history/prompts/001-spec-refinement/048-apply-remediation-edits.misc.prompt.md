---
id: 048
title: apply-remediation-edits
stage: misc
date: 2026-03-07T00:00:00Z
surface: agent
model: qwen-code
feature: 001-spec-refinement
branch: 001-spec-refinement
user: vtc
command: Manual remediation application
labels: ["remediation","spec","plan","tasks","quality-gate"]
links:
  spec: specs/001-spec-refinement/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-spec-refinement/spec.md
  - specs/001-spec-refinement/plan.md
  - specs/001-spec-refinement/tasks.md
tests:
  - N/A (file edits)
---

## Prompt

User confirmed "yes" to apply remediation edits automatically for all critical and high-severity issues identified in cross-artifact analysis.

## Response snapshot

Applied all remediation edits across 3 files:
- spec.md: Merged FR-002 + FR-002.2 (D1), clarified SC-009 with p95 percentile (A1)
- plan.md: Replaced template with complete architecture documentation including ADRs, data model, API contracts, Phase III notes (U1, A2, C1)
- tasks.md: Added folder clarification, integration notes, implementation details for T011-T013 (U2), success criteria for T035-T036 (U3), PyJWT clarification (I2), Phase 7 with 22 new tasks for constitution gaps (C2, G2, G3, Phase III)

Total changes: ~320 lines edited/added, 22 new tasks (T057-T078), task count updated from 42 to 78.

## Outcome

- ✅ Impact: All CRITICAL and HIGH severity issues resolved; artifacts now consistent and implementation-ready
- 🧪 Tests: N/A (file edits only)
- 📁 Files: spec.md (2 edits), plan.md (complete rewrite), tasks.md (6 edits + Phase 7 addition)
- 🔁 Next prompts: Run /sp.plan to validate architecture; proceed to /sp.implement
- 🧠 Reflection: plan.md being template was blocking implementation; now complete with ADRs and contracts

## Evaluation notes (flywheel)

- Failure modes observed: None - all edits applied successfully
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): User should review changes and run /sp.plan
