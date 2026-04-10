// Client-side form validation helpers
// [Tasks]: T038

export type ValidationError = { field: string; message: string };

/**
 * Validate task title
 * Rules: required, 1-255 chars, no leading/trailing whitespace only
 */
export const validateTaskTitle = (title: string): string | null => {
  if (!title || title.trim().length === 0) {
    return 'Title is required';
  }
  if (title.trim().length < 1) {
    return 'Title must be at least 1 character';
  }
  if (title.length > 255) {
    return 'Title must be less than 255 characters';
  }
  return null;
};

/**
 * Validate task description (optional)
 * Rules: max 1000 chars if provided
 */
export const validateTaskDescription = (desc: string | undefined): string | null => {
  if (!desc || desc.trim().length === 0) {
    return null; // Optional field
  }
  if (desc.length > 1000) {
    return 'Description must be less than 1000 characters';
  }
  return null;
};

/**
 * Validate email format
 */
export const validateEmail = (email: string): string | null => {
  if (!email || email.trim().length === 0) {
    return 'Email is required';
  }
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    return 'Please enter a valid email address';
  }
  return null;
};

/**
 * Validate password strength
 * Rules: min 8 chars, at least 1 uppercase, at least 1 number
 */
export const validatePassword = (password: string): string | null => {
  if (!password || password.length === 0) {
    return 'Password is required';
  }
  if (password.length < 8) {
    return 'Password must be at least 8 characters';
  }
  if (!/[A-Z]/.test(password)) {
    return 'Password must contain at least one uppercase letter';
  }
  if (!/[0-9]/.test(password)) {
    return 'Password must contain at least one number';
  }
  return null;
};

/**
 * Validate category name
 * Rules: 1-100 chars, non-whitespace
 */
export const validateCategoryName = (name: string): string | null => {
  if (!name || name.trim().length === 0) {
    return 'Category name is required';
  }
  if (name.trim().length < 1) {
    return 'Category name must be at least 1 character';
  }
  if (name.length > 100) {
    return 'Category name must be less than 100 characters';
  }
  return null;
};

/**
 * Run validation on all fields and return array of errors
 * Used after first submit attempt or on blur
 */
export const validateForm = (
  fields: Record<string, string | undefined>,
  validators: Record<string, (value: string | undefined) => string | null>
): ValidationError[] => {
  const errors: ValidationError[] = [];

  for (const [field, validator] of Object.entries(validators)) {
    const value = fields[field];
    const message = validator(value);
    if (message) {
      errors.push({ field, message });
    }
  }

  return errors;
};

/**
 * Map server-side validation errors to client format
 * Expected server format: { errors: [{ field: string, message: string }] }
 */
export const mapServerErrors = (
  serverErrors: { field: string; message: string }[]
): ValidationError[] => {
  return serverErrors.map((err) => ({
    field: err.field,
    message: err.message,
  }));
};
