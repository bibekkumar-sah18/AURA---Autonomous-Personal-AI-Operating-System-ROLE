import React from 'react';
import { AlertTriangle, ShieldAlert, CheckCircle, XCircle } from 'lucide-react';

interface ConfirmationModalProps {
  isOpen: boolean;
  toolName: string;
  toolArgs: any;
  riskLevel: string;
  message: string;
  onConfirm: () => void;
  onDecline: () => void;
}

export const ConfirmationModal: React.FC<ConfirmationModalProps> = ({
  isOpen,
  toolName,
  toolArgs,
  riskLevel,
  message,
  onConfirm,
  onDecline
}) => {
  if (!isOpen) return null;

  const isCritical = riskLevel === 'CRITICAL';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-fadeIn">
      <div className="w-full max-w-lg overflow-hidden rounded-2xl bg-slate-900 border border-amber-500/30 shadow-2xl shadow-amber-500/10 text-slate-100 p-6 space-y-5">
        
        {/* Header */}
        <div className="flex items-center space-x-3 text-amber-400 border-b border-slate-800 pb-4">
          <div className={`p-3 rounded-xl ${isCritical ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30' : 'bg-amber-500/20 border border-amber-500/30'}`}>
            {isCritical ? <ShieldAlert className="w-7 h-7" /> : <AlertTriangle className="w-7 h-7" />}
          </div>
          <div>
            <h3 className="text-xl font-bold tracking-tight">Authorization Request Required</h3>
            <p className="text-xs text-amber-400/80 font-mono mt-0.5">Risk Level: <span className="font-bold underline">{riskLevel}</span></p>
          </div>
        </div>

        {/* Details */}
        <div className="space-y-3 bg-slate-950/60 p-4 rounded-xl border border-slate-800 text-sm">
          <p className="text-slate-200 leading-relaxed font-medium">{message}</p>
          <div className="pt-2 border-t border-slate-800/80">
            <span className="text-xs text-slate-400 font-mono uppercase tracking-wider block mb-1">Target Action & Arguments:</span>
            <div className="bg-slate-900 p-3 rounded-lg font-mono text-xs text-cyan-300 overflow-x-auto border border-slate-800">
              <span className="text-slate-400">{toolName}(</span>
              {JSON.stringify(toolArgs, null, 2)}
              <span className="text-slate-400">)</span>
            </div>
          </div>
        </div>

        {/* Warning banner */}
        <div className="text-xs text-slate-400 bg-amber-500/10 border border-amber-500/20 rounded-xl p-3 flex items-start space-x-2">
          <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
          <span>AURA will only proceed after receiving your explicit confirmation. Silent deletion or execution is strictly prohibited.</span>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-end space-x-3 pt-2">
          <button
            onClick={onDecline}
            className="px-5 py-2.5 rounded-xl font-medium text-sm text-slate-300 bg-slate-800 hover:bg-slate-700 transition-colors flex items-center space-x-2 border border-slate-700"
          >
            <XCircle className="w-4 h-4 text-rose-400" />
            <span>Decline Action</span>
          </button>
          <button
            onClick={onConfirm}
            className={`px-5 py-2.5 rounded-xl font-semibold text-sm text-white shadow-lg transition-all flex items-center space-x-2 ${
              isCritical 
                ? 'bg-gradient-to-r from-rose-600 to-red-600 hover:from-rose-500 hover:to-red-500 shadow-rose-600/30' 
                : 'bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-500 hover:to-orange-500 shadow-amber-600/30'
            }`}
          >
            <CheckCircle className="w-4 h-4" />
            <span>Authorize & Execute</span>
          </button>
        </div>

      </div>
    </div>
  );
};
