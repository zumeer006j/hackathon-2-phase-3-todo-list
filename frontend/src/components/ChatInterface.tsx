/**
 * ChatInterface component using custom chat UI.
 * Note: OpenAI ChatKit may require specific setup - this is a custom implementation.
 */

import { useState, useEffect, useRef } from 'react';
import {
  sendChatMessage,
  getStoredConversationId,
  storeConversationId,
  clearConversationId,
  type ChatMessage
} from '../services/chatApi';

export default function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load conversation ID on mount
  useEffect(() => {
    const storedId = getStoredConversationId();
    if (storedId) {
      setConversationId(storedId);
    }
  }, []);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputValue.trim() || isLoading) return;

    const userMessage = inputValue.trim();
    setInputValue('');
    setError(null);

    // Add user message to UI immediately
    setMessages(prev => [
      ...prev,
      {
        role: 'user',
        content: userMessage
      }
    ]);

    setIsLoading(true);

    try {
      // Send to backend
      const response = await sendChatMessage(userMessage, conversationId);

      // Store conversation ID
      if (!conversationId) {
        setConversationId(response.conversation_id);
        storeConversationId(response.conversation_id);
      }

      // Add assistant response to UI
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: response.response,
          tool_calls: response.tool_calls,
          created_at: response.created_at
        }
      ]);
    } catch (err: any) {
      setError(err.message || 'An error occurred');
      console.error('Chat error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setConversationId(null);
    clearConversationId();
    setError(null);
  };

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto p-4">
      {/* Header */}
      <div className="flex justify-between items-center mb-4 pb-4 border-b">
        <h1 className="text-2xl font-bold">Todo AI Assistant</h1>
        <button
          onClick={handleNewConversation}
          className="px-4 py-2 text-sm bg-gray-200 hover:bg-gray-300 rounded-lg transition-colors"
        >
          New Conversation
        </button>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto mb-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-8">
            <p className="text-lg mb-2">👋 Hi! I'm your Todo assistant.</p>
            <p className="text-sm">Ask me to add, list, update, complete, or delete tasks.</p>
            <div className="mt-4 text-left max-w-md mx-auto space-y-2 text-sm">
              <p className="font-semibold">Try saying:</p>
              <ul className="list-disc list-inside space-y-1 text-gray-600">
                <li>"Add a task to buy groceries"</li>
                <li>"What are my tasks?"</li>
                <li>"Mark 'buy groceries' as complete"</li>
                <li>"Delete the old task"</li>
              </ul>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[70%] rounded-lg px-4 py-2 ${
                message.role === 'user'
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-200 text-gray-800'
              }`}
            >
              <div className="whitespace-pre-wrap">{message.content}</div>

              {/* Tool calls display (optional, for debugging) */}
              {message.tool_calls && message.tool_calls.length > 0 && (
                <div className="mt-2 text-xs opacity-75 border-t pt-2">
                  <details>
                    <summary className="cursor-pointer">Tool calls ({message.tool_calls.length})</summary>
                    <ul className="mt-1 space-y-1">
                      {message.tool_calls.map((tc, i) => (
                        <li key={i}>
                          <strong>{tc.tool}</strong>
                          {tc.result.success ? ' ✓' : ' ✗'}
                        </li>
                      ))}
                    </ul>
                  </details>
                </div>
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-200 rounded-lg px-4 py-2 text-gray-600">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-4 p-3 bg-red-100 border border-red-300 text-red-800 rounded-lg">
          <p className="text-sm"><strong>Error:</strong> {error}</p>
        </div>
      )}

      {/* Input Area */}
      <form onSubmit={handleSendMessage} className="flex gap-2">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Ask me to manage your todos..."
          className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isLoading}
          maxLength={5000}
        />
        <button
          type="submit"
          disabled={!inputValue.trim() || isLoading}
          className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-medium"
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </form>

      {/* Conversation Info */}
      {conversationId && (
        <div className="mt-2 text-xs text-gray-500 text-center">
          Conversation ID: {conversationId.slice(0, 8)}...
        </div>
      )}
    </div>
  );
}
