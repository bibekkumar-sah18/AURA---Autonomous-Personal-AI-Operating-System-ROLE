import React, { useState, useEffect } from 'react';
import { ShieldCheck, ShieldAlert, Lock, Terminal, FileCode, CheckCircle2, AlertTriangle, RefreshCw } from 'lucide-react';
import { fetchAuditLogs, fetchPermissions, executeDirectTool } from '../api/client';
import { AuditLog, PermissionPolicy } from '../types';

export const SecurityPage: React.FC = () => {
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [permissions, setPermissions] = useState<PermissionPolicy[]>([]);
  const [sandboxFiles, setSandboxFiles] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [logs, perms, filesRes] = await Promise.all([
        fetchAuditLogs(),
        fetchPermissions(),
        executeDirectTool('list_files', { directory: '' })
      ]);
      setAuditLogs(logs);
      setPermissions(perms);
      if (filesRes.success && filesRes.data) {
        setSandboxFiles(filesRes.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-8 max-w-7xl mx-auto">
      
      {/* Header Banner */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-emerald-950/40 to-slate-900 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-100">Security Architecture & Audit Trails</h2>
            <p className="text-xs text-slate-400">Path traversal protection, sandboxed directory bounds, risk level policy gating.</p>
          </div>
        </div>

        <button
          onClick={loadData}
          className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold flex items-center space-x-1.5 border border-slate-700"
        >
          <RefreshCw className="w-3.5 h-3.5 text-emerald-400" />
          <span>Refresh Logs</span>
        </button>
      </div>

      {/* Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Permission Policies */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <div className="flex items-center space-x-2">
            <Lock className="w-5 h-5 text-emerald-400" />
            <h3 className="text-base font-bold text-slate-100">Tool Permission Policies</h3>
          </div>

          <div className="space-y-3">
            {permissions.map((p) => (
              <div key={p.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between text-xs">
                <div>
                  <h4 className="font-bold font-mono text-slate-200">{p.tool_name}</h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">{p.description}</p>
                </div>
                <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                  p.risk_level === 'CRITICAL' ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30' :
                  p.risk_level === 'HIGH' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' :
                  p.risk_level === 'MEDIUM' ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30' :
                  'bg-slate-800 text-slate-400'
                }`}>
                  {p.risk_level}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Sandbox Directory Explorer */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <div className="flex items-center space-x-2">
            <FileCode className="w-5 h-5 text-cyan-400" />
            <h3 className="text-base font-bold text-slate-100">Sandbox Isolation View</h3>
          </div>

          <p className="text-xs text-slate-400">
            Files stored in safe sandbox directory. Attempts to navigate outside (e.g. <code className="text-rose-400">../../</code>) trigger security blocks.
          </p>

          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
            <span className="text-[10px] font-mono text-slate-500 uppercase tracking-wider font-bold block">Sandbox Directory Items:</span>
            {sandboxFiles.length === 0 ? (
              <p className="text-xs text-slate-500 italic">No files in sandbox.</p>
            ) : (
              sandboxFiles.map((file, idx) => (
                <div key={idx} className="p-2 rounded bg-slate-900 text-xs font-mono text-cyan-300 flex items-center justify-between border border-slate-800">
                  <span>{file.name}</span>
                  <span className="text-slate-500 text-[10px]">{file.size_bytes ? `${file.size_bytes} B` : 'DIR'}</span>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Real-time Audit Logs Stream */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4 lg:col-span-3">
          <div className="flex items-center space-x-2">
            <Terminal className="w-5 h-5 text-amber-400" />
            <h3 className="text-base font-bold text-slate-100">Live Security Audit Stream</h3>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-slate-950 text-slate-400 uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="p-3">Timestamp</th>
                  <th className="p-3">Action</th>
                  <th className="p-3">Tool</th>
                  <th className="p-3">Risk Level</th>
                  <th className="p-3">Status</th>
                  <th className="p-3">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {auditLogs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-950/40">
                    <td className="p-3 text-slate-400">{new Date(log.timestamp).toLocaleTimeString()}</td>
                    <td className="p-3 font-bold text-slate-200">{log.action}</td>
                    <td className="p-3 text-cyan-400">{log.tool_name || '-'}</td>
                    <td className="p-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        log.risk_level === 'CRITICAL' ? 'bg-rose-500/20 text-rose-400' :
                        log.risk_level === 'HIGH' ? 'bg-amber-500/20 text-amber-400' :
                        'bg-slate-800 text-slate-400'
                      }`}>
                        {log.risk_level}
                      </span>
                    </td>
                    <td className="p-3">
                      <span className={`font-bold ${
                        log.status === 'SUCCESS' ? 'text-emerald-400' :
                        log.status === 'CONFIRMATION_REQUESTED' ? 'text-amber-400' :
                        'text-rose-400'
                      }`}>
                        {log.status}
                      </span>
                    </td>
                    <td className="p-3 text-slate-300 max-w-xs truncate">{log.details || log.target || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

      </div>

    </div>
  );
};
