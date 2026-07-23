import clsx from "clsx";
import { Inbox, X } from "lucide-react";
import { useEffect } from "react";
import { fetchComplaints } from "../store/complaintSlice";
import { useAppDispatch, useAppSelector } from "../store/hooks";

const riskDot: Record<string, string> = {
  Critical: "bg-red-500",
  Major: "bg-orange-500",
  Minor: "bg-emerald-500",
};

export default function SavedComplaintsDrawer({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const dispatch = useAppDispatch();
  const saved = useAppSelector((s) => s.complaint.saved);

  useEffect(() => {
    if (open) dispatch(fetchComplaints());
  }, [open, dispatch]);

  return (
    <>
      <div
        className={clsx(
          "fixed inset-0 z-40 bg-slate-900/30 backdrop-blur-sm transition-opacity",
          open ? "opacity-100" : "pointer-events-none opacity-0",
        )}
        onClick={onClose}
      />
      <aside
        className={clsx(
          "fixed right-0 top-0 z-50 flex h-full w-full max-w-md flex-col bg-white shadow-float transition-transform duration-300",
          open ? "translate-x-0" : "translate-x-full",
        )}
      >
        <div className="flex items-center justify-between border-b border-slate-100 p-5">
          <div className="flex items-center gap-2">
            <Inbox size={18} className="text-brand-600" />
            <h3 className="text-base font-bold text-slate-900">
              Logged Complaints
            </h3>
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-500">
              {saved.length}
            </span>
          </div>
          <button
            onClick={onClose}
            className="grid h-8 w-8 place-items-center rounded-lg text-slate-400 hover:bg-slate-100 hover:text-slate-600"
            aria-label="Close"
          >
            <X size={18} />
          </button>
        </div>

        <div className="scroll-slim flex-1 space-y-2.5 overflow-y-auto p-4">
          {saved.length === 0 && (
            <div className="mt-16 text-center text-sm text-slate-400">
              <Inbox size={32} className="mx-auto mb-2 opacity-40" />
              No complaints logged yet.
            </div>
          )}
          {saved.map((c) => (
            <div
              key={c.id}
              className="rounded-xl border border-slate-200 p-3.5 transition hover:border-brand-200 hover:shadow-card"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold text-brand-700">
                  {c.complaint_number}
                </span>
                <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[10px] font-semibold text-amber-700">
                  {c.status}
                </span>
              </div>
              <p className="mt-1.5 text-sm font-semibold text-slate-800">
                {c.product_name ?? "Unspecified product"}
              </p>
              <p className="text-xs text-slate-500">
                {c.complaint_category ?? "—"}
                {c.batch_number && ` · Batch ${c.batch_number}`}
              </p>
              <div className="mt-2 flex items-center justify-between">
                <span className="text-xs text-slate-400">
                  {c.customer_name ?? "Unknown customer"}
                </span>
                {c.severity && (
                  <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-500">
                    <span
                      className={clsx(
                        "h-2 w-2 rounded-full",
                        riskDot[c.severity] ?? "bg-slate-300",
                      )}
                    />
                    {c.severity}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </aside>
    </>
  );
}
