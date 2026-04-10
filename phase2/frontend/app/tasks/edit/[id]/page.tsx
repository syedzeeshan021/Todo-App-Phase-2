/**
 * Edit Task Page
 * [Task]: T054 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 * [Plan]: specs/001-spec-refinement/plan.md §ADR-002 (Optimistic Locking)
 */

'use client';

import { useState, useEffect, useCallback } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { tasksAPI } from '@/lib/api';
import { toast } from '@/components/Toast';
import Link from 'next/link';
import Navbar from '@/components/Navbar';

interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export default function EditTaskPage() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [completed, setCompleted] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [charCount, setCharCount] = useState(0);
  const [serverUpdatedAt, setServerUpdatedAt] = useState('');
  const router = useRouter();
  const { id } = useParams();
  const userId = typeof window !== 'undefined' ? localStorage.getItem('user_id') || '' : '';

  // Load task data on component mount
  useEffect(() => {
    const fetchTask = async () => {
      try {
        setLoading(true);
        const task = await tasksAPI.getTask(userId, id as string);
        setTitle(task.title);
        setDescription(task.description || '');
        setCompleted(task.completed);
        setCharCount(task.description ? task.description.length : 0);
        setServerUpdatedAt(task.updated_at);
      } catch (err: any) {
        setError(err.message || 'Failed to load task');
      } finally {
        setLoading(false);
      }
    };

    if (id && userId) {
      fetchTask();
    }
  }, [id, userId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (title.trim().length < 1 || title.trim().length > 200) {
      setError('Title must be between 1 and 200 characters');
      setLoading(false);
      return;
    }

    try {
      const taskData = {
        title: title.trim(),
        description: description.trim() || undefined,
        updated_at: serverUpdatedAt
      };

      await tasksAPI.updateTask(userId, id as string, taskData);
      toast.success('Task updated successfully');
      router.push('/tasks');
    } catch (err: any) {
      setError(err.message || 'An error occurred while updating the task');
    } finally {
      setLoading(false);
    }
  };

  const handleConflictRefresh = useCallback(async () => {
    try {
      setLoading(true);
      const task = await tasksAPI.getTask(userId, id as string);
      setTitle(task.title);
      setDescription(task.description || '');
      setCompleted(task.completed);
      setCharCount(task.description ? task.description.length : 0);
      setServerUpdatedAt(task.updated_at);
      setError('');
      toast.success('Task data refreshed');
    } catch (err: any) {
      setError('Failed to refresh task data');
    } finally {
      setLoading(false);
    }
  }, [userId, id]);

  const handleConflictDiscard = useCallback(() => {
    setError('');
    toast.info('You can continue editing or refresh to get latest data');
  }, []);

  const handleDescriptionChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const value = e.target.value;
    if (value.length <= 1000) {
      setDescription(value);
      setCharCount(value.length);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this task?')) return;

    try {
      await tasksAPI.deleteTask(userId, id as string);
      toast.success('Task deleted successfully');
      router.push('/tasks');
    } catch (err: any) {
      setError(err.message || 'Failed to delete task');
    }
  };

  if (loading && !title) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 py-12">
        <div className="max-w-3xl mx-auto px-4">
          <div className="glass-card p-8">
            <div className="animate-pulse space-y-6">
              <div className="h-8 bg-gray-200 rounded-xl w-1/3"></div>
              <div className="h-4 bg-gray-100 rounded w-1/4"></div>
              <div className="h-12 bg-gray-100 rounded-xl w-full"></div>
              <div className="h-4 bg-gray-100 rounded w-1/4"></div>
              <div className="h-32 bg-gray-100 rounded-xl w-full"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50">
      <Navbar />
      <main>
        <div className="max-w-3xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
          {/* Back Link */}
          <Link
            href="/tasks"
            className="inline-flex items-center text-sm text-gray-500 hover:text-indigo-600 transition-colors mb-6"
          >
            ← Back to tasks
          </Link>

          {/* Main Card */}
          <div className="glass-card overflow-hidden">
            <div className="px-8 py-6 bg-gradient-to-r from-indigo-50 to-purple-50 border-b border-gray-100">
              <h2 className="text-xl font-bold text-gray-900">Edit Task</h2>
              <p className="text-sm text-gray-500 mt-0.5">Update the details for your task</p>
            </div>

            <form onSubmit={handleSubmit} className="p-8">
              {error && (
                <div className="bg-red-50 border border-red-100 rounded-xl p-4 mb-6">
                  <p className="text-sm font-medium text-red-900">Error</p>
                  <p className="text-sm text-red-700 mt-1">{error}</p>
                  {error.includes('modified') && (
                    <div className="mt-3 flex gap-2">
                      <button
                        type="button"
                        onClick={handleConflictRefresh}
                        className="text-sm font-semibold text-indigo-600 hover:text-indigo-700 underline"
                      >
                        Refresh
                      </button>
                      <button
                        type="button"
                        onClick={handleConflictDiscard}
                        className="text-sm font-semibold text-gray-600 hover:text-gray-700 underline"
                      >
                        Discard
                      </button>
                    </div>
                  )}
                </div>
              )}

              <div className="space-y-6">
                <div>
                  <label htmlFor="title" className="block text-sm font-semibold text-gray-700 mb-2">
                    Title <span className="text-red-500">*</span>
                  </label>
                  <input
                    type="text"
                    id="title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    className="input-premium"
                    placeholder="Enter task title"
                    maxLength={200}
                    required
                  />
                  <div className="mt-2 flex items-center justify-between">
                    <p className="text-xs text-gray-500">Clear and descriptive title (1-200 characters)</p>
                    <span className={`text-xs ${title.length > 180 ? 'text-amber-600 font-medium' : 'text-gray-400'}`}>
                      {title.length}/200
                    </span>
                  </div>
                </div>

                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label htmlFor="description" className="block text-sm font-semibold text-gray-700">
                      Description
                    </label>
                    <span className={`text-xs ${charCount > 900 ? 'text-amber-600 font-medium' : 'text-gray-400'}`}>
                      {charCount}/1000
                    </span>
                  </div>
                  <textarea
                    id="description"
                    value={description}
                    onChange={handleDescriptionChange}
                    className="input-premium min-h-[120px] resize-y"
                    placeholder="Add more details about this task (optional)"
                    rows={4}
                    maxLength={1000}
                  />
                  <p className="mt-2 text-xs text-gray-500">
                    Provide additional context or details (optional)
                  </p>
                </div>

                <div className="flex items-center p-4 bg-gray-50 rounded-xl border border-gray-100">
                  <input
                    id="completed"
                    type="checkbox"
                    checked={completed}
                    onChange={(e) => setCompleted(e.target.checked)}
                    className="h-5 w-5 text-indigo-600 rounded-lg border-gray-300 focus:ring-2 focus:ring-indigo-500 cursor-pointer"
                  />
                  <label htmlFor="completed" className="ml-3 block text-sm font-medium text-gray-900 cursor-pointer">
                    Mark this task as completed
                  </label>
                </div>

                <div className="flex items-center gap-3 pt-6 border-t border-gray-100">
                  <button
                    type="submit"
                    disabled={loading}
                    className="btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? 'Updating...' : 'Update Task'}
                  </button>

                  <Link href="/tasks" className="btn-secondary">
                    Cancel
                  </Link>

                  <button
                    type="button"
                    onClick={handleDelete}
                    className="btn-danger"
                  >
                    Delete
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </main>
    </div>
  );
}
