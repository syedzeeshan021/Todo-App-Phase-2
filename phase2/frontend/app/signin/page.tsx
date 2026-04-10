/**
 * Sign In Page
 * [Task]: T025, T063, T065, T066
 * [From]: specs/001-spec-refinement/tasks.md §Phase 11
 */

'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { authAPI } from '../../lib/api';
import { ErrorBanner } from '../../components/ui/ErrorBanner';
import Link from 'next/link';

export default function SigninPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [showError, setShowError] = useState(false);
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [rateLimitCountdown, setRateLimitCountdown] = useState(0);
  const router = useRouter();

  // Rate limit countdown timer
  useEffect(() => {
    if (rateLimitCountdown <= 0) return;
    const timer = setTimeout(() => setRateLimitCountdown(prev => prev - 1), 1000);
    return () => clearTimeout(timer);
  }, [rateLimitCountdown]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const credentials = { email, password };
      const result = await authAPI.signin(credentials);

      localStorage.setItem('access_token', result.access_token);
      localStorage.setItem('user_id', result.user_id);

      router.push('/dashboard');
    } catch (err: unknown) {
      const errorObj = err as { message?: string; retryAfter?: number };
      if (errorObj.retryAfter) {
        // Rate limit error (T065)
        const minutes = Math.ceil(errorObj.retryAfter / 60);
        setError(`Too many attempts. Please try again in ${minutes} minutes.`);
        setRateLimitCountdown(errorObj.retryAfter);
      } else if (errorObj.message?.includes('connect') || errorObj.message?.includes('network')) {
        // Network error (T066)
        setError('Unable to connect. Please check your connection and try again.');
      } else {
        setError(errorObj.message || 'Invalid email or password');
      }
      setShowError(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 flex items-center justify-center py-12 px-4">
      <div className="max-w-md w-full">
        {/* Header */}
        <div className="text-center mb-8">
          <Link href="/" className="inline-block mb-4">
            <span className="text-3xl font-bold gradient-text">TaskEase</span>
          </Link>
          <h1 className="text-2xl font-bold text-gray-900">Welcome back</h1>
          <p className="text-gray-600 mt-1">Sign in to access your tasks</p>
        </div>

        {/* Sign In Form */}
        <form className="glass-card p-8 space-y-6" onSubmit={handleSubmit}>
          {showError && error && (
            <ErrorBanner
              message={error}
              dismissible={rateLimitCountdown <= 0}
              autoDismissMs={rateLimitCountdown > 0 ? 0 : 10000}
              onClose={() => setShowError(false)}
            />
          )}

          <div className="space-y-4">
            <div>
              <label htmlFor="email" className="block text-sm font-semibold text-gray-700 mb-2">
                Email address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                className="input-premium"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-semibold text-gray-700 mb-2">
                Password
              </label>
              <div className="relative">
                <input
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  required
                  className="input-premium pr-20"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-sm text-gray-500 hover:text-gray-700 transition-colors"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full btn-primary py-3 text-base disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>

        {/* Sign Up Link */}
        <div className="text-center mt-6">
          <p className="text-sm text-gray-600">
            Don&apos;t have an account?{' '}
            <Link href="/signup" className="link-primary">
              Create one now
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
