/**
 * Navbar Component - Main navigation bar
 * [Task]: T080 [From]: specs/001-spec-refinement/tasks.md §Phase 8
 */

'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

interface NavbarProps {
  showUserMenu?: boolean;
}

export default function Navbar({ showUserMenu = true }: NavbarProps) {
  const pathname = usePathname();

  const navLinks = [
    { href: '/dashboard', label: 'Dashboard', exact: true },
    { href: '/tasks', label: 'Tasks' },
    { href: '/chat', label: 'AI Chat' },
  ];

  const isActive = (link: typeof navLinks[0]) => {
    if (link.exact) {
      return pathname === link.href;
    }
    return pathname?.startsWith(link.href);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_id');
    window.location.href = '/signin';
  };

  return (
    <nav className="bg-white/80 backdrop-blur-xl border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/dashboard" className="flex items-center space-x-2">
            <span className="text-xl font-bold gradient-text">TaskEase</span>
          </Link>

          {/* Navigation Links */}
          <div className="hidden md:flex items-center space-x-1">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                  isActive(link)
                    ? 'bg-indigo-50 text-indigo-600'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                {link.label}
              </Link>
            ))}
          </div>

          {/* User Menu */}
          {showUserMenu && (
            <div className="flex items-center space-x-2">
              <button
                onClick={handleLogout}
                className="px-4 py-2 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-50 rounded-lg transition-all duration-200"
              >
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
