"use client";

/** One step of the path: the to-do list of a study day (all three tracks) or of a practice day. */

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import Lesson from "@/components/Lesson";
import Notes from "@/components/Notes";
import OwnTopics from "@/components/OwnTopics";
import TaskItem from "@/components/TaskItem";
import { Bar, Loading, Problem, Rich, hours, niceDate } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle, useToday } from "@/hooks/usePage";
import { challengeApi, errorText } from "@/lib/api";
import type { Section, Step, StepProgress, StepRef, Task } from "@/types";

const LIMIT = 360; // minutes of study in one day
const STATE_TEXT = { done: "done", current: "now", locked: "later" };

export const stepName = ({ kind, number }: StepRef) => `${kind === "day" ? "day" : "practice day"} ${number}`;
export const stepPath = ({ kind, number }: StepRef) => `/${kind}/${number}`;

function WeekStrip({ step }: { step: Step }) {
  return (
    <nav aria-label={`Week ${step.week}`} className="week-strip">
      {step.progress.week_steps.map((s) => (
        <Link
          key={`${s.kind}-${s.number}`}
          href={stepPath(s)}
          data-state={s.status}
          aria-current={s.kind === step.kind && s.number === step.number ? "page" : undefined}
          className="week-step"
        >
          <span>{s.kind === "day" ? "Day" : "Practice"}</span>
          <span className="text-lg font-bold">{s.number}</span>
          <span className="sr-only">{STATE_TEXT[s.status]}</span>
        </Link>
      ))}
    </nav>
  );
}

function Extras({ section }: { section: Section }) {
  const more = "inline-flex min-h-11 cursor-pointer items-center text-accent underline";
  return (
    <div className="border-t border-line px-4 py-2 sm:px-5">
      {section.pattern && (
        <details>
          <summary className={more}>Pattern to know by heart</summary>
          <pre tabIndex={0} className="overflow-x-auto rounded-lg bg-(--code-bg) p-4 text-sm leading-relaxed text-(--code-ink)">
            <code className="font-mono">{section.pattern}</code>
          </pre>
          <Lesson text={section.pattern_note ?? ""} />
        </details>
      )}
      {!!section.resources?.length && (
        <details>
          <summary className={more}>Extra reading, if you want more</summary>
          <ul className="mb-2 grid gap-2">
            {section.resources.map((r) => (
              <li key={r.url}>
                <a href={r.url} target="_blank" rel="noreferrer" className="text-accent underline">{r.title}</a>
                {r.note && <span className="text-ink-2">: <Rich text={r.note} /></span>}
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}

function Block({
  section, ticked, locked, leftOver, onTick,
}: {
  section: Section; ticked: string[]; locked: boolean; leftOver: StepProgress["left_over"];
  onTick: (track: string, task: Task, done: boolean) => void;
}) {
  const done = section.tasks.filter((t) => ticked.includes(t.key)).length;
  const isDay = section.day_title !== undefined;
  return (
    <details open id={section.track} data-track={section.track} className="block-card mt-5 scroll-mt-32">
      <summary className="block-head">
        <h2 className="text-xl font-bold">{section.title}</h2>
        {isDay && <span className="font-semibold"><Rich text={section.day_title!} /></span>}
        <span className="w-full text-sm text-ink-2">
          {done === section.tasks.length
            ? <span className="done-chip">✓ All done</span>
            : `${done} of ${section.tasks.length} done`}, about {hours(section.minutes)}
          {section.phase && ` · ${section.phase}`}
        </span>
      </summary>
      <ul className="divide-y divide-line border-t border-line px-4 sm:px-5">
        {section.tasks.map((t) => (
          <TaskItem
            key={t.key}
            task={t}
            done={ticked.includes(t.key)}
            locked={locked}
            leftOver={t.key === "open" ? leftOver : undefined}
            onTick={(value) => onTick(section.track, t, value)}
          />
        ))}
      </ul>
      {isDay && <Extras section={section} />}
    </details>
  );
}

function View({ step, userId, change }: { step: Step; userId: string; change: (f: (s: Step) => Step) => void }) {
  const [saveError, setSaveError] = useState("");
  const queue = useRef(Promise.resolve());
  const waiting = useRef(0);
  const confirmed = useRef<StepProgress | null>(null); // the last state the backend confirmed
  const { progress } = step;
  const isDay = step.kind === "day";

  // A link such as #dsa can only work once the step is on the page
  useEffect(() => {
    if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, []);

  const isTicked = (track: string, task: Task) => !!progress.ticked[track]?.includes(task.key);
  const all = step.sections.flatMap((s) => s.tasks.map((task) => ({ task, done: isTicked(s.track, task) })));
  const must = all.filter((t) => t.task.must);
  const mustDone = must.filter((t) => t.done).length;
  const open = all.filter((t) => !t.done).length;
  const mustMinutes = must.reduce((sum, t) => sum + t.task.minutes, 0);
  const locked = progress.status === "locked";
  const next = progress.week_steps.find((s) => s.kind === step.kind && s.number === step.number + 1)
    ?? (isDay ? progress.week_steps.find((s) => s.kind === "practice") : { kind: "day" as const, number: step.number * 5 + 1 });
  const isLast = step.index === step.total;
  const ownMinutes = step.own.reduce((sum, t) => sum + t.minutes, 0);
  const minutes = step.minutes + ownMinutes;

  /** Saves one after another in the background. After the last one, shows exactly what is in the database.
      `before` is what to go back to when nothing could be saved. */
  function enqueue(save: () => Promise<StepProgress>, onError: (e: unknown) => void, before: StepProgress | null = null) {
    if (waiting.current === 0) confirmed.current = before;
    waiting.current += 1;
    queue.current = queue.current.then(async () => {
      try {
        confirmed.current = await save();
      } catch (e) {
        onError(e);
      }
      waiting.current -= 1;
      if (waiting.current === 0) change((s) => ({ ...s, progress: confirmed.current ?? s.progress }));
    });
  }

  // Show the tick at once, and save it in the background
  function onTick(track: string, task: Task, done: boolean) {
    setSaveError("");
    change((s) => {
      const others = (s.progress.ticked[track] ?? []).filter((k) => k !== task.key);
      const ticked = { ...s.progress.ticked, [track]: done ? [...others, task.key] : others };
      return { ...s, progress: { ...s.progress, ticked } };
    });
    enqueue(
      () => challengeApi.tick(step, track, task.key, done),
      (e) => setSaveError(`"${task.title}" was not saved. ${errorText(e)}`),
      progress,
    );
  }

  return (
    <article className="mx-auto max-w-3xl">
      <header>
        <WeekStrip step={step} />
        <div className="mt-6 flex flex-wrap items-end justify-between gap-x-8 gap-y-2">
          <div>
            <h1 className="text-4xl font-bold">{isDay ? `Day ${step.number}` : `Practice day ${step.number}`}</h1>
            <p className="mt-1 text-ink-2">Week {step.week}: {step.week_title}</p>
          </div>
          <p className="text-sm text-ink-2">
            Step {step.index} of {step.total}
            {progress.streak > 1 && <span className="font-semibold"> · {progress.streak} days in a row</span>}
          </p>
        </div>
      </header>

      <section aria-label="Note from your professor" className="mt-5 rounded-xl border border-line bg-panel p-4 sm:p-5">
        <p className="text-sm font-semibold text-ink-2">Your professor says</p>
        {(step.number - 1) % 5 === 0 && isDay && <p className="mt-1 max-w-[68ch]">{step.aim}</p>}
        <p className="mt-1 max-w-[68ch] text-lg"><Rich text={step.note} /></p>
      </section>

      {/* Stays visible, so you always see how much is left and where to go next */}
      <div className="sticky top-0 z-10 -mx-4 mt-3 border-b border-line bg-page px-4 py-3 sm:mx-0 sm:px-0">
        {locked && progress.current ? (
          <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
            <p>You are reading ahead. Ticking opens after {stepName(progress.current)}.</p>
            <Link href={stepPath(progress.current)} className="btn btn-main">Go to {stepName(progress.current)}</Link>
          </div>
        ) : (
          <>
            <div className="mb-2 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 text-sm text-ink-2">
              <span role="status">
                {progress.status === "done"
                  ? <strong className="text-good">✓ All must-do tasks are done</strong>
                  : <><strong className="text-ink">{mustDone} of {must.length}</strong> must-do tasks done</>}
              </span>
              {progress.status === "done" && !isLast && next
                ? <Link href={stepPath(next)} className="btn btn-main">Go to {stepName(next)}</Link>
                : <span>About {hours(minutes)}, must-do {hours(mustMinutes)}</span>}
            </div>
            <Bar value={mustDone} max={must.length} label="Must-do tasks done" />
          </>
        )}
      </div>
      {saveError && (
        <p role="alert" className="sticky top-20 z-10 mt-4 rounded-xl border-2 border-bad bg-panel p-4 font-semibold text-bad">{saveError}</p>
      )}

      {step.sections.map((s) => (
        <Block
          key={s.track}
          section={s}
          ticked={progress.ticked[s.track] ?? []}
          locked={locked}
          leftOver={progress.left_over}
          onTick={onTick}
        />
      ))}

      <details open id="own" data-track="own" className="block-card mt-5 scroll-mt-32">
        <summary className="block-head">
          <h2 className="text-xl font-bold">My own topics</h2>
          <span className="text-sm text-ink-2">
            {step.own.length > 0 && `${step.own.filter((t) => t.done).length} of ${step.own.length} done, about ${hours(ownMinutes)}`}
          </span>
        </summary>
        <div className="px-4 py-3 sm:px-5">
          {step.own.length === 0 && (
            <p className="max-w-[68ch]">
              Is something missing in this day? Add it here. It counts for your streak, and it never blocks the next day.
            </p>
          )}
          {minutes > LIMIT && ownMinutes > 0 && (
            <p className="mb-2 rounded-lg bg-sunk p-3">
              This day is now {hours(minutes)}, more than 6 hours. Press Change to move a topic to another day, or make room
              on an <Link href="/extra" className="font-semibold text-accent underline">extra day</Link>.
            </p>
          )}
          <OwnTopics
            topics={step.own}
            place={{ kind: step.kind, number: step.number }}
            change={(f) => change((s) => ({ ...s, own: f(s.own) }))}
            onSaved={() => enqueue(async () => (await challengeApi.step(step)).progress, () => {})}
          />
        </div>
      </details>

      {progress.status === "done" && (
        <section className="mt-6 rounded-xl border-2 border-good bg-panel p-4 sm:p-5">
          <p className="text-lg font-semibold text-good">
            {isLast ? "You finished the whole path. Well done!" : `${isDay ? "Day" : "Practice day"} ${step.number} is done.`}
          </p>
          {open > 0 && isDay && (
            <p className="mt-1">
              {open === 1 ? "One smaller task is" : `${open} smaller tasks are`} still open. Do {open === 1 ? "it" : "them"} now if
              you have time. If not, the practice day will show {open === 1 ? "it" : "them"} again.
            </p>
          )}
          {!isLast && next && <Link href={stepPath(next)} className="btn btn-main mt-3">Go to {stepName(next)}</Link>}
        </section>
      )}

      <Notes key={`${step.kind}-${step.number}`} userId={userId} step={step} initial={step.notes} />

      <section aria-labelledby="progress" className="mt-10">
        <h2 id="progress" className="text-xl font-bold">Your progress</h2>
        <dl className="mt-3 grid grid-cols-2 gap-4 text-sm text-ink-2 sm:grid-cols-3">
          {([
            ["Steps done", `${progress.steps_done} of ${step.total}`],
            ["Days in a row", progress.streak],
            ["Longest run", progress.longest_streak],
            ["Ticked today", progress.ticked_today],
            ["Problems solved", progress.problems_solved],
            ...(progress.own_total ? [["Own topics done", `${progress.own_done} of ${progress.own_total}`]] as const : []),
          ] as const).map(([label, value]) => (
            <div key={label} className="flex flex-col-reverse justify-end">
              <dt>{label}</dt>
              <dd className="text-2xl font-bold text-ink">{value}</dd>
            </div>
          ))}
        </dl>
        {progress.current && (
          <p className="mt-3 text-sm text-ink-2">With one step a day, extra days included, you finish on {niceDate(progress.finish_on)}.</p>
        )}
      </section>
    </article>
  );
}

/** Loads a step and shows it. Without `step`, it shows the one to work on now. */
export default function StepView({ step: wanted }: { step?: StepRef }) {
  const { user } = useAuth();
  const today = useToday();
  const { data, error, reload, setData } = useLoad(
    user && `${wanted ? stepPath(wanted) : "today"}/${today}`,
    () => (wanted ? challengeApi.step(wanted) : challengeApi.today()),
  );
  usePageTitle(data && (data.kind === "day" ? `Day ${data.number}` : `Practice day ${data.number}`));

  if (error) return <Problem error={error} onRetry={reload} />;
  if (!data || !user) return <Loading />;
  return <View step={data} userId={user.id} change={setData} />;
}
