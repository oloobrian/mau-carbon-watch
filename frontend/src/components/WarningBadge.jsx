const COLORS = {
  green: "bg-green-50 text-green-700 ring-green-600/20",
  yellow: "bg-yellow-50 text-yellow-800 ring-yellow-600/20",
  orange: "bg-orange-50 text-orange-700 ring-orange-600/20",
  red: "bg-red-50 text-red-700 ring-red-600/20",
};

const DOTS = {
  green: "bg-green-500",
  yellow: "bg-yellow-500",
  orange: "bg-orange-500",
  red: "bg-red-500",
};

export default function WarningBadge({ level }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide ring-1 ring-inset ${COLORS[level] || "bg-slate-100 text-slate-600 ring-slate-300"}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${DOTS[level] || "bg-slate-400"}`} />
      {level}
    </span>
  );
}
