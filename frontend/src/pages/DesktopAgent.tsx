import React, { useState, useEffect } from 'react';
import { 
  fetchDesktopAgentStatus, toggleDesktopAutomation, fetchDesktopMetrics, 
  fetchMediaLibrary, executeDesktopAction,
  fetchNottyStatus, toggleNottyWakeWord, toggleNottyStartup, testNottyMic, sendNottyCommand
} from '../api/client';
import { DesktopAgentStatus, SystemMetrics, MediaFileItem } from '../types';
import { 
  Play, Pause, Volume2, VolumeX, Volume1, SkipForward, SkipBack, 
  Monitor, Cpu, HardDrive, Battery, ShieldCheck, Lock, Globe, 
  Folder, FileText, CheckCircle2, AlertTriangle, RefreshCw, Terminal, 
  Layers, AppWindow, PlayCircle, Mic, MicOff, Radio, Power, Sparkles
} from 'lucide-react';

interface DesktopAgentProps {
  onPendingConfirmation?: (info: any) => void;
}

export const DesktopAgentPage: React.FC<DesktopAgentProps> = ({ onPendingConfirmation }) => {
  const [status, setStatus] = useState<DesktopAgentStatus | null>(null);
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  const [mediaList, setMediaList] = useState<MediaFileItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [customUrl, setCustomUrl] = useState('');
  const [customSearch, setCustomSearch] = useState('');
  const [lastActionResult, setLastActionResult] = useState<any>(null);
  const [nottyStatus, setNottyStatus] = useState<any>(null);
  const [nottyInput, setNottyInput] = useState('');
  const [testingMic, setTestingMic] = useState(false);

  useEffect(() => {
    loadDesktopData();
    const interval = setInterval(loadMetricsOnly, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadDesktopData = async () => {
    setLoading(true);
    try {
      const [st, mt, md, nt] = await Promise.all([
        fetchDesktopAgentStatus(),
        fetchDesktopMetrics().catch(() => null),
        fetchMediaLibrary().catch(() => ({ total: 0, media: [] })),
        fetchNottyStatus().catch(() => null)
      ]);
      setStatus(st);
      if (mt) setMetrics(mt);
      if (md) setMediaList(md.media);
      if (nt) setNottyStatus(nt);
    } catch (e) {
      console.error("Error loading desktop agent data:", e);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleWakeWord = async () => {
    if (!nottyStatus) return;
    try {
      const res = await toggleNottyWakeWord(!nottyStatus.wake_word_enabled);
      setNottyStatus((prev: any) => ({ ...prev, wake_word_enabled: res.wake_word_enabled }));
    } catch (e) {
      console.error(e);
    }
  };

  const handleToggleStartup = async () => {
    if (!nottyStatus) return;
    try {
      const res = await toggleNottyStartup(!nottyStatus.startup_enabled);
      setNottyStatus((prev: any) => ({ ...prev, startup_enabled: res.startup_enabled }));
    } catch (e) {
      console.error(e);
    }
  };

  const handleTestMic = async () => {
    setTestingMic(true);
    try {
      const res = await testNottyMic();
      setNottyStatus((prev: any) => ({ ...prev, microphone_status: res.status }));
    } catch (e) {
      console.error(e);
    } finally {
      setTestingMic(false);
    }
  };

  const handleSendNottyCommand = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nottyInput.trim()) return;
    try {
      const res = await sendNottyCommand(nottyInput);
      setLastActionResult({
        success: true,
        action: 'notty_command',
        message: res.reply || 'Command executed by Notty.'
      });
      setNottyInput('');
      const nt = await fetchNottyStatus().catch(() => null);
      if (nt) setNottyStatus(nt);
    } catch (e: any) {
      setLastActionResult({
        success: false,
        error: e.response?.data?.detail || e.message
      });
    }
  };

  const loadMetricsOnly = async () => {
    try {
      const mt = await fetchDesktopMetrics();
      if (mt) setMetrics(mt);
    } catch (e) {
      // ignore background poll error
    }
  };

  const handleToggleAutomation = async () => {
    if (!status) return;
    try {
      const newEnabled = status.automation_status !== 'Enabled';
      await toggleDesktopAutomation(newEnabled);
      loadDesktopData();
    } catch (e) {
      console.error(e);
    }
  };

  const runAction = async (action: string, target?: string, args?: any) => {
    try {
      const res = await executeDesktopAction(action, target, args);
      setLastActionResult(res);
      if (res.pending_confirmation && onPendingConfirmation) {
        onPendingConfirmation(res);
      }
      loadMetricsOnly();
    } catch (e: any) {
      setLastActionResult({
        success: false,
        error: e.response?.data?.detail || e.message || 'Execution error'
      });
    }
  };

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      
      {/* 1. Desktop Agent Status Banner */}
      <div className="bg-gradient-to-r from-cyan-950/60 via-slate-900 to-indigo-950/60 border border-cyan-500/30 rounded-2xl p-6 shadow-xl backdrop-blur-md relative overflow-hidden">
        <div className="absolute top-0 right-0 p-8 opacity-10 pointer-events-none">
          <Monitor className="w-48 h-48 text-cyan-400" />
        </div>

        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 relative z-10">
          <div>
            <div className="flex items-center gap-3">
              <span className="flex h-3.5 w-3.5 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3.5 w-3.5 bg-emerald-500"></span>
              </span>
              <h2 className="text-2xl font-bold text-slate-100">AURA Desktop Agent</h2>
              <span className="px-2.5 py-0.5 text-xs font-mono rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
                v{status?.version || '1.0.0'}
              </span>
            </div>
            <p className="text-slate-400 text-sm mt-1">
              Real Computer Control subsystem with Windows Native Execution Driver & Permission Gating
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={handleToggleAutomation}
              className={`px-4 py-2 text-sm font-medium rounded-xl border transition-all flex items-center gap-2 ${
                status?.automation_status === 'Enabled'
                  ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/20'
                  : 'bg-amber-500/10 border-amber-500/30 text-amber-300 hover:bg-amber-500/20'
              }`}
            >
              <ShieldCheck className="w-4 h-4" />
              Automation: {status?.automation_status || 'Enabled'}
            </button>
            <button
              onClick={loadDesktopData}
              disabled={loading}
              className="p-2 bg-slate-800/80 hover:bg-slate-700/80 text-slate-300 rounded-xl border border-slate-700/60 transition"
              title="Refresh Agent Status"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>

        {/* Status Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-5 border-t border-slate-800/80">
          <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block">Agent Status</span>
            <span className="text-sm font-semibold text-emerald-400 flex items-center gap-1.5 mt-0.5">
              <CheckCircle2 className="w-3.5 h-3.5" /> {status?.status || 'Connected'}
            </span>
          </div>
          <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block">User Authorization</span>
            <span className="text-sm font-semibold text-cyan-400 flex items-center gap-1.5 mt-0.5">
              <ShieldCheck className="w-3.5 h-3.5" /> {status?.user_status || 'Authorized'}
            </span>
          </div>
          <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block">Backend Link</span>
            <span className="text-sm font-semibold text-indigo-400 flex items-center gap-1.5 mt-0.5">
              <Layers className="w-3.5 h-3.5" /> {status?.backend_status || 'Connected'}
            </span>
          </div>
          <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block">Host Platform</span>
            <span className="text-sm font-semibold text-slate-200 truncate block mt-0.5">
              {status?.platform || 'Windows 11'}
            </span>
          </div>
        </div>
      </div>

      {/* 2. Real-time Telemetry Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-900/60 border border-slate-800/80 p-4 rounded-xl flex items-center gap-4">
          <div className="p-3 bg-cyan-500/10 text-cyan-400 rounded-xl border border-cyan-500/20">
            <Cpu className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-slate-400">CPU Activity</span>
            <div className="text-xl font-bold text-slate-100">{metrics?.cpu_percent ?? 12.5}%</div>
            <span className="text-[11px] text-emerald-400 font-medium">Optimal</span>
          </div>
        </div>

        <div className="bg-slate-900/60 border border-slate-800/80 p-4 rounded-xl flex items-center gap-4">
          <div className="p-3 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/20">
            <HardDrive className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-slate-400">RAM Allocation</span>
            <div className="text-xl font-bold text-slate-100">{metrics?.ram_used_gb ?? 7.6} GB</div>
            <span className="text-[11px] text-slate-400 font-medium">{metrics?.ram_percent ?? 48}% of {metrics?.ram_total_gb ?? 16} GB</span>
          </div>
        </div>

        <div className="bg-slate-900/60 border border-slate-800/80 p-4 rounded-xl flex items-center gap-4">
          <div className="p-3 bg-emerald-500/10 text-emerald-400 rounded-xl border border-emerald-500/20">
            <Battery className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-slate-400">Power Status</span>
            <div className="text-xl font-bold text-slate-100">{metrics?.battery || 'AC Power'}</div>
            <span className="text-[11px] text-emerald-400 font-medium">Connected</span>
          </div>
        </div>

        <div className="bg-slate-900/60 border border-slate-800/80 p-4 rounded-xl flex items-center gap-4">
          <div className="p-3 bg-purple-500/10 text-purple-400 rounded-xl border border-purple-500/20">
            <Monitor className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-slate-400">Device Node</span>
            <div className="text-lg font-bold text-slate-100 truncate max-w-[150px]">{metrics?.hostname || 'Host PC'}</div>
            <span className="text-[11px] text-cyan-400 font-medium">Local Session</span>
          </div>
        </div>
      </div>

      {/* 3. Action Execution Verification Feedback */}
      {lastActionResult && (
        <div className={`p-4 rounded-xl border transition-all ${
          lastActionResult.success 
            ? 'bg-emerald-950/40 border-emerald-500/30 text-emerald-200' 
            : lastActionResult.pending_confirmation
            ? 'bg-amber-950/40 border-amber-500/30 text-amber-200'
            : 'bg-rose-950/40 border-rose-500/30 text-rose-200'
        }`}>
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-2">
              <Terminal className="w-4 h-4" />
              <span className="font-semibold text-sm">Action Execution Response:</span>
              <span className="text-xs font-mono uppercase px-2 py-0.5 rounded bg-black/40">
                {lastActionResult.success ? 'SUCCESS' : (lastActionResult.pending_confirmation ? 'CONFIRMATION REQUIRED' : 'FAILED')}
              </span>
            </div>
            <button onClick={() => setLastActionResult(null)} className="text-xs opacity-70 hover:opacity-100">Dismiss</button>
          </div>
          <p className="text-sm mt-1 font-mono text-slate-300">
            {lastActionResult.output || lastActionResult.message || lastActionResult.error || 'Action dispatched.'}
          </p>
        </div>
      )}

      {/* NOTTY Background Desktop Assistant Hub */}
      <div className="bg-gradient-to-br from-purple-950/40 via-slate-900/90 to-indigo-950/40 border border-purple-500/30 rounded-2xl p-6 shadow-2xl backdrop-blur-md relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-purple-500/20 text-purple-300 rounded-xl border border-purple-500/40 shadow-inner">
              <Radio className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-lg font-bold text-slate-100">NOTTY — Genuine Background Voice Assistant</h3>
                <span className="px-2 py-0.5 text-[11px] font-mono rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/40">
                  {nottyStatus?.state || 'LISTENING_FOR_WAKE_WORD'}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Say <strong className="text-purple-300">"Hey Notty"</strong> anywhere on your PC — responds with <strong className="text-emerald-300">"Yes boss."</strong> and executes allowlisted actions.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              onClick={handleToggleWakeWord}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold border flex items-center gap-1.5 transition ${
                nottyStatus?.wake_word_enabled
                  ? 'bg-emerald-500/20 border-emerald-500/40 text-emerald-300 hover:bg-emerald-500/30'
                  : 'bg-slate-800 border-slate-700 text-slate-400 hover:bg-slate-700'
              }`}
            >
              {nottyStatus?.wake_word_enabled ? <Mic className="w-3.5 h-3.5" /> : <MicOff className="w-3.5 h-3.5" />}
              Wake Word: {nottyStatus?.wake_word_enabled ? 'ON' : 'OFF'}
            </button>

            <button
              onClick={handleToggleStartup}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold border flex items-center gap-1.5 transition ${
                nottyStatus?.startup_enabled
                  ? 'bg-cyan-500/20 border-cyan-500/40 text-cyan-300 hover:bg-cyan-500/30'
                  : 'bg-slate-800 border-slate-700 text-slate-400 hover:bg-slate-700'
              }`}
            >
              <Power className="w-3.5 h-3.5" />
              Windows Auto-Start: {nottyStatus?.startup_enabled ? 'Active' : 'Disabled'}
            </button>

            <button
              onClick={handleTestMic}
              disabled={testingMic}
              className="px-3.5 py-1.5 bg-indigo-500/20 hover:bg-indigo-500/30 border border-indigo-500/40 text-indigo-300 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition"
            >
              <Sparkles className={`w-3.5 h-3.5 ${testingMic ? 'animate-spin' : ''}`} />
              {testingMic ? 'Testing...' : `Mic: ${nottyStatus?.microphone_status || 'Ready'}`}
            </button>
          </div>
        </div>

        {/* Quick Notty Command Trigger */}
        <form onSubmit={handleSendNottyCommand} className="mt-4 pt-4 border-t border-purple-500/20 flex gap-2">
          <input
            type="text"
            value={nottyInput}
            onChange={(e) => setNottyInput(e.target.value)}
            placeholder='Test Notty directly: "Hey Notty, Open Chrome" or "Volume up"'
            className="flex-1 bg-slate-950/80 border border-purple-500/30 rounded-xl px-4 py-2 text-xs text-slate-200 focus:outline-none focus:border-purple-400 placeholder:text-slate-500"
          />
          <button
            type="submit"
            className="px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-purple-900/30 transition"
          >
            Send to Notty
          </button>
        </form>
      </div>

      {/* 4. Interactive Controller Decks */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Applications Controller */}
        <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-slate-200 font-semibold">
              <AppWindow className="w-5 h-5 text-cyan-400" />
              <span>Applications</span>
            </div>
            <span className="text-xs text-slate-400">Direct Launch</span>
          </div>

          <div className="grid grid-cols-2 gap-2.5">
            <button
              onClick={() => runAction('open_application', 'Chrome')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">Google Chrome</div>
              <div className="text-xs text-slate-400">Launch Browser</div>
            </button>

            <button
              onClick={() => runAction('open_application', 'VS Code')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">VS Code</div>
              <div className="text-xs text-slate-400">Open IDE</div>
            </button>

            <button
              onClick={() => runAction('open_application', 'Spotify')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">Spotify</div>
              <div className="text-xs text-slate-400">Music App</div>
            </button>

            <button
              onClick={() => runAction('open_application', 'Notepad')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">Notepad</div>
              <div className="text-xs text-slate-400">Text Editor</div>
            </button>

            <button
              onClick={() => runAction('open_folder', 'PyroAlert')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">Project Folder</div>
              <div className="text-xs text-slate-400">Explorer: PyroAlert</div>
            </button>

            <button
              onClick={() => runAction('open_file', 'pyroalert_report.txt')}
              className="p-3 bg-slate-800/60 hover:bg-cyan-500/10 hover:border-cyan-500/40 border border-slate-700/60 rounded-xl text-left transition group"
            >
              <div className="text-sm font-medium text-slate-200 group-hover:text-cyan-300">PyroAlert Report</div>
              <div className="text-xs text-slate-400">View Document</div>
            </button>
          </div>
        </div>

        {/* Media & Master Volume Controller */}
        <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-slate-200 font-semibold">
              <PlayCircle className="w-5 h-5 text-indigo-400" />
              <span>Media & Audio Control</span>
            </div>
            <span className="text-xs text-slate-400">Native Driver</span>
          </div>

          {/* Transport Controls */}
          <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800 flex items-center justify-center gap-3">
            <button
              onClick={() => runAction('media_previous')}
              className="p-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl transition"
              title="Previous Track"
            >
              <SkipBack className="w-4 h-4" />
            </button>

            <button
              onClick={() => runAction('play_media', 'project video')}
              className="p-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl shadow-lg shadow-indigo-600/30 transition"
              title="Play Project Video / Music"
            >
              <Play className="w-5 h-5" />
            </button>

            <button
              onClick={() => runAction('media_pause')}
              className="p-3 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl transition"
              title="Pause"
            >
              <Pause className="w-5 h-5" />
            </button>

            <button
              onClick={() => runAction('media_resume')}
              className="p-3 bg-slate-800 hover:bg-slate-700 text-emerald-400 rounded-xl transition"
              title="Resume"
            >
              <Play className="w-5 h-5" />
            </button>

            <button
              onClick={() => runAction('media_next')}
              className="p-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl transition"
              title="Next Track"
            >
              <SkipForward className="w-4 h-4" />
            </button>
          </div>

          {/* Volume Deck */}
          <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800 space-y-3">
            <span className="text-xs text-slate-400 font-medium block">Hardware Volume Adjustment</span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => runAction('volume_down', undefined, { steps: 5 })}
                className="flex-1 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl text-xs font-semibold flex items-center justify-center gap-1.5 transition"
              >
                <Volume1 className="w-4 h-4" /> Vol Down (-10%)
              </button>

              <button
                onClick={() => runAction('volume_up', undefined, { steps: 5 })}
                className="flex-1 py-2.5 bg-cyan-600/80 hover:bg-cyan-500 text-white rounded-xl text-xs font-semibold flex items-center justify-center gap-1.5 transition"
              >
                <Volume2 className="w-4 h-4" /> Vol Up (+10%)
              </button>

              <button
                onClick={() => runAction('volume_mute')}
                className="p-2.5 bg-slate-800 hover:bg-rose-500/20 text-rose-400 rounded-xl transition"
                title="Mute/Unmute"
              >
                <VolumeX className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Browser & System Controls */}
        <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-slate-200 font-semibold">
              <Globe className="w-5 h-5 text-emerald-400" />
              <span>Browser & Security</span>
            </div>
            <span className="text-xs text-slate-400">Safe Dispatch</span>
          </div>

          {/* Web Search */}
          <div className="space-y-1.5">
            <label className="text-xs text-slate-400">Search Web</label>
            <div className="flex gap-2">
              <input
                type="text"
                value={customSearch}
                onChange={(e) => setCustomSearch(e.target.value)}
                placeholder="e.g. Transformer architecture"
                className="flex-1 px-3 py-2 bg-slate-950/60 border border-slate-700/60 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && customSearch) {
                    runAction('search_web', customSearch);
                    setCustomSearch('');
                  }
                }}
              />
              <button
                onClick={() => {
                  if (customSearch) {
                    runAction('search_web', customSearch);
                    setCustomSearch('');
                  }
                }}
                className="px-3 py-2 bg-emerald-600/80 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold transition"
              >
                Search
              </button>
            </div>
          </div>

          {/* Open URL */}
          <div className="space-y-1.5">
            <label className="text-xs text-slate-400">Open URL</label>
            <div className="flex gap-2">
              <input
                type="text"
                value={customUrl}
                onChange={(e) => setCustomUrl(e.target.value)}
                placeholder="https://youtube.com"
                className="flex-1 px-3 py-2 bg-slate-950/60 border border-slate-700/60 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && customUrl) {
                    runAction('open_browser', customUrl);
                    setCustomUrl('');
                  }
                }}
              />
              <button
                onClick={() => {
                  if (customUrl) {
                    runAction('open_browser', customUrl);
                    setCustomUrl('');
                  }
                }}
                className="px-3 py-2 bg-indigo-600/80 hover:bg-indigo-500 text-white rounded-xl text-xs font-semibold transition"
              >
                Open
              </button>
            </div>
          </div>

          {/* Security Action: Lock Computer */}
          <div className="pt-2 border-t border-slate-800">
            <button
              onClick={() => runAction('lock_computer')}
              className="w-full py-2.5 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 border border-rose-500/30 rounded-xl text-xs font-semibold flex items-center justify-center gap-2 transition"
            >
              <Lock className="w-4 h-4" /> Lock Workstation (Requires Confirm)
            </button>
          </div>
        </div>

      </div>

      {/* 5. Media Intelligence Library Explorer */}
      <div className="bg-slate-900/60 border border-slate-800 p-6 rounded-2xl space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-bold text-slate-200 flex items-center gap-2">
              <PlayCircle className="w-5 h-5 text-cyan-400" />
              Local Media Intelligence Index
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Configured audio/video files indexed for natural language media commands
            </p>
          </div>
          <span className="text-xs text-slate-400 bg-slate-800 px-3 py-1 rounded-full">
            {mediaList.length} Media Item{mediaList.length === 1 ? '' : 's'} Indexed
          </span>
        </div>

        {mediaList.length === 0 ? (
          <div className="text-center py-8 text-slate-500 text-sm">
            No local media files indexed yet. Default sample files have been placed in sandbox/media.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {mediaList.map((item, idx) => (
              <div key={idx} className="bg-slate-950/60 border border-slate-800/80 p-3.5 rounded-xl flex items-center justify-between group hover:border-cyan-500/30 transition">
                <div className="min-w-0 flex-1 pr-3">
                  <div className="text-sm font-medium text-slate-200 truncate">{item.name}</div>
                  <div className="text-xs text-slate-400 flex items-center gap-2 mt-0.5">
                    <span className="uppercase text-[10px] font-mono px-1.5 py-0.2 rounded bg-slate-800 text-slate-300">
                      {item.type}
                    </span>
                    <span>{item.size_mb} MB</span>
                  </div>
                </div>
                <button
                  onClick={() => runAction('play_media', item.name)}
                  className="p-2.5 bg-cyan-500/10 hover:bg-cyan-500 text-cyan-300 hover:text-white rounded-lg transition"
                  title={`Play ${item.name}`}
                >
                  <Play className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
