/**
 * SkeletonLoader Component
 * Displays animated placeholder cards with shimmer effect during data loading.
 * Supports task and category skeleton types.
 * [Task]: T027 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 */

'use client';

import React from 'react';

export interface SkeletonLoaderProps {
  /** Number of skeleton cards to display (default: 3) */
  count?: number;
  /** Type of skeleton to render: 'task' or 'category' (default: 'task') */
  type?: 'task' | 'category';
}

/**
 * SkeletonLoader component for showing placeholder content during initial data fetch.
 * Uses Tailwind's animate-pulse for smooth shimmer animation effect.
 */
export default function SkeletonLoader({ count = 3, type = 'task' }: SkeletonLoaderProps) {
  return (
    <div className="flex flex-col gap-3" aria-label="Loading content" aria-busy="true">
      {Array.from({ length: count }).map((_, index) => (
        <div
          key={index}
          className="bg-white rounded-xl border border-gray-200 p-4 animate-pulse"
        >
          {type === 'task' ? (
            <TaskSkeleton />
          ) : (
            <CategorySkeleton />
          )}
        </div>
      ))}
    </div>
  );
}

function TaskSkeleton() {
  return (
    <div className="flex flex-col gap-2">
      {/* Title bar */}
      <div className="h-5 bg-gray-200 rounded-md w-3/4" />
      {/* Description bar */}
      <div className="h-4 bg-gray-100 rounded-md w-full" />
      {/* Meta bar (date, priority, etc.) */}
      <div className="h-3 bg-gray-100 rounded-md w-1/2 mt-1" />
    </div>
  );
}

function CategorySkeleton() {
  return (
    <div className="flex items-center gap-3">
      {/* Category icon placeholder */}
      <div className="h-10 w-10 bg-gray-200 rounded-lg" />
      {/* Category name */}
      <div className="h-5 bg-gray-200 rounded-md w-2/5" />
      {/* Task count */}
      <div className="h-4 bg-gray-100 rounded-md w-1/6 ml-auto" />
    </div>
  );
}
