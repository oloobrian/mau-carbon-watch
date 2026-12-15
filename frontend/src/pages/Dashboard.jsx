import { Link } from "react-router-dom";
import { useResult } from "./ResultContext";
import WarningBadge from "../components/WarningBadge";
import { Card, Alert, EmptyState, InfoHint } from "../components/ui";

function StatCard({ label, value, unit, tone = "default", hint }) {
  const valueTone =
    tone === "up" ? "text-green-600" : tone === "down" ? "text-red-600" : "text-slate-900";
  return (
    <Card className="p-4">
      <div className="flex items-center text-xs font-medium uppercase tracking-wide text-slate-600">
        {label}
        {hint && <InfoHint text={hint} place="bottom" />}
      </div>
      <div className={`mt-1 text-2xl font-bold ${valueTone}`}>
        {value}
        <span className="ml-1 text-sm font-medium text-slate-600">{unit}</span>
      </div>
    </Card>
  );
}

const WARNING_HELP =
  "Illustrative thresholds guide imagery review and field verification.";
const TCHA_HELP = "Tonnes of carbon per hectare. Live estimates summarize matched valid pixels.";

export default function Dashboard() {
  const { result: r } = useResult();
  if (!r)
    return (
      <EmptyState
        title="No result yet — run a prediction to see the dashboard."
        action={<Link to="/" className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white hover:bg-green-800">Run a prediction</Link>}
      />
    );

  const changeTone = r.carbon_change > 0 ? "up" : r.carbon_change < 0 ? "down" : "default";
  const arrow = r.carbon_change > 0 ? "▲" : r.carbon_change < 0 ? "▼" : "▬";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">{r.area_label}</h1>
          <p className="mt-0.5 text-sm text-slate-600">Modeled carbon density change</p>
        </div>
        <span className="inline-flex items-center">
          <WarningBadge level={r.warning} />
          <InfoHint text={WARNING_HELP} place="bottom" />
        </span>
      </div>

      {r.demo && (
        <Alert tone="warn">Synthetic demo results for exploring the monitoring workflow.</Alert>
      )}

      {r.previous_period && r.current_period && (
        <p className="text-sm text-slate-600">
          {r.previous_period.start} to {r.previous_period.end} compared with {r.current_period.start} to {r.current_period.end}
        </p>
      )}
      {r.coverage && (
        <p className="text-sm text-slate-600">
          {r.coverage.paired_pixels.toLocaleString()} matched pixels scored.
          {" "}{r.coverage.previous_scenes} previous and {r.coverage.current_scenes} current scenes passed the scene filter.
        </p>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Previous period" value={r.previous_carbon} unit="t C/ha" hint={TCHA_HELP} />
        <StatCard label="Current period" value={r.current_carbon} unit="t C/ha" hint={TCHA_HELP} />
        <StatCard label="Change" value={`${arrow} ${r.carbon_change}`} unit="t C/ha" tone={changeTone}
          hint="Current minus previous modeled carbon density." />
        <StatCard label="Change %" value={r.percentage_change} unit="%" tone={changeTone}
          hint="Modeled density change as a percentage of the previous estimate." />
      </div>

      <Card className="p-5">
        <div className="flex items-center gap-2">
          <span className="flex items-center text-xs font-medium uppercase tracking-wide text-slate-600">
            Status
            <InfoHint text="Direction of change: Gain (carbon increased), Stable (little change), or Loss (carbon decreased)." />
          </span>
          <span className="text-lg font-semibold text-slate-900">{r.status}</span>
        </div>
        <p className="mt-3 text-slate-700">{r.message}</p>
        <div className="mt-4 rounded-lg bg-slate-50 p-3 text-sm text-slate-700">
          <div className="font-semibold text-slate-900">Recommended action</div> {r.recommended_action}
        </div>
      </Card>

      <div className="flex flex-wrap gap-3">
        <Link to="/map" className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-green-800">
          View map
        </Link>
        <Link to="/report" className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
          View report
        </Link>
      </div>
    </div>
  );
}
