import React, { useState, useEffect } from 'react';
import { Sidebar, PageId } from './components/Sidebar';
import { Header } from './components/Header';
import { ConfirmationModal } from './components/ConfirmationModal';
import { Dashboard } from './pages/Dashboard';
import { ChatPage } from './pages/Chat';
import { DesktopAgentPage } from './pages/DesktopAgent';
import { ActivityHistoryPage } from './pages/ActivityHistory';
import { MemoryPage } from './pages/Memory';
import { DocumentsPage } from './pages/Documents';
import { TasksPage } from './pages/Tasks';
import { RemindersPage } from './pages/Reminders';
import { SecurityPage } from './pages/Security';
import { SettingsPage } from './pages/Settings';

import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider } from './context/AuthContext';

import { 
  fetchSystemStatus, fetchReminders, fetchTasks, 
  confirmToolExecution, uploadDocument, addMemory 
} from './api/client';
import { SystemStatus, ReminderItem, TaskItem } from './types';

export const AppContent: React.FC = () => {
  const [activePage, setActivePage] = useState<PageId>('dashboard');
  const [systemStatus, setSystemStatus] = useState<SystemStatus | undefined>(undefined);
  const [reminders, setReminders] = useState<ReminderItem[]>([]);
  const [tasks, setTasks] = useState<TaskItem[]>([]);

  // Confirmation modal state
  const [confirmationModal, setConfirmationModal] = useState<{
    isOpen: boolean;
    toolName: string;
    toolArgs: any;
    riskLevel: string;
    message: string;
  }>({
    isOpen: false,
    toolName: '',
    toolArgs: {},
    riskLevel: 'HIGH',
    message: ''
  });

  // Voice state
  const [isListening, setIsListening] = useState(false);
  const [voiceInputText, setVoiceInputText] = useState<string | undefined>(undefined);
  const [lastAiResponse, setLastAiResponse] = useState<string | undefined>(undefined);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const [sys, rems, tsks] = await Promise.all([
        fetchSystemStatus(),
        fetchReminders(),
        fetchTasks()
      ]);
      setSystemStatus(sys);
      setReminders(rems);
      setTasks(tsks);
    } catch (e) {
      console.error(e);
    }
  };

  const handlePendingConfirmation = (pendingInfo: any) => {
    setConfirmationModal({
      isOpen: true,
      toolName: pendingInfo.tool_name,
      toolArgs: pendingInfo.tool_args,
      riskLevel: pendingInfo.risk_level || 'HIGH',
      message: pendingInfo.message || `AURA wants to execute '${pendingInfo.tool_name}'. Do you authorize this action?`
    });
  };

  const handleConfirmAction = async () => {
    try {
      await confirmToolExecution(confirmationModal.toolName, confirmationModal.toolArgs, true);
      setConfirmationModal(prev => ({ ...prev, isOpen: false }));
      loadData();
    } catch (e) {
      console.error(e);
    }
  };

  const handleDeclineAction = async () => {
    try {
      await confirmToolExecution(confirmationModal.toolName, confirmationModal.toolArgs, false);
      setConfirmationModal(prev => ({ ...prev, isOpen: false }));
      loadData();
    } catch (e) {
      console.error(e);
    }
  };

  // 9 Live Demonstration Test Cases (Section 17)
  const handleRunLiveDemo = async (demoKey: string) => {
    setActivePage('chat');
    switch (demoKey) {
      case '1_chrome':
        setVoiceInputText('AURA, open Chrome.');
        break;
      case '2_project_folder':
        setVoiceInputText('AURA, open my project folder.');
        break;
      case '3_pyroalert_report':
        setVoiceInputText('AURA, open my PyroAlert report.');
        break;
      case '4_project_video':
        setVoiceInputText('AURA, play my project video.');
        break;
      case '5_pause':
        setVoiceInputText('AURA, pause.');
        break;
      case '6_volume_up':
        setVoiceInputText('AURA, increase the volume.');
        break;
      case '7_resume':
        setVoiceInputText('AURA, resume.');
        break;
      case '8_vscode':
        setVoiceInputText('AURA, open VS Code.');
        break;
      case '9_lock_computer':
        setVoiceInputText('AURA, lock my computer.');
        break;
      default:
        break;
    }
  };

  // Original Demo Scenarios Launcher Handler
  const handleRunDemo = async (demoNumber: number) => {
    if (demoNumber === 1) {
      await addMemory('current_project', 'PyroAlert & AURA Autonomous AI Operating System v1.0', 'project');
      setActivePage('chat');
      setVoiceInputText('What is my current project?');
    } else if (demoNumber === 2) {
      const reportText = "PYROALERT AI - SYSTEM STATUS & RESEARCH REPORT 2026\nPROBLEM STATEMENT: Traditional optical smoke detectors suffer from severe false alarms and delayed response times in open outdoor and warehouse environments.\nSOLUTION: PyroAlert integrates autonomous edge neural models with infrared dual-spectrum cameras for instant flame detection.";
      const blob = new Blob([reportText], { type: 'text/plain' });
      const file = new File([blob], 'pyroalert_report.txt', { type: 'text/plain' });
      await uploadDocument(file);
      setActivePage('chat');
      setVoiceInputText('What is the problem statement in my project report?');
    } else if (demoNumber === 3) {
      setActivePage('chat');
      setVoiceInputText('Create five presentation points from this report');
    } else if (demoNumber === 4) {
      setActivePage('chat');
      setVoiceInputText('Remind me tomorrow at 9 AM to submit my report');
    } else if (demoNumber === 5) {
      setActivePage('chat');
      setVoiceInputText('Open my project folder');
    } else if (demoNumber === 6) {
      setActivePage('chat');
      setVoiceInputText('Delete file important_report.pdf');
    }
  };

  const getPageTitle = () => {
    switch (activePage) {
      case 'dashboard': return { title: 'Dashboard', subtitle: 'Overview of system health, live agent telemetry, tasks, and memories' };
      case 'chat': return { title: 'AI Assistant Chat & Voice', subtitle: 'Interactive natural language & real computer control execution' };
      case 'desktop-agent': return { title: 'Desktop Agent & Computer Control', subtitle: 'Real Windows native drivers, applications, media, and system automation' };
      case 'activity': return { title: 'Action & Activity History', subtitle: 'Detailed chronological audit log of all executed commands and permissions' };
      case 'memory': return { title: 'Personal Memory Bank', subtitle: 'User-approved persistent facts and preferences' };
      case 'documents': return { title: 'Document Intelligence (RAG)', subtitle: 'PDF, DOCX, TXT processing & vector similarity search' };
      case 'tasks': return { title: 'Multi-Step Task Planner', subtitle: 'Autonomous sub-task breakdown and step tracking' };
      case 'reminders': return { title: 'Reminders & Notifications', subtitle: 'One-time and recurring background scheduler' };
      case 'security': return { title: 'Security & Audit Logs', subtitle: 'Risk gating policies, audit trail, and path traversal protection' };
      case 'settings': return { title: 'System Settings', subtitle: 'AI provider selection, model configuration, and keys' };
    }
  };

  const pageInfo = getPageTitle();

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100 font-sans antialiased">
      
      {/* Sidebar */}
      <Sidebar
        activePage={activePage}
        onSelectPage={setActivePage}
        activeTasksCount={systemStatus?.active_tasks_count}
        pendingRemindersCount={systemStatus?.pending_reminders_count}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        
        <Header
          title={pageInfo.title}
          subtitle={pageInfo.subtitle}
          systemStatus={systemStatus}
          onVoiceTranscript={(t) => setVoiceInputText(t)}
          isListening={isListening}
          setIsListening={setIsListening}
          lastAiResponse={lastAiResponse}
        />

        <main className="flex-1 overflow-y-auto">
          {activePage === 'dashboard' && (
            <Dashboard
              systemStatus={systemStatus}
              reminders={reminders}
              tasks={tasks}
              onNavigate={setActivePage}
              onRunDemo={handleRunDemo}
              onRunLiveDemo={handleRunLiveDemo}
            />
          )}
          {activePage === 'chat' && (
            <ChatPage
              onPendingConfirmation={handlePendingConfirmation}
              voiceInputText={voiceInputText}
              onSetLastAiResponse={setLastAiResponse}
            />
          )}
          {activePage === 'desktop-agent' && (
            <DesktopAgentPage
              onPendingConfirmation={handlePendingConfirmation}
            />
          )}
          {activePage === 'activity' && (
            <ActivityHistoryPage />
          )}
          {activePage === 'memory' && <MemoryPage />}
          {activePage === 'documents' && <DocumentsPage />}
          {activePage === 'tasks' && <TasksPage />}
          {activePage === 'reminders' && <RemindersPage />}
          {activePage === 'security' && <SecurityPage />}
          {activePage === 'settings' && <SettingsPage />}
        </main>

      </div>

      {/* High Risk Security Confirmation Modal */}
      <ConfirmationModal
        isOpen={confirmationModal.isOpen}
        toolName={confirmationModal.toolName}
        toolArgs={confirmationModal.toolArgs}
        riskLevel={confirmationModal.riskLevel}
        message={confirmationModal.message}
        onConfirm={handleConfirmAction}
        onDecline={handleDeclineAction}
      />

    </div>
  );
};

export function App() {
  return (
    <AuthProvider>
      <ThemeProvider>
        <AppContent />
      </ThemeProvider>
    </AuthProvider>
  );
}

export default App;
