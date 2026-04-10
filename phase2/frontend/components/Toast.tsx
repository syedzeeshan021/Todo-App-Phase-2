/**
 * Toast Notification Component
 * [Task]: T020 [From]: specs/001-spec-refinement/tasks.md §Phase 4
 */

'use client';

import { useState, useEffect, useCallback } from 'react';

export type ToastType = 'success' | 'error' | 'warning' | 'info';

export interface ToastMessage {
  id: string;
  type: ToastType;
  message: string;
  action?: {
    label: string;
    onClick: () => void;
  };
  duration?: number;
}

interface ToastProps {
  toast: ToastMessage;
  onDismiss: (id: string) => void;
}

function Toast({ toast, onDismiss }: ToastProps) {
  useEffect(() => {
    const timer = setTimeout(() => {
      onDismiss(toast.id);
    }, toast.duration || 5000);

    return () => clearTimeout(timer);
  }, [toast.id, toast.duration, onDismiss]);

  const bgColor = {
    success: 'bg-green-500',
    error: 'bg-red-500',
    warning: 'bg-yellow-500',
    info: 'bg-blue-500',
  }[toast.type];

  const label = {
    success: 'Success',
    error: 'Error',
    warning: 'Warning',
    info: 'Info',
  }[toast.type];

  return (
    <div
      className={`${bgColor} text-white px-4 py-3 rounded-xl shadow-lg mb-2 flex items-center justify-between min-w-[280px] max-w-md animate-slide-in-right`}
      role="alert"
    >
      <div className="flex items-center gap-3">
        <span className="font-bold text-sm">{label}</span>
        <span className="text-sm">{toast.message}</span>
      </div>

      <div className="flex items-center gap-2">
        {toast.action && (
          <button
            onClick={() => {
              toast.action?.onClick();
              onDismiss(toast.id);
            }}
            className="text-white hover:text-gray-200 font-semibold text-xs underline"
          >
            {toast.action.label}
          </button>
        )}
        <button
          onClick={() => onDismiss(toast.id)}
          className="text-white hover:text-gray-200 text-lg font-bold ml-2"
          aria-label="Dismiss notification"
        >
          ×
        </button>
      </div>
    </div>
  );
}

export default function ToastContainer() {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  useEffect(() => {
    const handleToastEvent = (event: CustomEvent<ToastMessage>) => {
      setToasts((prev) => [...prev, event.detail]);
    };

    window.addEventListener('toast' as any, handleToastEvent as any);

    return () => {
      window.removeEventListener('toast' as any, handleToastEvent as any);
    };
  }, []);

  const dismissToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((toast) => toast.id !== id));
  }, []);

  return (
    <div
      className="fixed top-4 right-4 z-50 flex flex-col items-end"
      aria-live="polite"
      aria-atomic="true"
    >
      {toasts.map((toast) => (
        <Toast key={toast.id} toast={toast} onDismiss={dismissToast} />
      ))}
    </div>
  );
}

export function showToast(toast: Omit<ToastMessage, 'id'>) {
  const id = Math.random().toString(36).substr(2, 9);

  const event = new CustomEvent('toast', {
    detail: {
      ...toast,
      id,
    },
  });

  window.dispatchEvent(event);
}

export const toast = {
  success: (message: string, duration?: number) => {
    showToast({ type: 'success', message, duration });
  },

  error: (message: string, action?: ToastMessage['action'], duration?: number) => {
    showToast({ type: 'error', message, action, duration });
  },

  warning: (message: string, duration?: number) => {
    showToast({ type: 'warning', message, duration });
  },

  info: (message: string, duration?: number) => {
    showToast({ type: 'info', message, duration });
  },

  conflict: (onRefresh: () => void, onDiscard: () => void) => {
    showToast({
      type: 'error',
      message: 'Task was updated elsewhere. Your changes were not saved.',
      action: {
        label: 'Refresh',
        onClick: onRefresh,
      },
      duration: 10000,
    });

    setTimeout(() => {
      showToast({
        type: 'warning',
        message: 'Discard your changes?',
        action: {
          label: 'Discard',
          onClick: onDiscard,
        },
        duration: 5000,
      });
    }, 2000);
  },
};
