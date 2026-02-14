import { betterAuth } from 'better-auth';

// Initialize Better Auth server with JWT configuration
export const auth = betterAuth({
  database: {
    provider: 'postgresql', // Using PostgreSQL as specified in the project requirements
    url: process.env.DATABASE_URL || '',
  },
  secret: process.env.BETTER_AUTH_SECRET || 'Yr2MP8dR9wDuzHnIF0kgPxAfBawCg9Jq',
  // Enable JWT plugin to issue JWT tokens that the backend can verify
  jwt: {
    expiresIn: '7d', // Token expires in 7 days
  },
  // Configure the base URL for the auth endpoints
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || 'http://localhost:8000',
});