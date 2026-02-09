# Todo Full-Stack Web Application

A modern, multi-user todo application with persistent storage, RESTful APIs, responsive frontend, and JWT-based authentication.

## Features

- User registration and authentication
- Secure JWT-based authentication
- Create, read, update, and delete tasks
- Task completion tracking
- User isolation (users can only access their own tasks)
- Responsive UI that works on mobile and desktop
- RESTful API design

## Tech Stack

- **Frontend**: Next.js 16+, TypeScript, Tailwind CSS
- **Backend**: Python 3.13+, FastAPI, SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth with JWT
- **Package Management**: UV for Python dependencies

## Project Structure

```
phase2/
├── frontend/                 # Next.js app
│   ├── app/                  # Pages and layouts (App Router)
│   ├── components/           # Reusable UI components
│   ├── lib/                  # API client (e.g., api.ts)
│   ├── public/               # Static assets
│   ├── styles/               # Global styles
│   ├── .env.example          # Environment variables example
│   ├── next.config.js        # Next.js configuration
│   ├── package.json          # Dependencies
│   ├── tsconfig.json         # TypeScript configuration
│   └── tailwind.config.js    # Tailwind CSS configuration
└── backend/                  # FastAPI app
    ├── main.py               # Entry point
    ├── models.py             # SQLModel models
    ├── routes/               # API handlers
    │   ├── auth.py           # Authentication endpoints
    │   ├── tasks.py          # Task CRUD endpoints
    │   └── users.py          # User endpoints
    ├── middleware/           # Authentication middleware
    │   └── auth_middleware.py
    ├── db.py                 # DB connection and session management
    ├── config.py             # Configuration settings
    ├── .env.example          # Environment variables example
    ├── requirements.txt      # Python dependencies
    └── tests/                # Backend tests
        ├── conftest.py       # Test configuration
        ├── test_auth.py      # Authentication tests
        └── test_tasks.py     # Task functionality tests
```

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd phase2/backend
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your actual values:
   - `DATABASE_URL`: Your Neon PostgreSQL connection string
   - `BETTER_AUTH_SECRET`: Secret key for JWT signing (use a strong random value)

4. Run the backend server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd phase2/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env.local
   ```
   Edit `.env.local` with your actual values:
   - `NEXT_PUBLIC_API_BASE_URL`: Base URL for your backend API (e.g., http://localhost:8000)

4. Run the development server:
   ```bash
   npm run dev
   ```

## API Endpoints

### Authentication

- `POST /api/auth/signup` - Register a new user
- `POST /api/auth/signin` - Authenticate a user
- `POST /api/auth/logout` - Logout the current user

### Task Management

- `GET /api/users/{user_id}/tasks` - Retrieve all tasks for a specific user
- `POST /api/users/{user_id}/tasks` - Create a new task for a user
- `GET /api/users/{user_id}/tasks/{task_id}` - Retrieve a specific task for a user
- `PUT /api/users/{user_id}/tasks/{task_id}` - Update an existing task for a user
- `PATCH /api/users/{user_id}/tasks/{task_id}/complete` - Toggle the completion status of a task
- `DELETE /api/users/{user_id}/tasks/{task_id}` - Delete a task for a user

## Environment Variables

### Backend (.env)
- `DATABASE_URL`: Neon PostgreSQL connection string
- `BETTER_AUTH_SECRET`: Secret key for JWT signing (use a strong random value)
- `BETTER_AUTH_URL`: Base URL for your application (e.g., http://localhost:3000)

### Frontend (.env.local)
- `NEXT_PUBLIC_API_BASE_URL`: Base URL for your backend API (e.g., http://localhost:8000)

## Running Tests

### Backend Tests
```bash
cd phase2/backend
pytest
```

## Deployment

### Frontend
The frontend is built with Next.js and can be deployed to Vercel or any other hosting platform that supports Next.js applications.

### Backend
The backend can be deployed to any platform that supports Python applications (e.g., Heroku, AWS, Google Cloud).

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request