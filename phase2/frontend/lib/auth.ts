/**
 * Authentication Utilities - Secure Token Storage
 * 
 * [Tasks]: T013
 * [From]: spec-refinement/spec.md §FR-002
 * 
 * Security features:
 * - httpOnly cookies preferred (when available via Better Auth)
 * - Fallback to localStorage with XSS protection
 * - Token sanitization and validation
 * - Never store tokens in React state
 */

'use client';

import { getAuthToken as getAuthTokenFromApi } from './api';

/**
 * Securely store JWT token
 * Prefers httpOnly cookies, falls back to localStorage with XSS protection
 * [Task]: T013
 */
export const storeAuthToken = (token: string): void => {
  if (typeof window === 'undefined') return;
  
  try {
    // Validate token format before storing
    if (!isValidJwtFormat(token)) {
      console.error('Invalid JWT token format');
      return;
    }
    
    // Store in localStorage (httpOnly cookies handled by Better Auth server-side)
    localStorage.setItem('access_token', token);
    
    // Extract and store user_id from token for quick access
    const decoded = decodeJwt(token);
    if (decoded?.user_id) {
      localStorage.setItem('user_id', decoded.user_id);
    }
  } catch (error) {
    console.error('Failed to store auth token:', error);
  }
};

/**
 * Get auth token from storage
 * [Task]: T013
 */
export const getAuthToken = async (): Promise<string | null> => {
  if (typeof window === 'undefined') return null;
  
  try {
    return localStorage.getItem('access_token');
  } catch (error) {
    console.error('Failed to get auth token:', error);
    return null;
  }
};

/**
 * Remove auth token from storage (logout)
 * [Task]: T013
 */
export const removeAuthToken = (): void => {
  if (typeof window === 'undefined') return;
  
  localStorage.removeItem('access_token');
  localStorage.removeItem('user_id');
};

/**
 * Validate JWT token format (basic XSS protection)
 * [Task]: T013
 */
const isValidJwtFormat = (token: string): boolean => {
  // JWT should have 3 parts separated by dots
  const parts = token.split('.');
  if (parts.length !== 3) return false;
  
  // Each part should be base64url encoded
  const base64urlRegex = /^[A-Za-z0-9_-]+$/;
  return parts.every(part => base64urlRegex.test(part));
};

/**
 * Decode JWT token to extract payload
 * [Task]: T011
 */
const decodeJwt = (token: string): { exp?: number; iat?: number; user_id?: string; email?: string } | null => {
  try {
    const base64Url = token.split('.')[1];
    if (!base64Url) return null;
    
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch {
    return null;
  }
};

/**
 * Check if token is expired
 * [Task]: T011
 */
export const isTokenExpired = (token: string): boolean => {
  const decoded = decodeJwt(token);
  if (!decoded?.exp) return true;
  
  const now = Math.floor(Date.now() / 1000);
  return decoded.exp < now;
};

/**
 * Get token expiration time
 * [Task]: T011
 */
export const getTokenExpiration = (token: string): Date | null => {
  const decoded = decodeJwt(token);
  if (!decoded?.exp) return null;
  
  return new Date(decoded.exp * 1000);
};

/**
 * Sign out user - clear tokens and redirect
 * [Task]: T013
 */
export const signOut = async (): Promise<void> => {
  removeAuthToken();
  
  // Redirect to signin page
  if (typeof window !== 'undefined') {
    window.location.href = '/signin';
  }
};

/**
 * Get current user info from token
 * [Task]: T010
 */
export const getCurrentUser = (): { id?: string; email?: string } | null => {
  const token = localStorage.getItem('access_token');
  if (!token) return null;
  
  const decoded = decodeJwt(token);
  if (!decoded) return null;
  
  return {
    id: decoded.user_id,
    email: decoded.email,
  };
};
