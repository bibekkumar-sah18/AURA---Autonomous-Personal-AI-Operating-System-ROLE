import React from 'react';
import { Moon, Sun, User as UserIcon, Shield } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { VoiceWidget } from './VoiceWidget';
import { SystemStatus } from '../types';

interface HeaderProps {
  title: string;
  subtitle: string;
  systemStatus?: SystemStatus;
  onVoiceTranscript?: (text: string) => void;
  isListening?: boolean;
  setIsListening?: (val: boolean) => void;
  lastAiResponse?: string;
}

export const Header: React.FC<HeaderProps> = ({
  title,
  subtitle,
  systemStatus,
  onVoiceTranscript = () => {},
  isListening = false,
  setIsListening = () => {},
  lastAiResponse
}) => {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();

  return (
    <header className="sticky top-0 z-40 bg-slate-950/70 border-b border-slate-800/80 backdrop-blur-xl px-6 py-4 flex items-center justify-between">
      
      {/* Title & Subtitle */}
      <div>
        <h2 className="text-xl font-bold text-slate-100 tracking-tight">{title}</h2>
        <p className="text-xs text-slate-400 font-medium mt-0.5">{subtitle}</p>
      </div>

      {/* Right Controls */}
      <div className="flex items-center space-x-4">
        
        {/* Voice Assistant Controls */}
        <VoiceWidget
          onTranscript={onVoiceTranscript}
          isListening={isListening}
          setIsListening={setIsListening}
          speakText={lastAiResponse}
        />

        {/* AI Provider Status Pill */}
        <div className="hidden md:flex items-center space-x-2 px-3 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-xs">
          <Shield className="w-3.5 h-3.5 text-cyan-400" />
          <span className="text-slate-400 font-mono">Provider:</span>
          <span className="text-cyan-300 font-bold font-mono uppercase">{systemStatus?.ai_provider || 'Fallback'}</span>
        </div>

        {/* Theme Toggle Button */}
        <button
          onClick={toggleTheme}
          className="p-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 transition-colors"
          title="Toggle Dark / Light Theme"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-400" />}
        </button>

        {/* User Profile Menu */}
        <div className="flex items-center space-x-2.5 px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-200">
          <div className="w-6 h-6 rounded-full bg-gradient-to-tr from-blue-500 to-cyan-400 flex items-center justify-center text-slate-950 font-bold text-xs">
            <UserIcon className="w-3.5 h-3.5 text-slate-950" />
          </div>
          <span className="font-medium hidden sm:inline">{user.full_name || user.username}</span>
        </div>

      </div>

    </header>
  );
};
