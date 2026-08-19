export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
}

export interface Memory {
  id: number;
  category: string;
  key: string;
  value: string;
  is_active: boolean;
  source: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentItem {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  chunk_count: number;
  created_at: string;
}

export interface DocumentSearchResult {
  document_id: number;
  filename: string;
  chunk_index: number;
  content: string;
  score: number;
}

export interface TaskStep {
  id: number;
  step_number: number;
  action: string;
  tool_name?: string;
  tool_args?: string;
  status: 'pending' | 'running' | 'waiting_confirmation' | 'completed' | 'failed' | 'skipped';
  output?: string;
  risk_level: string;
  requires_confirmation: boolean;
  is_confirmed: boolean;
}

export interface TaskItem {
  id: number;
  title: string;
  description?: string;
  status: 'pending' | 'running' | 'waiting_confirmation' | 'completed' | 'failed' | 'cancelled';
  result?: string;
  created_at: string;
  updated_at: string;
  steps: TaskStep[];
}

export interface ReminderItem {
  id: number;
  title: string;
  description?: string;
  due_at: string;
  is_recurring: boolean;
  cron_pattern?: string;
  status: 'pending' | 'triggered' | 'cancelled';
  created_at: string;
}

export interface PermissionPolicy {
  id: number;
  tool_name: string;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  requires_confirmation: boolean;
  is_enabled: boolean;
  description?: string;
}

export interface AuditLog {
  id: number;
  user_id?: number;
  action: string;
  tool_name?: string;
  target?: string;
  risk_level: string;
  status: string;
  details?: string;
  timestamp: string;
}

export interface SystemStatus {
  app_name: string;
  version: string;
  ai_provider: string;
  ai_model: string;
  database: string;
  sandbox_dir: string;
  active_tasks_count: number;
  pending_reminders_count: number;
  total_memories_count: number;
  total_documents_count: number;
  system_health: string;
}

export interface Message {
  id?: number;
  conversation_id?: number;
  sender: 'user' | 'assistant' | 'system';
  content: string;
  tool_calls?: string;
  tool_results?: string;
  citations?: string;
  created_at?: string;
}

export interface Conversation {
  id: number;
  user_id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface DesktopAgentStatus {
  agent_name: string;
  status: string;
  user_status: string;
  backend_status: string;
  automation_status: string;
  platform: string;
  version: string;
  sandbox_path: string;
  media_path: string;
}

export interface SystemMetrics {
  os: string;
  os_release: string;
  hostname: string;
  cpu_percent?: number;
  ram_percent?: number;
  ram_used_gb?: number;
  ram_total_gb?: number;
  battery?: string;
  status: string;
}

export interface MediaFileItem {
  name: string;
  title: string;
  extension: string;
  path: string;
  size_mb: number;
  type: 'audio' | 'video';
}
