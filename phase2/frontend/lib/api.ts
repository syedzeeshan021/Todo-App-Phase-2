// API client for frontend-backend communication
import { toast } from '../components/Toast';
import { storeAuthToken } from './auth';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

// ============================================================================
// INTERFACES
// ============================================================================

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  completed: boolean;
  priority?: string;
  category_id?: string;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: string;
  user_id: string;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface PaginationInfo {
  page: number;
  limit: number;
  total: number;
  total_pages: number;
}

export interface TaskQueryParams {
  page?: number;
  limit?: number;
  sort?: string;
  order?: 'asc' | 'desc';
  completed?: boolean;
  priority?: string;
  category_id?: string;
  search?: string;
}

export interface PaginatedTaskResponse {
  data: Task[];
  pagination: PaginationInfo;
}

export interface RateLimitError {
  error: string;
  retryAfter: number;
}

export interface NetworkError {
  error: string;
}

/**
 * Decode JWT token to check expiration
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
 * Check if token needs refresh (less than 24 hours remaining)
 * [Task]: T011, T012
 */
const needsRefresh = (token: string): boolean => {
  const decoded = decodeJwt(token);
  if (!decoded?.exp) return true; // No expiration, needs refresh
  
  const now = Math.floor(Date.now() / 1000);
  const remainingSeconds = decoded.exp - now;
  const twentyFourHours = 24 * 60 * 60;
  
  return remainingSeconds < twentyFourHours;
};

/**
 * Refresh JWT token automatically
 * [Task]: T012
 */
const refreshAuthToken = async (): Promise<string | null> => {
  try {
    const currentToken = localStorage.getItem('access_token');
    if (!currentToken) return null;
    
    const response = await fetch(`${API_BASE_URL}/api/auth/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ token: currentToken }),
    });
    
    if (!response.ok) {
      throw new Error('Token refresh failed');
    }
    
    const data = await response.json();
    if (data.token) {
      localStorage.setItem('access_token', data.token);
      return data.token;
    }
    
    return null;
  } catch (error) {
    console.error('Token refresh failed:', error);
    // Clear invalid token and redirect to signin
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_id');
    return null;
  }
};

// Helper function to include auth token in requests with automatic refresh
const getAuthHeaders = async (): Promise<{ 'Content-Type': string; 'Authorization'?: string }> => {
  let token = localStorage.getItem('access_token');
  
  // Check if token needs refresh (T011: check expiration before each request)
  if (token && needsRefresh(token)) {
    console.log('Token expires soon, refreshing...');
    const newToken = await refreshAuthToken();
    if (newToken) {
      token = newToken;
    }
  }
  
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  };
};

/**
 * Handle API errors with user-friendly toast notifications (T025-T031)
 * 
 * Error types:
 * - 400: Bad Request (validation errors)
 * - 401: Unauthorized (invalid/expired token, invalid credentials)
 * - 403: Forbidden (cross-user access attempt)
 * - 404: Not Found (non-existent resource)
 * - 409: Conflict (optimistic locking failure)
 * - 500: Internal Server Error
 */
const handleApiError = (error: any, context: string = 'Operation failed') => {
  console.error(`[API Error] ${context}:`, error);
  
  // Check if it's an HTTP error with status code
  if (error?.status) {
    switch (error.status) {
      case 400:
        // Validation error - show field-specific messages if available
        if (error.detail?.errors) {
          // Field-specific validation errors
          error.detail.errors.forEach((fieldError: any) => {
            toast.error(`${fieldError.field}: ${fieldError.message}`);
          });
        } else {
          toast.error(error.detail || 'Validation failed. Please check your input.');
        }
        break;
      
      case 401:
        // Unauthorized - invalid credentials or expired token
        if (context.includes('signin') || context.includes('signup')) {
          toast.error('Invalid credentials. Please check your email and password.');
        } else {
          toast.error('Your session has expired. Please sign in again.');
          // Clear invalid token and redirect to signin
          localStorage.removeItem('access_token');
          localStorage.removeItem('user_id');
          setTimeout(() => {
            window.location.href = '/signin';
          }, 2000);
        }
        break;
      
      case 403:
        // Forbidden - cross-user access attempt (security)
        toast.error('Access denied. You do not have permission to access this resource.');
        break;
      
      case 404:
        // Not Found
        toast.error('The requested resource was not found.');
        break;
      
      case 409:
        // Conflict - optimistic locking failure (EC-001)
        toast.conflict(
          () => window.location.reload(), // Refresh to get latest data
          () => {} // Discard - caller should handle closing modal
        );
        break;

      case 429:
        // T065: Rate limit handling - Too Many Requests
        const retryAfter = error.headers?.get?.('Retry-After')
          ? parseInt(error.headers.get('Retry-After'), 10)
          : 60; // Default 60 seconds
        const retryMinutes = Math.ceil(retryAfter / 60);
        toast.error(`Too many attempts. Please try again in ${retryMinutes} minute${retryMinutes > 1 ? 's' : ''}.`);
        return { error: `Too many attempts. Please try again in ${retryMinutes} minutes.`, retryAfter: retryMinutes };

      case 500:
        // Internal Server Error
        toast.error('A server error occurred. Please try again later.');
        break;
      
      default:
        // Generic error
        toast.error(error.detail || context);
    }
  } else {
    // Network error or other exception
    if (error.message?.includes('Failed to fetch')) {
      toast.error('Network error. Please check your connection and try again.');
    } else {
      toast.error(error.message || context);
    }
  }
};

// Helper function to handle successful API calls with optional toast
const handleApiResponse = async (response: Response, successMessage?: string) => {
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    error.status = response.status;
    throw error;
  }
  
  const data = await response.json();
  
  if (successMessage) {
    toast.success(successMessage);
  }
  
  return data;
};

// AUTHENTICATION API CALLS
export const authAPI = {
  signup: async (userData: { email: string; password: string; name?: string }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/signup`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      return await handleApiResponse(response, 'Account created successfully! Please sign in.');
    } catch (error) {
      handleApiError(error, 'Signup failed');
      throw error;
    }
  },

  signin: async (credentials: { email: string; password: string }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/signin`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(credentials),
      });

      const data = await handleApiResponse(response);

      // Store token securely (T013: secure token storage)
      if (data.token) {
        storeAuthToken(data.token);
      }

      // Show success toast
      toast.success('Welcome back!');

      return data;
    } catch (error) {
      handleApiError(error, 'Signin failed');
      throw error;
    }
  },

  logout: async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/logout`, {
        method: 'POST',
        headers: await getAuthHeaders(),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Logout failed');
      }

      // Clear local storage
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_id');

      toast.success('Logged out successfully');

      return response.json();
    } catch (error) {
      // Even if logout fails, clear local data
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_id');
      handleApiError(error, 'Logout failed');
      throw error;
    }
  },
};

// TASKS API CALLS
export const tasksAPI = {
  // Get all tasks for a user with pagination support
  // [Tasks]: T031, T032, T065, T066
  getUserTasks: async (userId: string, params?: TaskQueryParams): Promise<PaginatedTaskResponse> => {
    try {
      let url = `${API_BASE_URL}/api/users/${userId}/tasks`;
      if (params) {
        const searchParams = new URLSearchParams();
        if (params.page !== undefined) searchParams.append('page', params.page.toString());
        if (params.limit !== undefined) searchParams.append('limit', params.limit.toString());
        if (params.sort) searchParams.append('sort', params.sort);
        if (params.order) searchParams.append('order', params.order);
        if (params.completed !== undefined) searchParams.append('completed', params.completed.toString());
        if (params.priority) searchParams.append('priority', params.priority);
        if (params.category_id) searchParams.append('category_id', params.category_id);
        if (params.search) searchParams.append('search', params.search);
        url += `?${searchParams.toString()}`;
      }

      const response = await fetch(url, {
        headers: await getAuthHeaders(),
      });

      const data = await handleApiResponse(response);
      return {
        data: data.tasks || data.data || [],
        pagination: data.pagination || {
          page: 1,
          limit: data.tasks?.length || 0,
          total: data.total || data.tasks?.length || 0,
          total_pages: 1,
        },
      };
    } catch (error: any) {
      // T066: Network error handling
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to fetch tasks');
      throw error;
    }
  },

  // Create a new task
  createTask: async (userId: string, taskData: { title: string; description?: string }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks`, {
        method: 'POST',
        headers: await getAuthHeaders(),
        body: JSON.stringify(taskData),
      });

      return await handleApiResponse(response, 'Task created successfully');
    } catch (error) {
      handleApiError(error, 'Failed to create task');
      throw error;
    }
  },

  // Get a specific task
  getTask: async (userId: string, taskId: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
        headers: await getAuthHeaders(),
      });

      return await handleApiResponse(response);
    } catch (error) {
      handleApiError(error, 'Failed to fetch task');
      throw error;
    }
  },

  // Update a task (with optimistic locking support)
  updateTask: async (userId: string, taskId: string, taskData: { title?: string; description?: string; updated_at?: string }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
        method: 'PUT',
        headers: await getAuthHeaders(),
        body: JSON.stringify(taskData),
      });

      return await handleApiResponse(response, 'Task updated successfully');
    } catch (error) {
      // handleApiError already handles 409 Conflict with toast.conflict()
      handleApiError(error, 'Failed to update task');
      throw error;
    }
  },

  // Update task completion status (with optimistic locking support)
  updateTaskCompletion: async (userId: string, taskId: string, completed: boolean, updated_at?: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}/complete`, {
        method: 'PATCH',
        headers: await getAuthHeaders(),
        body: JSON.stringify({ completed, updated_at }),
      });

      return await handleApiResponse(response);
    } catch (error) {
      handleApiError(error, 'Failed to update task');
      throw error;
    }
  },

  // Delete a task
  deleteTask: async (userId: string, taskId: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
        method: 'DELETE',
        headers: await getAuthHeaders(),
      });

      return await handleApiResponse(response, 'Task deleted successfully');
    } catch (error) {
      handleApiError(error, 'Failed to delete task');
      throw error;
    }
  },
};

// CATEGORIES API CALLS
export const categoriesAPI = {
  // Get all categories for a user
  getCategories: async (userId: string): Promise<Category[]> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/categories`, {
        headers: await getAuthHeaders(),
      });

      return await handleApiResponse(response);
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to fetch categories');
      throw error;
    }
  },

  // Create a new category
  createCategory: async (userId: string, name: string): Promise<Category> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/categories`, {
        method: 'POST',
        headers: await getAuthHeaders(),
        body: JSON.stringify({ name }),
      });

      return await handleApiResponse(response, 'Category created successfully');
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to create category');
      throw error;
    }
  },

  // Update a category
  updateCategory: async (userId: string, categoryId: string, name: string): Promise<Category> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/categories/${categoryId}`, {
        method: 'PUT',
        headers: await getAuthHeaders(),
        body: JSON.stringify({ name }),
      });

      return await handleApiResponse(response, 'Category updated successfully');
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to update category');
      throw error;
    }
  },

  // Delete a category
  deleteCategory: async (userId: string, categoryId: string): Promise<void> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userId}/categories/${categoryId}`, {
        method: 'DELETE',
        headers: await getAuthHeaders(),
      });

      await handleApiResponse(response, 'Category deleted successfully');
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to delete category');
      throw error;
    }
  },

  // Assign a category to a task
  assignCategoryToTask: async (userId: string, taskId: string, categoryId: string): Promise<Task> => {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/users/${userId}/tasks/${taskId}/categories/${categoryId}`,
        {
          method: 'POST',
          headers: await getAuthHeaders(),
        }
      );

      return await handleApiResponse(response, 'Category assigned to task');
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to assign category to task');
      throw error;
    }
  },

  // Remove a category from a task
  removeCategoryFromTask: async (userId: string, taskId: string, categoryId: string): Promise<void> => {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/users/${userId}/tasks/${taskId}/categories/${categoryId}`,
        {
          method: 'DELETE',
          headers: await getAuthHeaders(),
        }
      );

      await handleApiResponse(response, 'Category removed from task');
    } catch (error: any) {
      if (error.message?.includes('Failed to fetch') || error instanceof TypeError) {
        throw { error: "Unable to connect. Please check your connection and try again." };
      }
      handleApiError(error, 'Failed to remove category from task');
      throw error;
    }
  },
};