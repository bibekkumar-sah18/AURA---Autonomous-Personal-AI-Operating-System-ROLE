import React, { useState, useEffect } from 'react';
import { Bell, Plus, Clock, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';
import { fetchReminders, createReminder, cancelReminder } from '../api/client';
import { ReminderItem } from '../types';

export const RemindersPage: React.FC = () => {
  const [reminders, setReminders] = useState<ReminderItem[]>([]);
  const [titleInput, setTitleInput] = useState('');
  const [dueInput, setDueInput] = useState('');
  const [descInput, setDescInput] = useState('');
  const [isAdding, setIsAdding] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadReminders();
  }, []);

  const loadReminders = async () => {
    setLoading(true);
    try {
      const list = await fetchReminders();
      setReminders(list);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!titleInput.trim()) return;

    // Default due time to tomorrow 9 AM if not provided
    const targetDue = dueInput ? new Date(dueInput).toISOString() : new Date(Date.now() + 86400000).toISOString();

    try {
      await createReminder(titleInput.trim(), targetDue, descInput.trim());
      setTitleInput('');
      setDueInput('');
      setDescInput('');
      setIsAdding(false);
      loadReminders();
    } catch (e) {
      console.error(e);
    }
  };

  const handleCancel = async (id: number) => {
    try {
      await cancelReminder(id);
      loadReminders();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-slate-900/80 border border-slate-800 p-6 rounded-2xl">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
            <Bell className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-100">Reminders & Notifications Engine</h2>
            <p className="text-xs text-slate-400">Background scheduler handles one-time and recurring alarms.</p>
          </div>
        </div>

        <button
          onClick={() => setIsAdding(!isAdding)}
          className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-purple-500 to-indigo-500 hover:from-purple-400 hover:to-indigo-400 text-slate-950 font-bold text-xs shadow-lg shadow-purple-500/20 flex items-center space-x-2 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>New Reminder</span>
        </button>
      </div>

      {/* Add Reminder Form */}
      {isAdding && (
        <form onSubmit={handleCreate} className="p-5 rounded-2xl bg-slate-900 border border-purple-500/30 space-y-4 animate-fadeIn">
          <h3 className="text-sm font-bold text-purple-300">Schedule New Reminder</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-slate-400 block mb-1">Reminder Title</label>
              <input
                type="text"
                placeholder="e.g. Submit project status report"
                value={titleInput}
                onChange={(e) => setTitleInput(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-purple-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-400 block mb-1">Due Date & Time</label>
              <input
                type="datetime-local"
                value={dueInput}
                onChange={(e) => setDueInput(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-purple-500 focus:outline-none"
              />
            </div>
          </div>
          <div className="flex justify-end space-x-2">
            <button type="button" onClick={() => setIsAdding(false)} className="px-4 py-2 rounded-xl text-xs text-slate-400 hover:text-slate-200">
              Cancel
            </button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold text-xs shadow-md">
              Save Reminder
            </button>
          </div>
        </form>
      )}

      {/* Reminders Timeline */}
      {loading ? (
        <div className="p-12 text-center text-slate-500 text-xs">Loading scheduled reminders...</div>
      ) : reminders.length === 0 ? (
        <div className="p-12 text-center rounded-2xl bg-slate-900/60 border border-slate-800 text-slate-400 text-xs">
          No reminders currently scheduled. Ask AURA: "Remind me tomorrow at 9 AM to submit my report".
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {reminders.map((r) => (
            <div key={r.id} className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-3">
              <div className="flex items-center justify-between">
                <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase ${
                  r.status === 'triggered' ? 'bg-amber-500/10 text-amber-400 border border-amber-500/30' :
                  r.status === 'cancelled' ? 'bg-rose-500/10 text-rose-400 border border-rose-500/30' :
                  'bg-purple-500/10 text-purple-400 border border-purple-500/30'
                }`}>
                  {r.status}
                </span>

                {r.status === 'pending' && (
                  <button
                    onClick={() => handleCancel(r.id)}
                    className="text-slate-500 hover:text-rose-400 text-xs font-semibold"
                  >
                    Cancel
                  </button>
                )}
              </div>

              <div>
                <h4 className="text-base font-bold text-slate-100">{r.title}</h4>
                <p className="text-xs font-mono text-slate-400 flex items-center space-x-1 mt-1">
                  <Clock className="w-3.5 h-3.5 text-purple-400" />
                  <span>{new Date(r.due_at).toLocaleString()}</span>
                </p>
              </div>

            </div>
          ))}
        </div>
      )}

    </div>
  );
};
