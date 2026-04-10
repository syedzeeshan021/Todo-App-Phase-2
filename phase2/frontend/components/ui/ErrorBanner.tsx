/**
 * ErrorBanner Component
 * Dismissible error banner with auto-dismiss timeout.
 * Used for: auth errors, rate limit errors, network errors.
 * [Task]: T062 [From]: specs/001-spec-refinement/tasks.md §Phase 5
 * [Task]: T074 [From]: specs/002-accessibility/tasks.md §WCAG 2.1 Compliance
 */

'use client';

import { useState, useEffect, useCallback } from 'react';

export interface ErrorBannerProps {
  /** Error message to display */
  message: string;
  /** Whether the banner can be dismissed manually (default: true) */
  dismissible?: boolean;
  /** Auto-dismiss timeout in milliseconds (default: 10000) */
  autoDismissMs?: number;
  /** Callback when banner is closed */
  onClose?: () => void;
}

/**
 * ErrorBanner component for displaying error messages to the user.
 * Features:
 * - Dismissible via close button (X)
 * - Auto-dismisses after configurable timeout
 * - ARIA role="alert" and aria-live="assertive" for WCAG 2.1 compliance
 * - Red/warning color scheme for visual consistency
 */
export default function ErrorBanner({
  message,
  dismissible = true,
  autoDismissMs = 10000,
  onClose,
}: ErrorBannerProps) {
  const [isVisible, setIsVisible] = useState(true);

  const handleClose = useCallback(() => {
    setIsVisible(false);
    onClose?.();
  }, [onClose]);

  useEffect(() => {
    if (!autoDismissMs || autoDismissMs <= 0) return;

    const timer = setTimeout(() => {
      handleClose();
    }, autoDismissMs);

    return () => clearTimeout(timer);
  }, [autoDismissMs, handleClose]);

  if (!isVisible) return null;

  return (
    <div
      className="bg-red-50 border border-red-200 rounded-xl px-4 py-3 flex items-start justify-between gap-3"
      role="alert"
      aria-live="assertive"
    >
      <div className="flex items-start gap-3">
        <span className="text-red-600 text-lg flex-shrink-0" aria-hidden="true">
          ⚠️
        </span>
        <p className="text-red-800 text-sm">{message}</p>
      </div>

      {dismissible && (
        <button
          onClick={handleClose}
          className="text-red-600 hover:text-red-800 text-lg font-bold flex-shrink-0 focus:outline-none focus:ring-2 focus:ring-red-500 rounded"
          aria-label="Dismiss error message"
        >
          ×
        </button>
      )}
    </div>
  );
}
