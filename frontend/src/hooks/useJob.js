import { useCallback, useEffect, useRef, useState } from "react";
import { startMonitor, getJob } from "../api";

const POLL_INTERVAL_MS = 800;
const WAIT_LIMIT_MS = 5 * 60_000;

export function useJob() {
  const [job, setJob] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const generation = useRef(0);
  const active = useRef(false);

  useEffect(() => () => {
    generation.current += 1;
    active.current = false;
  }, []);

  const run = useCallback(async (payload) => {
    if (active.current) return;
    active.current = true;
    const id = ++generation.current;
    const isCurrent = () => generation.current === id;
    setBusy(true);
    setError(null);
    setJob(null);
    const deadline = Date.now() + WAIT_LIMIT_MS;
    try {
      let next = await startMonitor(payload);
      while (isCurrent()) {
        setJob(next);
        if (next.status === "done") break;
        if (next.status === "error") throw new Error(next.error);
        if (Date.now() >= deadline) {
          throw new Error("Monitoring took too long to finish. Try a shorter area comparison in a new job.");
        }
        await new Promise((resolve) => setTimeout(resolve, POLL_INTERVAL_MS));
        if (isCurrent()) next = await getJob(next.id);
      }
    } catch (problem) {
      if (isCurrent()) setError(problem.message);
    } finally {
      if (isCurrent()) {
        active.current = false;
        setBusy(false);
      }
    }
  }, []);

  return { job, error, busy, run };
}
