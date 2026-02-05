/**
 * Chat API service for communicating with FastAPI backend.
 */

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  tool_calls?: ToolCall[];
  created_at?: string;
}

export interface ToolCall {
  tool: string;
  parameters: Record<string, any>;
  result: Record<string, any>;
}

export interface ChatRequest {
  message: string;
  conversation_id?: string | null;
}

export interface ChatResponse {
  conversation_id: string;
  response: string;
  tool_calls?: ToolCall[];
  created_at: string;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

/**
 * Get JWT token from localStorage or cookies.
 * NOTE: This assumes Phase II Better Auth stores token in localStorage.
 */
function getAuthToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('auth_token') || sessionStorage.getItem('auth_token');
}

/**
 * Get stored conversation_id from localStorage.
 */
export function getStoredConversationId(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('current_conversation_id');
}

/**
 * Store conversation_id in localStorage.
 */
export function storeConversationId(conversationId: string): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem('current_conversation_id', conversationId);
}

/**
 * Clear stored conversation_id (start new conversation).
 */
export function clearConversationId(): void {
  if (typeof window === 'undefined') return;
  localStorage.removeItem('current_conversation_id');
}

/**
 * Send chat message to backend.
 */
export async function sendChatMessage(
  message: string,
  conversationId?: string | null
): Promise<ChatResponse> {
  const token = getAuthToken();

  if (!token) {
    throw new Error('Not authenticated. Please log in.');
  }

  const requestBody: ChatRequest = {
    message,
    conversation_id: conversationId || null
  };

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify(requestBody)
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));

    if (response.status === 401) {
      throw new Error('Unauthorized: Invalid or expired token');
    } else if (response.status === 404) {
      throw new Error('Conversation not found');
    } else if (response.status === 429) {
      const retryAfter = errorData.retry_after || 60;
      throw new Error(`Rate limit exceeded. Try again in ${retryAfter} seconds.`);
    } else if (response.status === 400) {
      throw new Error(errorData.message || 'Invalid request');
    } else {
      throw new Error(errorData.message || 'An error occurred. Please try again.');
    }
  }

  return response.json();
}

/**
 * Health check endpoint.
 */
export async function healthCheck(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE_URL}/health`);
  return response.json();
}
