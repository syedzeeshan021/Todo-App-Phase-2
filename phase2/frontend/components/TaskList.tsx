'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { getUserTasks, categoriesAPI, type Task, type Category, type PaginationInfo } from '../lib/api';
import { EmptyState } from './ui/EmptyState';
import { SkeletonLoader } from './ui/SkeletonLoader';
import { TaskForm } from './TaskForm';
import { CategoryManager } from './CategoryManager';
import { Toast } from './Toast';

/**
 * TaskList component with pagination, sorting, filtering, empty states, and skeleton loading.
 *
 * [Tasks]: T028, T029, T030, T074
 * [From]: spec-refinement/spec.md §Refined UX
 */

interface TaskListProps {
  userId: string;
  onTaskChange?: () => void;
}

export function TaskList({ userId, onTaskChange }: TaskListProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [pagination, setPagination] = useState<PaginationInfo>({ page: 1, limit: 50, total: 0, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);

  // Filter state
  const [filters, setFilters] = useState({
    sort: 'created_at',
    order: 'desc' as 'asc' | 'desc',
    completed: undefined as boolean | undefined,
    priority: undefined as string | undefined,
    search: '',
  });

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    try {
      const response = await getUserTasks(userId, {
        page: pagination.page,
        limit: pagination.limit,
        sort: filters.sort,
        order: filters.order,
        completed: filters.completed,
        priority: filters.priority,
        search: filters.search || undefined,
      });
      setTasks(response.data);
      setPagination(response.pagination);
    } catch (err: unknown) {
      console.error('Failed to fetch tasks:', err);
      setToast({ message: 'Failed to load tasks. Please try again.', type: 'error' });
    } finally {
      setLoading(false);
    }
  }, [userId, pagination.page, pagination.limit, filters]);

  useEffect(() => {
    fetchTasks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fetchTasks]);

  const handleCompleteToggle = async (task: Task) => {
    try {
      const response = await fetch(`/api/users/${userId}/tasks/${task.id}/complete`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({ completed: !task.completed }),
      });
      if (response.ok) {
        fetchTasks();
        onTaskChange?.();
      }
    } catch {
      setToast({ message: 'Failed to update task.', type: 'error' });
    }
  };

  const handleDelete = async (id: string) => {
    try {
      const response = await fetch(`/api/users/${userId}/tasks/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` },
      });
      if (response.ok) {
        fetchTasks();
        onTaskChange?.();
        setToast({ message: 'Task deleted.', type: 'success' });
      }
    } catch {
      setToast({ message: 'Failed to delete task.', type: 'error' });
    }
  };

  const handleFormSubmit = async () => {
    setShowForm(false);
    setEditingTask(null);
    fetchTasks();
    onTaskChange?.();
  };

  // Loading state
  if (loading && tasks.length === 0) {
    return <SkeletonLoader count={3} type="task" />;
  }

  // Empty state: no tasks
  if (!loading && tasks.length === 0 && !filters.search && !filters.priority && filters.completed === undefined) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <EmptyState
          icon={
            <svg className="w-16 h-16 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          }
          message="No tasks yet — create your first task!"
          ctaText="Create Task"
          onCtaClick={() => setShowForm(true)}
        />
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </div>
    );
  }

  // Empty state: no filtered results
  if (!loading && tasks.length === 0) {
    return (
      <EmptyState
        icon={
          <svg className="w-12 h-12 text-gray-400 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
          </svg>
        }
        message="No tasks match your filters. Try adjusting your search."
      />
    );
  }

  return (
    <div className="space-y-4" role="region" aria-label="Task list">
      {/* Filter controls */}
      <div className="flex flex-wrap gap-3 items-center" role="search" aria-label="Filter tasks">
        <input
          type="text"
          placeholder="Search tasks..."
          value={filters.search}
          onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          aria-label="Search tasks"
        />
        <select
          value={filters.priority || ''}
          onChange={(e) => setFilters(prev => ({ ...prev, priority: e.target.value || undefined }))}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
          aria-label="Filter by priority"
        >
          <option value="">All Priorities</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
          <option value="none">None</option>
        </select>
        <select
          value={filters.completed === undefined ? '' : filters.completed.toString()}
          onChange={(e) => setFilters(prev => ({ ...prev, completed: e.target.value === '' ? undefined : e.target.value === 'true' }))}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
          aria-label="Filter by completion status"
        >
          <option value="">All Status</option>
          <option value="true">Completed</option>
          <option value="false">Pending</option>
        </select>
        <select
          value={`${filters.sort}-${filters.order}`}
          onChange={(e) => {
            const [sort, order] = e.target.value.split('-');
            setFilters(prev => ({ ...prev, sort, order: order as 'asc' | 'desc' }));
          }}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
          aria-label="Sort tasks"
        >
          <option value="created_at-desc">Newest First</option>
          <option value="created_at-asc">Oldest First</option>
          <option value="priority-asc">Priority (Low → High)</option>
          <option value="priority-desc">Priority (High → Low)</option>
          <option value="due_date-asc">Due Date (Soonest)</option>
          <option value="updated_at-desc">Recently Updated</option>
        </select>
        <button
          onClick={() => setShowForm(true)}
          className="ml-auto px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          aria-label="Create new task"
        >
          + New Task
        </button>
      </div>

      {/* Task list */}
      <ul className="space-y-2" role="list" aria-label="Tasks">
        {tasks.map((task) => (
          <li
            key={task.id}
            className="flex items-start gap-3 p-4 bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow"
            role="listitem"
          >
            <input
              type="checkbox"
              checked={task.completed}
              onChange={() => handleCompleteToggle(task)}
              className="mt-1 h-5 w-5 rounded border-gray-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
              aria-label={`Mark "${task.title}" as ${task.completed ? 'incomplete' : 'complete'}`}
            />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <h3 className={`font-medium truncate ${task.completed ? 'line-through text-gray-500' : 'text-gray-900'}`}>
                  {task.title}
                </h3>
                {/* Priority badge */}
                {task.priority && task.priority !== 'none' && (
                  <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${
                    task.priority === 'high' ? 'bg-red-100 text-red-800' :
                    task.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`} aria-label={`Priority: ${task.priority}`}>
                    {task.priority}
                  </span>
                )}
              </div>
              {task.description && (
                <p className="text-sm text-gray-600 mt-1 line-clamp-2">{task.description}</p>
              )}
              <div className="flex items-center gap-3 mt-2 text-xs text-gray-500 flex-wrap">
                {/* Due date */}
                {task.due_date && (
                  <time dateTime={task.due_date} aria-label={`Due: ${new Date(task.due_date).toLocaleDateString()}`}>
                    📅 {new Date(task.due_date).toLocaleDateString()}
                  </time>
                )}
                {/* Category tags */}
                {task.categories && task.categories.length > 0 && (
                  <div className="flex gap-1 flex-wrap" aria-label="Categories">
                    {task.categories.map((cat: { id: string; name: string }) => (
                      <span key={cat.id} className="px-2 py-0.5 bg-blue-100 text-blue-700 rounded-full text-xs">
                        {cat.name}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
            {/* Actions */}
            <div className="flex gap-1 shrink-0">
              <button
                onClick={() => setEditingTask(task)}
                className="p-1.5 text-gray-500 hover:text-blue-600 rounded hover:bg-gray-100 focus:ring-2 focus:ring-blue-500 focus:outline-none"
                aria-label={`Edit task: ${task.title}`}
              >
                ✏️
              </button>
              <button
                onClick={() => handleDelete(task.id)}
                className="p-1.5 text-gray-500 hover:text-red-600 rounded hover:bg-gray-100 focus:ring-2 focus:ring-red-500 focus:outline-none"
                aria-label={`Delete task: ${task.title}`}
              >
                🗑️
              </button>
            </div>
          </li>
        ))}
      </ul>

      {/* Pagination controls */}
      {pagination.total_pages > 1 && (
        <nav className="flex items-center justify-center gap-2 mt-4" aria-label="Pagination">
          <button
            onClick={() => setPagination(prev => ({ ...prev, page: Math.max(1, prev.page - 1) }))}
            disabled={pagination.page <= 1}
            className="px-3 py-1.5 text-sm border border-gray-300 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            aria-label="Previous page"
          >
            ← Prev
          </button>
          <span className="text-sm text-gray-600" aria-live="polite">
            Page {pagination.page} of {pagination.total_pages} ({pagination.total} tasks)
          </span>
          <button
            onClick={() => setPagination(prev => ({ ...prev, page: Math.min(prev.total_pages, prev.page + 1) }))}
            disabled={pagination.page >= pagination.total_pages}
            className="px-3 py-1.5 text-sm border border-gray-300 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            aria-label="Next page"
          >
            Next →
          </button>
        </nav>
      )}

      {/* Task form modal */}
      {(showForm || editingTask) && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" role="dialog" aria-modal="true" aria-label={editingTask ? 'Edit task' : 'Create task'}>
          <div className="bg-white rounded-xl p-6 w-full max-w-lg max-h-[90vh] overflow-y-auto">
            <TaskForm
              mode={editingTask ? 'edit' : 'create'}
              initialData={editingTask ? {
                title: editingTask.title,
                description: editingTask.description || undefined,
                priority: editingTask.priority || 'none',
                dueDate: editingTask.due_date || undefined,
                categoryIds: editingTask.categories?.map((c: { id: string }) => c.id) || [],
              } : undefined}
              onSubmit={async () => handleFormSubmit()}
              onCancel={() => { setShowForm(false); setEditingTask(null); }}
            />
          </div>
        </div>
      )}

      {/* Toast notification */}
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  );
}
