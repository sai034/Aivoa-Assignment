import { Activity, FlaskConical, Inbox } from "lucide-react";
import { useEffect, useState } from "react";
import ComplaintForm from "./components/ComplaintForm";
import CopilotPanel from "./components/CopilotPanel";
import SavedComplaintsDrawer from "./components/SavedComplaintsDrawer";
import Toast from "./components/Toast";
import { fetchAiStatus } from "./store/aiSlice";
import {
  dismissCommitToast,
  fetchComplaints,
  fetchVocabulary,
} from "./store/complaintSlice";
import { useAppDispatch, useAppSelector } from "./store/hooks";

export default function App() {
  const dispatch = useAppDispatch();
  const [drawerOpen, setDrawerOpen] = useState(false);
  const { commitStatus, commitError, lastSaved, saved } = useAppSelector(
    (s) => s.complaint,
  );
  const status = useAppSelector((s) => s.ai.status);

  useEffect(() => {
    dispatch(fetchVocabulary());
    dispatch(fetchAiStatus());
    dispatch(fetchComplaints());
  }, [dispatch]);

  return (
    <div className="min-h-screen">
      {/* Top bar */}
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/80 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-2 px-3 py-2.5 sm:px-6 sm:py-3">
          <div className="flex min-w-0 items-center gap-2 sm:gap-2.5">
            <div className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-brand-600 text-white shadow-sm sm:h-9 sm:w-9">
              <FlaskConical size={17} />
            </div>
            <div className="min-w-0 leading-tight">
              <p className="truncate text-sm font-bold tracking-tight text-slate-900">
                AIVOA <span className="text-slate-400">·</span> Complaint QMS
              </p>
              <p className="hidden truncate text-xs text-slate-500 sm:block">
                AI-Powered Customer Complaint Management · Pharmaceutical (API &amp; FDF)
              </p>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            {status && (
              <span
                className="hidden items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600 md:inline-flex"
                title={`Graph backend: ${status.graph_backend}`}
              >
                <Activity size={13} className="text-brand-600" />
                {status.model}
              </span>
            )}
            <button
              onClick={() => setDrawerOpen(true)}
              className="btn-ghost gap-1.5 px-2.5 py-2 sm:px-4"
            >
              <Inbox size={15} />
              <span className="hidden xs:inline">Complaints</span>
              <span className="rounded-full bg-brand-100 px-1.5 text-xs font-bold text-brand-700">
                {saved.length}
              </span>
            </button>
          </div>
        </div>
      </header>

      {/* Main two-panel layout — equal-height cards on desktop, each scrolls internally */}
      <main className="mx-auto max-w-7xl px-3 py-5 sm:px-6 sm:py-7">
        <div className="grid grid-cols-1 gap-4 sm:gap-5 lg:grid-cols-[1.05fr_0.95fr] lg:gap-6 lg:h-[calc(100vh-8.5rem)] lg:min-h-[600px]">
          <ComplaintForm />
          <CopilotPanel />
        </div>

        <footer className="mt-6 px-2 text-center text-[11px] leading-relaxed text-slate-400 sm:mt-8 sm:text-xs">
          Built for the AIVOA Full-Stack Assessment · React + Redux · FastAPI ·
          LangGraph · Groq · Tailwind CSS
        </footer>
      </main>

      <SavedComplaintsDrawer open={drawerOpen} onClose={() => setDrawerOpen(false)} />

      {commitStatus === "success" && lastSaved && (
        <Toast
          kind="success"
          message={`Committed ${lastSaved.complaint_number} to the QMS ledger`}
          onDismiss={() => dispatch(dismissCommitToast())}
        />
      )}
      {commitStatus === "error" && (
        <Toast
          kind="error"
          message={commitError ?? "Failed to commit complaint"}
          onDismiss={() => dispatch(dismissCommitToast())}
        />
      )}
    </div>
  );
}
