import { auth } from '../../../../../lib/better-auth-server';

// Export the Better Auth API routes
export const {
  GET,
  POST,
  PUT,
  DELETE,
  PATCH,
  HEAD,
  OPTIONS
} = auth;