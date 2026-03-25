export type Role = "admin" | "support_agent" | "customer";

export interface User {
  id: string;
  organization_id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface DocumentRecord {
  id: string;
  organization_id: string;
  uploaded_by_id: string;
  filename: string;
  content_type: string;
  storage_path: string;
  title: string;
  status: string;
  error_message?: string | null;
  created_at: string;
  updated_at: string;
}

export interface Citation {
  chunk_id: string;
  document_id: string;
  title?: string | null;
  section?: string | null;
  snippet: string;
  score: number;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: "user" | "assistant" | "support_agent" | "system";
  content: string;
  citations: Citation[];
  confidence_score?: number | null;
  latency_ms?: number | null;
  created_at: string;
  updated_at: string;
}

export interface Conversation {
  id: string;
  organization_id: string;
  customer_id: string;
  title: string;
  messages: Message[];
  created_at: string;
  updated_at: string;
}

export interface Ticket {
  id: string;
  organization_id: string;
  conversation_id?: string | null;
  created_by_id: string;
  assigned_to_id?: string | null;
  subject: string;
  status: "open" | "in_progress" | "resolved";
  description: string;
  resolution?: string | null;
  created_at: string;
  updated_at: string;
}

export interface AnalyticsOverview {
  question_volume: number;
  unresolved_queries: number;
  positive_feedback: number;
  negative_feedback: number;
  average_latency_ms: number;
}
