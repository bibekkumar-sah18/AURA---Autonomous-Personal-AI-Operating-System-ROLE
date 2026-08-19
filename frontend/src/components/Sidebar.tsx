import React from 'react';
import { 
  LayoutDashboard, MessageSquare, Brain, FileText, 
  CheckSquare, Bell, ShieldCheck, Settings, Cpu, ChevronRight,
  Monitor, Activity
} from 'lucide-react';

export type PageId = 'dashboard' | 'chat' | 'desktop-agent' | 'activity' | 'memory' | 'documents' | 'tasks' | 'reminders' | 'security' | 'settings';

interface SidebarProps {
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  activeTasksCount?: number;
  pendingRemindersCount?: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activePage,
  onSelectPage,
  activeTasksCount = 0,
  pendingRemindersCount = 0
}) => {
  const menuItems: { id: PageId; label: string; icon: React.FC<{ className?: string }>; badge?: number }[] = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'chat', label: 'AI Chat & Voice', icon: MessageSquare },
    { id: 'desktop-agent', label: 'Desktop Agent', icon: Monitor },
    { id: 'activity', label: 'Action History', icon: Activity },
    { id: 'memory', label: 'Personal Memory', icon: Brain },
    { id: 'documents', label: 'Documents RAG', icon: FileText },
    { id: 'tasks', label: 'Task Planner', icon: CheckSquare, badge: activeTasksCount },
    { id: 'reminders', label: 'Reminders', icon: Bell, badge: pendingRemindersCount },
    { id: 'security', label: 'Security & Audit', icon: ShieldCheck },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside className="w-64 shrink-0 bg-slate-900/90 border-r border-slate-800/80 flex flex-col justify-between p-4 backdrop-blur-xl h-screen sticky top-0">
      
      <div>
        {/* Brand Header */}
        <div className="flex items-center space-x-3 px-3 py-4 mb-6 border-b border-slate-800/80">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-blue-600 to-indigo-600 p-0.5 shadow-lg shadow-cyan-500/20 flex items-center justify-center">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <Cpu className="w-5 h-5 text-cyan-400 animate-pulse" />
            </div>
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-cyan-400 via-sky-300 to-blue-400 bg-clip-text text-transparent">
              AURA
            </h1>
            <p className="text-[10px] font-mono uppercase tracking-widest text-slate-400">Personal AI OS</p>
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="space-y-1.5">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onSelectPage(item.id)}
                className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl font-medium text-sm transition-all duration-200 group ${
                  isActive
                    ? 'bg-gradient-to-r from-cyan-500/20 to-blue-500/10 text-cyan-300 border border-cyan-500/30 shadow-md shadow-cyan-500/10'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon className={`w-4 h-4 transition-transform group-hover:scale-110 ${isActive ? 'text-cyan-400' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </div>

                {item.badge && item.badge > 0 ? (
                  <span className="px-2 py-0.5 text-xs font-bold font-mono rounded-full bg-cyan-500/20 text-cyan-400 border border-cyan-500/30">
                    {item.badge}
                  </span>
                ) : isActive ? (
                  <ChevronRight className="w-4 h-4 text-cyan-400/60" />
                ) : null}
              </button>
            );
          })}
        </nav>
      </div>

      {/* System Status Footer */}
      <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400">Desktop Agent</span>
          <span className="text-emerald-400 font-mono text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/20">CONNECTED</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span>
          <span className="text-xs text-slate-300 font-medium">Windows Native Driver</span>
        </div>
      </div>

    </aside>
  );
};
