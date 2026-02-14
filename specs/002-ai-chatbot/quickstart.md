# Quickstart Guide: AI-Powered Todo Chatbot

## Getting Started

This guide will help you set up and run the AI-Powered Todo Chatbot locally.

### Prerequisites

- Node.js 18+ with npm/yarn/pnpm
- Python 3.13+
- PostgreSQL database (Neon Serverless recommended)
- Google Gemini API key
- Better Auth secret key

### Environment Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd todo-app-phase-2
   ```

2. Navigate to the frontend directory and install dependencies:
   ```bash
   cd phase2/frontend
   npm install
   ```

3. Navigate to the backend directory and install dependencies:
   ```bash
   cd ../backend
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Copy `.env.example` to `.env` in both frontend and backend directories
   - Update the following values in the backend `.env`:
     ```
     DATABASE_URL=your_postgresql_connection_string
     BETTER_AUTH_SECRET=your_better_auth_secret
     BETTER_AUTH_URL=http://localhost:8000
     GEMINI_API_KEY=your_google_gemini_api_key
     ```
   - Update the following values in the frontend `.env`:
     ```
     NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
     NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
     ```

### Running the Application

1. Start the backend server:
   ```bash
   cd phase2/backend
   uvicorn main:app --reload --port 8000
   ```

2. In a new terminal, start the frontend:
   ```bash
   cd phase2/frontend
   npm run dev
   ```

3. Access the application at `http://localhost:3000`

### Using the Chatbot

1. Register a new account or sign in to your existing account
2. Navigate to the dashboard or chat page
3. Use natural language commands to interact with your todo list:
   - "Add task buy groceries tomorrow"
   - "Show my pending tasks"
   - "Mark task 3 as done"
   - "Update task 2 to 'buy milk and eggs'"
   - "Delete the 'buy groceries' task"

### Key Features

- Natural language task management
- User isolation (each user sees only their own tasks)
- Conversation history persistence
- JWT-based authentication
- Responsive UI for desktop and mobile

### Troubleshooting

- If you get authentication errors, ensure your JWT tokens are properly configured
- If the AI doesn't respond, check that your Google Gemini API key is valid and has sufficient quota
- If database operations fail, verify your PostgreSQL connection string is correct
- For UI issues, check the browser console for errors and ensure all environment variables are set