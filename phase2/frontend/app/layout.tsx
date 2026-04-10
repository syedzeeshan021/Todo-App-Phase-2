import { ReactNode } from 'react';
import './globals.css';
import { Inter } from 'next/font/google';
import ToastContainer from '../components/Toast';

const inter = Inter({ subsets: ['latin'] });

export const metadata = {
  title: 'TaskEase - Todo Management App',
  description: 'A modern todo application for managing tasks',
};

export default function RootLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        {/* Toast notifications container (T020) */}
        <ToastContainer />
        {children}
      </body>
    </html>
  );
}