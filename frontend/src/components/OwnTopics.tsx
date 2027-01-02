"use client";

/** The learner's own topics on one day: add, tick, change, move and delete. */

import { useId, useState } from "react";
import { TRACK_LINKS } from "@/components/Shell";
import { Check, hours } from "@/components/bits";
import { challengeApi, errorText } from "@/lib/api";
import type { ExtraDay, OwnTopic, Place, TopicFields, TrackSlug } from "@/types";

const MINUTES = [15, 30, 45, 60, 90, 120, 180];
const placeName = ({ kind, number }: Place) =>
  ({ day: `Day ${number}`, practice: `Practice day ${number}`, extra: `Extra day ${number}` })[kind];
const range = (n: number) => Array.from({ length: n }, (_, i) => i + 1);

/** Where a topic belongs. Extra days are loaded when the form opens. */
function PlaceSelect({ place, extra, onChange }: { place: Place; extra: ExtraDay[]; onChange: (p: Place) => void }) {
  const numbers = extra.some((d) => d.number === place.number) || place.kind !== "extra"
    ? extra : [{ number: place.number, title: "" } as ExtraDay, ...extra];
  return (
    <label className="grid gap-1 font-medium">
      On which day
      <select
        className="field font-normal"
        value={`${place.kind}-${place.number}`}
        onChange={(e) => {
          const [kind, number] = e.target.value.split("-");
          onChange({ kind: kind as Place["kind"], number: Number(number) });
        }}
      >
        {numbers.length > 0 && (
          <optgroup label="Extra days">
            {numbers.map((d) => <option key={d.number} value={`extra-${d.number}`}>Extra day {d.number}{d.title && `: ${d.title}`}</option>)}
          </optgroup>
        )}
        <optgroup label="Study days">
          {range(100).map((n) => <option key={n} value={`day-${n}`}>Day {n}</option>)}
        </optgroup>
        <optgroup label="Practice days">
          {range(20).map((n) => <option key={n} value={`practice-${n}`}>Practice day {n}</option>)}
        </optgroup>
      </select>
    </label>
  );
}

function TopicForm({ place, topic, onSave, onCancel }: {
  place: Place; topic?: OwnTopic; onSave: (fields: TopicFields) => Promise<void>; onCancel: () => void;
}) {
  const [fields, setFields] = useState<TopicFields>({
    kind: place.kind, number: place.number, title: topic?.title ?? "", track: topic?.track ?? "",
    url: topic?.url ?? "", minutes: topic?.minutes ?? 30,
  });
  const [extra, setExtra] = useState<ExtraDay[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (change: Partial<TopicFields>) => setFields((f) => ({ ...f, ...change }));

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!fields.title.trim()) return setError("Please enter a topic first.");
    setBusy(true);
    setError("");
    try {
      await onSave(fields);
    } catch (e) {
      setError(errorText(e));
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="my-3 grid gap-4 rounded-xl bg-sunk p-4">
      <label className="grid gap-1 font-medium">
        Topic
        <input
          className="field font-normal" value={fields.title} maxLength={200} autoFocus
          placeholder="For example: Bloom filters" onChange={(e) => set({ title: e.target.value })}
        />
      </label>
      <label className="grid gap-1 font-medium">
        Link, if you have one
        <input
          className="field font-normal" value={fields.url} maxLength={480} inputMode="url" autoCapitalize="none"
          placeholder="https://" onChange={(e) => set({ url: e.target.value })}
        />
      </label>
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="grid gap-1 font-medium">
          Belongs to
          <select className="field font-normal" value={fields.track} onChange={(e) => set({ track: e.target.value as TrackSlug | "" })}>
            <option value="">Something else</option>
            {TRACK_LINKS.map((t) => <option key={t.slug} value={t.slug}>{t.label}</option>)}
          </select>
        </label>
        <label className="grid gap-1 font-medium">
          Time
          <select className="field font-normal" value={fields.minutes} onChange={(e) => set({ minutes: Number(e.target.value) })}>
            {[...new Set([...MINUTES, fields.minutes])].sort((a, b) => a - b).map((m) => <option key={m} value={m}>{hours(m)}</option>)}
          </select>
        </label>
      </div>
      {topic && (extra
        ? <PlaceSelect place={fields} extra={extra} onChange={set} />
        : (
          <button
            type="button" className="text-button justify-self-start"
            onClick={() => challengeApi.extraDays().then(setExtra, () => setExtra([]))}
          >
            Move to another day
          </button>
        ))}
      {error && <p role="alert" className="text-bad">{error}</p>}
      <div className="flex flex-wrap gap-2">
        <button className="btn btn-main" disabled={busy}>{busy ? "Saving…" : topic ? "Save" : "Add topic"}</button>
        <button type="button" className="btn btn-quiet" onClick={onCancel}>Cancel</button>
      </div>
    </form>
  );
}

function Topic({ topic, onTick, onEdit, onDelete }: {
  topic: OwnTopic; onTick: (done: boolean) => void; onEdit: () => void; onDelete: () => void;
}) {
  const id = useId();
  const [asking, setAsking] = useState(false);
  return (
    <li data-track={topic.track || undefined} className="flex gap-2 py-2">
      <Check id={id} checked={topic.done} onChange={onTick} />
      <div className="min-w-0 flex-1 pt-2">
        <div className="flex items-baseline justify-between gap-3">
          <label htmlFor={id} className={`cursor-pointer font-semibold wrap-anywhere ${topic.done ? "text-ink-2 line-through" : ""}`}>
            {topic.title}
          </label>
          <span className="shrink-0 text-sm text-ink-2">{hours(topic.minutes)}</span>
        </div>
        {asking ? (
          <div role="alertdialog" aria-label="Delete this topic?" className="flex flex-wrap items-center gap-2 py-1">
            <span className="mr-1">Delete this topic?</span>
            <button className="btn btn-danger" onClick={onDelete}>Delete</button>
            <button className="btn btn-quiet" onClick={() => setAsking(false)} autoFocus>Keep it</button>
          </div>
        ) : (
          <div className="flex flex-wrap items-center gap-x-5 text-sm">
            {topic.track && <span className="font-semibold text-accent">{TRACK_LINKS.find((t) => t.slug === topic.track)?.label}</span>}
            {topic.url && <a href={topic.url} target="_blank" rel="noreferrer" className="inline-flex min-h-9 items-center text-accent underline">Open link</a>}
            <button className="text-button" aria-label={`Change ${topic.title}`} onClick={onEdit}>Change</button>
            <button className="text-button" aria-label={`Delete ${topic.title}`} onClick={() => setAsking(true)}>Delete</button>
          </div>
        )}
      </div>
    </li>
  );
}

export default function OwnTopics({ topics, place, change, onSaved }: {
  topics: OwnTopic[]; place: Place; change: (f: (topics: OwnTopic[]) => OwnTopic[]) => void; onSaved?: () => void;
}) {
  const [form, setForm] = useState<"" | "new" | number>(""); // the id of the topic being changed
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const replace = (topic: OwnTopic) => change((all) => all.map((t) => (t.id === topic.id ? topic : t)));

  async function tick(topic: OwnTopic, done: boolean) {
    setError("");
    replace({ ...topic, done }); // at once; taken back if it was not saved
    try {
      await challengeApi.tickTopic(topic.id, done);
      onSaved?.();
    } catch (e) {
      replace(topic);
      setError(`"${topic.title}" was not saved. ${errorText(e)}`);
    }
  }

  async function remove(topic: OwnTopic) {
    setError("");
    try {
      await challengeApi.deleteTopic(topic.id);
      change((all) => all.filter((t) => t.id !== topic.id));
      onSaved?.();
    } catch (e) {
      setError(errorText(e));
    }
  }

  async function save(fields: TopicFields, old?: OwnTopic) {
    const topic = old ? await challengeApi.changeTopic(old.id, fields) : await challengeApi.addTopic(fields);
    const moved = topic.kind !== place.kind || topic.number !== place.number;
    if (!old) change((all) => [...all, topic]);
    else if (moved) change((all) => all.filter((t) => t.id !== topic.id));
    else replace(topic);
    setMessage(moved ? `"${topic.title}" is now on ${placeName(topic).toLowerCase()}.` : "");
    setForm("");
    onSaved?.();
  }

  return (
    <div>
      {topics.length > 0 && (
        <ul className="divide-y divide-line">
          {topics.map((t) =>
            form === t.id ? (
              <li key={t.id}><TopicForm place={place} topic={t} onSave={(f) => save(f, t)} onCancel={() => setForm("")} /></li>
            ) : (
              <Topic key={t.id} topic={t} onTick={(done) => tick(t, done)} onEdit={() => setForm(t.id)} onDelete={() => remove(t)} />
            ),
          )}
        </ul>
      )}
      <p role="status" className={message ? "my-2 text-good" : "sr-only"}>{message}</p>
      {error && <p role="alert" className="my-2 text-bad">{error}</p>}
      {form === "new"
        ? <TopicForm place={place} onSave={(f) => save(f)} onCancel={() => setForm("")} />
        : <button className="btn mt-2" onClick={() => { setForm("new"); setMessage(""); }}>+ Add a topic</button>}
    </div>
  );
}
