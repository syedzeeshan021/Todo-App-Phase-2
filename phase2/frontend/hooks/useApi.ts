// hooks/useApi.ts
import { useCallback } from 'react';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

interface ApiCallOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  body?: any;
  params?: Record<string, string>;
}

export const useApi = () => {
  const apiCall = useCallback(async (endpoint: string, options: ApiCallOptions = {}) => {
    const { method = 'GET', body, params } = options;
    
    // Build URL with query parameters
    let url = `${API_BASE_URL}${endpoint}`;
    if (params) {
      const searchParams = new URLSearchParams(params);
      url += `?${searchParams.toString()}`;
    }

    // Get the token from localStorage (Better Auth stores session data there)
    const token = typeof window !== 'undefined' 
      ? localStorage.getItem('better-auth.session_token') 
      : null;

    const response = await fetch(url, {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
      ...(body && { body: JSON.stringify(body) }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `API call failed: ${response.statusText}`);
    }

    return response.json();
  }, []);

  return { apiCall };
};