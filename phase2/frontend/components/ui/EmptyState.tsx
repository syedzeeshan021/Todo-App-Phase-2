/**
 * EmptyState Component
 * Displays a centered empty state with icon, message, and optional CTA button.
 * Used for: zero tasks, zero filtered results, zero categories.
 * [Task]: T026 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 * [Task]: T074 [From]: specs/002-accessibility/tasks.md §WCAG 2.1 Compliance
 */

'use client';

import React from 'react';

export interface EmptyStateProps {
  /** Icon to display (SVG, emoji, or custom React node) */
  icon: React.ReactNode;
  /** Message to display to the user */
  message: string;
  /** Optional CTA button text */
  ctaText?: string;
  /** Optional CTA button click handler */
  onCtaClick?: () => void;
}

/**
 * EmptyState component for displaying when there are no items to show.
 * Provides a centered layout with an icon, descriptive message, and optional call-to-action button.
 * Includes ARIA labels for WCAG 2.1 accessibility compliance.
 */
export default function EmptyState({ icon, message, ctaText, onCtaClick }: EmptyStateProps) {
  return (
    <div
      className="flex flex-col items-center justify-center py-12 px-4 text-center"
      role="region"
      aria-label="Empty state"
    >
      <div className="text-gray-400 mb-4" aria-hidden="true">
        {icon}
      </div>
      <p className="text-gray-500 text-base mb-6 max-w-sm">{message}</p>
      {ctaText && onCtaClick && (
        <button
          onClick={onCtaClick}
          className="px-5 py-2.5 bg-blue-600 text-white font-medium text-sm rounded-xl hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
          aria-label={ctaText}
        >
          {ctaText}
        </button>
      )}
    </div>
  );
}
