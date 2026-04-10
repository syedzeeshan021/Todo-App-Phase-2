/**
 * Chat Page - AI-powered task assistant
 * [Tasks]: T020 [From]: specs/001-spec-refinement/tasks.md §Phase 4
 */

'use client';

import { useState } from 'react';
import { useSession } from '@/lib/better-auth-client';
import { ChatWindow } from '@/components/Chat/ChatWindow';
import { ConversationHistory } from '@/components/Chat/ConversationHistory';

export default function ChatPage() {
  const { data: session } = useSession();
  const [selectedConversation, setSelectedConversation] = useState<string | null>(null);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  const handleNewConversation = () => {
    setSelectedConversation(null);
  };

  const handleSelectConversation = (conversationId: string) => {
    setSelectedConversation(conversationId);
    if (window.innerWidth < 768) {
      setIsSidebarOpen(false);
    }
  };

  return (
    <div className="flex h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50">
      {/* Conversation History Sidebar */}
      <div
        className={`${
          isSidebarOpen ? 'w-72' : 'w-0'
        } transition-all duration-300 overflow-hidden bg-white border-r border-gray-100`}
      >
        <ConversationHistory
          userId={session?.user?.id || null}
          onSelectConversation={handleSelectConversation}
          onNewConversation={handleNewConversation}
          selectedConversation={selectedConversation}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="bg-white/80 backdrop-blur-xl border-b border-gray-100 px-4 py-3 flex items-center justify-between sticky top-0 z-40">
          <button
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
            className="p-2 rounded-lg hover:bg-gray-100 transition-all duration-200"
            aria-label={isSidebarOpen ? 'Close sidebar' : 'Open sidebar'}
          >
            <svg className="w-5 h-5 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              {isSidebarOpen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              )}
            </svg>
          </button>

          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center shadow-md">
              <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
            </div>
            <div>
              <h1 className="text-base font-bold text-gray-900">AI Task Assistant</h1>
              <p className="text-xs text-gray-500">Manage tasks with natural language</p>
            </div>
          </div>

          <div className="w-9" />
        </header>

        {/* Chat Window */}
        <main className="flex-1 overflow-hidden">
          <ChatWindow
            userId={session?.user?.id || null}
            conversationId={selectedConversation}
            onConversationComplete={(conversationId) => {
              setSelectedConversation(conversationId);
            }}
          />
        </main>
      </div>
    </div>
  );
}
