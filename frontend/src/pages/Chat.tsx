import React, { useState, useEffect, useRef } from 'react';
import { 
  Send, Bot, User, Brain, FileText, Wrench, 
  AlertTriangle, ShieldCheck, Sparkles, RefreshCw, CheckCircle2 
} from 'lucide-react';
import { sendChatMessage, fetchConversations, fetchMessages } from '../api/client';
import { Message, Conversation } from '../types';

interface ChatProps {
  onPendingConfirmation: (toolInfo: any) => void;
  voiceInputText?: string;
  onSetLastAiResponse?: (text: string) => void;
}

export const ChatPage: React.FC<ChatProps> = ({
  onPendingConfirmation,
  voiceInputText,
  onSetLastAiResponse
}) => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<number | undefined>(undefined);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [useRag, setUseRag] = useState(true);
  const [useMemory, setUseMemory] = useState(true);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    if (voiceInputText) {
      setInputText(voiceInputText);
    }
  }, [voiceInputText]);

  const loadConversations = async () => {
    try {
      const list = await fetchConversations();
      setConversations(list);
      if (list.length > 0 && !activeConvId) {
        setActiveConvId(list[0].id);
        loadMessages(list[0].id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const loadMessages = async (convId: number) => {
    try {
      const msgs = await fetchMessages(convId);
      setMessages(msgs);
      scrollToBottom();
    } catch (e) {
      console.error(e);
    }
  };

  const scrollToBottom = () => {
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, 100);
  };

  const handleSend = async (textOverride?: string) => {
    const textToSend = textOverride || inputText;
    if (!textToSend.trim() || loading) return;

    setInputText('');
    setLoading(true);

    // Optimistic user message
    const tempUserMsg: Message = {
      sender: 'user',
      content: textToSend,
      created_at: new Date().toISOString()
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    scrollToBottom();

    try {
      const res = await sendChatMessage(textToSend, activeConvId, useRag, useMemory);
      setActiveConvId(res.conversation_id);
      
      const assistantMsg: Message = {
        conversation_id: res.conversation_id,
        sender: 'assistant',
        content: res.reply,
        tool_calls: JSON.stringify(res.tool_calls),
        tool_results: JSON.stringify(res.tool_results),
        citations: JSON.stringify(res.citations),
        created_at: new Date().toISOString()
      };

      setMessages((prev) => [...prev, assistantMsg]);
      if (onSetLastAiResponse) {
        onSetLastAiResponse(res.reply);
      }

      if (res.pending_confirmation) {
        onPendingConfirmation(res.pending_confirmation);
      }

      loadConversations();
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          content: 'Error: Failed to connect to AURA core server.',
          created_at: new Date().toISOString()
        }
      ]);
    } finally {
      setLoading(false);
      scrollToBottom();
    }
  };

  return (
    <div className="flex h-[calc(100vh-80px)] overflow-hidden">
      
      {/* Conversations Sidebar */}
      <div className="w-64 bg-slate-900/60 border-r border-slate-800 p-4 space-y-4 hidden md:block">
        <button
          onClick={() => {
            setActiveConvId(undefined);
            setMessages([]);
          }}
          className="w-full py-2.5 px-3 rounded-xl bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 text-xs font-semibold flex items-center justify-center space-x-2 transition-all shadow-sm"
        >
          <Sparkles className="w-4 h-4" />
          <span>New Chat Session</span>
        </button>

        <div className="space-y-1 overflow-y-auto max-h-[calc(100vh-180px)]">
          <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 font-bold px-2 block mb-2">History</span>
          {conversations.map((c) => (
            <button
              key={c.id}
              onClick={() => {
                setActiveConvId(c.id);
                loadMessages(c.id);
              }}
              className={`w-full text-left px-3 py-2.5 rounded-xl text-xs truncate transition-all ${
                activeConvId === c.id 
                  ? 'bg-slate-800 text-cyan-300 font-medium border border-slate-700' 
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/80'
              }`}
            >
              {c.title}
            </button>
          ))}
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col justify-between bg-slate-950/40">
        
        {/* Top Feature Toggles */}
        <div className="px-6 py-3 border-b border-slate-800/80 bg-slate-900/40 flex items-center justify-between text-xs">
          <div className="flex items-center space-x-4">
            <label className="flex items-center space-x-2 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={useMemory}
                onChange={(e) => setUseMemory(e.target.checked)}
                className="rounded bg-slate-900 border-slate-700 text-cyan-500 focus:ring-0"
              />
              <Brain className={`w-3.5 h-3.5 ${useMemory ? 'text-cyan-400' : 'text-slate-500'}`} />
              <span className={useMemory ? 'text-slate-200 font-medium' : 'text-slate-500'}>Personal Memory Context</span>
            </label>

            <label className="flex items-center space-x-2 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={useRag}
                onChange={(e) => setUseRag(e.target.checked)}
                className="rounded bg-slate-900 border-slate-700 text-blue-500 focus:ring-0"
              />
              <FileText className={`w-3.5 h-3.5 ${useRag ? 'text-blue-400' : 'text-slate-500'}`} />
              <span className={useRag ? 'text-slate-200 font-medium' : 'text-slate-500'}>Document RAG Ingestion</span>
            </label>
          </div>

          <div className="flex items-center space-x-1 text-slate-400 font-mono text-[11px]">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Sandboxed & Encrypted</span>
          </div>
        </div>

        {/* Message Stream */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto space-y-4">
              <div className="p-4 rounded-2xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
                <Bot className="w-10 h-10 animate-pulse" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-slate-100">AURA AI Assistant Ready</h3>
                <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                  Type a command, ask questions about uploaded documents, plan multi-step tasks, or schedule reminders.
                </p>
              </div>
            </div>
          ) : (
            messages.map((m, idx) => {
              const isUser = m.sender === 'user';
              let citationsList = [];
              let toolResultsList = [];
              try {
                if (m.citations) citationsList = JSON.parse(m.citations);
                if (m.tool_results) toolResultsList = JSON.parse(m.tool_results);
              } catch (e) {}

              return (
                <div key={idx} className={`flex items-start space-x-3 ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
                  <div className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 ${
                    isUser ? 'bg-gradient-to-tr from-cyan-500 to-blue-600 text-slate-950' : 'bg-slate-900 border border-cyan-500/30 text-cyan-400'
                  }`}>
                    {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                  </div>

                  <div className={`max-w-2xl rounded-2xl p-4 text-sm leading-relaxed ${
                    isUser 
                      ? 'bg-gradient-to-r from-cyan-600 to-blue-600 text-white rounded-tr-none shadow-md shadow-cyan-600/10' 
                      : 'bg-slate-900/90 border border-slate-800 text-slate-200 rounded-tl-none space-y-3'
                  }`}>
                    <p className="whitespace-pre-wrap">{m.content}</p>

                    {/* Tool Execution Badges */}
                    {toolResultsList.length > 0 && (
                      <div className="pt-2 border-t border-slate-800 space-y-1.5">
                        <span className="text-[10px] font-mono text-cyan-400 uppercase tracking-wider font-semibold flex items-center space-x-1">
                          <Wrench className="w-3 h-3" />
                          <span>Computer Tools Executed:</span>
                        </span>
                        {toolResultsList.map((tr: any, tIdx: number) => (
                          <div key={tIdx} className="bg-slate-950/80 p-2 rounded-lg text-xs font-mono text-cyan-300 border border-slate-800/80 flex items-center space-x-2">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                            <span>{tr.output || JSON.stringify(tr)}</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Citations / Sources */}
                    {citationsList.length > 0 && (
                      <div className="pt-2 border-t border-slate-800 space-y-1.5">
                        <span className="text-[10px] font-mono text-blue-400 uppercase tracking-wider font-semibold flex items-center space-x-1">
                          <FileText className="w-3 h-3" />
                          <span>Source Citations:</span>
                        </span>
                        {citationsList.map((c: any, cIdx: number) => (
                          <div key={cIdx} className="bg-slate-950/80 p-2 rounded-lg text-xs font-mono text-slate-300 border border-slate-800">
                            <span className="text-blue-400 font-bold">{c.filename}</span> (Chunk #{c.chunk_index}): "{c.snippet}"
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              );
            })
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Bar */}
        <div className="p-4 border-t border-slate-800/80 bg-slate-900/60 backdrop-blur-md">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            className="flex items-center space-x-3 max-w-4xl mx-auto"
          >
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Ask AURA anything, command tools, or upload documents..."
              className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/60 focus:ring-1 focus:ring-cyan-500/60 transition-all"
            />
            <button
              type="submit"
              disabled={loading || !inputText.trim()}
              className="px-5 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 disabled:opacity-50 text-slate-950 font-bold text-sm shadow-lg shadow-cyan-500/20 transition-all flex items-center space-x-2 shrink-0"
            >
              {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              <span>Send</span>
            </button>
          </form>
        </div>

      </div>

    </div>
  );
};
