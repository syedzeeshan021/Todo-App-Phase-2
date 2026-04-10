'use client';

import React, { useState, useEffect } from 'react';
import { categoriesAPI, type Category } from '../lib/api';
import { EmptyState } from './ui/EmptyState';

/**
 * CategoryManager component for creating, listing, and selecting categories.
 *
 * [Tasks]: T059, T060, T061, T074
 * [From]: spec-refinement/spec.md §Refined UX
 */

interface CategoryManagerProps {
  onCategorySelect?: (ids: string[]) => void;
  selectedCategoryIds?: string[];
  compact?: boolean;
}

export function CategoryManager({ onCategorySelect, selectedCategoryIds = [], compact = false }: CategoryManagerProps) {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [newName, setNewName] = useState('');
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchCategories();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const fetchCategories = async () => {
    setLoading(true);
    try {
      const data = await categoriesAPI.getCategories();
      setCategories(data);
    } catch {
      setError('Failed to load categories.');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async () => {
    if (!newName.trim()) return;
    setCreating(true);
    try {
      const category = await categoriesAPI.createCategory(newName.trim());
      setCategories(prev => [...prev, category]);
      setNewName('');
      setError(null);
    } catch (err: unknown) {
      const msg = (err as { detail?: string })?.detail || 'Failed to create category.';
      setError(msg);
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await categoriesAPI.deleteCategory(id);
      setCategories(prev => prev.filter(c => c.id !== id));
      // Remove from selection if selected
      if (selectedCategoryIds.includes(id)) {
        onCategorySelect?.(selectedCategoryIds.filter(cid => cid !== id));
      }
    } catch {
      setError('Failed to delete category.');
    }
  };

  const handleToggle = (id: string) => {
    const newIds = selectedCategoryIds.includes(id)
      ? selectedCategoryIds.filter(cid => cid !== id)
      : [...selectedCategoryIds, id];
    onCategorySelect?.(newIds);
  };

  if (loading) {
    return <div className="animate-pulse space-y-2"><div className="h-8 bg-gray-200 rounded" /><div className="h-8 bg-gray-200 rounded" /></div>;
  }

  if (categories.length === 0 && !error) {
    return (
      <div className="space-y-3">
        <EmptyState
          icon={
            <svg className="w-10 h-10 text-gray-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
            </svg>
          }
          message="No categories yet. Add categories to organize your tasks."
        />
        {/* Create new */}
        <div className="flex gap-2">
          <input
            type="text"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            placeholder="Category name..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
            aria-label="New category name"
            onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
          />
          <button
            onClick={handleCreate}
            disabled={creating || !newName.trim()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            aria-label="Create category"
          >
            {creating ? 'Creating...' : 'Add'}
          </button>
        </div>
        {error && <p className="text-sm text-red-600" role="alert">{error}</p>}
      </div>
    );
  }

  return (
    <div className="space-y-3" role="group" aria-label="Categories">
      {/* Category list */}
      {!compact && (
        <ul className="space-y-1" role="list">
          {categories.map((cat) => (
            <li key={cat.id} className="flex items-center justify-between py-1.5">
              <div className="flex items-center gap-2">
                {onCategorySelect && (
                  <input
                    type="checkbox"
                    checked={selectedCategoryIds.includes(cat.id)}
                    onChange={() => handleToggle(cat.id)}
                    className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                    aria-label={`Select category: ${cat.name}`}
                  />
                )}
                <span className="text-sm text-gray-700">{cat.name}</span>
                {(cat as Category & { task_count?: number }).task_count !== undefined && (
                  <span className="text-xs text-gray-500">({(cat as Category & { task_count?: number }).task_count} tasks)</span>
                )}
              </div>
              <button
                onClick={() => handleDelete(cat.id)}
                className="p-1 text-gray-400 hover:text-red-600 rounded focus:ring-2 focus:ring-red-500 focus:outline-none"
                aria-label={`Delete category: ${cat.name}`}
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}

      {/* Compact mode: just checkboxes for selection */}
      {compact && onCategorySelect && (
        <ul className="space-y-1" role="list">
          {categories.map((cat) => (
            <li key={cat.id} className="flex items-center gap-2 py-1">
              <input
                type="checkbox"
                checked={selectedCategoryIds.includes(cat.id)}
                onChange={() => handleToggle(cat.id)}
                className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                aria-label={`Select category: ${cat.name}`}
              />
              <span className="text-sm text-gray-700">{cat.name}</span>
            </li>
          ))}
        </ul>
      )}

      {/* Create new (always shown) */}
      <div className="flex gap-2 pt-2 border-t border-gray-200">
        <input
          type="text"
          value={newName}
          onChange={(e) => setNewName(e.target.value)}
          placeholder="New category..."
          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
          aria-label="New category name"
          onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
        />
        <button
          onClick={handleCreate}
          disabled={creating || !newName.trim()}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          aria-label="Create category"
        >
          {creating ? 'Creating...' : 'Add'}
        </button>
      </div>

      {error && <p className="text-sm text-red-600" role="alert">{error}</p>}
    </div>
  );
}
