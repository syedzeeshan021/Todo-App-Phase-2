'use client';

import { useState, useRef, useEffect } from 'react';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { toast } from '../Toast';

interface Message {
  id: string;
  sender_type: 'user' | 'ai';
  content: string;
  created_at: string;
}

interface ChatWindowProps {
  userId: string | null;
  conversationId: string | null;
  onConversationComplete: (conversationId: string) => void;
}

/**
 * ChatWindow Component
 * 
 * Main chat interface with message list and input.
 * Handles sending messages and receiving AI responses.
 * 
 * [Task]: T021
 */
export function ChatWindow({ userId, conversationId, onConversationComplete }: ChatWindowProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(conversationId);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load conversation messages when conversationId changes
  useEffect(() => {
    if (conversationId) {
      loadConversation(conversationId);
      setCurrentConversationId(conversationId);
    } else {
      setMessages([]);
      setCurrentConversationId(null);
    }
  }, [conversationId]);

  // Load conversation messages from API
  const loadConversation = async (convId: string) => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(`/api/conversations/${convId}/messages`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages);
      }
    } catch (error) {
      console.error('Failed to load conversation:', error);
    }
  };

  // Send message to AI assistant
  const sendMessage = async (content: string) => {
    if (!userId) {
      toast.error('Please sign in to chat');
      return;
    }

    if (!content.trim()) {
      return;
    }

    setIsLoading(true);

    // Add user message to list
    const userMessage: Message = {
      id: Date.now().toString(),
      sender_type: 'user',
      content: content,
      created_at: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);

    try {
      const token = localStorage.getItem('access_token');
      
      // Send message to chat API
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          message: content,
          conversation_id: currentConversationId
        })
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();

      // Add AI response to messages
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        sender_type: 'ai',
        content: data.response,
        created_at: new Date().toISOString()
      };

      setMessages(prev => [...prev, aiMessage]);

      // If this is a new conversation, update the conversation ID
      if (!currentConversationId && data.conversation_id) {
        setCurrentConversationId(data.conversation_id);
        onConversationComplete(data.conversation_id);
      }

    } catch (error) {
      console.error('Chat error:', error);
      toast.error('Failed to send message. Please try again.');
      
      // Remove the user message if failed
      setMessages(prev => prev.filter(m => m.id !== userMessage.id));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Message List */}
      <div className="flex-1 overflow-y-auto">
        <MessageList
          messages={messages}
          isLoading={isLoading}
        />
        <div ref={messagesEndRef} />
      </div>

      {/* Message Input */}
      <div className="border-t border-gray-200 bg-white p-4">
        <MessageInput
          onSendMessage={sendMessage}
          isLoading={isLoading}
          disabled={!userId}
        />
      </div>
    </div>
  );
}
