import { useEffect, useRef } from "react";

/**
 * Polling hook with:
 * - Configurable interval
 * - Auto-pause when tab is hidden (visibilitychange)
 * - Auto-resume when tab regains focus
 * - Stops when `active` is false or callback returns "stop"
 */
export function usePolling(callback, intervalMs = 2000, active = true) {
  const timerRef = useRef(null);
  const callbackRef = useRef(callback);
  const activeRef = useRef(active);

  // Keep callback ref fresh without re-triggering effect
  useEffect(() => {
    callbackRef.current = callback;
  }, [callback]);

  useEffect(() => {
    activeRef.current = active;
  }, [active]);

  useEffect(() => {
    if (!active) {
      clearInterval(timerRef.current);
      timerRef.current = null;
      return;
    }

    const startPolling = () => {
      if (timerRef.current) return;
      timerRef.current = setInterval(async () => {
        if (!activeRef.current) return;
        try {
          const result = await callbackRef.current();
          if (result === "stop") {
            clearInterval(timerRef.current);
            timerRef.current = null;
          }
        } catch {
          // Swallow errors — let the next tick retry
        }
      }, intervalMs);
    };

    const stopPolling = () => {
      clearInterval(timerRef.current);
      timerRef.current = null;
    };

    const handleVisibility = () => {
      if (document.hidden) {
        stopPolling();
      } else if (activeRef.current) {
        // Immediately poll on refocus, then restart interval
        callbackRef.current().catch(() => {});
        startPolling();
      }
    };

    startPolling();
    document.addEventListener("visibilitychange", handleVisibility);

    return () => {
      stopPolling();
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [active, intervalMs]);
}
