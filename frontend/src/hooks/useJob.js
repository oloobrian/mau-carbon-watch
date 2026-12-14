import { useCallback, useRef, useState } from "react";
import { startMonitor, getJob } from "../api";

// Submit -> poll -> result state machine. Handles GEE failures via job.error.
export function useJob() {
  const [job, setJob] = useState(null);
  const [error, setError] = useState(null);
  const timer = useRef(null);

  const run = useCallback(async (payload) => {
    setError(null);
    setJob(null);
    try {
      const created = await startMonitor(payload);
      setJob(created);
      clearInterval(timer.current);
      timer.current = setInterval(async () => {
        const j = await getJob(created.id);
        setJob(j);
        if (j.status === "done" || j.status === "error") {
          clearInterval(timer.current);
          if (j.status === "error") setError(j.error);
        }
      }, 800);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  const busy = job && (job.status === "pending" || job.status === "running");
  return { job, error, busy, run };
}
