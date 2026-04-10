---
id: 2
title: Fill Technical Context Plan
stage: plan
date: 2026-02-22
surface: agent
model: qwen-max
feature: 001-spec-refinement
branch: 001-spec-refinement
user: vtc
command: /sp.plan to fill in technical context placeholders: - Language/Version: Python 3.13+, Node.js 20+ - Primary Dependencies: FastAPI, SQLModel, Next.js 16+, Tailwind CSS - Performance Goals: <200ms API, <50ms DB queries - Scale/Scope: 100 concurrent users, 10k tasks
labels: ["plan", "technical-context", "refinement", "jwt", "performance"]
links:
  spec: specs/001-spec-refinement/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-spec-refinement/plan.md
tests:
 - Constitution check validation
 - Technical completeness review
---

## Prompt

/sp.plan to fill in technical context placeholders:
        - Language/Version: Python 3.13+, Node.js 20+
        - Primary Dependencies: FastAPI, SQLModel, Next.js 16+, Tailwind CSS
        - Performance Goals: <200ms API, <50ms DB queries
        - Scale/Scope: 100 concurrent users, 10k tasks

## Response snapshot

Completed Phase 0 (Research) and Phase 1 (Design) to fill all technical context placeholders in plan.md:

**Phase 0 Research Completed**:
1. **JWT Token Management**: 7-day expiration with sliding window refresh (<24h remaining) - balances security with UX
2. **Optimistic Locking**: Timestamp-based with 409 Conflict response and toast notification - prevents silent data loss
3. **Database Index Strategy**: Three indexes (user_id, completed, composite) - enables <50ms queries
4. **WCAG 2.1 Compliance**: Automated testing + manual keyboard navigation audit - AA level required

**Phase 1 Design Completed**:
1. **Data Model Updates**: Task entity with indexes on user_id, completed, and composite (user_id, completed)
2. **API Contracts**: All original endpoints maintained, plus new POST /api/auth/refresh for sliding window refresh
3. **Error Responses**: 400/401/403/404/409 with specific messages for each case
4. **Source Structure**: phase2/frontend (Next.js) and phase2/backend (FastAPI) monorepo

**Constitution Check**: All 8 principles pass with evidence:
- Spec-Driven Development: Plan derived from refined spec
- Security: JWT 7-day expiry, middleware enforcement, optimistic locking
- Performance: Indexes specified, <200ms/<50ms targets
- Clean Code: 80%+ test coverage, PEP 8/ESLint
- Accessibility: WCAG 2.1 AA audit task
- Error Handling: Toast notifications, JSON logging
- Tech Stack: Next.js 16+, FastAPI, SQLModel, Neon, Better Auth
- Phase III: JWT foundation for MCP tools

**Technical Context Filled**:
- Language/Version: Python 3.13+, Node.js 20+
- Dependencies: FastAPI 0.109+, SQLModel 0.0.14+, Next.js 16+, TypeScript 5.3+, Tailwind CSS 3.4+
- Performance: <200ms API p95, <50ms DB queries, FCP <1.5s, TTI <3.5s
- Scale: 100 concurrent users, 10k tasks per user, registration <2min, login <30s

## Outcome

- ✅ Impact: All technical context placeholders resolved. Plan ready for /sp.tasks command.
- 🧪 Tests: Constitution check passed - all 8 principles satisfied with evidence
- 📁 Files: Updated specs/001-spec-refinement/plan.md with complete technical details
- 🔁 Next prompts: Run `/sp.tasks` to generate refined task breakdown, then `/sp.implement`
- 🧠 Reflection: Plan supplements original (001-todo-fullstack-web) rather than replacing. All refinements address critical findings from analysis.

## Evaluation notes (flywheel)

- Failure modes observed: None - plan workflow completed successfully
- Graders run and results (PASS/FAIL): PASS - Constitution check all ✅
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to /sp.tasks for task generation
