'use client';

import { ReactNode } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();

  // Check if user is authenticated (in a real app, this would check for a valid token)
  const isAuthenticated = typeof window !== 'undefined' && !!localStorage.getItem('access_token');

  // Define navigation items
  const navItems = [
    { name: 'Home', href: '/', protected: false },
    { name: 'Dashboard', href: '/dashboard', protected: true },
    { name: 'Tasks', href: '/tasks', protected: true },
    { name: 'New Task', href: '/tasks/new', protected: true },
  ];

  // Filter nav items based on auth status
  const filteredNavItems = navItems.filter(item => !item.protected || isAuthenticated);

  return (
    <div className="min-h-screen flex flex-col">
      {/* Navigation */}
      <nav className="bg-indigo-600 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <Link href="/" className="flex-shrink-0 flex items-center">
                <div className="bg-white rounded-lg p-1.5 mr-2">
                  <svg className="h-5 w-5 text-indigo-600" width="20" height="20" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                </div>
                <span className="text-lg font-semibold">TaskEase</span>
              </Link>
              <div className="hidden md:ml-6 md:flex md:space-x-8">
                {filteredNavItems.map((item) => (
                  <Link
                    key={item.name}
                    href={item.href}
                    className={`${
                      pathname === item.href
                        ? 'border-b-2 border-white'
                        : 'hover:border-b-2 hover:border-indigo-300'
                    } inline-flex items-center px-1 pt-1 text-sm font-medium transition duration-200`}
                  >
                    {item.name}
                  </Link>
                ))}
              </div>
            </div>
            <div className="flex items-center">
              {isAuthenticated ? (
                <div className="flex items-center space-x-4">
                  <button className="bg-indigo-700 p-1 rounded-full text-indigo-200 hover:text-white focus:outline-none">
                    <span className="sr-only">View notifications</span>
                    <svg className="h-6 w-6" width="24" height="24" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                    </svg>
                  </button>
                  <div className="ml-3 relative">
                    <div>
                      <button className="flex text-sm rounded-full focus:outline-none">
                        <div className="h-8 w-8 rounded-full bg-indigo-400 flex items-center justify-center">
                          <span className="font-medium text-white">JD</span>
                        </div>
                      </button>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      localStorage.removeItem('access_token');
                      window.location.reload();
                    }}
                    className="ml-4 px-4 py-2 text-sm font-medium rounded-md text-white bg-indigo-700 hover:bg-indigo-800 transition duration-200"
                  >
                    Sign Out
                  </button>
                </div>
              ) : (
                <div className="flex space-x-4">
                  <Link
                    href="/signin"
                    className="px-4 py-2 text-sm font-medium rounded-md text-white bg-indigo-700 hover:bg-indigo-800 transition duration-200"
                  >
                    Sign In
                  </Link>
                  <Link
                    href="/signup"
                    className="px-4 py-2 text-sm font-medium rounded-md text-indigo-600 bg-white hover:bg-indigo-50 transition duration-200"
                  >
                    Sign Up
                  </Link>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Mobile menu */}
        <div className="md:hidden">
          <div className="pt-2 pb-3 space-y-1">
            {filteredNavItems.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className={`${
                  pathname === item.href
                    ? 'bg-indigo-700 text-white'
                    : 'text-indigo-200 hover:bg-indigo-700 hover:text-white'
                } block pl-3 pr-4 py-2 text-base font-medium rounded-md transition duration-200`}
              >
                {item.name}
              </Link>
            ))}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="flex-grow">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <div className="md:flex md:items-center md:justify-between">
            <div className="text-center md:text-left">
              <p className="text-sm text-gray-500">&copy; {new Date().getFullYear()} TaskEase. All rights reserved.</p>
            </div>
          </div>
        </div>
    </div>
  );
}