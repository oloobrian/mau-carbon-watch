const BASE = "/api";

export async function getBlocks() {
  const r = await fetch(`${BASE}/blocks`);
  return r.json();
}

export async function startMonitor(payload) {
  const r = await fetch(`${BASE}/monitor`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!r.ok) throw new Error((await r.json()).detail || "request failed");
  return r.json();
}

export async function getJob(id) {
  const r = await fetch(`${BASE}/jobs/${id}`);
  return r.json();
}

export async function getAdminStatus() {
  const r = await fetch(`${BASE}/admin/status`);
  return r.json();
}

export async function getThresholds() {
  const r = await fetch(`${BASE}/admin/thresholds`);
  return r.json();
}

export async function saveThresholds(data, token) {
  const r = await fetch(`${BASE}/admin/thresholds`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(data),
  });
  if (!r.ok) throw new Error((await r.json()).detail || "save failed");
  return r.json();
}
