// Public, browser-only comparisons. Mirrors the backend's synthetic recipe.
// The hosted bundle contains no Earth Engine configuration or research artifacts.
import thresholds from "../../backend/config/warning_thresholds.json" with { type: "json" };

export const BLOCKS = ["Eastern Mau", "South West Mau", "Transmara", "Maasai Mau", "Western Mau", "Southern Mau"];
const ENTIRE = "Entire Mau Forest Complex";
const DAY_MS = 86_400_000;
let latestJob;

// Python round uses ties-to-even for an exactly representable decimal halfway.
function rounded(value, digits) {
  const sign = Math.sign(value);
  const absolute = Math.abs(value);
  const half = absolute * (2 ** (digits + 1));
  if (Number.isSafeInteger(half) && half % 2 === 1) {
    const factor = 10 ** digits;
    const lower = Math.floor(absolute * factor);
    return sign * (lower + (lower % 2)) / factor;
  }
  return Number(value.toFixed(digits));
}

async function density(label, period) {
  const identity = new TextEncoder().encode(`${label}|${period.start}|${period.end}`);
  const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", identity));
  let remainder = 0;
  for (const byte of digest) remainder = (remainder * 256 + byte) % 3500;
  return rounded(60 + remainder / 100, 1);
}

function validatePeriod(period) {
  const datePattern = /^\d{4}-\d{2}-\d{2}$/;
  for (const value of [period?.start, period?.end]) {
    if (!datePattern.test(value ?? "") || !Number.isFinite(Date.parse(value))
        || new Date(value).toISOString().slice(0, 10) !== value) {
      throw new Error("Both observation dates must be valid calendar dates.");
    }
  }
  if (period.start < "2017-03-28" || period.end > new Date().toISOString().slice(0, 10)
      || period.end < period.start || Date.parse(period.end) - Date.parse(period.start) >= 31 * DAY_MS) {
    throw new Error("Choose an ordered observation period of at most 31 days within the Sentinel-2 date range.");
  }
}

export async function syntheticComparison(payload) {
  const { area_type, block, previous_month, current_month, model_choice = "xgboost" } = payload;
  if (!["entire_mau", "block"].includes(area_type) || (area_type === "block" && !BLOCKS.includes(block))) {
    throw new Error("Choose a supported forest region.");
  }
  if (model_choice !== "xgboost") throw new Error("Choose the supported model interface.");
  validatePeriod(previous_month);
  validatePeriod(current_month);
  if (previous_month.end >= current_month.start) throw new Error("The previous period must end before the current period starts.");

  const area = area_type === "block" ? block : ENTIRE;
  const [previous, current] = await Promise.all([density(area, previous_month), density(area, current_month)]);
  const difference = current - previous;
  const percentage = difference / previous * 100;
  const stable = thresholds.stable_band_pct;
  let status = "Loss";
  let warning = "yellow";
  if (percentage > stable) {
    status = "Gain";
    warning = "green";
  } else if (Math.abs(percentage) <= stable) {
    status = "Stable";
  } else if (-percentage >= thresholds.severe_loss_pct) {
    warning = "red";
  } else if (-percentage >= thresholds.moderate_loss_pct) {
    warning = "orange";
  }
  const change = rounded(percentage, 2);
  const message = status === "Loss"
    ? `${area}: potential carbon stock decline detected (${Math.abs(change)}% lower modeled carbon density). Field verification is recommended.`
    : status === "Gain"
      ? `${area}: modeled carbon density increased by ${change}%.`
      : `${area}: modeled carbon density is within the configured stable band.`;

  return {
    area_label: area, previous_carbon: previous, current_carbon: current,
    carbon_change: rounded(difference, 2), percentage_change: change,
    status, warning, recommended_action: thresholds.actions[warning], message,
    demo: true, previous_period: previous_month, current_period: current_month,
    map_tile_url: null, map_method: null, bounds: null, coverage: null,
  };
}

// Only the current synthetic job is retained in this browser tab.
export async function requestDemo(path, options = {}) {
  switch (path) {
    case "/blocks": return { blocks: BLOCKS, entire_mau: ENTIRE };
    case "/health": return { status: "ok", demo_mode: true };
    case "/admin/status": return { admin_enabled: false };
    case "/admin/thresholds":
      if (options.method === "PUT") throw new Error("Administration is disabled for the public synthetic demo.");
      return thresholds;
    case "/monitor": {
      const result = await syntheticComparison(JSON.parse(options.body));
      latestJob = { id: crypto.randomUUID(), status: "done", stage: "done", result, error: null };
      return latestJob;
    }
    default:
      if (latestJob && path === "/jobs/" + latestJob.id) return latestJob;
      throw new Error("This synthetic comparison is no longer available.");
  }
}
