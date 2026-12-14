import { useEffect, useState } from "react";
import { getAdminStatus, getThresholds, saveThresholds } from "../api";
import { Card, Field, Input, Textarea, Alert, Spinner, InfoHint } from "../components/ui";

const LEVELS = [
  ["green", "Green — gain / stable"],
  ["yellow", "Yellow — mild loss"],
  ["orange", "Orange — notable loss"],
  ["red", "Red — severe loss"],
];

export default function Admin() {
  const [token, setToken] = useState(() => localStorage.getItem("admin_token") || "");
  const [enabled, setEnabled] = useState(true);
  const [form, setForm] = useState(null);
  const [status, setStatus] = useState({ tone: null, msg: "" });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    getAdminStatus().then((s) => setEnabled(s.admin_enabled)).catch(() => {});
    getThresholds().then((t) => setForm({
      stable_band_pct: t.stable_band_pct,
      moderate_loss_pct: t.moderate_loss_pct,
      severe_loss_pct: t.severe_loss_pct,
      actions: t.actions,
    }));
  }, []);

  if (!form) return <div className="flex justify-center py-16"><Spinner className="h-6 w-6 text-green-700" /></div>;

  const num = (k) => (e) => setForm({ ...form, [k]: e.target.value === "" ? "" : Number(e.target.value) });
  const act = (lvl) => (e) => setForm({ ...form, actions: { ...form.actions, [lvl]: e.target.value } });

  const save = async (e) => {
    e.preventDefault();
    setSaving(true); setStatus({ tone: null, msg: "" });
    try {
      localStorage.setItem("admin_token", token);
      await saveThresholds(form, token);
      setStatus({ tone: "success", msg: "Thresholds saved. New predictions will use them immediately." });
    } catch (err) {
      setStatus({ tone: "error", msg: err.message });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Admin — warning thresholds</h1>
        <p className="mt-1 text-sm text-slate-500">
          Percentage-change thresholds that map a monthly carbon change to a warning level and action.
        </p>
      </div>

      {!enabled && (
        <Alert tone="warn">Admin editing is disabled on this server (no <code>ADMIN_TOKEN</code> configured). You can view the values but saving will be rejected.</Alert>
      )}

      <Card>
        <form onSubmit={save} className="space-y-6 p-6">
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Stable band %" tip="Changes within ±this percent count as Stable (yellow).">
              <Input type="number" step="0.1" min="0" value={form.stable_band_pct} onChange={num("stable_band_pct")} />
            </Field>
            <Field label="Moderate loss %" tip="Loss at or above this percent is Orange.">
              <Input type="number" step="0.1" min="0" value={form.moderate_loss_pct} onChange={num("moderate_loss_pct")} />
            </Field>
            <Field label="Severe loss %" tip="Loss at or above this percent is Red.">
              <Input type="number" step="0.1" min="0" value={form.severe_loss_pct} onChange={num("severe_loss_pct")} />
            </Field>
          </div>
          <p className="text-xs text-slate-400">Must satisfy: stable &lt; moderate &lt; severe.</p>

          <div className="space-y-3">
            <div className="flex items-center text-sm font-medium text-slate-700">
              Recommended actions
              <InfoHint text="Shown to the user for each warning level in the dashboard and report." />
            </div>
            {LEVELS.map(([lvl, label]) => (
              <Field key={lvl} label={label}>
                <Textarea rows={2} value={form.actions[lvl] || ""} onChange={act(lvl)} />
              </Field>
            ))}
          </div>

          <Field label="Admin token" tip="The ADMIN_TOKEN configured on the server. Stored in this browser for convenience.">
            <Input type="password" value={token} placeholder="Required to save"
              onChange={(e) => setToken(e.target.value)} autoComplete="off" />
          </Field>

          {status.tone && <Alert tone={status.tone === "success" ? "info" : "error"}>{status.msg}</Alert>}

          <div className="flex items-center gap-3">
            <button type="submit" disabled={saving || !token}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-green-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-green-800 focus:outline-none focus:ring-2 focus:ring-green-600 focus:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-60">
              {saving && <Spinner />}
              {saving ? "Saving…" : "Save thresholds"}
            </button>
          </div>

          <p className="text-xs text-slate-400">
            Note: on the hosted (Hugging Face) demo the filesystem is ephemeral — saved edits
            apply immediately but revert to the repo defaults when the Space restarts.
          </p>
        </form>
      </Card>
    </div>
  );
}
