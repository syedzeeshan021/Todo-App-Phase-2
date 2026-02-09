# Quickstart Guide: Todo Full-Stack Web Application

## Prerequisites

- Node.js 18+ (for frontend development)
- Python 3.13+ (for backend development)
- UV package manager (for Python dependencies)
- Docker Desktop (for local development with Neon PostgreSQL)
- Git

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd hackathon-todo
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd phase2/backend

# Install Python dependencies using UV
uv pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your actual values:
# - DATABASE_URL: Your Neon PostgreSQL connection string
# - BETTER_AUTH_SECRET: Secret key for JWT signing
# - BETTER_AUTH_URL: Base URL for your application

# Run the backend server
uv run python main.py
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd phase2/frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env.local
# Edit .env.local with your actual values:
# - NEXT_PUBLIC_API_BASE_URL: Base URL for your backend API

# Run the development server
npm run dev
```

### 4. Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Backend API Docs: http://localhost:8000/docs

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
uv run pytest
```

### Frontend Tests
```bash
cd phase2/frontend
npm run test
```

## Building for Production

### Backend
```bash
cd phase2/backend
# Follow deployment instructions for your Python hosting solution
```

### Frontend
```bash
cd phase2/frontend
npm run build
# Deploy the output to your preferred hosting solution (e.g., Vercel)
```

## Docker Compose (Optional)
For local development with Docker:
```bash
# From the repository root
docker-compose up
```

## Troubleshooting

1. **Database Connection Issues**: Ensure your Neon PostgreSQL connection string is correct in the backend .env file
2. **Authentication Issues**: Verify that BETTER_AUTH_SECRET matches between frontend and backend
3. **API Connection Issues**: Check that NEXT_PUBLIC_API_BASE_URL in frontend matches your backend URL
4. **Dependency Issues**: Ensure you're using the correct Python and Node.js versions