import React from 'react';
import { 
  Brain, FileText, CheckSquare, Bell, ShieldCheck, 
  Sparkles, ArrowRight, Play, Cpu, Monitor, Volume2, 
  Pause, PlayCircle, Folder, Lock, ExternalLink, Activity, Clock
} from 'lucide-react';
import { SystemStatus, ReminderItem, TaskItem } from '../types';
import { PageId } from '../components/Sidebar';

interface DashboardProps {
  systemStatus?: SystemStatus;
  reminders: ReminderItem[];
  tasks: TaskItem[];
  onNavigate: (page: PageId) => void;
  onRunDemo: (demoNumber: number) => void;
  onRunLiveDemo?: (demoKey: string) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  systemStatus,
  reminders,
  tasks,
  onNavigate,
  onRunDemo,
  onRunLiveDemo
}) => {
  const pendingReminders = reminders.filter(r => r.status === 'pending');
  const activeTasks = tasks.filter(t => t.status === 'running' || t.status === 'pending');

  const liveDemoCases = [
    { key: '1_chrome', label: '1. Open Chrome', icon: Monitor, phrase: '"AURA, open Chrome."' },
    { key: '2_project_folder', label: '2. Project Folder', icon: Folder, phrase: '"AURA, open my project folder."' },
    { key: '3_pyroalert_report', label: '3. PyroAlert Report', icon: FileText, phrase: '"AURA, open my PyroAlert report."' },
    { key: '4_project_video', label: '4. Play Video', icon: PlayCircle, phrase: '"AURA, play my project video."' },
    { key: '5_pause', label: '5. Pause Media', icon: Pause, phrase: '"AURA, pause."' },
    { key: '6_volume_up', label: '6. Increase Volume', icon: Volume2, phrase: '"AURA, increase the volume."' },
    { key: '7_resume', label: '7. Resume Media', icon: Play, phrase: '"AURA, resume."' },
    { key: '8_vscode', label: '8. Open VS Code', icon: ExternalLink, phrase: '"AURA, open VS Code."' },
    { key: '9_lock_computer', label: '9. Lock Computer', icon: Lock, phrase: '"AURA, lock my computer."' },
  ];

  return (
    <div className="p-6 space-y-8 max-w-7xl mx-auto">
      
      {/* Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-slate-900 via-blue-950/60 to-slate-900 border border-slate-800 p-8 shadow-2xl">
        <div className="absolute top-0 right-0 -mt-12 -mr-12 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none"></div>
        <div className="relative z-10 space-y-4">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-xs font-mono text-cyan-300">
            <Sparkles className="w-3.5 h-3.5" />
            <span>AURA Autonomous AI Operating System v1.0</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-100 tracking-tight">
            Welcome back, <span className="bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">Alex</span>
          </h1>
          <p className="text-sm text-slate-300 max-w-2xl leading-relaxed">
            Your privacy-focused personal AI system is active. All processing, document intelligence, long-term memory, real desktop automation, and media controls execute securely on your computer.
          </p>

          {/* 9 Live Demonstration Test Scenarios (Section 17) */}
          <div className="pt-3 border-t border-slate-800/80">
            <div className="flex items-center justify-between mb-2.5">
              <span className="text-xs font-mono uppercase tracking-wider text-cyan-300 block font-bold flex items-center gap-1.5">
                <Monitor className="w-3.5 h-3.5" />
                Live Desktop Demonstration Actions (Section 17):
              </span>
              <button
                onClick={() => onNavigate('desktop-agent')}
                className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 transition"
              >
                Open Agent Control Center <ArrowRight className="w-3 h-3" />
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-3 gap-2">
              {liveDemoCases.map((demo) => {
                const Icon = demo.icon;
                return (
                  <button
                    key={demo.key}
                    onClick={() => onRunLiveDemo && onRunLiveDemo(demo.key)}
                    className="p-2.5 rounded-xl bg-slate-950/70 hover:bg-cyan-500/15 border border-slate-800 hover:border-cyan-500/40 text-left transition group flex items-start space-x-2.5"
                  >
                    <div className="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 group-hover:scale-110 transition-transform mt-0.5 shrink-0">
                      <Icon className="w-3.5 h-3.5" />
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="text-xs font-semibold text-slate-200 group-hover:text-cyan-300 truncate">
                        {demo.label}
                      </div>
                      <div className="text-[11px] text-slate-400 truncate font-mono">
                        {demo.phrase}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

        </div>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        
        {/* Desktop Agent & Computer Control */}
        <div 
          onClick={() => onNavigate('desktop-agent')}
          className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition-all cursor-pointer group shadow-lg"
        >
          <div className="flex items-center justify-between">
            <div className="p-3 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 group-hover:scale-110 transition-transform">
              <Monitor className="w-6 h-6" />
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-cyan-400 transition-colors" />
          </div>
          <div className="mt-4">
            <h3 className="text-2xl font-bold text-slate-100 font-mono">Online</h3>
            <p className="text-xs text-slate-400 font-medium mt-1">Windows Desktop Agent Active</p>
          </div>
        </div>

        {/* Action History Card */}
        <div 
          onClick={() => onNavigate('activity')}
          className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-emerald-500/40 transition-all cursor-pointer group shadow-lg"
        >
          <div className="flex items-center justify-between">
            <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 group-hover:scale-110 transition-transform">
              <Activity className="w-6 h-6" />
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-emerald-400 transition-colors" />
          </div>
          <div className="mt-4">
            <h3 className="text-2xl font-bold text-slate-100 font-mono">Real-time</h3>
            <p className="text-xs text-slate-400 font-medium mt-1">Audit Trail & Action Logs</p>
          </div>
        </div>

        {/* Documents Card */}
        <div 
          onClick={() => onNavigate('documents')}
          className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-blue-500/40 transition-all cursor-pointer group shadow-lg"
        >
          <div className="flex items-center justify-between">
            <div className="p-3 rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/20 group-hover:scale-110 transition-transform">
              <FileText className="w-6 h-6" />
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-blue-400 transition-colors" />
          </div>
          <div className="mt-4">
            <h3 className="text-2xl font-bold text-slate-100 font-mono">{systemStatus?.total_documents_count || 0}</h3>
            <p className="text-xs text-slate-400 font-medium mt-1">Indexed RAG Documents</p>
          </div>
        </div>

        {/* Tasks Card */}
        <div 
          onClick={() => onNavigate('tasks')}
          className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-indigo-500/40 transition-all cursor-pointer group shadow-lg"
        >
          <div className="flex items-center justify-between">
            <div className="p-3 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 group-hover:scale-110 transition-transform">
              <CheckSquare className="w-6 h-6" />
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors" />
          </div>
          <div className="mt-4">
            <h3 className="text-2xl font-bold text-slate-100 font-mono">{activeTasks.length}</h3>
            <p className="text-xs text-slate-400 font-medium mt-1">Active Multi-step Tasks</p>
          </div>
        </div>

      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Active Multi-step Tasks */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <CheckSquare className="w-5 h-5 text-indigo-400" />
              <h3 className="text-base font-bold text-slate-100">Active Task Workflows</h3>
            </div>
            <button onClick={() => onNavigate('tasks')} className="text-xs font-semibold text-cyan-400 hover:underline">
              View All Tasks
            </button>
          </div>

          {tasks.length === 0 ? (
            <div className="p-6 text-center rounded-xl bg-slate-950/40 border border-slate-800/80 text-xs text-slate-400">
              No tasks currently queued. Ask AURA: "Analyze my project report and create five presentation points."
            </div>
          ) : (
            <div className="space-y-3">
              {tasks.slice(0, 3).map((task) => (
                <div key={task.id} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-semibold text-slate-200">{task.title}</h4>
                    <p className="text-xs text-slate-400 mt-0.5">{task.steps.length} step(s) in pipeline</p>
                  </div>
                  <span className={`px-2.5 py-1 rounded-full text-xs font-mono font-bold uppercase ${
                    task.status === 'completed' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30' :
                    task.status === 'running' ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 animate-pulse' :
                    'bg-slate-800 text-slate-400'
                  }`}>
                    {task.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Pending Reminders */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Bell className="w-5 h-5 text-purple-400" />
              <h3 className="text-base font-bold text-slate-100">Upcoming Reminders</h3>
            </div>
            <button onClick={() => onNavigate('reminders')} className="text-xs font-semibold text-purple-400 hover:underline">
              Manage Reminders
            </button>
          </div>

          {reminders.length === 0 ? (
            <div className="p-6 text-center rounded-xl bg-slate-950/40 border border-slate-800/80 text-xs text-slate-400">
              No reminders scheduled. Ask AURA: "Remind me tomorrow at 9 AM to submit my report".
            </div>
          ) : (
            <div className="space-y-3">
              {reminders.slice(0, 3).map((reminder) => (
                <div key={reminder.id} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between">
                  <div className="flex items-start space-x-3">
                    <Clock className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" />
                    <div>
                      <h4 className="text-sm font-semibold text-slate-200">{reminder.title}</h4>
                      <p className="text-xs text-slate-400 font-mono mt-0.5">{new Date(reminder.due_at).toLocaleString()}</p>
                    </div>
                  </div>
                  <span className={`px-2.5 py-1 rounded-full text-xs font-mono font-bold uppercase ${
                    reminder.status === 'triggered' ? 'bg-amber-500/10 text-amber-400 border border-amber-500/30' :
                    'bg-purple-500/10 text-purple-400 border border-purple-500/30'
                  }`}>
                    {reminder.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>

    </div>
  );
};
