'use client';

import { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';

interface Message {
  id: string;
  sender_type: 'user' | 'ai';
  content: string;
  created_at: string;
}

interface MessageListProps {
  messages: Message[];
  isLoading: boolean;
}

/**
 * MessageList Component - Simplified without icons
 */
export function MessageList({ messages, isLoading }: MessageListProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Empty state - simplified without icons
  if (messages.length === 0 && !isLoading) {
    return (
      <div className="h-full flex items-center justify-center p-8">
        <div className="text-center max-w-md">
          <h2 className="text-2xl font-bold text-gray-900 mb-3">
            Welcome to AI Task Assistant
          </h2>
          <p className="text-gray-600 mb-8">
            I can help you manage your tasks using natural language. Try saying:
          </p>
          <div className="space-y-3 text-left">
            {[
              '"Create a task to buy groceries tomorrow"',
              '"What are my pending tasks?"',
              '"Mark the groceries task as complete"',
            ].map((text, index) => (
              <div
                key={index}
                className="bg-white/80 backdrop-blur-sm rounded-xl p-4 text-sm text-gray-700 border border-gray-100 shadow-sm hover:shadow-md hover:border-indigo-100 transition-all duration-200 cursor-default"
              >
                <span className="text-indigo-600 font-medium">💬 </span>
                {text}
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto p-4 space-y-4">
      {messages.map((message, index) => (
        <div
          key={message.id}
          className={`flex ${message.sender_type === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in-up`}
          style={{ animationDelay: `${index * 50}ms` }}
        >
          <div
            className={`max-w-[85%] rounded-2xl px-5 py-3.5 shadow-sm
              ${
                message.sender_type === 'user'
                  ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-indigo-500/20'
                  : 'bg-white text-gray-900 border border-gray-100'
              }`}
          >
            {/* Sender Label */}
            <div
              className={`text-xs mb-1.5 font-medium ${
                message.sender_type === 'user'
                  ? 'text-indigo-100'
                  : 'text-gray-500'
              }`}
            >
              {message.sender_type === 'user' ? 'You' : 'AI Assistant'}
            </div>

            {/* Message Content */}
            <div className={`text-sm leading-relaxed ${message.sender_type === 'user' ? '' : 'prose prose-sm prose-indigo'}`}>
              {mounted && message.sender_type === 'ai' ? (
                <ReactMarkdown>{message.content}</ReactMarkdown>
              ) : (
                message.content
              )}
            </div>

            {/* Timestamp */}
            <div
              className={`text-xs mt-2 ${
                message.sender_type === 'user'
                  ? 'text-indigo-200'
                  : 'text-gray-400'
              }`}
            >
              {new Date(message.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </div>
          </div>
        </div>
      ))}

      {/* Loading Indicator */}
      {isLoading && (
        <div className="flex justify-start animate-fade-in-up">
          <div className="max-w-[85%] rounded-2xl px-5 py-4 bg-white border border-gray-100 shadow-sm">
            <div className="text-xs text-gray-500 mb-3 font-medium">AI Assistant is typing...</div>
            <div className="flex space-x-2">
              <div className="w-2.5 h-2.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
              <div className="w-2.5 h-2.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
              <div className="w-2.5 h-2.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
