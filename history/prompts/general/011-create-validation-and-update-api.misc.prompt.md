---
id: 011
title: create-validation-and-update-api
stage: misc
date: 2026-04-11
surface: agent
model: qwen
feature: none
branch: main
user: vtc
command: Create and update frontend library files for a Next.js todo application
labels: ["frontend", "validation", "api", "typescript", "tasks"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - F:\todoappphase_2\phase2\frontend\lib\validation.ts
  - F:\todoappphase_2\phase2\frontend\lib\api.ts
tests:
  - None run
---

## Prompt

Create and update frontend library files for a Next.js todo application.

FILES TO CREATE/UPDATE:

1. CREATE: F:\todoappphase_2\phase2\frontend\lib\validation.ts [Task T038]
2. UPDATE: F:\todoappphase_2\phase2\frontend\lib\api.ts [Tasks T031, T032, T065, T066]

CONTEXT:
- Next.js 16+ with App Router, TypeScript
- Existing API client pattern in lib/api.ts - READ IT FIRST
- Tailwind CSS for styling
- Backend API at /api/users/{user_id}/tasks and /api/auth/*

FILE 1: validation.ts
Create client-side form validation helpers:
- validateTaskTitle(title: string): string | null - returns error message or null
- validateTaskDescription(desc: string | undefined): string | null  
- validateEmail(email: string): string | null
- validatePassword(password: string): string | null (min 8 chars, 1 uppercase, 1 number)
- validateCategoryName(name: string): string | null (1-100 chars, non-whitespace)
- Validation runs on blur after first submit attempt
- Return { field: string, message: string }[] for server error field mapping

FILE 2: api.ts (UPDATE existing file)
Read the existing file first, then ADD/UPDATE:

Pagination support:
- Add interface TaskQueryParams: { page?: number, limit?: number, sort?: string, order?: 'asc'|'desc', completed?: boolean, priority?: string, category_id?: string, search?: string }
- Update getTasks() to accept these params and build query string
- Add interface PaginationInfo: { page: number, limit: number, total: number, total_pages: number }
- Add interface PaginatedTaskResponse: { data: Task[], pagination: PaginationInfo }
- Update return type of getTasks() to PaginatedTaskResponse

Rate limit handling (T065):
- In the fetch wrapper, detect 429 responses
- Parse Retry-After header
- Return error with countdown: { error: "Too many attempts. Please try again in N minutes.", retryAfter: number }

Network error handling (T066):
- Catch fetch errors and return: { error: "Unable to connect. Please check your connection and try again." }

Add category API functions:
- createCategory(name: string): Promise<Category>
- getCategories(): Promise<Category[]>
- updateCategory(id: string, name: string): Promise<Category>
- deleteCategory(id: string): Promise<void>
- assignCategoryToTask(taskId: string, categoryId: string): Promise<Task>
- removeCategoryFromTask(taskId: string, categoryId: string): Promise<void>

IMPORTANT:
- Use existing API base URL pattern from the file
- Include Authorization header with Bearer token from localStorage
- Include task ID comments
- Use TypeScript interfaces
- Handle errors consistently

Read the existing api.ts first, then write both files.

## Response snapshot

Read existing `api.ts`, then created `validation.ts` with form validation helpers and updated `api.ts` with pagination interfaces, rate limit handling (429), network error handling, and full categories API CRUD operations.

## Outcome

- ✅ Impact: Frontend now has centralized validation helpers and comprehensive API client with pagination, rate limiting, and category management
- 🧪 Tests: None run
- 📁 Files: Created validation.ts, updated api.ts with new interfaces and categoriesAPI export
- 🔁 Next prompts: Implement form components using validation helpers, update task list page to use pagination
- 🧠 Reflection: Followed existing patterns consistently; all error handling uses the same network error check pattern

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
