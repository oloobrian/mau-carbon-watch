import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getBlocks } from "../api";
import { useJob } from "../hooks/useJob";
import { useResult } from "./ResultContext";
import { Card, Field, Input, Select, Alert, Spinner, InfoHint } from "../components/ui";

const S2_START = "2015-06-23"; // Sentinel-2 surface reflectance archive begins here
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
    if (e <= s) errs.push(`${name} period end date must be after its start date.`);
    if (s < S2_START) errs.push(`${name} period predates Sentinel-2 imagery (available from June 2015).`);
    if (e > now) errs.push(`${name} period is in the future — no imagery exists yet.`);
  }
  if (form.prev_start && form.curr_start && form.curr_start < form.prev_start)
    errs.push("Current period starts before the previous period — usually you compare an earlier month to a later one.");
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
  const [areaType, setAreaType] = useState("block");
  const [form, setForm] = useState({
    block: "South West Mau",
    model_choice: "xgboost",
    prev_start: "2024-03-01", prev_end: "2024-04-01",
    curr_start: "2024-06-01", curr_end: "2024-07-01",
  });
  const { job, error, busy, run } = useJob();
  const { setResult } = useResult();
  const nav = useNavigate();

  useEffect(() => { getBlocks().then((d) => setBlocks(d.blocks)); }, []);
  useEffect(() => {
    if (job?.status === "done" && job.result) { setResult({ ...job.result, job_id: job.id }); nav("/dashboard"); }
  }, [job]); // eslint-disable-line

  const upd = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const issues = validate(form);

  const submit = (e) => {
    e.preventDefault();
    if (issues.length) return;
    run({
      area_type: areaType,
      block: areaType === "block" ? form.block : null,
      model_choice: form.model_choice,
      previous_month: { start: form.prev_start, end: form.prev_end },
      current_month: { start: form.curr_start, end: form.curr_end },
    });
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Run carbon monitoring</h1>
        <p className="mt-1 text-sm text-slate-500">
          Pick an area and two months. We fetch Sentinel-2 imagery, predict carbon per month,
          and report the gain/loss with a warning level.
        </p>
      </div>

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
            <legend className="flex items-center px-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
              Previous period
              <InfoHint text="The earlier month. We build one cloud-free median Sentinel-2 composite from all imagery in this date range." />
            </legend>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Start"><Input type="date" value={form.prev_start} onChange={upd("prev_start")} /></Field>
              <Field label="End"><Input type="date" value={form.prev_end} onChange={upd("prev_end")} /></Field>
            </div>
          </fieldset>

          <fieldset className="rounded-lg border border-slate-200 p-4">
            <legend className="flex items-center px-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
              Current period
              <InfoHint text="The later month to compare against. Carbon change = current − previous." />
            </legend>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Start"><Input type="date" value={form.curr_start} onChange={upd("curr_start")} /></Field>
              <Field label="End"><Input type="date" value={form.curr_end} onChange={upd("curr_end")} /></Field>
            </div>
          </fieldset>

          <Field label="Model" tip="XGBoost is the deployed model — it predicts above-ground biomass from 7 Sentinel-2 vegetation indices, then converts to carbon.">

            <Select value={form.model_choice} onChange={upd("model_choice")}>
              <option value="xgboost">XGBoost (deployed)</option>
              <option value="random_forest">Random Forest</option>
            </Select>
          </Field>

          {!busy && issues.length > 0 && (
            <Alert tone="warn">
              <ul className="list-inside list-disc space-y-0.5">
                {issues.map((m) => <li key={m}>{m}</li>)}
              </ul>
            </Alert>
          )}

          <div className="flex items-center gap-3">
            <button type="submit" disabled={busy || issues.length > 0}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-green-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-green-800 focus:outline-none focus:ring-2 focus:ring-green-600 focus:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-60">
              {busy && <Spinner />}
              {busy ? (job?.stage || "Working…") : "Run carbon monitoring"}
            </button>
            {busy && <span className="text-sm text-slate-500">This can take 30 s–2 min for large blocks.</span>}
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
