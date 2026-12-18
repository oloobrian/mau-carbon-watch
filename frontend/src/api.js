const REQUEST_TIMEOUT_MS = 15_000;
export const STATIC_DEMO = import.meta.env.MODE === "pages";

async function request(path, options) {
  if (STATIC_DEMO) return (await import("./staticDemo.js")).requestDemo(path, options);
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch("/api" + path, { ...options, signal: controller.signal });
    const data = await response.json().catch(() => null);
    if (!response.ok) {
      const detail = data?.detail;
      const message = Array.isArray(detail)
        ? detail.map((issue) => issue.msg).filter(Boolean).join(" ")
        : detail;
      throw new Error(message || ("Request failed (" + response.status + ")."));
    }
    if (data === null) throw new Error("The monitoring server returned an unreadable response.");
    return data;
  } catch (error) {
    if (controller.signal.aborted) throw new Error("The monitoring server did not respond in time.");
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

export const getBlocks = () => request("/blocks");
export const getHealth = () => request("/health");
export const getJob = (id) => request("/jobs/" + encodeURIComponent(id));
export const getAdminStatus = () => request("/admin/status");
export const getThresholds = () => request("/admin/thresholds");

export function startMonitor(payload) {
  return request("/monitor", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function saveThresholds(data, token) {
  return request("/admin/thresholds", {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(data),
  });
}
