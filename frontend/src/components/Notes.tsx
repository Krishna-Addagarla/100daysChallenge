"use client";

import { useEffect, useId, useState } from "react";
import { ApiError, challengeApi } from "@/lib/api";
import { storage } from "@/lib/storage";
import type { Place } from "@/types";

/** Notes that save themselves shortly after you stop typing, and keep trying if that fails.
    Unsaved text is also kept in this browser, so a stopped backend or a logout cannot lose it. */
export default function Notes({ userId, step, initial }: { userId: string; step: Place; initial: string }) {
  const { kind, number } = step;
  const key = `note:${userId}:${kind}:${number}`;
  const id = useId();
  const [text, setText] = useState(() => storage.get(key) ?? initial);
  const [saved, setSaved] = useState(initial);
  const [failures, setFailures] = useState(0);
  const [refused, setRefused] = useState("");
  const dirty = text !== saved;

  useEffect(() => {
    if (!dirty || refused) return;
    const save = () =>
      challengeApi.saveNotes({ kind, number }, text).then(
        () => {
          if (storage.get(key) === text) storage.remove(key); // unless something newer was typed meanwhile
          setSaved(text);
          setFailures(0);
        },
        (e) => {
          // Sending the same text again cannot help when the server refuses it
          if (e instanceof ApiError && [404, 422].includes(e.status)) setRefused(e.message);
          else setFailures((n) => n + 1);
        },
      );
    const timer = setTimeout(save, failures ? 5000 : 800);
    return () => clearTimeout(timer);
  }, [dirty, refused, text, kind, number, key, failures]);

  // Leaving for another page of the app: send whatever is still unsaved
  useEffect(
    () => () => {
      const left = storage.get(key);
      if (left !== null)
        challengeApi.saveNotes({ kind, number }, left).then(
          () => { if (storage.get(key) === left) storage.remove(key); },
          () => {},
        );
    },
    [key, kind, number],
  );

  function change(value: string) {
    storage.set(key, value);
    setRefused("");
    setText(value);
  }

  const status = refused || (!dirty ? (saved ? "Saved" : "") : failures ? "Not saved yet. Kept in this browser, trying again…" : "Saving…");
  return (
    <section aria-labelledby={id} className="mt-8">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4">
        <h2 id={id} className="text-xl font-bold">My notes</h2>
        <span role="status" className={`text-sm ${dirty && (failures || refused) ? "text-bad" : "text-ink-2"}`}>{status}</span>
      </div>
      <textarea
        aria-labelledby={id}
        className="field mt-3 min-h-36"
        maxLength={20000}
        placeholder="What did I miss? What will I look for next time?"
        value={text}
        onChange={(e) => change(e.target.value)}
      />
    </section>
  );
}
