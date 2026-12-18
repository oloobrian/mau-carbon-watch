import { useEffect, useState } from "react";
import { getAdminStatus, getThresholds, saveThresholds, STATIC_DEMO } from "../api";
import { Card, Field, Input, Textarea, Alert, Spinner, InfoHint } from "../components/ui";

const LEVELS = [
  ["green", "Green · modeled gain"],
  ["yellow", "Yellow · stable or slight modeled loss"],
  ["orange", "Orange — notable loss"],
  ["red", "Red — severe loss"],
];

export default function Admin() {
  const [token, setToken] = useState("");
  const [enabled, setEnabled] = useState(false);
  const [form, setForm] = useState(null);
  const [status, setStatus] = useState({ tone: null, msg: "" });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let visible = true;
    try { localStorage.removeItem("admin_token"); } catch { /* Storage can be blocked. */ }
    Promise.all([getAdminStatus(), getThresholds()]).then(([admin, thresholds]) => {
      if (!visible) return;
      setEnabled(admin.admin_enabled);
      setForm(thresholds);
    }).catch((error) => {
      if (visible) setStatus({ tone: "error", msg: error.message });
    });
    return () => { visible = false; };
  }, []);

  if (!form && status.msg) return <Alert tone="error">{status.msg}</Alert>;
  if (!form) return <div className="flex justify-center py-16" role="status"><Spinner className="h-6 w-6 text-green-700" /><span className="sr-only">Loading thresholds</span></div>;

  const num = (k) => (e) => setForm({ ...form, [k]: e.target.value === "" ? "" : Number(e.target.value) });
  const act = (lvl) => (e) => setForm({ ...form, actions: { ...form.actions, [lvl]: e.target.value } });

  const save = async (e) => {
    e.preventDefault();
    setSaving(true); setStatus({ tone: null, msg: "" });
    try {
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
          Illustrative thresholds for triaging changes in modeled carbon density.
        </p>
      </div>

      {!enabled && (
        <Alert tone="warn">{STATIC_DEMO ? "The public synthetic demo uses fixed, illustrative warning thresholds." : <>Admin editing is disabled on this server (no <code>ADMIN_TOKEN</code> configured). You can view the values but saving will be rejected.</>}</Alert>
      )}

      <Card>
        <form onSubmit={save} className="space-y-6 p-6">
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Stable band %" tip="Changes within ±this percent count as Stable (yellow).">
              <Input readOnly={!enabled} type="number" step="0.1" min="0" value={form.stable_band_pct} onChange={num("stable_band_pct")} />
            </Field>
            <Field label="Moderate loss %" tip="Loss at or above this percent is Orange.">
              <Input readOnly={!enabled} type="number" step="0.1" min="0" value={form.moderate_loss_pct} onChange={num("moderate_loss_pct")} />
            </Field>
            <Field label="Severe loss %" tip="Loss at or above this percent is Red.">
              <Input readOnly={!enabled} type="number" step="0.1" min="0" value={form.severe_loss_pct} onChange={num("severe_loss_pct")} />
            </Field>
          </div>
          <p className="text-xs text-slate-600">Set the stable threshold below moderate, and moderate below severe.</p>

          <div className="space-y-3">
            <div className="flex items-center text-sm font-medium text-slate-700">
              Recommended actions
              <InfoHint text="Shown to the user for each warning level in the dashboard and report." />
            </div>
            {LEVELS.map(([lvl, label]) => (
              <Field key={lvl} label={label}>
                <Textarea readOnly={!enabled} rows={2} maxLength={400} value={form.actions[lvl] || ""} onChange={act(lvl)} />
              </Field>
            ))}
          </div>

          {!STATIC_DEMO && (<>
          <Field label="Admin token" tip="Enter the token configured on the server.">
            <Input type="password" value={token} placeholder="Required to save"
              onChange={(e) => setToken(e.target.value)} autoComplete="off" />
          </Field>

          {status.tone && <Alert tone={status.tone === "success" ? "info" : "error"}>{status.msg}</Alert>}

          <div className="flex items-center gap-3">
            <button type="submit" disabled={saving || !enabled || !token}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-green-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-green-800 focus:outline-none focus:ring-2 focus:ring-green-600 focus:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-60">
              {saving && <Spinner />}
              {saving ? "Saving…" : "Save thresholds"}
            </button>
          </div>

          <p className="text-xs text-slate-600">
            New comparisons use saved thresholds. Container deployments need a persistent config volume to retain edits.
          </p>
          </>)}
        </form>
      </Card>
    </div>
  );
}
