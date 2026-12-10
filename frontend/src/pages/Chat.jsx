import { useEffect, useRef, useState } from "react";

import {
  BrainCircuit,
  Plus,
  Send,
  History,
  MessageSquare,
  LoaderCircle,
  Sparkles,
  AlertCircle,
  ChevronDown,
  ChevronUp,
  Pencil,
  Trash2,
} from "lucide-react";

import { apiRequest } from "../services/api";
import QueryResult from "../components/QueryResult";

const SUGGESTIONS = [
  "What is our total revenue?",
  "Show revenue by product",
  "What is our total gross profit?",
  "Which is our best-performing product?",
];

export default function Chat({ onLogout }) {
  // Conversation states
  const [sessions, setSessions] = useState([]);
  const [activeSession, setActiveSession] = useState(null);

  // Message states
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [pendingQuestion, setPendingQuestion] = useState("");
  const [retryMetric, setRetryMetric] = useState(null);

  // Interface states
  const [busy, setBusy] = useState("sessions");
  const [error, setError] = useState("");
  const [historyOpen, setHistoryOpen] = useState(false);

  // References
  const messagesContainerRef = useRef(null);
  const inputRef = useRef(null);
  const requestLockRef = useRef(false);

  // Scroll only the conversation container
  useEffect(() => {
    const container = messagesContainerRef.current;

    if (!container) return;

    container.scrollTo({
      top: container.scrollHeight,
      behavior: busy === "query" ? "smooth" : "auto",
    });
  }, [messages, busy, error, pendingQuestion]);

  // Load saved conversations
  useEffect(() => {
    const controller = new AbortController();

    async function loadSessions() {
      setBusy("sessions");
      setError("");

      try {
        const data = await apiRequest("/sessions?limit=100", {
          signal: controller.signal,
        });

        if (!controller.signal.aborted) {
          setSessions(data);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        if (err.status === 401) {
          onLogout();
          return;
        }

        setError(err.message || "Unable to load conversations.");
      } finally {
        if (!controller.signal.aborted) {
          setBusy("");
        }
      }
    }

    loadSessions();

    return () => controller.abort();
  }, [onLogout]);

  // Common API error handling
  function handleError(err) {
    if (err.status === 401) {
      onLogout();
      return;
    }

    if (err.status === 429) {
      setError("Gemini free-tier limit reached. Please try again later.");
      return;
    }

    if (err.status === 503) {
      setError(err.message || "Service temporarily unavailable.");
      return;
    }

    setError(err.message || "Something went wrong.");
  }

  // Start a new conversation
  function newChat() {
    if (busy || requestLockRef.current) return;

    setActiveSession(null);
    setMessages([]);
    setQuestion("");
    setPendingQuestion("");
    setRetryMetric(null);
    setError("");
    setHistoryOpen(false);

    inputRef.current?.focus();
  }

  // Open saved conversation
  async function openSession(session) {
    if (busy || requestLockRef.current) return;

    requestLockRef.current = true;

    setBusy("history");
    setError("");
    setHistoryOpen(false);

    try {
      const history = await apiRequest(
        `/sessions/${session.id}/history?limit=100`,
      );

      setActiveSession(session.id);

      // Backend returns newest first
      setMessages([...history].reverse());

      setQuestion("");
      setPendingQuestion("");
      setRetryMetric(null);
    } catch (err) {
      handleError(err);
    } finally {
      requestLockRef.current = false;
      setBusy("");
    }
  }

  // Rename conversation
  async function renameSession(session) {
    if (busy || requestLockRef.current) return;

    const input = window.prompt(
      "Enter a new conversation title",
      session.title,
    );

    if (input === null) return;

    const title = input.trim();

    if (!title || title.length > 100) {
      setError("Conversation title must contain 1–100 characters.");
      return;
    }

    if (title === session.title) return;

    requestLockRef.current = true;

    setBusy("manage");
    setError("");

    try {
      const updated = await apiRequest(`/sessions/${session.id}`, {
        method: "PATCH",
        body: JSON.stringify({ title }),
      });

      setSessions((previous) => [
        updated,

        ...previous.filter((item) => item.id !== session.id),
      ]);
    } catch (err) {
      handleError(err);
    } finally {
      requestLockRef.current = false;
      setBusy("");
    }
  }

  // Delete conversation
  async function deleteSession(session) {
    if (busy || requestLockRef.current) return;

    const confirmed = window.confirm(
      `Remove "${session.title}" from your conversations?`,
    );

    if (!confirmed) return;

    requestLockRef.current = true;

    setBusy("manage");
    setError("");

    try {
      await apiRequest(`/sessions/${session.id}`, {
        method: "DELETE",
      });

      setSessions((previous) =>
        previous.filter((item) => item.id !== session.id),
      );

      // Reset workspace if active conversation is deleted
      if (activeSession === session.id) {
        setActiveSession(null);
        setMessages([]);
        setQuestion("");
        setPendingQuestion("");
        setRetryMetric(null);
      }
    } catch (err) {
      handleError(err);
    } finally {
      requestLockRef.current = false;
      setBusy("");
    }
  }

  // Generate, validate, execute and save SQL
  async function sendQuestion(inputQuestion, selectedMetric = null) {
    const text = inputQuestion.trim();

    if (
      text.length < 3 ||
      text.length > 2000 ||
      busy ||
      requestLockRef.current
    ) {
      return;
    }

    requestLockRef.current = true;

    setBusy("query");
    setError("");
    setHistoryOpen(false);
    setRetryMetric(null);

    const displayQuestion = selectedMetric
      ? `${text} [Selected metric: ${selectedMetric}]`
      : text;

    setPendingQuestion(displayQuestion);
    setQuestion("");

    let sessionId = activeSession;

    try {
      // Create conversation on first question
      if (!sessionId) {
        const session = await apiRequest("/sessions", {
          method: "POST",
          body: JSON.stringify({
            title: text.slice(0, 80),
          }),
        });

        sessionId = session.id;

        setActiveSession(sessionId);

        setSessions((previous) => [session, ...previous]);
      }

      const payload = {
        question: text,
      };

      if (selectedMetric) {
        payload.selected_metric = selectedMetric;
      }

      // Execute complete backend AI pipeline
      const result = await apiRequest(`/sessions/${sessionId}/ask`, {
        method: "POST",
        body: JSON.stringify(payload),
      });

      // Append completed AI response
      setMessages((previous) => [
        ...previous,

        {
          id: result.history_id,
          question: text,

          clarified_question: selectedMetric ? displayQuestion : null,

          status: result.status,
          result_payload: result,
          created_at: new Date().toISOString(),
        },
      ]);

      // Move recently used conversation to top
      setSessions((previous) => {
        const selected = previous.find((item) => item.id === sessionId);

        if (!selected) return previous;

        return [
          {
            ...selected,
            updated_at: new Date().toISOString(),
          },

          ...previous.filter((item) => item.id !== sessionId),
        ];
      });
    } catch (err) {
      handleError(err);

      // Restore question and selected metric for retry
      setQuestion(text);
      setRetryMetric(selectedMetric);
    } finally {
      requestLockRef.current = false;

      setPendingQuestion("");
      setBusy("");
    }
  }

  // Resolve ambiguous business questions
  function resolveClarification(message, option) {
    if (busy || requestLockRef.current) return;

    const result = message.result_payload;

    if (!result.model_name) {
      // Deterministic clarification
      sendQuestion(message.question, option);
    } else {
      // Model-generated clarification
      setRetryMetric(null);

      setQuestion(
        `${message.question} — ${option.replaceAll("_", " ")}`.slice(0, 2000),
      );

      inputRef.current?.focus();
    }
  }

  // Handle question input
  function handleQuestionChange(event) {
    setQuestion(event.target.value);
    setRetryMetric(null);
  }

  // Submit question
  function handleSubmit(event) {
    event.preventDefault();
    sendQuestion(question, retryMetric);
  }

  const activeTitle = sessions.find(
    (session) => session.id === activeSession,
  )?.title;

  return (
    <div className="grid min-h-0 min-w-0 flex-1 grid-rows-[auto_minmax(0,1fr)] gap-3 overflow-hidden xl:grid-cols-[260px_minmax(0,1fr)] xl:grid-rows-1">
      {/* Conversation sidebar */}
      <aside className="glass-panel flex min-h-0 min-w-0 flex-col overflow-hidden rounded-2xl p-3 xl:p-4">
        {/* Sidebar actions */}
        <div className="flex shrink-0 items-center gap-2 xl:block">
          <button
            type="button"
            onClick={newChat}
            disabled={!!busy}
            className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-teal-400 px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-teal-300 xl:w-full"
          >
            <Plus size={19} />
            New chat
          </button>

          {/* Mobile and tablet history toggle */}
          <button
            type="button"
            aria-label="Toggle conversation history"
            aria-expanded={historyOpen}
            aria-controls="conversation-list"
            onClick={() => setHistoryOpen((previous) => !previous)}
            className="flex items-center gap-2 rounded-xl border border-slate-700 px-3 py-3 text-sm text-slate-300 transition hover:bg-slate-800 xl:hidden"
          >
            <History size={18} />

            {historyOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
        </div>

        {/* Conversation heading */}
        <div
          className={`my-5 shrink-0 items-center gap-2 text-xs font-medium uppercase tracking-widest text-slate-400 ${
            historyOpen ? "flex" : "hidden"
          } xl:flex`}
        >
          <History size={15} />
          Conversations
          <span className="ml-auto text-[10px] tabular-nums">
            {sessions.length}
          </span>
        </div>

        {/* Independently scrollable history */}
        <div
          id="conversation-list"
          className={`max-h-[20dvh] min-h-0 space-y-2 overflow-y-auto overscroll-contain ${
            historyOpen ? "block" : "hidden"
          } xl:block xl:max-h-none xl:flex-1`}
        >
          {busy === "sessions" ? (
            <div className="flex items-center gap-2 p-3 text-xs text-slate-400">
              <LoaderCircle size={15} className="animate-spin text-teal-400" />
              Loading conversations...
            </div>
          ) : sessions.length === 0 ? (
            <p className="p-3 text-xs text-slate-500">No conversations yet.</p>
          ) : (
            sessions.map((session) => (
              <div
                key={session.id}
                className={`group flex min-w-0 items-center gap-1 rounded-xl transition ${
                  activeSession === session.id
                    ? "bg-teal-500/10 text-teal-400"
                    : "text-slate-400 hover:bg-slate-800"
                }`}
              >
                {/* Open conversation */}
                <button
                  type="button"
                  disabled={!!busy}
                  onClick={() => openSession(session)}
                  title={session.title}
                  aria-current={
                    activeSession === session.id ? "true" : undefined
                  }
                  className="flex min-w-0 flex-1 items-center gap-2 p-3 text-left text-sm"
                >
                  <MessageSquare size={16} className="shrink-0" />

                  <span className="min-w-0 flex-1 truncate">
                    {session.title}
                  </span>
                </button>

                {/* Rename conversation */}
                <button
                  type="button"
                  disabled={!!busy}
                  title="Rename conversation"
                  aria-label={`Rename ${session.title}`}
                  onClick={() => renameSession(session)}
                  className="shrink-0 rounded-lg p-2 text-slate-400 transition hover:bg-teal-500/10 hover:text-teal-400"
                >
                  <Pencil size={14} />
                </button>

                {/* Delete conversation */}
                <button
                  type="button"
                  disabled={!!busy}
                  title="Delete conversation"
                  aria-label={`Delete ${session.title}`}
                  onClick={() => deleteSession(session)}
                  className="mr-1 shrink-0 rounded-lg p-2 text-slate-400 transition hover:bg-red-500/10 hover:text-red-400"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))
          )}
        </div>

        {/* Management loading indicator */}
        {busy === "manage" && (
          <div className="mt-3 flex items-center gap-2 text-xs text-slate-400">
            <LoaderCircle size={14} className="animate-spin text-teal-400" />
            Updating conversation...
          </div>
        )}

        <p className="mt-5 hidden shrink-0 text-xs text-slate-500 xl:block">
          Conversations are saved automatically.
        </p>
      </aside>

      {/* Main AI workspace */}
      <section className="glass-panel flex min-h-0 min-w-0 flex-col overflow-hidden rounded-2xl">
        {/* Fixed chat header */}
        <header className="shrink-0 border-b border-slate-800 px-4 py-4 sm:px-5">
          <div className="flex items-center gap-3">
            <BrainCircuit size={28} className="shrink-0 text-teal-400" />

            <div className="min-w-0 flex-1">
              <h1
                title={activeTitle || "AI Analytics"}
                className="truncate text-base font-semibold sm:text-lg"
              >
                {activeTitle || "AI Analytics"}
              </h1>

              <p className="mt-1 truncate text-xs text-slate-400">
                Natural language to business insights
              </p>
            </div>

            <div className="hidden items-center gap-2 rounded-full border border-teal-500/15 bg-teal-500/5 px-3 py-1.5 text-xs text-teal-400 sm:flex">
              <span className="h-2 w-2 rounded-full bg-teal-400" />
              AI Analytics
            </div>
          </div>
        </header>

        {/* Independently scrollable conversation */}
        <div
          ref={messagesContainerRef}
          className="min-h-0 min-w-0 flex-1 space-y-6 overflow-x-hidden overflow-y-auto overscroll-contain p-4 sm:p-6"
          aria-busy={busy === "query" || busy === "history"}
        >
          {busy === "history" ? (
            <div
              role="status"
              className="flex min-h-40 items-center justify-center gap-3 text-sm text-slate-400"
            >
              <LoaderCircle size={24} className="animate-spin text-teal-400" />
              Loading conversation...
            </div>
          ) : messages.length === 0 && busy !== "query" ? (
            /* Welcome screen */
            <div className="mx-auto max-w-xl py-8 text-center sm:py-12">
              <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-3xl border border-teal-500/20 bg-teal-500/10 shadow-lg shadow-teal-500/5">
                <BrainCircuit size={42} className="text-teal-400" />
              </div>

              <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">
                Ask your data anything.
              </h2>

              <p className="mt-3 text-sm leading-relaxed text-slate-400">
                Explore revenue, sales, customers, products and business
                performance using natural language.
              </p>

              {/* Suggested questions */}
              <div className="mt-8 grid gap-3 sm:grid-cols-2">
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    disabled={!!busy}
                    onClick={() => sendQuestion(suggestion)}
                    className="group flex items-start gap-3 rounded-xl border border-slate-700 p-4 text-left text-sm text-slate-300 transition hover:border-teal-500/40 hover:bg-teal-500/5"
                  >
                    <Sparkles
                      size={18}
                      className="shrink-0 text-teal-400 transition group-hover:scale-110"
                    />

                    <span>{suggestion}</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* Saved and completed messages */
            messages.map((message, index) => (
              <div
                key={message.id}
                className="mx-auto w-full min-w-0 max-w-5xl space-y-4"
              >
                {/* User message */}
                <div className="flex justify-end">
                  <div className="max-w-[90%] wrap-break-word whitespace-pre-wrap rounded-2xl rounded-tr-sm border border-teal-500/15 bg-teal-500/10 px-4 py-3 text-sm leading-relaxed text-slate-200 sm:max-w-[80%]">
                    {message.clarified_question || message.question}
                  </div>
                </div>

                {/* AI response */}
                {message.result_payload ? (
                  <QueryResult
                    result={message.result_payload}
                    disabled={!!busy}
                    sessionId={activeSession}
                    historyId={message.id}
                    onLogout={onLogout}
                    onResolve={
                      index === messages.length - 1
                        ? (option) => resolveClarification(message, option)
                        : undefined
                    }
                  />
                ) : (
                  <div className="rounded-xl border border-slate-800 p-4 text-sm text-slate-400">
                    {message.error_message || `Query status: ${message.status}`}
                  </div>
                )}
              </div>
            ))
          )}

          {/* Display user question immediately */}
          {busy === "query" && pendingQuestion && (
            <div className="mx-auto flex w-full max-w-5xl justify-end">
              <div className="max-w-[90%] wrap-break-word whitespace-pre-wrap rounded-2xl rounded-tr-sm border border-teal-500/15 bg-teal-500/10 px-4 py-3 text-sm leading-relaxed text-slate-200 sm:max-w-[80%]">
                {pendingQuestion}
              </div>
            </div>
          )}

          {/* AI loading animation */}
          {busy === "query" && (
            <div
              role="status"
              className="mx-auto flex w-full max-w-5xl items-start gap-4 rounded-2xl border border-teal-500/15 bg-teal-500/5 p-5"
            >
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-teal-500/10">
                <LoaderCircle
                  size={24}
                  className="animate-spin text-teal-400"
                />
              </div>

              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold">
                  Analyzing your question...
                </p>

                <p className="mt-2 text-xs leading-relaxed text-slate-400">
                  Generating, validating and executing your analytics query.
                </p>

                <div className="mt-4 flex items-center gap-1.5">
                  {[0, 1, 2].map((item) => (
                    <span
                      key={item}
                      style={{
                        animationDelay: `${item * 150}ms`,
                      }}
                      className="h-2 w-2 animate-bounce rounded-full bg-teal-400"
                    />
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* API error */}
          {error && (
            <div
              role="alert"
              className="mx-auto flex w-full max-w-5xl items-start gap-3 rounded-xl border border-red-500/20 bg-red-500/5 p-4 text-sm text-red-400"
            >
              <AlertCircle size={18} className="shrink-0" />

              <div className="min-w-0 flex-1">
                <p className="wrap-break-word">{error}</p>
              </div>

              <button
                type="button"
                onClick={() => setError("")}
                className="shrink-0 text-xs underline"
              >
                Dismiss
              </button>
            </div>
          )}
        </div>

        {/* Fixed bottom question input */}
        <div className="shrink-0 border-t border-slate-800 bg-[#101725]/95 p-3 backdrop-blur-xl sm:p-5">
          <div className="mx-auto max-w-5xl">
            {/* Selected metric for failed request retry */}
            {retryMetric && (
              <div className="mb-3 flex items-center gap-2 text-xs text-teal-400">
                Selected metric:
                <span className="font-semibold capitalize">
                  {retryMetric.replaceAll("_", " ")}
                </span>
                <button
                  type="button"
                  onClick={() => setRetryMetric(null)}
                  className="ml-auto underline"
                >
                  Clear
                </button>
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="flex items-end gap-3 rounded-2xl border border-slate-700 bg-slate-950/60 p-3 transition focus-within:border-teal-500/50 focus-within:shadow-lg focus-within:shadow-teal-500/5"
            >
              <textarea
                ref={inputRef}
                value={question}
                onChange={handleQuestionChange}
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault();

                    sendQuestion(question, retryMetric);
                  }
                }}
                disabled={!!busy}
                rows={2}
                maxLength={2000}
                aria-label="Ask a business question"
                placeholder="Ask your data anything..."
                className="min-w-0 flex-1 resize-none bg-transparent px-2 py-2 text-sm leading-relaxed text-slate-100 outline-none placeholder:text-slate-500"
              />

              <button
                type="submit"
                disabled={!!busy || question.trim().length < 3}
                aria-label="Send question"
                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-teal-400 text-slate-950 transition hover:bg-teal-300 active:scale-95"
              >
                {busy === "query" ? (
                  <LoaderCircle size={20} className="animate-spin" />
                ) : (
                  <Send size={19} />
                )}
              </button>
            </form>

            {/* Composer footer */}
            <div className="mt-3 flex items-center justify-between gap-3">
              <p className="hidden text-[11px] text-slate-500 sm:block">
                Enter to send · Shift + Enter for new line
              </p>

              <span className="ml-auto text-[11px] tabular-nums text-slate-500">
                {question.length}/2000
              </span>
            </div>

            <p className="mt-2 text-center text-[10px] leading-relaxed text-slate-500 sm:text-[11px]">
              AI-generated queries can make mistakes. Verify important business
              results.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
