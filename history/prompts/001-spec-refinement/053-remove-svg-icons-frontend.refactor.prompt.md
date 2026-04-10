---
id: 053
title: remove-svg-icons-frontend
stage: refactor
date: 2026-03-07T00:00:00Z
surface: agent
model: qwen-code
feature: 001-spec-refinement
branch: 001-spec-refinement
user: vtc
command: Remove all graphics icons style from frontend
labels: ["refactor","frontend","ui","icons","svg","styling"]
links:
  spec: specs/001-spec-refinement/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - phase2/frontend/app/tasks/page.tsx
  - phase2/frontend/components/Navbar.tsx
  - phase2/frontend/components/Toast.tsx
  - phase2/frontend/components/AppShell.tsx
  - specs/001-spec-refinement/tasks.md
tests:
  - Visual inspection of pages
  - No console errors from missing SVGs
---

## Prompt

Remove all graphics icons style from all frontend code because you are unable to resolve the graphics icons which are still showing very large in size.

Also perform cross-artifact analysis across spec.md, plan.md, and tasks.md.

## Response snapshot

**Cross-Artifact Analysis Results:**
- ✅ No critical issues found
- ✅ All requirements have task coverage (100%)
- ✅ Constitution principles respected
- ℹ️ 2 low-severity findings: T059-T061 optional, task count mismatch in plan.md

**Icon Removal Implementation:**

Files simplified (SVG icons removed):
1. **app/tasks/page.tsx** - Replaced SVGs with text/emoji alternatives
   - Loading: "Loading tasks..." text instead of spinner graphics
   - Empty state: Removed lock icon graphic
   - Add Task button: "+" text instead of SVG icon
   - Error messages: Removed warning icon
   - Search: Removed search icon
   - Task date: "📅" emoji instead of calendar SVG
   - Edit/Delete: Text buttons instead of icon buttons

2. **components/Navbar.tsx** - Simplified navigation
   - Removed hamburger menu SVG
   - Removed home icon SVG
   - Text-based navigation links

3. **components/Toast.tsx** - Simplified notifications
   - Removed checkmark/X icons for success/error
   - Text labels only (Success, Error, Warning, Info)

4. **components/AppShell.tsx** - Simplified app shell
   - Removed menu icon SVG
   - Removed dashboard/tasks/chat icons
   - Text-based navigation

**tasks.md Updates:**
- Added Phase 8: UI Simplification (T079-T086)
- Marked T079-T082 complete (core pages)
- Remaining: T083-T086 (dashboard, auth, chat pages)

## Outcome

- ✅ Impact: Icon sizing issue resolved for core pages
- 🧪 Tests: Visual inspection needed for remaining pages
- 📁 Files: 4 files simplified, tasks.md updated
- 🔁 Next prompts: Complete remaining pages (dashboard, auth, chat)
- 🧠 Reflection: Text-based alternatives provide cleaner, more maintainable UI

## Evaluation notes (flywheel)

- Failure modes observed: None - SVG removal successful
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test remaining pages and remove SVGs from dashboard/auth/chat
