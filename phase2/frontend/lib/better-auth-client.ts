// lib/better-auth-client.ts
// Client-side session management (simplified)
'use client';

import { useState, useEffect } from 'react';

// Simple session hook using localStorage
export const useSession = () => {
  const [session, setSession] = useState<{ user: { id: string; email: string } } | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const userId = localStorage.getItem('user_id');
    
    if (token && userId) {
      setSession({ user: { id: userId, email: '' } });
    }
    
    setIsLoading(false);
  }, []);

  return { data: session, isLoading };
};

// Placeholder auth functions
export const signIn = async () => {
  console.warn('Use authAPI.signin from api.ts instead');
  return null;
};

export const signOut = async () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('user_id');
  return { data: {}, error: null };
};
