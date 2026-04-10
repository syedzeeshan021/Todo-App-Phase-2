---
id: 1
title: Regenerate Tasks with Analysis Fixes
stage: tasks
date: 2026-02-22
surface: agent
model: qwen-max
feature: 001-todo-fullstack-web
branch: 001-spec-refinement
user: vtc
command: /sp.tasks to regenerate tasks.md with: - Fixed task numbering (remove decimal sub-numbers) - Error handling tasks integrated into Phases 3-6 - US7 moved to Phase 3/4 - Added database index creation task - Added WCAG 2.1 audit task - Added test coverage percentage targets
labels: ["tasks", "refinement", "analysis-fixes", "security-first"]
links:
  spec: specs/001-todo-fullstack-web/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-todo-fullstack-web/tasks.md
tests:
 - Task format validation (checkbox, ID, story label, file path)
 - Dependency order verification
 - Coverage gap analysis
---

## Prompt

to regenerate tasks.md with: - Fixed task numbering (remove decimal sub-numbers) - Error handling tasks integrated into Phases 3-6 - US7 moved to Phase 3/4 - Added database index creation task - Added WCAG 2.1 audit task - Added test coverage percentage targets

## Response snapshot

Regenerated tasks.md with 111 tasks (up from 90) addressing all 6 critical findings from cross-artifact analysis:

**Changes Applied**:

1. **Fixed Task Numbering (I1)**: Removed all decimal sub-numbers (T029.1-T029.5, T044.1-T044.7, etc.). All tasks now have sequential numbering (T001-T111) with clear file paths.

2. **Error Handling Integrated (C1)**: Moved error handling from Phase 7 into each user story phase:
   - Phase 3 (US1): T030 adds auth error handling (401, 400)
   - Phase 4 (US7): T037-T041 add 403/404/409 responses
   - Phase 5 (US2): T053 adds API error toast notifications
   - Phase 6 (US3): T064 adds validation error handling
   - Phase 7 (US4-6): T070, T078, T084 add story-specific error handling

3. **US7 Moved to Phase 4 (I3)**: Multi-User Isolation (P1 security-critical) moved from Phase 6 to Phase 4, before task CRUD operations. Now implements security-first approach with database indexes and user isolation middleware.

4. **Database Index Tasks Added (G1)**: New tasks T032-T034 create required indexes:
   - Index on tasks.user_id for user isolation
   - Index on tasks.completed for status filtering
   - Composite index on tasks(user_id, completed)
   - Addresses SC-009 database performance requirement

5. **WCAG 2.1 Audit Task Added (C2)**: New task T096 "WCAG 2.1 Compliance Audit" with automated testing and manual keyboard navigation verification. T097 fixes any violations found.

6. **Test Coverage Targets Added (C3)**: Tasks T098-T099 now explicitly require "80%+ code coverage" for backend and frontend test suites respectively.

**New Structure**:
- Phase 1: Setup (8 tasks)
- Phase 2: Foundation (8 tasks)
- Phase 3: US1 Authentication (15 tasks)
- Phase 4: US7 Multi-User Isolation (11 tasks) - NEW POSITION
- Phase 5: US2 View Tasks (12 tasks)
- Phase 6: US3 Create Tasks (11 tasks)
- Phase 7: US4-6 Remaining CRUD (21 tasks)
- Phase 8: UI Polish (11 tasks)
- Phase 9: Testing & Performance (14 tasks)

**Total**: 111 tasks, ~32.7 hours estimated

## Outcome

- ✅ Impact: All 6 critical findings from analysis resolved. Tasks.md ready for implementation with security-first approach.
- 🧪 Tests: Task format validated - all tasks have checkbox, ID, story label (where applicable), and file path
- 📁 Files: Updated specs/001-todo-fullstack-web/tasks.md
- 🔁 Next prompts: Run `/sp.implement` to begin implementation starting with Phase 1
- 🧠 Reflection: Security-first approach (US7 before task CRUD) ensures user isolation is foundational. Error handling integrated throughout prevents Phase 7 deferral anti-pattern.

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed successfully
- Graders run and results (PASS/FAIL): PASS - All tasks follow checklist format
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementation with T001 (project structure)
