/**
 * Dashboard Page - User's main overview
 * [Task]: T052 [From]: specs/001-spec-refinement/tasks.md §Phase 6
 */

'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import Navbar from '../../components/Navbar';
import { tasksAPI } from '../../lib/api';

interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export default function Dashboard() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [userId, setUserId] = useState<string>('');
  const [stats, setStats] = useState({
    total: 0,
    completed: 0,
    pending: 0
  });

  useEffect(() => {
    const storedUserId = localStorage.getItem('user_id');
    if (storedUserId) {
      setUserId(storedUserId);
    }
  }, []);

  useEffect(() => {
    if (userId) {
      fetchTasks();
    }
  }, [userId]);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await tasksAPI.getUserTasks(userId, { status: 'all', limit: 10 });
      setTasks(response.tasks);

      const completedCount = response.tasks.filter((task: Task) => task.completed).length;
      setStats({
        total: response.tasks.length,
        completed: completedCount,
        pending: response.tasks.length - completedCount
      });
    } catch (err: any) {
      setError(err.message || 'Failed to fetch tasks');
    } finally {
      setLoading(false);
    }
  };

  const toggleTaskCompletion = async (taskId: string, currentStatus: boolean) => {
    try {
      await tasksAPI.updateTaskCompletion(userId, taskId, !currentStatus);
      setTasks(tasks.map(task =>
        task.id === taskId ? { ...task, completed: !currentStatus } : task
      ));

      if (currentStatus) {
        setStats(prev => ({
          ...prev,
          completed: prev.completed - 1,
          pending: prev.pending + 1
        }));
      } else {
        setStats(prev => ({
          ...prev,
          completed: prev.completed + 1,
          pending: prev.pending - 1
        }));
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block px-6 py-3 bg-indigo-600 text-white rounded-xl font-medium animate-pulse">
            Loading dashboard...
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50">
      <Navbar />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-1">Welcome Back</h1>
          <p className="text-gray-600">Here&apos;s an overview of your tasks and productivity</p>
        </div>

        {/* Error message */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-100 rounded-xl p-4">
            <p className="text-sm font-medium text-red-900">Error</p>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
        )}

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {/* Total Tasks */}
          <div className="premium-card p-6">
            <p className="text-sm font-medium text-gray-600 mb-1">📋 Total Tasks</p>
            <p className="text-4xl font-bold text-gray-900">{stats.total}</p>
            <p className="text-xs text-gray-500 mt-2">All your tasks in one place</p>
          </div>

          {/* Completed */}
          <div className="premium-card p-6">
            <p className="text-sm font-medium text-gray-600 mb-1">✅ Completed</p>
            <p className="text-4xl font-bold text-green-600">{stats.completed}</p>
            <p className="text-xs text-gray-500 mt-2">
              {stats.total > 0 ? Math.round((stats.completed / stats.total) * 100) : 0}% completion rate
            </p>
          </div>

          {/* Pending */}
          <div className="premium-card p-6">
            <p className="text-sm font-medium text-gray-600 mb-1">⏳ Pending</p>
            <p className="text-4xl font-bold text-amber-600">{stats.pending}</p>
            <p className="text-xs text-gray-500 mt-2">Tasks awaiting completion</p>
          </div>
        </div>

        {/* Progress Bar */}
        {stats.total > 0 && (
          <div className="glass-card p-6 mb-8">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-medium text-gray-700">Overall Progress</span>
              <span className="text-sm font-bold text-indigo-600">
                {Math.round((stats.completed / stats.total) * 100)}%
              </span>
            </div>
            <div className="w-full h-3 bg-gray-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-indigo-600 to-purple-600 rounded-full transition-all duration-500"
                style={{ width: `${(stats.completed / stats.total) * 100}%` }}
              />
            </div>
          </div>
        )}

        {/* Recent Tasks */}
        <div className="glass-card overflow-hidden">
          <div className="px-6 py-5 border-b border-gray-100 flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold text-gray-900">Recent Tasks</h2>
              <p className="text-sm text-gray-500 mt-0.5">Your latest tasks at a glance</p>
            </div>
            <Link
              href="/tasks"
              className="text-sm font-semibold text-indigo-600 hover:text-indigo-700"
            >
              View all →
            </Link>
          </div>

          {tasks.length === 0 ? (
            <div className="p-12 text-center">
              <h3 className="text-lg font-bold text-gray-900 mb-2">No tasks yet</h3>
              <p className="text-gray-600 mb-6">Get started by creating your first task</p>
              <Link href="/tasks/new" className="btn-primary inline-flex items-center">
                + Create Task
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-gray-50">
              {tasks.slice(0, 5).map((task) => (
                <div
                  key={task.id}
                  className="px-6 py-4 hover:bg-indigo-50/50 transition-all duration-200"
                >
                  <div className="flex items-start gap-4">
                    <input
                      type="checkbox"
                      checked={task.completed}
                      onChange={() => toggleTaskCompletion(task.id, task.completed)}
                      className="mt-1 w-5 h-5 text-indigo-600 rounded-lg border-gray-300 focus:ring-2 focus:ring-indigo-500 cursor-pointer"
                    />
                    <div className="flex-1 min-w-0">
                      <h3
                        className={`font-semibold transition-all duration-300 ${
                          task.completed
                            ? 'line-through text-gray-400'
                            : 'text-gray-900'
                        }`}
                      >
                        {task.title}
                      </h3>
                      {task.description && (
                        <p className={`mt-1 text-sm ${
                          task.completed ? 'text-gray-400' : 'text-gray-600'
                        }`}>
                          {task.description}
                        </p>
                      )}
                      <div className="mt-2 flex items-center gap-3">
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
                    <Link
                      href={`/tasks/edit/${task.id}`}
                      className="px-3 py-2 text-sm text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg opacity-0 group-hover:opacity-100 transition-all duration-200"
                    >
                      Edit
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
