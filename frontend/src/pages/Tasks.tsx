import React, { useState, useEffect } from 'react';
import { CheckSquare, Play, XCircle, Plus, CheckCircle2, Clock, AlertTriangle, RefreshCw } from 'lucide-react';
import { fetchTasks, createTask, executeTask, cancelTask } from '../api/client';
import { TaskItem, TaskStep } from '../types';


export const TasksPage: React.FC = () => {
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [titleInput, setTitleInput] = useState('');
  const [descInput, setDescInput] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadTasks();
  }, []);

  const loadTasks = async () => {
    setLoading(true);
    try {
      const list = await fetchTasks();
      setTasks(list);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!titleInput.trim()) return;

    try {
      const task = await createTask(titleInput.trim(), descInput.trim());
      setTitleInput('');
      setDescInput('');
      setIsCreating(false);
      // Auto execute task
      await executeTask(task.id);
      loadTasks();
    } catch (e) {
      console.error(e);
    }
  };

  const handleExecute = async (taskId: number) => {
    try {
      await executeTask(taskId);
      loadTasks();
    } catch (e) {
      console.error(e);
    }
  };

  const handleCancel = async (taskId: number) => {
    try {
      await cancelTask(taskId);
      loadTasks();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="p-6 space-y-8 max-w-7xl mx-auto">
      
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-slate-900/80 border border-slate-800 p-6 rounded-2xl">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
            <CheckSquare className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-100">Autonomous Multi-step Task Planner</h2>
            <p className="text-xs text-slate-400">AURA decomposes complex goals into explicit, permission-checked sub-tasks.</p>
          </div>
        </div>

        <button
          onClick={() => setIsCreating(!isCreating)}
          className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-500 to-cyan-500 hover:from-indigo-400 hover:to-cyan-400 text-slate-950 font-bold text-xs shadow-lg shadow-indigo-500/20 flex items-center space-x-2 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>New Multi-step Goal</span>
        </button>
      </div>

      {/* New Task Form */}
      {isCreating && (
        <form onSubmit={handleCreateTask} className="p-5 rounded-2xl bg-slate-900 border border-indigo-500/30 space-y-4 animate-fadeIn">
          <h3 className="text-sm font-bold text-indigo-300">Create Multi-step Execution Goal</h3>
          <div className="space-y-3">
            <div>
              <label className="text-xs text-slate-400 block mb-1">Goal Title</label>
              <input
                type="text"
                placeholder="e.g. Analyze my project report and create five presentation points"
                value={titleInput}
                onChange={(e) => setTitleInput(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-indigo-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-400 block mb-1">Optional Details</label>
              <input
                type="text"
                placeholder="Additional instructions..."
                value={descInput}
                onChange={(e) => setDescInput(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:border-indigo-500 focus:outline-none"
              />
            </div>
          </div>
          <div className="flex justify-end space-x-2">
            <button type="button" onClick={() => setIsCreating(false)} className="px-4 py-2 rounded-xl text-xs text-slate-400 hover:text-slate-200">
              Cancel
            </button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs shadow-md">
              Launch Task
            </button>
          </div>
        </form>
      )}

      {/* Task List */}
      {loading ? (
        <div className="p-12 text-center text-slate-500 text-xs">Loading task workflows...</div>
      ) : tasks.length === 0 ? (
        <div className="p-12 text-center rounded-2xl bg-slate-900/60 border border-slate-800 text-slate-400 text-xs">
          No task workflows currently active. Click "New Multi-step Goal" to start!
        </div>
      ) : (
        <div className="space-y-6">
          {tasks.map((task) => (
            <div key={task.id} className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-5">
              
              {/* Task Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-mono font-bold text-indigo-400">TASK #{task.id}</span>
                    <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase ${
                      task.status === 'completed' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30' :
                      task.status === 'running' ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 animate-pulse' :
                      'bg-slate-800 text-slate-400'
                    }`}>
                      {task.status}
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-slate-100 mt-1">{task.title}</h3>
                </div>

                <div className="flex items-center space-x-2">
                  {task.status !== 'completed' && task.status !== 'cancelled' && (
                    <>
                      <button
                        onClick={() => handleExecute(task.id)}
                        className="px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs flex items-center space-x-1.5 shadow-sm"
                      >
                        <Play className="w-3.5 h-3.5" />
                        <span>Run Task</span>
                      </button>
                      <button
                        onClick={() => handleCancel(task.id)}
                        className="px-3.5 py-1.5 rounded-xl bg-slate-800 hover:bg-rose-500/20 text-slate-400 hover:text-rose-400 text-xs font-semibold"
                      >
                        Cancel
                      </button>
                    </>
                  )}
                </div>
              </div>

              {/* Step Pipeline Visualization */}
              <div className="space-y-3">
                <span className="text-xs font-mono text-slate-400 uppercase tracking-wider font-semibold">Sub-task Breakdown Pipeline:</span>
                <div className="space-y-2.5">
                  {task.steps.map((step: TaskStep) => (

                    <div key={step.id} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 flex items-start justify-between text-xs">
                      <div className="flex items-start space-x-3">
                        <div className={`p-1.5 rounded-lg shrink-0 mt-0.5 ${
                          step.status === 'completed' ? 'bg-emerald-500/20 text-emerald-400' :
                          step.status === 'running' ? 'bg-cyan-500/20 text-cyan-400 animate-spin' :
                          'bg-slate-800 text-slate-500'
                        }`}>
                          {step.status === 'completed' ? <CheckCircle2 className="w-4 h-4" /> : <Clock className="w-4 h-4" />}
                        </div>
                        <div>
                          <span className="font-bold text-slate-200">Step {step.step_number}: {step.action}</span>
                          {step.output && (
                            <p className="text-[11px] font-mono text-cyan-300 mt-1 bg-slate-900 p-2 rounded border border-slate-800">
                              Output: {step.output}
                            </p>
                          )}
                        </div>
                      </div>

                      <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-900 text-slate-400 border border-slate-800 shrink-0">
                        {step.risk_level} RISK
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Final Result Output */}
              {task.result && (
                <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 space-y-2">
                  <span className="text-xs font-bold font-mono text-emerald-400 uppercase tracking-wider">Final Output Generated:</span>
                  <pre className="text-xs text-slate-200 font-mono whitespace-pre-wrap">{task.result}</pre>
                </div>
              )}

            </div>
          ))}
        </div>
      )}

    </div>
  );
};
