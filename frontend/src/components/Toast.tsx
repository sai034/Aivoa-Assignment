import clsx from "clsx";
import { CheckCircle2, XCircle } from "lucide-react";
import { useEffect } from "react";

export default function Toast({
  kind,
  message,
  onDismiss,
}: {
  kind: "success" | "error";
  message: string;
  onDismiss: () => void;
}) {
  useEffect(() => {
    const id = setTimeout(onDismiss, 4000);
    return () => clearTimeout(id);
  }, [onDismiss]);

  return (
    <div className="fixed bottom-5 left-1/2 z-[60] -translate-x-1/2 animate-fade-in">
      <div
        className={clsx(
          "flex items-center gap-2.5 rounded-xl px-4 py-3 text-sm font-medium text-white shadow-float",
          kind === "success" ? "bg-slate-900" : "bg-red-600",
        )}
      >
        {kind === "success" ? (
          <CheckCircle2 size={18} className="text-emerald-400" />
        ) : (
          <XCircle size={18} />
        )}
        {message}
      </div>
    </div>
  );
}
