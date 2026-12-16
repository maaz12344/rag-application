"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

interface DocumentItem {
  document_id: string;
  filename: string;
  file_type: string;
  chunk_count: number;
}

interface SourceChunk {
  document_id: string;
  filename: string;
  chunk_index: number;
  content: string;
  distance: number | null;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceChunk[];
  isError?: boolean;
}

const SUGGESTED_QUESTIONS = [
  "Summarize the main topics in the uploaded documents.",
  "What are the key takeaways or definitions mentioned?",
  "List any important processes or steps described.",
];

export default function Home() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [expandedSources, setExpandedSources] = useState<Record<string, boolean>>(
    {}
  );

  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const chatEndRef = useRef<HTMLDivElement | null>(null);

  const fetchDocuments = useCallback(async () => {
    setLoadingDocs(true);
    try {
      const res = await fetch(`${API_BASE}/api/documents`);
      if (!res.ok) throw new Error("Failed to load documents");
      const data = await res.json();
      setDocuments(data.documents || []);
    } catch {
      setDocuments([]);
    } finally {
      setLoadingDocs(false);
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, asking]);

  const handleUploadFile = async (file: File) => {
    setUploading(true);
    setUploadStatus(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(`${API_BASE}/api/documents/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      setUploadStatus({
        type: "success",
        text: `Indexed "${data.filename}" (${data.chunk_count} chunks).`,
      });
      await fetchDocuments();
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Could not upload document.";
      setUploadStatus({ type: "error", text: message });
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  const handleDeleteDocument = async (documentId: string, filename: string) => {
    try {
      const res = await fetch(`${API_BASE}/api/documents/${documentId}`, {
        method: "DELETE",
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || "Delete failed");
      }
      setUploadStatus({
        type: "success",
        text: `Removed "${filename}".`,
      });
      await fetchDocuments();
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Failed to delete document.";
      setUploadStatus({ type: "error", text: message });
    }
  };

  const submitQuestion = async (textToAsk: string) => {
    const trimmed = textToAsk.trim();
    if (!trimmed || asking) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: trimmed,
    };

    setMessages((prev) => [...prev, userMsg]);
    setQuestion("");
    setAsking(true);

    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Failed to generate answer");
      }

      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: "assistant",
        content: data.answer,
        sources: data.sources || [],
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Unable to reach the backend server.";
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "assistant",
          content: `Error: ${message}`,
          isError: true,
        },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const toggleSources = (messageId: string) => {
    setExpandedSources((prev) => ({
      ...prev,
      [messageId]: !prev[messageId],
    }));
  };

  return (
    <div className="flex h-screen flex-col md:flex-row bg-zinc-950 text-zinc-100 overflow-hidden">
      {/* Sidebar: Document Management */}
      <aside className="w-full md:w-80 lg:w-96 shrink-0 border-b md:border-b-0 md:border-r border-zinc-800 bg-zinc-900/60 flex flex-col max-h-[42vh] md:max-h-screen">
        <div className="p-5 border-b border-zinc-800">
          <div className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-lg bg-indigo-500/20 border border-indigo-400/30 flex items-center justify-center text-indigo-300 font-semibold text-sm">
              R
            </div>
            <div>
              <h1 className="text-base font-semibold tracking-tight text-white">
                DocuMind RAG
              </h1>
              <p className="text-xs text-zinc-400">
                Local Ollama + ChromaDB
              </p>
            </div>
          </div>
        </div>

        {/* Upload Dropzone */}
        <div className="p-4 border-b border-zinc-800">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleUploadFile(file);
            }}
          />

          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setIsDragging(false);
              const file = e.dataTransfer.files?.[0];
              if (file) handleUploadFile(file);
            }}
            onClick={() => !uploading && fileInputRef.current?.click()}
            className={`cursor-pointer rounded-xl border-2 border-dashed p-4 text-center transition-colors ${
              isDragging
                ? "border-indigo-400 bg-indigo-500/10"
                : "border-zinc-700 hover:border-zinc-500 bg-zinc-950/40"
            }`}
          >
            <p className="text-sm font-medium text-zinc-200">
              {uploading ? "Indexing document..." : "Upload a document"}
            </p>
            <p className="mt-1 text-xs text-zinc-400">
              Drag & drop or click (.pdf, .docx, .txt up to 10 MB)
            </p>
          </div>

          {uploadStatus && (
            <div
              className={`mt-3 rounded-lg px-3 py-2 text-xs ${
                uploadStatus.type === "success"
                  ? "bg-emerald-500/10 text-emerald-300 border border-emerald-500/20"
                  : "bg-rose-500/10 text-rose-300 border border-rose-500/20"
              }`}
            >
              {uploadStatus.text}
            </div>
          )}
        </div>

        {/* Indexed Documents List */}
        <div className="flex-1 overflow-y-auto p-4">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
              Knowledge Base ({documents.length})
            </h2>
            <button
              type="button"
              onClick={fetchDocuments}
              className="text-xs text-zinc-400 hover:text-zinc-200 transition-colors"
            >
              Refresh
            </button>
          </div>

          {loadingDocs ? (
            <p className="text-xs text-zinc-500">Loading documents...</p>
          ) : documents.length === 0 ? (
            <p className="text-xs text-zinc-500 leading-relaxed">
              No documents indexed yet. Upload a PDF, DOCX, or TXT file to
              start asking questions.
            </p>
          ) : (
            <ul className="space-y-2">
              {documents.map((doc) => (
                <li
                  key={doc.document_id}
                  className="group flex items-center justify-between gap-2 rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p
                      className="truncate text-sm font-medium text-zinc-200"
                      title={doc.filename}
                    >
                      {doc.filename}
                    </p>
                    <p className="text-xs text-zinc-500">
                      {doc.file_type.replace(".", "").toUpperCase() || "DOC"} ·{" "}
                      {doc.chunk_count} chunk{doc.chunk_count === 1 ? "" : "s"}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() =>
                      handleDeleteDocument(doc.document_id, doc.filename)
                    }
                    className="shrink-0 rounded-md px-2 py-1 text-xs text-zinc-400 hover:bg-rose-500/15 hover:text-rose-300 transition-colors"
                    title="Delete document"
                  >
                    Delete
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col min-w-0 h-full">
        <header className="px-6 py-4 border-b border-zinc-800 flex items-center justify-between bg-zinc-950/80 backdrop-blur">
          <div>
            <h2 className="text-sm font-semibold text-zinc-100">
              Ask Your Documents
            </h2>
            <p className="text-xs text-zinc-400">
              Answers are grounded strictly in your uploaded knowledge base
            </p>
          </div>
          {messages.length > 0 && (
            <button
              type="button"
              onClick={() => setMessages([])}
              className="rounded-lg border border-zinc-800 px-3 py-1.5 text-xs text-zinc-300 hover:bg-zinc-900 transition-colors"
            >
              Clear chat
            </button>
          )}
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-8 py-6 space-y-6">
          {messages.length === 0 ? (
            <div className="max-w-2xl mx-auto mt-10 text-center space-y-6">
              <div className="space-y-2">
                <h3 className="text-xl font-semibold text-white">
                  What would you like to know?
                </h3>
                <p className="text-sm text-zinc-400">
                  Upload documents on the left, then ask questions below.
                  Sources from your files will be cited with every answer.
                </p>
              </div>
              <div className="grid gap-2.5 sm:grid-cols-3 text-left">
                {SUGGESTED_QUESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => submitQuestion(suggestion)}
                    className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-3.5 text-xs text-zinc-300 hover:border-indigo-500/40 hover:bg-zinc-900 transition-colors"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto space-y-5">
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${
                    msg.role === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  <div
                    className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                      msg.role === "user"
                        ? "bg-indigo-600 text-white"
                        : msg.isError
                          ? "bg-rose-500/10 border border-rose-500/30 text-rose-200"
                          : "bg-zinc-900 border border-zinc-800 text-zinc-100"
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{msg.content}</p>

                    {msg.sources && msg.sources.length > 0 && (
                      <div className="mt-3 pt-2.5 border-t border-zinc-800">
                        <button
                          type="button"
                          onClick={() => toggleSources(msg.id)}
                          className="text-xs font-medium text-indigo-300 hover:text-indigo-200 transition-colors"
                        >
                          {expandedSources[msg.id]
                            ? `Hide sources (${msg.sources.length})`
                            : `Show sources (${msg.sources.length})`}
                        </button>

                        {expandedSources[msg.id] && (
                          <div className="mt-2.5 space-y-2">
                            {msg.sources.map((src, idx) => (
                              <div
                                key={`${msg.id}-src-${idx}`}
                                className="rounded-lg bg-zinc-950 border border-zinc-800/80 p-2.5 text-xs"
                              >
                                <div className="flex items-center justify-between text-zinc-400 mb-1">
                                  <span className="font-medium text-zinc-300">
                                    {src.filename} · Chunk {src.chunk_index + 1}
                                  </span>
                                  {src.distance !== null &&
                                    src.distance !== undefined && (
                                      <span className="font-mono text-[11px] text-zinc-500">
                                        dist: {src.distance.toFixed(3)}
                                      </span>
                                    )}
                                </div>
                                <p className="text-zinc-400 line-clamp-4 whitespace-pre-wrap">
                                  {src.content}
                                </p>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {asking && (
                <div className="flex justify-start">
                  <div className="rounded-2xl bg-zinc-900 border border-zinc-800 px-4 py-3 text-sm text-zinc-400">
                    Searching documents &amp; generating answer...
                  </div>
                </div>
              )}

              <div ref={chatEndRef} />
            </div>
          )}
        </div>

        {/* Input Form */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submitQuestion(question);
          }}
          className="p-4 sm:px-8 border-t border-zinc-800 bg-zinc-950"
        >
          <div className="max-w-3xl mx-auto flex gap-2.5">
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question about your uploaded documents..."
              disabled={asking}
              className="flex-1 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-3 text-sm text-zinc-100 placeholder:text-zinc-500 focus:border-indigo-500 focus:outline-none disabled:opacity-60"
            />
            <button
              type="submit"
              disabled={asking || !question.trim()}
              className="rounded-xl bg-indigo-600 px-5 py-3 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {asking ? "Sending..." : "Ask"}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}
