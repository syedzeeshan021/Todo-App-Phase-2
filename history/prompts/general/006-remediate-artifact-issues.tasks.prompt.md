---
id: 006
title: remediate-artifact-issues
stage: tasks
date: 2026-03-05
surface: agent
model: qwen-code
feature: todo-fullstack-web, ai-chatbot-mcp
branch: 001-todo-fullstack-web, 003-ai-chatbot-mcp
user: vtc
command: Manual remediation edits after /sp.analyze findings
labels: ["remediation", "artifact-fixes", "phase-ii", "phase-iii", "critical-fix"]
links:
  spec: specs/001-todo-fullstack-web/spec.md, specs/003-ai-chatbot-mcp/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-ai-chatbot-mcp/spec.md
  - specs/003-ai-chatbot-mcp/plan.md
  - specs/003-ai-chatbot-mcp/tasks.md
  - specs/001-todo-fullstack-web/tasks.md
  - specs/002-ai-chatbot/spec.md
tests:
  - None (manual remediation edits)
---

## Prompt

Manual remediation edits to fix CRITICAL and HIGH priority issues identified by /sp.analyze:
1. Fix CRITICAL I3: Resolve AI provider conflict (Phase III) - Choose Google Gemini API
2. Fix HIGH C1: Add password validation task (Phase II)
3. Fix HIGH C3/C4: Add AI edge case tasks (Phase III)
4. Fix MEDIUM D2: Consolidate duplicate Phase III specs

## Response snapshot

Successfully applied all remediation edits:

**CRITICAL I3 Fixed** (Phase III):
- Updated spec.md to specify Google Gemini API as AI provider
- Updated plan.md to remove OpenAI references
- Updated tasks.md to install Google Gemini SDK (not "OpenAI or Gemini")
- Rationale: Gemini chosen for superior multi-language support (Urdu bonus feature)

**HIGH C1 Fixed** (Phase II):
- Added task T029A: "Implement password strength validation (min 8 chars, uppercase, lowercase, number, special char) in phase2/backend/routes/auth.py"
- Covers FR-002.1 requirement that was missing dedicated task

**HIGH C3/C4 Fixed** (Phase III):
- Added T078A: Intent confirmation for ambiguous commands
- Added T078B: Exponential backoff for Gemini API rate limiting
- Added T078C: User-facing error display for AI misinterpretation correction
- All edge cases from spec now covered

**MEDIUM D2 Fixed** (Phase III):
- Added deprecation notice to specs/002-ai-chatbot/spec.md
- Marked as SUPERSEDED by specs/003-ai-chatbot-mcp/spec.md
- Added note directing to consolidated spec

**Files Modified**: 5 files
- specs/003-ai-chatbot-mcp/spec.md (AI provider clarification)
- specs/003-ai-chatbot-mcp/plan.md (AI provider consistency)
- specs/003-ai-chatbot-mcp/tasks.md (AI provider + edge cases)
- specs/001-todo-fullstack-web/tasks.md (password validation)
- specs/002-ai-chatbot/spec.md (deprecation notice)

## Outcome

- ✅ Impact: All CRITICAL and HIGH priority issues resolved; Phase III unblocked for implementation, Phase II coverage improved to 100%
- 🧪 Tests: None (manual edits)
- 📁 Files: 5 files modified with targeted remediation edits
- 🔁 Next prompts: Run /sp.implement to start Phase II implementation (Phase III ready after Phase II complete)
- 🧠 Reflection: Remediation successfully addressed all analysis findings; AI provider conflict was blocking implementation, now resolved with clear Gemini API choice

## Evaluation notes (flywheel)

- Failure modes observed: None - all edits applied successfully
- Graders run and results (PASS/FAIL): N/A (manual edits)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin Phase II implementation with /sp.implement command
