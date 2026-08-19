import axios from 'axios';
import { 
  SystemStatus, Memory, DocumentItem, DocumentSearchResult, 
  TaskItem, ReminderItem, PermissionPolicy, AuditLog, 
  Conversation, Message, DesktopAgentStatus, SystemMetrics, MediaFileItem
} from '../types';

const API_BASE = 'http://127.0.0.1:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// System & Health
export const fetchSystemStatus = async (): Promise<SystemStatus> => {
  const res = await api.get('/system/status');
  return res.data;
};

// Chat API
export const sendChatMessage = async (
  message: string, 
  conversationId?: number, 
  useRag: boolean = true, 
  useMemory: boolean = true
) => {
  const res = await api.post('/chat/send', {
    message,
    conversation_id: conversationId,
    use_rag: useRag,
    use_memory: useMemory
  });
  return res.data;
};

export const fetchConversations = async (): Promise<Conversation[]> => {
  const res = await api.get('/chat/conversations');
  return res.data;
};

export const fetchMessages = async (conversationId: number): Promise<Message[]> => {
  const res = await api.get(`/chat/conversations/${conversationId}/messages`);
  return res.data;
};

// Memory API
export const fetchMemories = async (category?: string): Promise<Memory[]> => {
  const res = await api.get('/memory/', { params: { category } });
  return res.data;
};

export const addMemory = async (key: string, value: string, category: string = 'general'): Promise<Memory> => {
  const res = await api.post('/memory/', { key, value, category, source: 'user_manual' });
  return res.data;
};

export const searchMemories = async (q: string): Promise<Memory[]> => {
  const res = await api.get('/memory/search', { params: { q } });
  return res.data;
};

export const deleteMemory = async (id: number): Promise<void> => {
  await api.delete(`/memory/${id}`);
};

export const clearAllMemories = async (): Promise<void> => {
  await api.delete('/memory/clear-all/confirm');
};

// Document RAG API
export const uploadDocument = async (file: File): Promise<DocumentItem> => {
  const formData = new FormData();
  formData.append('file', file);
  const res = await api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return res.data;
};

export const fetchDocuments = async (): Promise<DocumentItem[]> => {
  const res = await api.get('/documents/');
  return res.data;
};

export const searchDocuments = async (q: string): Promise<{ query: string; results: DocumentSearchResult[] }> => {
  const res = await api.get('/documents/search', { params: { q } });
  return res.data;
};

export const deleteDocument = async (id: number): Promise<void> => {
  await api.delete(`/documents/${id}`);
};

// Task Planner API
export const fetchTasks = async (): Promise<TaskItem[]> => {
  const res = await api.get('/tasks/');
  return res.data;
};

export const createTask = async (title: string, description?: string): Promise<TaskItem> => {
  const res = await api.post('/tasks/', { title, description });
  return res.data;
};

export const executeTask = async (taskId: number): Promise<TaskItem> => {
  const res = await api.post(`/tasks/${taskId}/execute`);
  return res.data;
};

export const cancelTask = async (taskId: number): Promise<TaskItem> => {
  const res = await api.post(`/tasks/${taskId}/cancel`);
  return res.data;
};

// Reminders API
export const fetchReminders = async (status?: string): Promise<ReminderItem[]> => {
  const res = await api.get('/reminders/', { params: { status } });
  return res.data;
};

export const createReminder = async (title: string, dueAt: string, description?: string): Promise<ReminderItem> => {
  const res = await api.post('/reminders/', { title, due_at: dueAt, description });
  return res.data;
};

export const cancelReminder = async (reminderId: number): Promise<ReminderItem> => {
  const res = await api.post(`/reminders/${reminderId}/cancel`);
  return res.data;
};

// Security & Tools API
export const fetchPermissions = async (): Promise<PermissionPolicy[]> => {
  const res = await api.get('/security/permissions');
  return res.data;
};

export const fetchAuditLogs = async (limit: number = 50): Promise<AuditLog[]> => {
  const res = await api.get('/security/audit-logs', { params: { limit } });
  return res.data;
};

export const confirmToolExecution = async (toolName: string, toolArgs: any, approved: boolean) => {
  const res = await api.post('/tools/confirm', { tool_name: toolName, tool_args: toolArgs, approved });
  return res.data;
};

export const executeDirectTool = async (toolName: string, toolArgs: any = {}) => {
  const res = await api.post('/tools/execute', { tool_name: toolName, tool_args: toolArgs });
  return res.data;
};

// Desktop Agent API
export const fetchDesktopAgentStatus = async (): Promise<DesktopAgentStatus> => {
  const res = await api.get('/desktop-agent/status');
  return res.data;
};

export const toggleDesktopAutomation = async (enabled: boolean) => {
  const res = await api.post('/desktop-agent/toggle', { enabled });
  return res.data;
};

export const fetchDesktopMetrics = async (): Promise<SystemMetrics> => {
  const res = await api.get('/desktop-agent/metrics');
  return res.data.data;
};

export const fetchMediaLibrary = async (): Promise<{ total: number; media: MediaFileItem[] }> => {
  const res = await api.get('/desktop-agent/media');
  return res.data;
};

export const executeDesktopAction = async (action: string, target?: string, args?: any, confirm: boolean = false) => {
  const res = await api.post('/desktop-agent/execute', { action, target, args, confirm });
  return res.data;
};

export const fetchActionHistory = async (limit: number = 50): Promise<AuditLog[]> => {
  const res = await api.get('/desktop-agent/history', { params: { limit } });
  return res.data;
};

// Settings API
export const fetchSettings = async () => {
  const res = await api.get('/settings/');
  return res.data;
};

export const updateSetting = async (key: string, value: string) => {
  const res = await api.post('/settings/', { key, value });
  return res.data;
};

// NOTTY Desktop Assistant API
export const fetchNottyStatus = async () => {
  const res = await api.get('/notty/status');
  return res.data;
};

export const toggleNottyWakeWord = async (enabled: boolean) => {
  const res = await api.post('/notty/toggle-wake-word', { enabled });
  return res.data;
};

export const toggleNottyStartup = async (enabled: boolean) => {
  const res = await api.post('/notty/toggle-startup', { enabled });
  return res.data;
};

export const testNottyMic = async () => {
  const res = await api.post('/notty/test-mic');
  return res.data;
};

export const sendNottyCommand = async (command: string) => {
  const res = await api.post('/notty/command', { command });
  return res.data;
};
