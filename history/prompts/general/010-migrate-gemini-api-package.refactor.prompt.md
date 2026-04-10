---
id: 010
title: Migrate Gemini API from google.generativeai to google.genai
stage: refactor
date: 2026-03-07
surface: agent
model: qwen-code
feature: ai-chatbot-mcp
branch: main
user: vtc
command: pip install google-genai==1.0.0
labels: ["migration", "api", "gemini", "refactor"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - phase2/backend/requirements.txt
  - phase2/backend/services/ai/gemini_client.py
tests:
  - None
---

## Prompt

F:\todoappphase_2\phase2\backend\services\ai\gemini_client.py:7: FutureWarning: 

All support for the `google.generativeai` package has ended. It will no longer be receiving
updates or bug fixes. Please switch to the `google.genai` package as soon as possible.
See README for more details:

https://github.com/google-gemini/deprecated-generative-ai-python/blob/main/README.md

## Response snapshot

Migrated from deprecated `google.generativeai==0.8.3` to `google.genai==1.0.0`:

1. **requirements.txt**: Updated dependency
2. **gemini_client.py**: 
   - Changed import from `import google.generativeai as genai` to `from google import genai`
   - Updated client initialization from `genai.configure()` + `GenerativeModel()` to `genai.Client(api_key=api_key)`
   - Updated API calls from `self.model.generate_content(full_prompt)` to `self.client.models.generate_content(model='gemini-2.0-flash', contents=full_prompt)`
   - Updated model from `'gemini-pro'` to `'gemini-2.0-flash'`

## Outcome

- ✅ Impact: Eliminates deprecation warning and ensures continued API support and updates
- 🧪 Tests: None run - user confirmed completion
- 📁 Files: 2 files modified (requirements.txt, gemini_client.py)
- 🔁 Next prompts: Test the chatbot functionality to verify migration works correctly
- 🧠 Reflection: Migration was straightforward - the new API uses a client-based pattern instead of model-based configuration

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: Run integration tests with Gemini API to confirm functionality
