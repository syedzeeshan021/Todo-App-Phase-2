import { initClient } from 'better-auth/react';

// Initialize Better Auth client with proper configuration
export const { signIn, signUp, signOut, useSession } = initClient({
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || 'http://localhost:8000',
  // This should match the secret used in the backend
  secret: process.env.BETTER_AUTH_SECRET || 'Yr2MP8dR9wDuzHnIF0kgPxAfBawCg9Jq',
});

// Function to get the JWT token from Better Auth
export const getAuthToken = async (): Promise<string | null> => {
  try {
    // Get the session from Better Auth
    const session = await useSession();
    if (session) {
      // Return the JWT token
      return session.token;
    }
    return null;
  } catch (error) {
    console.error('Error getting auth token:', error);
    return null;
  }
};