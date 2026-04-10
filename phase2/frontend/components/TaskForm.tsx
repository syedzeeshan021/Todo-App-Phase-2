'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { categoriesAPI } from '../lib/api';
import { toast } from './Toast';

// ============================================================================
// INTERFACES
// ============================================================================

export interface TaskFormData {
  title: string;
  description?: string;
  priority: 'none' | 'low' | 'medium' | 'high';
  dueDate?: string; // ISO 8601
  categoryIds: string[];
}

interface ValidationErrors {
  [field: string]: string;
}

interface TaskFormProps {
  onSubmit: (data: TaskFormData) => Promise<void>;
  initialData?: TaskFormData;
  mode?: 'create' | 'edit';
  onCancel?: () => void;
}

// ============================================================================
// VALIDATION HELPERS
// ============================================================================

const MAX_TITLE_LENGTH = 255;
const MAX_DESCRIPTION_LENGTH = 1000;

function validateField(name: string, value: any): string | null {
  switch (name) {
    case 'title': {
      const trimmed = typeof value === 'string' ? value.trim() : '';
      if (!trimmed) return 'Title is required.';
      if (trimmed.length < 1) return 'Title must be at least 1 character.';
      if (trimmed.length > MAX_TITLE_LENGTH) return `Title must be ${MAX_TITLE_LENGTH} characters or fewer.`;
      return null;
    }
    case 'description': {
      const trimmed = typeof value === 'string' ? value : '';
      if (trimmed.length > MAX_DESCRIPTION_LENGTH) return `Description must be ${MAX_DESCRIPTION_LENGTH} characters or fewer.`;
      return null;
    }
    case 'priority': {
      const valid = ['none', 'low', 'medium', 'high'];
      if (!valid.includes(value)) return 'Invalid priority value.';
      return null;
    }
    case 'dueDate': {
      if (value && isNaN(Date.parse(value))) return 'Invalid date format.';
      return null;
    }
    default:
      return null;
  }
}

function validateForm(data: TaskFormData): ValidationErrors {
  const errors: ValidationErrors = {};

  const titleError = validateField('title', data.title);
  if (titleError) errors.title = titleError;

  const descError = validateField('description', data.description);
  if (descError) errors.description = descError;

  const priorityError = validateField('priority', data.priority);
  if (priorityError) errors.priority = priorityError;

  const dateError = validateField('dueDate', data.dueDate);
  if (dateError) errors.dueDate = dateError;

  return errors;
}

// ============================================================================
// CATEGORY MULTI-SELECT COMPONENT
// ============================================================================

interface CategoryMultiSelectProps {
  selectedIds: string[];
  onChange: (ids: string[]) => void;
  categories: Array<{ id: string; name: string }>;
  onCreateCategory: (name: string) => Promise<{ id: string; name: string } | null>;
  disabled: boolean;
}

function CategoryMultiSelect({ selectedIds, onChange, categories, onCreateCategory, disabled }: CategoryMultiSelectProps) {
  const [newCategoryName, setNewCategoryName] = useState('');
  const [isCreating, setIsCreating] = useState(false);

  const handleToggle = (categoryId: string) => {
    if (selectedIds.includes(categoryId)) {
      onChange(selectedIds.filter((id) => id !== categoryId));
    } else {
      onChange([...selectedIds, categoryId]);
    }
  };

  const handleCreate = async () => {
    const trimmed = newCategoryName.trim();
    if (!trimmed) return;

    setIsCreating(true);
    try {
      const created = await onCreateCategory(trimmed);
      if (created) {
        onChange([...selectedIds, created.id]);
        setNewCategoryName('');
      }
    } finally {
      setIsCreating(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleCreate();
    }
  };

  return (
    <div className="space-y-3">
      <label className="block text-sm font-medium text-gray-700" id="categories-label">
        Categories
      </label>

      {categories.length === 0 ? (
        <div className="text-sm text-gray-500 italic py-2" role="status" aria-label="No categories available">
          No categories yet. Create one below.
        </div>
      ) : (
        <fieldset className="space-y-2" aria-labelledby="categories-label">
          {categories.map((category) => (
            <label
              key={category.id}
              className="flex items-center gap-2 cursor-pointer py-1"
            >
              <input
                type="checkbox"
                checked={selectedIds.includes(category.id)}
                onChange={() => handleToggle(category.id)}
                disabled={disabled}
                className="h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                aria-label={`Category: ${category.name}`}
              />
              <span className="text-sm text-gray-700">{category.name}</span>
            </label>
          ))}
        </fieldset>
      )}

      <div className="flex gap-2 pt-2">
        <input
          type="text"
          value={newCategoryName}
          onChange={(e) => setNewCategoryName(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="New category name"
          disabled={disabled || isCreating}
          className="flex-1 px-3 py-2 text-sm border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50"
          aria-label="Create new category"
          maxLength={100}
        />
        <button
          type="button"
          onClick={handleCreate}
          disabled={disabled || isCreating || !newCategoryName.trim()}
          className="px-3 py-2 text-sm bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
          aria-label="Add new category"
        >
          {isCreating ? (
            <span className="flex items-center gap-1">
              <SpinnerIcon className="w-3 h-3" />
              Adding...
            </span>
          ) : (
            'Add'
          )}
        </button>
      </div>
    </div>
  );
}

// ============================================================================
// SPINNER ICON
// ============================================================================

function SpinnerIcon({ className = 'w-5 h-5' }: { className?: string }) {
  return (
    <svg
      className={`animate-spin ${className}`}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      aria-hidden="true"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
  );
}

// ============================================================================
// MAIN TASK FORM COMPONENT
// ============================================================================

export default function TaskForm({
  onSubmit,
  initialData,
  mode = 'create',
  onCancel,
}: TaskFormProps) {
  // Form field state
  const [title, setTitle] = useState(initialData?.title ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
  const [priority, setPriority] = useState<TaskFormData['priority']>(initialData?.priority ?? 'none');
  const [dueDate, setDueDate] = useState(initialData?.dueDate ?? '');
  const [categoryIds, setCategoryIds] = useState<string[]>(initialData?.categoryIds ?? []);

  // Validation & submit state
  const [errors, setErrors] = useState<ValidationErrors>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [hasAttemptedSubmit, setHasAttemptedSubmit] = useState(false);

  // Category state
  const [categories, setCategories] = useState<Array<{ id: string; name: string }>>([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);

  // For optimistic rollback
  const previousDataRef = useRef<TaskFormData | null>(null);

  // Get current userId from localStorage (same pattern as CreateTaskForm)
  const userId = typeof window !== 'undefined'
    ? (localStorage.getItem('user_id') ?? 'placeholder-user-id')
    : 'placeholder-user-id';

  // Fetch categories on mount
  useEffect(() => {
    let cancelled = false;

    const fetchCategories = async () => {
      try {
        const result = await categoriesAPI.getCategories(userId);
        if (!cancelled) {
          setCategories(result ?? []);
        }
      } catch {
        if (!cancelled) {
          setCategories([]);
        }
      } finally {
        if (!cancelled) {
          setCategoriesLoading(false);
        }
      }
    };

    fetchCategories();
    return () => {
      cancelled = true;
    };
  }, [userId]);

  // Build current form data object
  const getCurrentData = useCallback((): TaskFormData => {
    return {
      title: title.trim(),
      description: description.trim() || undefined,
      priority,
      dueDate: dueDate || undefined,
      categoryIds,
    };
  }, [title, description, priority, dueDate, categoryIds]);

  // Handle blur validation after first submit attempt
  const handleBlur = useCallback(
    (fieldName: string) => {
      if (!hasAttemptedSubmit) return;

      const data = getCurrentData();
      const value = (data as any)[fieldName];
      const error = validateField(fieldName, value);

      setErrors((prev) => {
        const next = { ...prev };
        if (error) {
          next[fieldName] = error;
        } else {
          delete next[fieldName];
        }
        return next;
      });
    },
    [hasAttemptedSubmit, getCurrentData]
  );

  // Handle form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const data = getCurrentData();

    // Full validation
    const validationErrors = validateForm(data);
    setErrors(validationErrors);
    setHasAttemptedSubmit(true);

    // Block if any errors
    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    // Save previous data for rollback
    previousDataRef.current = data;

    setIsSubmitting(true);

    try {
      // Optimistic: notify parent immediately
      await onSubmit(data);
    } catch (err: any) {
      // Rollback to previous data
      if (previousDataRef.current) {
        const prev = previousDataRef.current;
        setTitle(prev.title);
        setDescription(prev.description ?? '');
        setPriority(prev.priority);
        setDueDate(prev.dueDate ?? '');
        setCategoryIds(prev.categoryIds);
      }

      // Map server errors to fields
      if (err?.detail?.errors) {
        const serverErrors: ValidationErrors = {};
        for (const fieldError of err.detail.errors) {
          const field = fieldError.field ?? fieldError.loc?.[0];
          if (field) {
            serverErrors[field] = fieldError.message ?? fieldError.msg ?? 'Invalid value';
          }
        }
        setErrors((prev) => ({ ...prev, ...serverErrors }));
      }

      // Show toast for the error
      toast.error(err?.message ?? err?.detail ?? 'An unexpected error occurred. Please try again.');

      throw err; // Re-throw so caller can handle if needed
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handle creating a new category inline
  const handleCreateCategory = async (name: string) => {
    try {
      const created = await categoriesAPI.createCategory(userId, name);
      setCategories((prev) => [...prev, created]);
      return { id: created.id, name: created.name };
    } catch {
      return null;
    }
  };

  return (
    <div className="max-w-2xl mx-auto mt-8 p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">
        {mode === 'edit' ? 'Edit Task' : 'Create New Task'}
      </h2>

      <form onSubmit={handleSubmit} noValidate>
        {/* Title Input [Task T036] */}
        <div className="mb-4">
          <label htmlFor="task-title" className="block text-gray-700 font-medium mb-2">
            Title <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="task-title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            onBlur={() => handleBlur('title')}
            className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 ${
              errors.title
                ? 'border-red-500 focus:ring-red-500'
                : 'border-gray-300 focus:ring-indigo-500'
            }`}
            placeholder="Enter task title"
            maxLength={MAX_TITLE_LENGTH}
            required
            aria-required="true"
            aria-invalid={!!errors.title}
            aria-describedby={errors.title ? 'title-error' : undefined}
            disabled={isSubmitting}
          />
          <div className="flex justify-between mt-1">
            {errors.title ? (
              <p id="title-error" className="text-sm text-red-600" role="alert">
                {errors.title}
              </p>
            ) : (
              <span />
            )}
            <span className="text-sm text-gray-500">
              {title.length}/{MAX_TITLE_LENGTH}
            </span>
          </div>
        </div>

        {/* Description Textarea [Task T036] */}
        <div className="mb-4">
          <label htmlFor="task-description" className="block text-gray-700 font-medium mb-2">
            Description
          </label>
          <textarea
            id="task-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            onBlur={() => handleBlur('description')}
            className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 ${
              errors.description
                ? 'border-red-500 focus:ring-red-500'
                : 'border-gray-300 focus:ring-indigo-500'
            }`}
            placeholder="Enter task description (optional)"
            rows={4}
            maxLength={MAX_DESCRIPTION_LENGTH}
            aria-invalid={!!errors.description}
            aria-describedby={errors.description ? 'description-error' : undefined}
            disabled={isSubmitting}
          />
          <div className="flex justify-between mt-1">
            {errors.description ? (
              <p id="description-error" className="text-sm text-red-600" role="alert">
                {errors.description}
              </p>
            ) : (
              <span />
            )}
            <span className="text-sm text-gray-500">
              {description.length}/{MAX_DESCRIPTION_LENGTH}
            </span>
          </div>
        </div>

        {/* Priority Select [Task T036] */}
        <div className="mb-4">
          <label htmlFor="task-priority" className="block text-gray-700 font-medium mb-2">
            Priority
          </label>
          <select
            id="task-priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value as TaskFormData['priority'])}
            onBlur={() => handleBlur('priority')}
            className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 ${
              errors.priority
                ? 'border-red-500 focus:ring-red-500'
                : 'border-gray-300 focus:ring-indigo-500'
            }`}
            aria-invalid={!!errors.priority}
            aria-describedby={errors.priority ? 'priority-error' : undefined}
            disabled={isSubmitting}
          >
            <option value="none">None</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
          {errors.priority && (
            <p id="priority-error" className="text-sm text-red-600 mt-1" role="alert">
              {errors.priority}
            </p>
          )}
        </div>

        {/* Due Date Picker [Task T037] */}
        <div className="mb-4">
          <label htmlFor="task-due-date" className="block text-gray-700 font-medium mb-2">
            Due Date
          </label>
          <input
            type="datetime-local"
            id="task-due-date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
            onBlur={() => handleBlur('dueDate')}
            className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 ${
              errors.dueDate
                ? 'border-red-500 focus:ring-red-500'
                : 'border-gray-300 focus:ring-indigo-500'
            }`}
            aria-invalid={!!errors.dueDate}
            aria-describedby={errors.dueDate ? 'dueDate-error' : undefined}
            disabled={isSubmitting}
          />
          {errors.dueDate && (
            <p id="dueDate-error" className="text-sm text-red-600 mt-1" role="alert">
              {errors.dueDate}
            </p>
          )}
        </div>

        {/* Category Multi-Select [Task T060] */}
        <div className="mb-6">
          {categoriesLoading ? (
            <div className="flex items-center gap-2 text-sm text-gray-500 py-2">
              <SpinnerIcon className="w-4 h-4" />
              Loading categories...
            </div>
          ) : (
            <CategoryMultiSelect
              selectedIds={categoryIds}
              onChange={setCategoryIds}
              categories={categories}
              onCreateCategory={handleCreateCategory}
              disabled={isSubmitting}
            />
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-between pt-4 border-t border-gray-200">
          <button
            type="submit"
            disabled={isSubmitting}
            className="px-6 py-2.5 bg-indigo-600 text-white font-medium rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 min-w-[140px] justify-center"
            aria-label={mode === 'edit' ? 'Save task changes' : 'Create new task'}
          >
            {isSubmitting ? (
              <>
                <SpinnerIcon className="w-4 h-4" />
                Saving...
              </>
            ) : mode === 'edit' ? (
              'Save Changes'
            ) : (
              'Create Task'
            )}
          </button>

          {onCancel && (
            <button
              type="button"
              onClick={onCancel}
              disabled={isSubmitting}
              className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
              aria-label="Cancel and go back"
            >
              Cancel
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
