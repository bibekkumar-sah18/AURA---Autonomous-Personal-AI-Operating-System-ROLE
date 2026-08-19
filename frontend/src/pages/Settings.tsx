import React, { useState, useEffect } from 'react';
import { Settings as SettingsIcon, Save, Key, Cpu, Shield, Database, CheckCircle2 } from 'lucide-react';
import { fetchSettings, updateSetting, fetchSystemStatus } from '../api/client';
import { SystemStatus } from '../types';

export const SettingsPage: React.FC = () => {
  const [provider, setProvider] = useState('fallback');
  const [apiKey, setApiKey] = useState('');
  const [model, setModel] = useState('gpt-4o-mini');
  const [systemStatus, setSystemStatus] = useState<SystemStatus | undefined>(undefined);
  const [savedMessage, setSavedMessage] = useState(false);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const [stList, sysStatus] = await Promise.all([
        fetchSettings(),
        fetchSystemStatus()
      ]);
      setSystemStatus(sysStatus);
      stList.forEach((st: any) => {
        if (st.key === 'ai_provider') setProvider(st.value);
        if (st.key === 'ai_model') setModel(st.value);
        if (st.key === 'openai_api_key') setApiKey(st.value);
      });
    } catch (e) {
      console.error(e);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await updateSetting('ai_provider', provider);
      await updateSetting('ai_model', model);
      if (apiKey) {
        await updateSetting('openai_api_key', apiKey);
      }
      setSavedMessage(true);
      setTimeout(() => setSavedMessage(false), 3000);
      loadSettings();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="p-6 space-y-8 max-w-4xl mx-auto">
      
      {/* Header */}
      <div className="flex items-center space-x-3 p-6 rounded-2xl bg-slate-900/80 border border-slate-800">
        <div className="p-3 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
          <SettingsIcon className="w-6 h-6" />
        </div>
        <div>
          <h2 className="text-lg font-bold text-slate-100">System & AI Configuration</h2>
          <p className="text-xs text-slate-400">Configure local or external AI model providers and security settings.</p>
        </div>
      </div>

      {savedMessage && (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold flex items-center space-x-2 animate-fadeIn">
          <CheckCircle2 className="w-4 h-4" />
          <span>Settings saved and applied to runtime environment successfully!</span>
        </div>
      )}

      {/* AI Provider Settings Form */}
      <form onSubmit={handleSave} className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-6">
        
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider font-mono flex items-center space-x-2">
            <Cpu className="w-4 h-4" />
            <span>AI Provider Abstraction</span>
          </h3>

          <div className="space-y-3">
            <div>
              <label className="text-xs text-slate-300 font-semibold block mb-1">Active AI Provider</label>
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-cyan-500 focus:outline-none"
              >
                <option value="fallback">Offline Rule/Smart Fallback Provider (Zero API Dependency)</option>
                <option value="openai">OpenAI API (Cloud GPT Models)</option>
                <option value="local">Local AI Model (Ollama / LocalAI endpoint)</option>
              </select>
            </div>

            <div>
              <label className="text-xs text-slate-300 font-semibold block mb-1">Target Model Name</label>
              <input
                type="text"
                value={model}
                onChange={(e) => setModel(e.target.value)}
                placeholder="e.g. gpt-4o-mini or llama3"
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-cyan-500 focus:outline-none font-mono"
              />
            </div>

            <div>
              <label className="text-xs text-slate-300 font-semibold block mb-1">API Key (Optional for Local/Fallback)</label>
              <div className="relative">
                <Key className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-proj-..."
                  className="w-full pl-9 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 font-mono focus:border-cyan-500 focus:outline-none"
                />
              </div>
              <p className="text-[11px] text-slate-500 mt-1">Keys are stored securely in local SQLite database and `.env`.</p>
            </div>
          </div>
        </div>

        <div className="pt-4 border-t border-slate-800 flex justify-end">
          <button
            type="submit"
            className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-500/20 flex items-center space-x-2 transition-all"
          >
            <Save className="w-4 h-4" />
            <span>Save Configuration</span>
          </button>
        </div>

      </form>

      {/* System Metrics Info Box */}
      <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider font-mono flex items-center space-x-2">
          <Database className="w-4 h-4 text-purple-400" />
          <span>System Environment Metrics</span>
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs font-mono">
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-500 block">Database Storage</span>
            <span className="font-bold text-slate-200">{systemStatus?.database || 'SQLite'}</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-500 block">Sandbox Boundary</span>
            <span className="font-bold text-cyan-300 truncate block">{systemStatus?.sandbox_dir}</span>
          </div>
        </div>
      </div>

    </div>
  );
};
