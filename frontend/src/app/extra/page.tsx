"use client";

/** Extra days: days that the learner adds, outside the 120 steps. */

import { useState } from "react";
import Notes from "@/components/Notes";
import OwnTopics from "@/components/OwnTopics";
import Shell from "@/components/Shell";
import { Loading, Problem } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle } from "@/hooks/usePage";
import { challengeApi, errorText } from "@/lib/api";
import { storage } from "@/lib/storage";
import type { ExtraDay } from "@/types";

/** One field for the name of a day, used to add a day and to rename one. */
function TitleForm({ label, button, initial = "", onSave, onCancel }: {
  label: string; button: string; initial?: string; onSave: (title: string) => Promise<void>; onCancel?: () => void;
}) {
  const [title, setTitle] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!title.trim()) return setError("Please enter a name for the day first.");
    setBusy(true);
    setError("");
    try {
      await onSave(title);
      setTitle("");
    } catch (e) {
      setError(errorText(e));
    }
    setBusy(false);
  }

  return (
    <form onSubmit={submit} className="grid gap-2">
      <label className="grid gap-1 font-medium">
        {label}
        <input
          className="field font-normal" value={title} maxLength={120} autoFocus={!!onCancel}
          placeholder="For example: Kafka in practice" onChange={(e) => setTitle(e.target.value)}
        />
      </label>
      {error && <p role="alert" className="text-bad">{error}</p>}
      <div className="flex flex-wrap gap-2">
        <button className="btn btn-main" disabled={busy}>{busy ? "Saving…" : button}</button>
        {onCancel && <button type="button" className="btn btn-quiet" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  );
}

function Day({ day, userId, change, remove }: {
  day: ExtraDay; userId: string; change: (f: (d: ExtraDay) => ExtraDay) => void; remove: () => void;
}) {
  const [mode, setMode] = useState<"" | "rename" | "delete">("");
  const [error, setError] = useState("");
  const done = day.topics.filter((t) => t.done).length;
  const finished = day.topics.length > 0 && done === day.topics.length;
  const [openAtFirst] = useState(!finished); // ticking the last topic must not close the day

  async function confirmDelete() {
    setError("");
    try {
      await challengeApi.deleteExtraDay(day.number);
      storage.remove(`note:${userId}:extra:${day.number}`);
      remove();
    } catch (e) {
      setError(errorText(e));
    }
  }

  return (
    <details open={openAtFirst} id={`extra-${day.number}`} data-track="own" className="block-card mt-5">
      <summary className="block-head">
        <h2 className="text-xl font-bold">{day.title}</h2>
        <span className="text-sm">Extra day {day.number}</span>
        <span className={`ml-auto text-sm font-semibold ${finished ? "done-chip" : ""}`}>
          {finished ? "✓ Done" : day.topics.length ? `${done} of ${day.topics.length} done` : "No topics yet"}
        </span>
      </summary>
      <div className="p-4 sm:px-5">
        <OwnTopics
          topics={day.topics}
          place={{ kind: "extra", number: day.number }}
          change={(f) => change((d) => ({ ...d, topics: f(d.topics) }))}
        />
        <Notes userId={userId} step={{ kind: "extra", number: day.number }} initial={day.notes} />
        <div className="mt-4 border-t border-line pt-3">
          {mode === "rename" && (
            <TitleForm
              label="New name of this day" button="Save name" initial={day.title} onCancel={() => setMode("")}
              onSave={async (title) => {
                const saved = await challengeApi.renameExtraDay(day.number, title);
                change((d) => ({ ...d, title: saved.title }));
                setMode("");
              }}
            />
          )}
          {mode === "delete" && (
            <div role="alertdialog" aria-label="Delete this day?" className="flex flex-wrap items-center gap-2">
              <p className="mr-2">Delete this day with its topics and notes? This cannot be undone.</p>
              <button className="btn btn-danger" onClick={confirmDelete}>Delete day</button>
              <button className="btn btn-quiet" onClick={() => setMode("")} autoFocus>Keep it</button>
            </div>
          )}
          {!mode && (
            <div className="flex gap-5 text-sm">
              <button className="text-button" onClick={() => setMode("rename")}>Rename day</button>
              <button className="text-button" onClick={() => setMode("delete")}>Delete day</button>
            </div>
          )}
          {error && <p role="alert" className="mt-2 text-bad">{error}</p>}
        </div>
      </div>
    </details>
  );
}

export default function ExtraDaysPage() {
  const { user } = useAuth();
  const { data, error, reload, setData } = useLoad(user && "extra", challengeApi.extraDays);
  usePageTitle("Extra days");

  return (
    <Shell>
      <div className="mx-auto max-w-3xl">
        <h1 className="text-3xl font-bold">Extra days</h1>
        <p className="mt-2 max-w-[62ch] text-ink-2">
          Add your own days for anything the plan does not cover. They are tracked like the others, and they never
          block the next step of the path.
        </p>
        {error && <div className="mt-5"><Problem error={error} onRetry={reload} /></div>}
        {!data && !error && <Loading />}
        {data && user && (
          <>
            {data.map((day) => (
              <Day
                key={day.number} day={day} userId={user.id}
                change={(f) => setData((days) => days.map((d) => (d.number === day.number ? f(d) : d)))}
                remove={() => setData((days) => days.filter((d) => d.number !== day.number))}
              />
            ))}
            <section className="mt-5 rounded-xl border-2 border-dashed border-line bg-panel p-4 sm:p-5">
              <TitleForm
                label={data.length ? "Add another day" : "Name your first extra day"} button="Add day"
                onSave={async (title) => {
                  const day = await challengeApi.addExtraDay(title);
                  setData((days) => [...days, day]);
                }}
              />
            </section>
          </>
        )}
      </div>
    </Shell>
  );
}
