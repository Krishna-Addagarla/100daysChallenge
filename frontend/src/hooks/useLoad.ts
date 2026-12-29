"use client";

import { useCallback, useEffect, useState } from "react";

/** Loads data when `key` changes. Returns the data, an error message, and ways to reload or change it. */
export function useLoad<T>(key: string | null, load: () => Promise<T>) {
  const [state, setState] = useState<{ key: string; data?: T; error?: string } | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (key === null) return;
    let stale = false;
    load().then(
      (data) => !stale && setState({ key, data }),
      (e: unknown) => !stale && setState({ key, error: e instanceof Error ? e.message : String(e) }),
    );
    return () => {
      stale = true;
    };
    // `load` is a new function on every render; `key` says when the request really changes
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, attempt]);

  const reload = useCallback(() => setAttempt((n) => n + 1), []);
  const setData = useCallback(
    (change: (data: T) => T) =>
      setState((s) => (s?.data === undefined ? s : { key: s.key, data: change(s.data) })),
    [],
  );
  const current = state?.key === key ? state : null;
  return { data: current?.data, error: current?.error, reload, setData };
}
