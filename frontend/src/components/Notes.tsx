"use client";

import { useEffect, useState } from "react";
import { challengeApi } from "@/lib/api";

// Unsaved text is also kept in this browser, so a stopped backend or a logout cannot lose it
const draft = {
  read(key: string) {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  },
  write(key: string, text: string) {
    try {
      localStorage.setItem(key, text);
    } catch {
      // Storage is blocked or full: saving to the backend still works
    }
  },
  /** Forget the draft, unless something newer was typed meanwhile. */
  clear(key: string, savedText: string) {
    if (draft.read(key) === savedText) localStorage.removeItem(key);
  },
};

/** Notes that save themselves shortly after you stop typing, and keep trying if that fails. */
export default function Notes({
  userId, track, day, initial,
}: { userId: string; track: string; day: number; initial: string }) {
  const key = `note:${userId}:${track}:${day}`;
  const [text, setText] = useState(() => draft.read(key) ?? initial);
  const [saved, setSaved] = useState(initial);
  const [failures, setFailures] = useState(0);
  const dirty = text !== saved;

  useEffect(() => {
    if (!dirty) return;
    const save = () =>
      challengeApi.saveNotes(track, day, text).then(
        () => {
          draft.clear(key, text);
          setSaved(text);
          setFailures(0);
        },
        () => setFailures((n) => n + 1),
      );
    const timer = setTimeout(save, failures ? 5000 : 800);
    return () => clearTimeout(timer);
  }, [dirty, text, track, day, key, failures]);

  // Leaving for another page of the app: send whatever is still unsaved
  useEffect(
    () => () => {
      const left = draft.read(key);
      if (left !== null)
        challengeApi.saveNotes(track, day, left).then(() => draft.clear(key, left), () => {});
    },
    [key, track, day],
  );

  function change(value: string) {
    draft.write(key, value);
    setText(value);
  }

  return (
    <section aria-labelledby="notes" className="mt-10">
      <div className="flex items-baseline justify-between gap-4">
        <h2 id="notes" className="text-xl font-bold">My notes</h2>
        <span role="status" className={`text-sm ${failures && dirty ? "text-bad" : "text-ink-2"}`}>
          {failures && dirty
            ? "Not saved yet. Kept in this browser, trying again…"
            : dirty
              ? "Saving…"
              : saved
                ? "Saved"
                : ""}
        </span>
      </div>
      <textarea
        aria-labelledby="notes"
        className="field mt-3 min-h-36"
        maxLength={20000}
        placeholder="What did I miss? What will I look for next time?"
        value={text}
        onChange={(e) => change(e.target.value)}
      />
    </section>
  );
}
