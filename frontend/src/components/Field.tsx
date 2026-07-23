import clsx from "clsx";
import type { ComplaintFields } from "../types";

type Common = {
  label: string;
  name: keyof ComplaintFields;
  value: string | null;
  changed?: boolean;
  placeholder?: string;
  onChange: (name: keyof ComplaintFields, value: string) => void;
};

const cls = (changed?: boolean, filled?: boolean) =>
  clsx("field-input", changed ? "field-changed" : filled && "field-filled");

export function TextField({
  label,
  name,
  value,
  changed,
  placeholder = "Awaiting AI extraction…",
  onChange,
}: Common) {
  return (
    <div>
      <label className="field-label">{label}</label>
      <input
        type="text"
        className={cls(changed, !!value)}
        placeholder={placeholder}
        value={value ?? ""}
        onChange={(e) => onChange(name, e.target.value)}
      />
    </div>
  );
}

export function TextArea({
  label,
  name,
  value,
  changed,
  placeholder = "Awaiting AI extraction…",
  onChange,
  rows = 3,
}: Common & { rows?: number }) {
  return (
    <div className="sm:col-span-2">
      <label className="field-label">{label}</label>
      <textarea
        rows={rows}
        className={clsx(cls(changed, !!value), "resize-y leading-relaxed")}
        placeholder={placeholder}
        value={value ?? ""}
        onChange={(e) => onChange(name, e.target.value)}
      />
    </div>
  );
}

export function SelectField({
  label,
  name,
  value,
  changed,
  options,
  onChange,
  placeholder = "Awaiting AI classification…",
}: Common & { options: string[] }) {
  return (
    <div>
      <label className="field-label">{label}</label>
      <select
        className={clsx(cls(changed, !!value), !value && "text-slate-400")}
        value={value ?? ""}
        onChange={(e) => onChange(name, e.target.value)}
      >
        <option value="" disabled>
          {placeholder}
        </option>
        {value && !options.includes(value) && <option value={value}>{value}</option>}
        {options.map((opt) => (
          <option key={opt} value={opt}>
            {opt}
          </option>
        ))}
      </select>
    </div>
  );
}
