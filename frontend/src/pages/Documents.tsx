import React, { useState, useEffect } from 'react';
import { FileText, Upload, Trash2, Search, Cpu, CheckCircle2, RefreshCw } from 'lucide-react';
import { fetchDocuments, uploadDocument, searchDocuments, deleteDocument } from '../api/client';
import { DocumentItem, DocumentSearchResult } from '../types';

export const DocumentsPage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [uploading, setUploading] = useState(false);
  const [ragQuery, setRagQuery] = useState('');
  const [ragResults, setRagResults] = useState<DocumentSearchResult[]>([]);
  const [searching, setSearching] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    setLoading(true);
    try {
      const list = await fetchDocuments();
      setDocuments(list);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];

    setUploading(true);
    try {
      await uploadDocument(file);
      loadDocuments();
    } catch (e: any) {
      alert(e.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await deleteDocument(id);
      loadDocuments();
    } catch (e) {
      console.error(e);
    }
  };

  const handleRagSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ragQuery.trim()) return;

    setSearching(true);
    try {
      const res = await searchDocuments(ragQuery.trim());
      setRagResults(res.results);
    } catch (e) {
      console.error(e);
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="p-6 space-y-8 max-w-7xl mx-auto">
      
      {/* Upload Dropzone Header */}
      <div className="p-8 rounded-3xl bg-slate-900/80 border border-slate-800 border-dashed hover:border-blue-500/50 transition-all text-center space-y-4 shadow-xl">
        <div className="w-14 h-14 rounded-2xl bg-blue-500/10 text-blue-400 border border-blue-500/20 flex items-center justify-center mx-auto">
          <Upload className="w-7 h-7" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-slate-100">Upload Project Reports & Documents</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto">
            Supports PDF, DOCX, TXT, and Markdown files. Automatic text extraction, chunking, and TF-IDF similarity vector indexing.
          </p>
        </div>

        <label className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-slate-950 font-bold text-xs shadow-lg shadow-blue-500/20 cursor-pointer transition-all">
          <Upload className="w-4 h-4" />
          <span>{uploading ? 'Parsing & Indexing Document...' : 'Choose File to Upload'}</span>
          <input type="file" accept=".pdf,.docx,.txt,.md" onChange={handleFileUpload} className="hidden" />
        </label>
      </div>

      {/* RAG Vector Search Sandbox */}
      <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
        <div className="flex items-center space-x-2">
          <Cpu className="w-5 h-5 text-blue-400" />
          <h3 className="text-base font-bold text-slate-100">RAG Vector Query Test Workbench</h3>
        </div>

        <form onSubmit={handleRagSearch} className="flex items-center space-x-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3.5" />
            <input
              type="text"
              placeholder="e.g. What is the problem statement in my project report?"
              value={ragQuery}
              onChange={(e) => setRagQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-3 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500/60"
            />
          </div>
          <button
            type="submit"
            disabled={searching || !ragQuery.trim()}
            className="px-5 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs transition-all flex items-center space-x-1.5 shrink-0"
          >
            {searching ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
            <span>Vector Search</span>
          </button>
        </form>

        {ragResults.length > 0 && (
          <div className="space-y-3 pt-2">
            <span className="text-xs font-mono text-blue-400 font-bold uppercase tracking-wider">Top Relevant Chunks Found:</span>
            {ragResults.map((r, idx) => (
              <div key={idx} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between text-slate-400 font-mono">
                  <span className="font-bold text-blue-400">{r.filename} (Chunk #{r.chunk_index})</span>
                  <span>Similarity Score: {(r.score * 100).toFixed(1)}%</span>
                </div>
                <p className="text-slate-200 leading-relaxed italic font-serif bg-slate-900/60 p-3 rounded-lg border border-slate-800/80">
                  "{r.content}"
                </p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Indexed Documents Table */}
      <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <FileText className="w-5 h-5 text-cyan-400" />
            <h3 className="text-base font-bold text-slate-100">Indexed Knowledge Documents</h3>
          </div>
          <span className="text-xs font-mono text-slate-400">{documents.length} File(s)</span>
        </div>

        {loading ? (
          <div className="p-8 text-center text-slate-500 text-xs">Loading documents...</div>
        ) : documents.length === 0 ? (
          <div className="p-8 text-center rounded-xl bg-slate-950/40 border border-slate-800 text-xs text-slate-400">
            No documents uploaded yet. Upload your report or project document above to test RAG search!
          </div>
        ) : (
          <div className="divide-y divide-slate-800/80">
            {documents.map((doc) => (
              <div key={doc.id} className="py-4 flex items-center justify-between text-xs">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-xl bg-slate-800 text-blue-400 border border-slate-700">
                    <FileText className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-200 text-sm">{doc.filename}</h4>
                    <p className="text-slate-400 font-mono text-[11px] mt-0.5">
                      Type: <span className="uppercase text-cyan-400">{doc.file_type}</span> | Size: {(doc.file_size / 1024).toFixed(1)} KB | Chunks: {doc.chunk_count}
                    </p>
                  </div>
                </div>

                <div className="flex items-center space-x-3">
                  <span className="px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-mono text-[10px] font-bold">
                    INDEXED
                  </span>
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="p-2 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition-all"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
