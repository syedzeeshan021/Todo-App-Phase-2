/**
 * Create Task Page
 * [Task]: T053 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 */

'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import Navbar from '../../../components/Navbar';
import { tasksAPI } from '../../../lib/api';

export default function CreateTaskPage() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [userId, setUserId] = useState<string>('');
  const router = useRouter();

  useState(() => {
    const storedUserId = localStorage.getItem('user_id');
    if (storedUserId) {
      setUserId(storedUserId);
    }
  });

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
        description: description.trim() || undefined
      };

      await tasksAPI.createTask(userId, taskData);
      router.push('/tasks');
    } catch (err: any) {
      setError(err.message || 'An error occurred while creating the task');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50">
      <Navbar />
      <div className="py-12">
        <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8">
          {/* Back Link */}
          <Link
            href="/tasks"
            className="inline-flex items-center text-sm text-gray-500 hover:text-indigo-600 transition-colors mb-6"
          >
            ← Back to tasks
          </Link>

          {/* Form Card */}
          <div className="glass-card p-8">
            <div className="mb-6">
              <h1 className="text-2xl font-bold text-gray-900 mb-1">Create New Task</h1>
              <p className="text-sm text-gray-500">Add a new task to your list</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              {error && (
                <div className="bg-red-50 border border-red-100 rounded-xl p-4">
                  <p className="text-sm font-medium text-red-900">Error</p>
                  <p className="text-sm text-red-700 mt-1">{error}</p>
                </div>
              )}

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
                  placeholder="What do you need to do?"
                  maxLength={200}
                  required
                />
                <div className="mt-2 flex items-center justify-between">
                  <p className="text-xs text-gray-500">Give your task a clear and descriptive title</p>
                  <span className={`text-xs font-medium ${title.length > 180 ? 'text-amber-600' : 'text-gray-400'}`}>
                    {title.length}/200
                  </span>
                </div>
              </div>

              <div>
                <label htmlFor="description" className="block text-sm font-semibold text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  id="description"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="input-premium min-h-[120px] resize-y"
                  placeholder="Add more details (optional)"
                  maxLength={1000}
                  rows={4}
                />
                <div className="mt-2 flex items-center justify-between">
                  <p className="text-xs text-gray-500">Provide additional context or details</p>
                  <span className={`text-xs font-medium ${description.length > 900 ? 'text-amber-600' : 'text-gray-400'}`}>
                    {description.length}/1000
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-3 pt-4 border-t border-gray-100">
                <button
                  type="submit"
                  disabled={loading}
                  className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed min-w-[140px]"
                >
                  {loading ? 'Creating...' : 'Create Task'}
                </button>

                <Link href="/tasks" className="btn-secondary">
                  Cancel
                </Link>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
