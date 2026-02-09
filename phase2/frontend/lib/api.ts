// API client for frontend-backend communication
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

// Helper function to include auth token in requests
const getAuthHeaders = () => {
  const token = localStorage.getItem('access_token');
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  };
};

// AUTHENTICATION API CALLS
export const authAPI = {
  signup: async (userData: { email: string; password: string; name?: string }) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/signup`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Signup failed');
    }

    return response.json();
  },

  signin: async (credentials: { email: string; password: string }) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/signin`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Signin failed');
    }

    return response.json();
  },

  logout: async () => {
    const response = await fetch(`${API_BASE_URL}/api/auth/logout`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Logout failed');
    }

    return response.json();
  },
};

// TASKS API CALLS
export const tasksAPI = {
  // Get all tasks for a user
  getUserTasks: async (userId: string, params?: { status?: string; sort?: string; limit?: number; offset?: number }) => {
    let url = `${API_BASE_URL}/api/users/${userId}/tasks`;
    if (params) {
      const searchParams = new URLSearchParams();
      if (params.status) searchParams.append('status', params.status);
      if (params.sort) searchParams.append('sort', params.sort);
      if (params.limit !== undefined) searchParams.append('limit', params.limit.toString());
      if (params.offset !== undefined) searchParams.append('offset', params.offset.toString());
      url += `?${searchParams.toString()}`;
    }

    const response = await fetch(url, {
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch tasks');
    }

    return response.json();
  },

  // Create a new task
  createTask: async (userId: string, taskData: { title: string; description?: string }) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(taskData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create task');
    }

    return response.json();
  },

  // Get a specific task
  getTask: async (userId: string, taskId: string) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch task');
    }

    return response.json();
  },

  // Update a task
  updateTask: async (userId: string, taskId: string, taskData: { title?: string; description?: string }) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(taskData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to update task');
    }

    return response.json();
  },

  // Update task completion status
  updateTaskCompletion: async (userId: string, taskId: string, completed: boolean) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}/complete`, {
      method: 'PATCH',
      headers: getAuthHeaders(),
      body: JSON.stringify({ completed }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to update task completion');
    }

    return response.json();
  },

  // Delete a task
  deleteTask: async (userId: string, taskId: string) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${userId}/tasks/${taskId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete task');
    }

    return response.json();
  },
};