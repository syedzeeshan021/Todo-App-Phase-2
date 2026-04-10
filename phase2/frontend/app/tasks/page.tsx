/**
 * Tasks List Page - View and manage all tasks
 * [Task]: T050 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 */

'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import { useApi } from '@/hooks/useApi';

interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export default function TaskListPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'pending' | 'completed'>('all');
  const [sortBy, setSortBy] = useState<'created' | 'title'>('created');
  const [searchTerm, setSearchTerm] = useState('');

  const userId = typeof window !== 'undefined' ? localStorage.getItem('user_id') : null;
  const { apiCall } = useApi();

  useEffect(() => {
    if (userId) {
      fetchTasks();
    }
  }, [filter, sortBy, userId]);

  const fetchTasks = async () => {
    if (!userId) return;

    try {
      setLoading(true);
      const response: any = await apiCall(`/api/users/${userId}/tasks`, {
        params: { status: filter, sort: sortBy }
      });
      setTasks(response.tasks);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch tasks');
    } finally {
      setLoading(false);
    }
  };

  const toggleTaskCompletion = async (taskId: string, currentStatus: boolean) => {
    if (!userId) return;

    try {
      await apiCall(`/api/users/${userId}/tasks/${taskId}/complete`, {
        method: 'PATCH',
        body: { completed: !currentStatus }
      });
      setTasks(tasks.map(task =>
        task.id === taskId ? { ...task, completed: !currentStatus } : task
      ));
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
    }
  };

  const deleteTask = async (taskId: string) => {
    if (!window.confirm('Are you sure you want to delete this task?')) return;
    if (!userId) return;

    try {
      await apiCall(`/api/users/${userId}/tasks/${taskId}`, {
        method: 'DELETE'
      });
      setTasks(tasks.filter(task => task.id !== taskId));
    } catch (err: any) {
      setError(err.message || 'Failed to delete task');
    }
  };

  const filteredTasks = tasks.filter(task =>
    task.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (task.description && task.description.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block px-6 py-3 bg-indigo-600 text-white rounded-xl font-medium animate-pulse">
            Loading tasks...
          </div>
        </div>
      </div>
    );
  }

  if (!userId) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 py-12">
        <div className="max-w-md mx-auto px-4 text-center">
          <div className="glass-card p-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-3">Sign in to access your tasks</h2>
            <p className="text-gray-600 mb-6">Manage your tasks and boost productivity</p>
            <Link href="/signin" className="btn-primary inline-flex">
              Sign In
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50">
      <Navbar />

      {/* Header */}
      <div className="bg-white/80 backdrop-blur-xl border-b border-gray-100 sticky top-16 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">My Tasks</h1>
              <p className="mt-1 text-sm text-gray-500">
                <span className="font-semibold text-gray-900">{filteredTasks.length}</span> tasks
                {filter !== 'all' && (
                  <span className="ml-2 badge-indigo capitalize">{filter}</span>
                )}
              </p>
            </div>
            <Link href="/tasks/new" className="btn-primary">
              + Add Task
            </Link>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Error message */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-100 rounded-xl p-4">
            <p className="text-sm font-medium text-red-900">Error</p>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
        )}

        {/* Search and Filters */}
        <div className="mb-8 flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <input
              type="text"
              placeholder="Search tasks..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-premium"
            />
          </div>
          <div className="flex gap-2">
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value as any)}
              className="input-premium w-auto"
            >
              <option value="all">All Tasks</option>
              <option value="pending">Active</option>
              <option value="completed">Completed</option>
            </select>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="input-premium w-auto"
            >
              <option value="created">By Date</option>
              <option value="title">By Title</option>
            </select>
          </div>
        </div>

        {/* Tasks List */}
        {filteredTasks.length === 0 ? (
          <div className="glass-card p-16 text-center">
            <h3 className="text-xl font-bold text-gray-900 mb-2">No tasks found</h3>
            <p className="text-gray-600 mb-8 max-w-sm mx-auto">
              {searchTerm
                ? `No tasks match "${searchTerm}". Try a different search term.`
                : 'Get started by creating your first task!'}
            </p>
            <Link href="/tasks/new" className="btn-primary inline-flex">
              + Create Your First Task
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredTasks.map((task, index) => (
              <div
                key={task.id}
                className="group task-card p-5 flex items-start gap-4 animate-fade-in-up"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <input
                  type="checkbox"
                  checked={task.completed}
                  onChange={() => toggleTaskCompletion(task.id, task.completed)}
                  className="mt-1 w-5 h-5 text-indigo-600 rounded-lg border-gray-300 focus:ring-2 focus:ring-indigo-500 cursor-pointer"
                />
                <div className="flex-1 min-w-0">
                  <h3
                    className={`text-base font-semibold transition-all duration-300 ${
                      task.completed
                        ? 'line-through text-gray-400'
                        : 'text-gray-900'
                    }`}
                  >
                    {task.title}
                  </h3>
                  {task.description && (
                    <p className={`mt-1.5 text-sm ${
                      task.completed ? 'text-gray-400' : 'text-gray-600'
                    }`}>
                      {task.description}
                    </p>
                  )}
                  <div className="mt-2.5 flex items-center gap-4">
                    <span className={`text-xs ${
                      task.completed ? 'text-green-600' : 'text-gray-400'
                    }`}>
                      📅 {new Date(task.created_at).toLocaleDateString('en-US', {
                        month: 'short',
                        day: 'numeric',
                        year: 'numeric'
                      })}
                    </span>
                    {task.completed && (
                      <span className="badge-green">Completed</span>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <Link
                    href={`/tasks/edit/${task.id}`}
                    className="px-3 py-2 text-sm text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg"
                    title="Edit task"
                  >
                    Edit
                  </Link>
                  <button
                    onClick={() => deleteTask(task.id)}
                    className="px-3 py-2 text-sm text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg"
                    title="Delete task"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
