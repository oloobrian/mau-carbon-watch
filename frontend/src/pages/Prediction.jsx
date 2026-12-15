import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getBlocks, getHealth } from "../api";
import { useJob } from "../hooks/useJob";
import { useResult } from "./ResultContext";
import { Card, Field, Input, Select, Alert, Spinner, InfoHint } from "../components/ui";

const S2_START = "2017-03-28";
const DAY_MS = 86_400_000;
const today = () => new Date().toISOString().slice(0, 10);

// Catch obviously-bad date ranges before hitting the backend.
function validate(form) {
  const errs = [];
  const now = today();
  for (const [name, s, e] of [
    ["Previous", form.prev_start, form.prev_end],
    ["Current", form.curr_start, form.curr_end],
  ]) {
    if (!s || !e) { errs.push(`${name} period needs both a start and end date.`); continue; }
    if (e < s) errs.push(`${name} period must end on or after its start date.`);
    if (Date.parse(e) - Date.parse(s) >= 31 * DAY_MS) errs.push(`${name} period may span at most 31 days.`);
    if (s < S2_START) errs.push(`${name} period predates this surface reflectance collection.`);
    if (e > now) errs.push(`${name} period is in the future — no imagery exists yet.`);
  }
  if (form.prev_end && form.curr_start && form.curr_start <= form.prev_end)
    errs.push("The previous period must end before the current period starts.");
  return errs;
}

// Turn raw fetch/backend errors into something a user can act on.
function friendlyError(msg) {
  if (!msg) return "Something went wrong. Please try again.";
  if (/failed to fetch|networkerror|load failed/i.test(msg))
    return "Couldn't reach the server. Check your connection and try again.";
  return msg; // backend already returns human-readable domain messages
}

export default function Prediction() {
  const [blocks, setBlocks] = useState([]);
  const [mode, setMode] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [areaType, setAreaType] = useState("block");
  const [form, setForm] = useState({
    block: "South West Mau",
    prev_start: "2024-03-01", prev_end: "2024-03-31",
    curr_start: "2024-06-01", curr_end: "2024-06-30",
  });
  const { job, error, busy, run } = useJob();
  const { setResult } = useResult();
  const nav = useNavigate();

  useEffect(() => {
    let visible = true;
    Promise.all([getBlocks(), getHealth()]).then(([areas, health]) => {
      if (!visible) return;
      setBlocks(areas.blocks);
      setMode(health.demo_mode ? "demo" : "live");
    }).catch((problem) => {
      if (visible) setLoadError(friendlyError(problem.message));
    });
    return () => { visible = false; };
  }, []);
  useEffect(() => {
    if (job?.status === "done" && job.result) { setResult({ ...job.result, job_id: job.id }); nav("/dashboard"); }
  }, [job, setResult, nav]);

  const upd = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const issues = validate(form);

  const submit = (e) => {
    e.preventDefault();
    if (issues.length || !mode || busy) return;
    run({
      area_type: areaType,
      block: areaType === "block" ? form.block : null,
      previous_month: { start: form.prev_start, end: form.prev_end },
      current_month: { start: form.curr_start, end: form.curr_end },
    });
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Run carbon monitoring</h1>
        <p className="mt-1 text-sm text-slate-500">
          Compare modeled carbon density for one area over two non-overlapping date ranges.
        </p>
      </div>

      {mode === "demo" && <Alert tone="warn">Synthetic demo. Results illustrate the workflow.</Alert>}
      {loadError && <Alert tone="error">{loadError}</Alert>}

      <Card>
        <form onSubmit={submit} className="space-y-6 p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Monitoring area" tip="Choose the whole Mau Forest Complex or a single forest block to monitor.">
              <Select value={areaType} onChange={(e) => setAreaType(e.target.value)}>
                <option value="entire_mau">Entire Mau Forest Complex</option>
                <option value="block">Specific forest block</option>
              </Select>
            </Field>
            {areaType === "block" && (
              <Field label="Forest block">
                <Select value={form.block} onChange={upd("block")}>
                  {blocks.map((b) => <option key={b}>{b}</option>)}
                </Select>
              </Field>
            )}
          </div>

          <fieldset className="rounded-lg border border-slate-200 p-4">
            <legend className="flex items-center px-1 text-xs font-semibold uppercase tracking-wide text-slate-600">
              Previous period
              <InfoHint text="Both dates are included. Live mode composites the usable Sentinel-2 observations." />
            </legend>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Start"><Input type="date" value={form.prev_start} onChange={upd("prev_start")} /></Field>
              <Field label="End"><Input type="date" value={form.prev_end} onChange={upd("prev_end")} /></Field>
            </div>
          </fieldset>

          <fieldset className="rounded-lg border border-slate-200 p-4">
            <legend className="flex items-center px-1 text-xs font-semibold uppercase tracking-wide text-slate-600">
              Current period
              <InfoHint text="The later range starts after the previous range ends." />
            </legend>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Start"><Input type="date" value={form.curr_start} onChange={upd("curr_start")} /></Field>
              <Field label="End"><Input type="date" value={form.curr_end} onChange={upd("curr_end")} /></Field>
            </div>
          </fieldset>

          {!busy && issues.length > 0 && (
            <Alert tone="warn">
              <ul className="list-inside list-disc space-y-0.5">
                {issues.map((m) => <li key={m}>{m}</li>)}
              </ul>
            </Alert>
          )}

          <div className="flex items-center gap-3">
            <button type="submit" disabled={busy || !mode || issues.length > 0}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-green-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-green-800 focus:outline-none focus:ring-2 focus:ring-green-600 focus:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-60">
              {busy && <Spinner />}
              {busy ? (job?.stage || "Working…") : "Run carbon monitoring"}
            </button>
            {busy && <span role="status" className="text-sm text-slate-600">{job?.stage || "Submitting comparison"}</span>}
          </div>

          {error && !busy && (
            <Alert tone="error">
              <p className="font-semibold">Prediction failed</p>
              <p className="mt-0.5">{friendlyError(error)}</p>
              <p className="mt-1 text-xs opacity-70">Adjust the form above and run again.</p>
            </Alert>
          )}
        </form>
      </Card>
    </div>
  );
}
