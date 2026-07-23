import clsx from "clsx";
import { Loader2, RotateCcw, ShieldCheck, UploadCloud } from "lucide-react";
import { useAppDispatch, useAppSelector } from "../store/hooks";
import { commitComplaint, resetForm, setField } from "../store/complaintSlice";
import { resetAi } from "../store/aiSlice";
import type { ComplaintFields } from "../types";
import { SelectField, TextArea, TextField } from "./Field";

const SectionTitle = ({ n, children }: { n: number; children: string }) => (
  <div className="section-title mb-4">
    <span className="grid h-5 w-5 place-items-center rounded-md bg-slate-100 text-[11px] font-bold text-slate-500">
      {n}
    </span>
    {children}
  </div>
);

export default function ComplaintForm() {
  const dispatch = useAppDispatch();
  const { fields, changedKeys, status, vocabulary, commitStatus } = useAppSelector(
    (s) => s.complaint,
  );

  const onChange = (name: keyof ComplaintFields, value: string) =>
    dispatch(setField({ key: name, value }));
  const ch = (k: keyof ComplaintFields) => changedKeys.includes(k);

  const ready = status === "Ready to Commit" || status === "Committed";
  const handleReset = () => {
    dispatch(resetForm());
    dispatch(resetAi());
  };

  return (
    <section className="card flex flex-col lg:h-full lg:min-h-0">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 border-b border-slate-100 p-4 sm:p-6">
        <div className="min-w-0">
          <h1 className="text-lg font-bold tracking-tight text-slate-900 sm:text-xl">
            Log Customer Complaint
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 sm:text-sm">
            API &amp; FDF Quality Assurance Module
          </p>
        </div>
        <span
          className={clsx(
            "shrink-0 whitespace-nowrap rounded-full border px-2.5 py-1 text-[11px] font-semibold transition-colors sm:px-3 sm:text-xs",
            ready
              ? "border-emerald-200 bg-emerald-50 text-emerald-700"
              : "border-amber-200 bg-amber-50 text-amber-700",
          )}
        >
          {ready && <span className="mr-1">●</span>}
          {status}
        </span>
      </div>

      {/* Body */}
      <div className="scroll-slim flex-1 space-y-6 p-4 sm:space-y-7 sm:p-6 lg:min-h-0 lg:overflow-y-auto">
        <div>
          <SectionTitle n={1}>ORIGIN &amp; CUSTOMER DETAILS</SectionTitle>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <SelectField
              label="Complaint Source"
              name="complaint_source"
              value={fields.complaint_source}
              changed={ch("complaint_source")}
              options={vocabulary?.complaint_sources ?? []}
              onChange={onChange}
            />
            <TextField
              label="Customer Name"
              name="customer_name"
              value={fields.customer_name}
              changed={ch("customer_name")}
              onChange={onChange}
            />
          </div>
        </div>

        <div>
          <SectionTitle n={2}>PRODUCT &amp; BATCH IDENTIFICATION</SectionTitle>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <TextField label="Product Name" name="product_name" value={fields.product_name} changed={ch("product_name")} onChange={onChange} />
            <TextField label="Product Strength / Grade" name="product_strength" value={fields.product_strength} changed={ch("product_strength")} onChange={onChange} />
            <TextField label="Batch / Lot Number" name="batch_number" value={fields.batch_number} changed={ch("batch_number")} onChange={onChange} />
            <TextField label="Affected Quantity" name="affected_quantity" value={fields.affected_quantity} changed={ch("affected_quantity")} onChange={onChange} />
            <TextField label="Manufacturing Date" name="manufacturing_date" value={fields.manufacturing_date} changed={ch("manufacturing_date")} onChange={onChange} />
            <TextField label="Expiry Date" name="expiry_date" value={fields.expiry_date} changed={ch("expiry_date")} onChange={onChange} />
          </div>
        </div>

        <div>
          <SectionTitle n={3}>FACILITY &amp; MATERIAL IMPACT</SectionTitle>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <TextField label="Originating Site Block" name="originating_site_block" value={fields.originating_site_block} changed={ch("originating_site_block")} placeholder="Awaiting AI classification…" onChange={onChange} />
            <TextField label="Impacted Non-Product Materials (NPM)" name="impacted_npm" value={fields.impacted_npm} changed={ch("impacted_npm")} placeholder="e.g., Primary packaging…" onChange={onChange} />
          </div>
        </div>

        <div>
          <SectionTitle n={4}>DEFECT ANALYSIS</SectionTitle>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <SelectField
              label="Complaint Category"
              name="complaint_category"
              value={fields.complaint_category}
              changed={ch("complaint_category")}
              options={vocabulary?.complaint_categories ?? []}
              onChange={onChange}
            />
            <div className="hidden sm:block" />
            <TextArea
              label="Complaint Description"
              name="complaint_description"
              value={fields.complaint_description}
              changed={ch("complaint_description")}
              rows={3}
              placeholder="AI will synthesize the complaint into a formal QMS description…"
              onChange={onChange}
            />
          </div>
        </div>

        {/* AI copilot risk assessment */}
        <div className="rounded-xl border border-brand-100 bg-brand-50/50 p-4">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-brand-700">
            <ShieldCheck size={14} />
            AI Copilot Risk Assessment
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <SelectField
              label="Severity (Suggested)"
              name="severity"
              value={fields.severity}
              changed={ch("severity")}
              options={vocabulary?.severities ?? []}
              onChange={onChange}
            />
            <TextField
              label="Suggested Next Action"
              name="suggested_next_action"
              value={fields.suggested_next_action}
              changed={ch("suggested_next_action")}
              placeholder="Awaiting AI recommendation…"
              onChange={onChange}
            />
            <TextArea
              label="Initial Risk Assessment"
              name="initial_risk_assessment"
              value={fields.initial_risk_assessment}
              changed={ch("initial_risk_assessment")}
              rows={2}
              placeholder="AI will assess probable cause and patient/quality impact…"
              onChange={onChange}
            />
          </div>
        </div>
      </div>

      {/* Footer actions */}
      <div className="mt-auto flex items-center justify-between gap-3 border-t border-slate-100 bg-slate-50/60 p-4 sm:px-6">
        <button className="btn-ghost" onClick={handleReset} type="button">
          <RotateCcw size={15} />
          Reset
        </button>
        <button
          className="btn-primary"
          onClick={() => dispatch(commitComplaint())}
          disabled={commitStatus === "saving" || !ready}
          type="button"
        >
          {commitStatus === "saving" ? (
            <Loader2 size={15} className="animate-spin" />
          ) : (
            <UploadCloud size={15} />
          )}
          Commit to QMS Ledger
        </button>
      </div>
    </section>
  );
}
