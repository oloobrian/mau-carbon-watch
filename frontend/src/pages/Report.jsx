import { useState } from "react";
import { STATIC_DEMO } from "../api";
import { useResult } from "./ResultContext";
import { Link } from "react-router-dom";
import WarningBadge from "../components/WarningBadge";
import { Alert, Card, EmptyState } from "../components/ui";

export default function Report() {
  const { result: r } = useResult();
  const [downloadError, setDownloadError] = useState("");
  const [downloading, setDownloading] = useState(false);
  const download = async (format) => {
    setDownloading(true);
    setDownloadError("");
    try {
      const { downloadSyntheticReport } = await import("../staticReports.js");
      await downloadSyntheticReport(r, format);
    } catch {
      setDownloadError("The report could not be generated. Please try again.");
    } finally {
      setDownloading(false);
    }
  };
  if (!r)
    return (
      <EmptyState
        icon="📄"
        title="No result yet — run a prediction to generate a report."
        action={<Link to="/" className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white hover:bg-green-800">Run a prediction</Link>}
      />
    );

  const rows = [
    ["Selected area", r.area_label],
    ["Previous period density", `${r.previous_carbon} t C/ha`],
    ["Current period density", `${r.current_carbon} t C/ha`],
    ["Modeled density change", `${r.carbon_change} t C/ha (${r.percentage_change}%)`],
    ["Status", r.status],
    ["Recommended action", r.recommended_action],
  ];

  return (
    <div className="mx-auto max-w-2xl space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Monitoring report</h1>
        <WarningBadge level={r.warning} />
      </div>

      {r.demo && <Alert tone="warn">Synthetic demonstration data.</Alert>}
      <Card className="overflow-hidden">
        <table className="w-full text-left text-sm">
          <tbody>
            {rows.map(([k, v], i) => (
              <tr key={k} className={i % 2 ? "bg-slate-50/60" : ""}>
                <th className="w-2/5 px-4 py-3 font-medium text-slate-500">{k}</th>
                <td className="px-4 py-3 text-slate-800">{v}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      {downloadError && <Alert tone="error">{downloadError}</Alert>}
      <div className="flex flex-wrap items-center gap-3">
        {STATIC_DEMO ? (
          <>
            <button type="button" disabled={downloading} onClick={() => download("pdf")}
              className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-green-800 disabled:opacity-60">
              Download PDF
            </button>
            <button type="button" disabled={downloading} onClick={() => download("xlsx")}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-60">
              Download Excel
            </button>
          </>
        ) : r.job_id ? (
          <>
            <a href={`/api/jobs/${r.job_id}/report.pdf`} target="_blank" rel="noreferrer"
              className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-green-800">
              Download PDF
            </a>
            <a href={`/api/jobs/${r.job_id}/report.xlsx`}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
              Download Excel
            </a>
          </>
        ) : (
          <span className="text-xs text-slate-400">Run a prediction to enable downloads.</span>
        )}
      </div>
    </div>
  );
}
