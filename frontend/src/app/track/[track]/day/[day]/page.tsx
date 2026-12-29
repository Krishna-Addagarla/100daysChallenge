"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import Notes from "@/components/Notes";
import Shell from "@/components/Shell";
import TaskItem from "@/components/TaskItem";
import { Bar, Problem, Rich, hours, niceDate } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle } from "@/hooks/usePage";
import { challengeApi, localToday } from "@/lib/api";
import type { DayDetail, Task } from "@/types";

const SECTIONS: Record<Task["kind"], { title: string; help: string }> = {
  learn: { title: "Learn", help: "Tick a topic when you could teach it to someone else." },
  solve: { title: "Solve", help: "Try for 30 minutes before you open a hint or a video." },
  build: { title: "Build", help: "Tick it when your work meets every requirement written here." },
  prove: { title: "Prove", help: "Answer aloud without notes, then compare with the answer." },
};

function Section({
  kind, day, locked, onTick,
}: { kind: Task["kind"]; day: DayDetail; locked: boolean; onTick: (task: Task, done: boolean) => void }) {
  const tasks = day.tasks.filter((t) => t.kind === kind);
  if (!tasks.length) return null;
  return (
    <section aria-labelledby={kind} className="mt-10">
      <h2 id={kind} className="scroll-mt-24 text-xl font-bold">{SECTIONS[kind].title}</h2>
      <p className="mt-1 text-ink-2">{SECTIONS[kind].help}</p>
      <ul className="mt-2 divide-y divide-line border-y border-line">
        {tasks.map((t) => (
          <TaskItem key={t.key} task={t} locked={locked} onTick={(done) => onTick(t, done)} />
        ))}
      </ul>
    </section>
  );
}

function DayView({ track, number }: { track: string; number: number }) {
  const { user } = useAuth();
  const { data: day, error, reload, setData } = useLoad(
    user && `${track}/${number}`,
    () => challengeApi.day(track, number),
  );
  const [saveError, setSaveError] = useState("");
  const [reviewing, setReviewing] = useState(false);
  const queue = useRef(Promise.resolve());
  const waiting = useRef(0);
  const confirmed = useRef<DayDetail | null>(null); // the last state the backend confirmed
  usePageTitle(day && `${day.track_title}, day ${day.number}: ${day.title}`);

  // A link such as #prove can only work once the day is on the page
  const loaded = day !== undefined;
  useEffect(() => {
    if (loaded && location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, [loaded]);

  if (error) return <Problem message={error} onRetry={reload} />;
  if (!day || !user) return <p className="text-ink-2">Loading…</p>;

  const locked = day.status === "locked";
  const ticked = day.tasks.filter((t) => t.done).length;
  // Also wait for the backend, because the next day unlocks only then
  const finished = ticked === day.tasks.length && day.completed_on !== null;
  const reviewDue = day.review_due !== null && day.review_due <= localToday();

  // Show the tick at once, and save the ticks one after another in the background
  function tick(shown: DayDetail, task: Task, done: boolean) {
    const reopens = !done && shown.completed_on !== null;
    if (reopens && !window.confirm(
      `Day ${number} is finished. Un-ticking reopens it, and its finish date and revision dates start again. Un-tick anyway?`,
    )) return;

    if (waiting.current === 0) confirmed.current = shown;
    waiting.current += 1;
    setSaveError("");
    setData((d) => ({ ...d, tasks: d.tasks.map((t) => (t.key === task.key ? { ...t, done } : t)) }));
    queue.current = queue.current.then(async () => {
      try {
        confirmed.current = await challengeApi.tick(track, number, task.key, done);
      } catch (e) {
        setSaveError(`"${task.title}" was not saved. ${e instanceof Error ? e.message : ""}`);
      }
      waiting.current -= 1;
      // After the last one, show exactly what is in the database
      if (waiting.current === 0) setData((d) => confirmed.current ?? d);
    });
  }

  async function review() {
    setReviewing(true);
    try {
      const fresh = await challengeApi.review(track, number);
      setData(() => fresh);
    } catch (e) {
      setSaveError(e instanceof Error ? e.message : "The revision was not saved.");
    }
    setReviewing(false);
  }

  const onTick = (task: Task, done: boolean) => tick(day, task, done);

  return (
    <article className="mx-auto max-w-3xl">
      <p className="text-ink-2">
        <Link href={`/track/${track}`} className="text-accent underline">{day.track_title}</Link>
        {" / "}{day.phase_title}
      </p>
      <h1 className="mt-2 text-3xl font-bold">Day {day.number}: <Rich text={day.title} /></h1>
      <p className="mt-3 text-lg"><Rich text={day.goal} /></p>

      {locked && (
        <p className="mt-5 rounded-lg border border-line bg-panel p-4">
          You can read this day now. Ticking opens after you finish{" "}
          <Link href={`/track/${track}/day/${day.current_day}`} className="font-semibold text-accent underline">
            day {day.current_day}
          </Link>.
        </p>
      )}
      {day.completed_on && (
        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-line bg-panel p-4">
          <p>
            Finished on {niceDate(day.completed_on)}.{" "}
            {reviewDue
              ? "Time to revise it: answer the Prove questions from memory."
              : day.review_due
                ? `Next revision on ${niceDate(day.review_due)}.`
                : "Both revisions are done."}
          </p>
          {reviewDue && <button onClick={review} disabled={reviewing} className="btn">I revised this day</button>}
        </div>
      )}

      {/* Stays visible, so you always see how much is left */}
      <div className="sticky top-0 z-10 -mx-4 mt-5 border-b border-line bg-page px-4 py-3 sm:mx-0 sm:px-0">
        <p className="mb-2 flex justify-between text-sm text-ink-2">
          <span role="status">{ticked} of {day.tasks.length} ticked</span>
          <span>About {hours(day.minutes)}</span>
        </p>
        <Bar value={ticked} max={day.tasks.length} label="Progress of this day" />
      </div>
      {saveError && <div className="sticky top-16 z-10 mt-4"><Problem message={saveError} /></div>}

      <Section kind="learn" day={day} locked={locked} onTick={onTick} />

      <section aria-labelledby="read" className="mt-10">
        <h2 id="read" className="text-xl font-bold">Read</h2>
        <ul className="mt-2 grid gap-1">
          {day.resources.map((r) => (
            <li key={r.url} className="py-1">
              <a href={r.url} target="_blank" rel="noreferrer" className="font-medium text-accent underline">{r.title}</a>
              {r.note && <span className="text-ink-2">: <Rich text={r.note} /></span>}
            </li>
          ))}
        </ul>
      </section>

      {day.pattern && (
        <section aria-labelledby="pattern" className="mt-10">
          <h2 id="pattern" className="text-xl font-bold">Pattern to know by heart</h2>
          <p className="mt-1 text-ink-2">Read it, close it, and write it again from memory.</p>
          <pre tabIndex={0} className="mt-3 overflow-x-auto rounded-lg bg-(--code-bg) p-4 text-sm leading-relaxed text-(--code-ink)">
            <code className="font-mono">{day.pattern}</code>
          </pre>
        </section>
      )}

      <Section kind="solve" day={day} locked={locked} onTick={onTick} />
      <Section kind="build" day={day} locked={locked} onTick={onTick} />
      <Section kind="prove" day={day} locked={locked} onTick={onTick} />
      <Notes userId={user.id} track={track} day={number} initial={day.notes} />

      <nav aria-label="Days" className="mt-10 flex flex-wrap items-center justify-between gap-3">
        {number > 1 ? (
          <Link href={`/track/${track}/day/${number - 1}`} className="btn btn-quiet">Day {number - 1}</Link>
        ) : <span />}
        {finished && !locked && <p className="font-semibold text-good">Every item is ticked. Day {number} is done.</p>}
        {number < day.total_days && (
          <Link href={`/track/${track}/day/${number + 1}`} className={`btn ${finished ? "" : "btn-quiet"}`}>
            {finished ? `Go to day ${number + 1}` : `Preview day ${number + 1}`}
          </Link>
        )}
      </nav>
    </article>
  );
}

export default function DayPage() {
  const { track, day } = useParams<{ track: string; day: string }>();
  return (
    <Shell track={track}>
      <DayView key={`${track}/${day}`} track={track} number={Number(day)} />
    </Shell>
  );
}
