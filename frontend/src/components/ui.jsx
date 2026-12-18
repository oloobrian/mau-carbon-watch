import { cloneElement, useId } from "react";

export function Card({ className = "", children }) {
  return (
    <div className={`rounded-xl border border-slate-200 bg-white shadow-card ${className}`}>
      {children}
    </div>
  );
}

export function Spinner({ className = "" }) {
  return (
    <svg aria-hidden="true" className={`h-4 w-4 animate-spin ${className}`} viewBox="0 0 24 24" fill="none">
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.4 0 0 5.4 0 12h4z" />
    </svg>
  );
}

const ALERT_TONES = {
  info: "bg-slate-50 text-slate-700 border-slate-200",
  warn: "bg-amber-50 text-amber-800 border-amber-200",
  error: "bg-red-50 text-red-700 border-red-200",
};

export function Alert({ tone = "info", className = "", children }) {
  return (
    <div role={tone === "error" ? "alert" : "status"} className={`rounded-lg border px-4 py-3 text-sm ${ALERT_TONES[tone]} ${className}`}>
      {children}
    </div>
  );
}

export function Field({ label, hint, tip, children }) {
  const generatedId = useId();
  const id = children.props.id || generatedId;
  const hintId = hint ? `${id}-hint` : undefined;
  return (
    <div>
      <div className="flex items-center text-sm font-medium text-slate-700">
        <label htmlFor={id}>{label}</label>
        {tip && <InfoHint text={tip} />}
      </div>
      {cloneElement(children, { id, "aria-describedby": hintId || children.props["aria-describedby"] })}
      {hint && <span id={hintId} className="mt-1 block text-xs text-slate-600">{hint}</span>}
    </div>
  );
}

const INPUT =
  "mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 shadow-sm transition focus:border-green-600 focus:outline-none focus:ring-2 focus:ring-green-600/20";

export function Select({ className = "", ...props }) {
  return <select className={`${INPUT} ${className}`} {...props} />;
}

export function Input({ className = "", ...props }) {
  return <input className={`${INPUT} ${className}`} {...props} />;
}

export function Textarea({ className = "", ...props }) {
  return <textarea className={`${INPUT} ${className}`} {...props} />;
}

// Floating explanation shown on hover / keyboard focus. `place` = "top" | "bottom".
export function Tooltip({ text, place = "top", children }) {
  const id = useId();
  const pos =
    place === "bottom"
      ? "xl:top-full xl:bottom-auto xl:mt-2"
      : "xl:bottom-full xl:mb-2";
  const arrow =
    place === "bottom"
      ? "bottom-full border-b-slate-900 border-t-transparent"
      : "top-full border-t-slate-900 border-b-transparent";
  return (
    <span className="group relative inline-flex items-center">
      {cloneElement(children, { "aria-describedby": id })}
      <span
        id={id}
        role="tooltip"
        className={`pointer-events-none fixed inset-x-4 bottom-4 z-50 xl:absolute xl:left-1/2 xl:right-auto xl:w-60 xl:-translate-x-1/2 rounded-lg bg-slate-900 px-3 py-2 text-xs font-normal normal-case leading-snug tracking-normal text-white opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100 group-focus-within:opacity-100 ${pos}`}
      >
        {text}
        <span className={`absolute hidden xl:block left-1/2 -translate-x-1/2 border-4 border-x-transparent ${arrow}`} />
      </span>
    </span>
  );
}

// A small "i" affordance that reveals a Tooltip on hover/focus.
export function InfoHint({ text, place = "top" }) {
  return (
    <Tooltip text={text} place={place}>
      <button
        type="button"
        aria-label="More information"
        className="ml-1 inline-flex h-4 w-4 cursor-help items-center justify-center rounded-full bg-slate-200 text-[10px] font-bold text-slate-600 transition hover:bg-slate-300 focus:outline-none focus:ring-2 focus:ring-green-600/30"
      >
        i
      </button>
    </Tooltip>
  );
}

export function EmptyState({ icon = "🌲", title, action }) {
  return (
    <Card className="mx-auto max-w-md">
      <div className="flex flex-col items-center gap-3 px-6 py-12 text-center">
        <div className="text-4xl">{icon}</div>
        <p className="text-slate-600">{title}</p>
        {action}
      </div>
    </Card>
  );
}
