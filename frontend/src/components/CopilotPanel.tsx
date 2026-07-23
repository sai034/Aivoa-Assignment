import clsx from "clsx";
import { AlertTriangle, Bot, Paperclip, Send, Sparkles } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { pushUserMessage, sendCopilotFile, sendCopilotMessage } from "../store/aiSlice";
import { useAppDispatch, useAppSelector } from "../store/hooks";

const SAMPLES = [
  "Apollo Pharmacy reported discolored capsules in Amoxicillin Capsules 500 mg. Batch number AMX240602. Manufacturing date March 2026. Expiry date February 2028. Please log this complaint",
  "ABC Formulations Ltd. reported multiple dark foreign particles inside one sealed HDPE drum of Metformin Hydrochloride API IP/BP during incoming quality inspection. Batch MFH260712A. Manufacturing date 25 June 2026. Please log this complaint.",
];

export default function CopilotPanel() {
  const dispatch = useAppDispatch();
  const { chat, loading, aiMode, duplicates } = useAppSelector((s) => s.ai);
  const [input, setInput] = useState("");
  const [dragging, setDragging] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat, loading]);

  const send = (text: string) => {
    const message = text.trim();
    if (!message || loading) return;
    dispatch(pushUserMessage(message));
    dispatch(sendCopilotMessage(message));
    setInput("");
  };

  const onFiles = (files: FileList | null) => {
    if (!files || !files[0] || loading) return;
    dispatch(pushUserMessage(`📎 Uploaded ${files[0].name}`));
    dispatch(sendCopilotFile(files[0]));
  };

  const isFresh = useMemo(() => chat.length <= 1, [chat.length]);

  return (
    <section
      className="card relative flex flex-col overflow-hidden lg:h-full lg:min-h-0"
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        onFiles(e.dataTransfer.files);
      }}
    >
      {/* Drag overlay */}
      {dragging && (
        <div className="pointer-events-none absolute inset-0 z-10 grid place-items-center rounded-2xl border-2 border-dashed border-brand-500 bg-brand-50/90">
          <div className="text-center text-brand-700">
            <Paperclip size={26} className="mx-auto mb-1" />
            <p className="text-sm font-semibold">Drop the complaint document</p>
            <p className="text-xs">PDF, DOCX, TXT or EML · Max 10 MB</p>
          </div>
        </div>
      )}

      {/* Header */}
      <div className="flex items-center justify-between gap-2 border-b border-slate-100 p-4 sm:p-6">
        <div className="flex min-w-0 items-center gap-2 sm:gap-2.5">
          <div className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-sm sm:h-9 sm:w-9">
            <Bot size={17} />
          </div>
          <div className="min-w-0">
            <h2 className="truncate text-sm font-bold text-slate-900 sm:text-base">
              AIVOA Copilot
            </h2>
            <p className="truncate text-[11px] text-slate-500 sm:text-xs">
              Drop complaint files or paste text below.
            </p>
          </div>
        </div>
        <span
          className={clsx(
            "shrink-0 rounded-full px-2 py-1 text-[10px] font-bold uppercase tracking-wide sm:px-2.5",
            aiMode === "groq"
              ? "bg-emerald-50 text-emerald-700"
              : "bg-slate-100 text-slate-500",
          )}
          title={
            aiMode === "groq"
              ? "Live Groq LLM"
              : "Deterministic offline mode — add GROQ_API_KEY for live LLM"
          }
        >
          {aiMode === "groq" ? "● Live LLM" : "● Demo mode"}
        </span>
      </div>

      {/* Conversation */}
      <div className="scroll-slim flex-1 space-y-3.5 overflow-y-auto p-4 sm:p-6">
        {chat.map((m, i) => (
          <div key={i} className={clsx("flex gap-2.5", m.role === "user" && "flex-row-reverse")}>
            {m.role === "assistant" && (
              <div className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-brand-600 text-white">
                <Sparkles size={14} />
              </div>
            )}
            <div
              className={clsx(
                "max-w-[86%] whitespace-pre-wrap rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed animate-fade-in",
                m.role === "user"
                  ? "rounded-tr-sm bg-brand-600 text-white"
                  : "rounded-tl-sm bg-slate-100 text-slate-700",
              )}
            >
              {m.content}
            </div>
          </div>
        ))}

        {duplicates.length > 0 && (
          <div className="animate-fade-in rounded-xl border border-amber-200 bg-amber-50/80 p-3 text-xs text-amber-800">
            <div className="mb-1.5 flex items-center gap-1.5 font-semibold">
              <AlertTriangle size={13} />
              Possible duplicate{duplicates.length > 1 ? "s" : ""} detected
            </div>
            <ul className="space-y-1">
              {duplicates.map((d) => (
                <li key={d.id}>
                  <span className="font-semibold">{d.complaint_number}</span> ·{" "}
                  {Math.round(d.similarity * 100)}% — {d.reason}
                </li>
              ))}
            </ul>
          </div>
        )}

        {loading && (
          <div className="flex gap-2.5">
            <div className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-brand-600 text-white">
              <Sparkles size={14} />
            </div>
            <div className="flex items-center gap-1 rounded-2xl rounded-tl-sm bg-slate-100 px-4 py-3">
              {[0, 1, 2].map((d) => (
                <span
                  key={d}
                  className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400"
                  style={{ animationDelay: `${d * 0.15}s` }}
                />
              ))}
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {/* Sample chips (only before first interaction) */}
      {isFresh && (
        <div className="flex flex-wrap gap-2 px-4 pb-1 sm:px-6">
          {SAMPLES.map((s, i) => (
            <button
              key={i}
              onClick={() => send(s)}
              className="rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-600 hover:border-brand-300 hover:bg-brand-50 hover:text-brand-700"
            >
              {i === 0 ? "Try: discoloration complaint" : "Try: foreign matter complaint"}
            </button>
          ))}
        </div>
      )}

      {/* Composer */}
      <div className="border-t border-slate-100 p-3 sm:p-4">
        <form
          className="flex items-center gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            send(input);
          }}
        >
          <button
            type="button"
            onClick={() => fileRef.current?.click()}
            className="grid h-11 w-10 shrink-0 place-items-center rounded-lg text-slate-400 hover:bg-slate-100 hover:text-brand-600"
            aria-label="Attach complaint document"
            title="Attach PDF / DOCX / TXT / EML"
          >
            <Paperclip size={17} />
          </button>
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.docx,.txt,.eml,.md"
            className="hidden"
            onChange={(e) => onFiles(e.target.files)}
          />
          <input
            className="field-input"
            placeholder="Type a message or paste a complaint…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="grid h-11 w-11 shrink-0 place-items-center rounded-lg bg-brand-600 text-white hover:bg-brand-700 disabled:opacity-50"
            aria-label="Send"
          >
            <Send size={16} />
          </button>
        </form>
        <p className="mt-2 text-center text-[10px] font-semibold uppercase tracking-widest text-slate-300">
          Powered by LangGraph
        </p>
      </div>
    </section>
  );
}
