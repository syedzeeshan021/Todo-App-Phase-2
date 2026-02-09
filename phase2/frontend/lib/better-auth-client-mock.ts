// lib/better-auth-client.ts (temporary mock)
import { createContext, useContext } from 'react';

// Mock implementation for development
export const ClientProvider = ({ children }: { children: React.ReactNode }) => <>{children}</>;

// Mock session data
const mockSession = {
  data: {
    user: {
      id: 'mock-user-id',
      email: 'test@example.com',
      name: 'Test User'
    },
    session: {
      token: 'mock-token'
    }
  },
  isLoading: false
};

export const useSession = () => mockSession;

export const signIn = async (provider: string, options?: any) => {
  console.log('Mock signIn called with:', provider, options);
  return { data: { user: mockSession.data.user }, error: null };
};

export const signOut = async () => {
  console.log('Mock signOut called');
  return { data: {}, error: null };
};