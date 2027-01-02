"use client";

/** One line of the to-do list. Explanations stay closed until you ask for them. */

import Link from "next/link";
import { useId } from "react";
import Lesson from "@/components/Lesson";
import { TRACK_LINKS } from "@/components/Shell";
import { Check, Rich, hours } from "@/components/bits";
import type { StepProgress, Task } from "@/types";

const LEVEL_COLOR = { "": "", Easy: "text-good", Medium: "text-warn", Hard: "text-bad" };
const LINK = "text-accent underline";

/** A part that opens when you press its label. */
function More({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <details className="open:basis-full">
      <summary className={`inline-flex min-h-9 cursor-pointer items-center text-sm ${LINK}`}>{label}</summary>
      <div className="mb-2 max-w-[68ch] rounded-lg bg-sunk p-3 sm:p-4">{children}</div>
    </details>
  );
}

function LearnHelp({ task }: { task: Task }) {
  return (
    <More label="Help">
      <p><Rich text={task.detail} /></p>
      {task.words.length > 0 && (
        <dl className="mt-3 grid gap-1.5">
          {task.words.map((w) => (
            <div key={w.term}>
              <dt className="inline font-semibold"><Rich text={w.term} /></dt>
              <dd className="inline">: <Rich text={w.meaning} /></dd>
            </div>
          ))}
        </dl>
      )}
      {task.lesson && <p className="mt-3 font-semibold">Look for these points</p>}
      <div className="*:mt-1"><Lesson text={task.lesson} /></div>
    </More>
  );
}

function SolveHelp({ task }: { task: Task }) {
  const video = `https://www.youtube.com/results?search_query=${encodeURIComponent(
    `leetcode ${task.number} ${task.title} python explained`,
  )}`;
  return (
    <div className="flex flex-wrap gap-x-4">
      {task.asks && <More label="What it asks"><p><Rich text={task.asks} /></p></More>}
      {task.detail && <More label="Hint, after 30 minutes"><p><Rich text={task.detail} /></p></More>}
      <a href={video} target="_blank" rel="noreferrer" className={`inline-flex min-h-9 items-center text-sm ${LINK}`}>Find a video</a>
    </div>
  );
}

/** The link of a topic with the part of the page to use, or the page of a problem. */
function Where({ task }: { task: Task }) {
  if (task.kind === "solve")
    return (
      <p className="mt-0.5">
        <a href={task.url} target="_blank" rel="noreferrer" className={LINK}>Open on LeetCode</a>
        <span className="text-ink-2">
          {" · "}<span className={`font-semibold ${LEVEL_COLOR[task.difficulty]}`}>{task.difficulty}</span>
          {task.redo && " · solve it again from memory"}
          {task.premium && " · needs LeetCode Premium"}
        </span>
      </p>
    );
  if (!task.learn) return null;
  return (
    <p className="mt-0.5 max-w-[68ch]">
      <a href={task.learn.url} target="_blank" rel="noreferrer" className={LINK}>{task.learn.title}</a>
      {task.learn.note && <span>: <Rich text={task.learn.note} /></span>}
    </p>
  );
}

function Questions({ items }: { items: Task["questions"] }) {
  return (
    <ol className="mt-1 grid grid-cols-1 list-decimal gap-1 pl-5">
      {items.map((q) => (
        <li key={q.question}>
          <Rich text={q.question} />
          <More label="Show answer"><p><Rich text={q.answer} /></p></More>
        </li>
      ))}
    </ol>
  );
}

function LeftOver({ items }: { items: StepProgress["left_over"] }) {
  if (!items.length) return <p className="mt-1 text-good">Nothing is open. This week is complete.</p>;
  return (
    <ul className="mt-1 grid grid-cols-1 gap-x-6">
      {items.map((t, i) => (
        <li key={`${t.track}-${t.day}-${i}`} data-track={t.track}>
          <Link href={`/day/${t.day}#${t.track}`} className="flex min-h-9 flex-wrap items-center gap-x-2 hover:underline">
            <span className="text-sm text-accent">Day {t.day}, {TRACK_LINKS.find((l) => l.slug === t.track)?.label ?? "my topic"}:</span>
            <span><Rich text={t.title} /></span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

export default function TaskItem({
  task, done, locked, leftOver, onTick,
}: {
  task: Task; done: boolean; locked: boolean; leftOver?: StepProgress["left_over"]; onTick: (done: boolean) => void;
}) {
  const id = useId();
  const days = [...new Set(task.questions.flatMap((q) => q.day ?? []))]; // when you revise
  return (
    <li className="flex gap-2 py-3">
      <Check id={id} checked={done} disabled={locked} title={locked ? "This day is not open yet" : undefined} onChange={onTick} />
      <div className="min-w-0 flex-1 pt-2">
        <div className="flex items-baseline justify-between gap-3">
          <label htmlFor={id} className={`font-semibold ${locked ? "" : "cursor-pointer"} ${done ? "text-ink-2 line-through" : ""}`}>
            {task.number && `${task.number}. `}<Rich text={task.title} />
          </label>
          <span className="shrink-0 text-right text-sm text-ink-2">
            {task.must && <span className="must-mark">must</span>} {hours(task.minutes)}
          </span>
        </div>

        <Where task={task} />
        {(task.kind === "build" || task.kind === "practice") && task.detail && (
          <p className="mt-0.5 max-w-[68ch]"><Rich text={task.detail} /></p>
        )}
        {leftOver && <LeftOver items={leftOver} />}
        {task.kind === "practice" && <div className="*:mt-1"><Lesson text={task.lesson} /></div>}
        {days.map((d) => (
          <details key={d}>
            <summary className={`inline-flex min-h-9 cursor-pointer items-center ${LINK}`}>Questions of day {d}</summary>
            <Questions items={task.questions.filter((q) => q.day === d)} />
          </details>
        ))}
        {!days.length && task.questions.length > 0 && <Questions items={task.questions} />}
        {task.done_when && (
          <p className="mt-1 max-w-[68ch] text-ink-2"><span className="font-semibold">Done when</span>{" "}
            <Rich text={task.done_when.replace(/^(You|Your|The|All|Every|Each|Both|It|A|An|For|In|On|With|One|Two|Three|Four) /, (w) => w.toLowerCase())} /></p>
        )}
        {task.kind === "learn" && <LearnHelp task={task} />}
        {task.kind === "solve" && <SolveHelp task={task} />}
        {task.kind === "build" && task.lesson && (
          <More label="Steps"><div className="*:mt-0"><Lesson text={task.lesson} /></div></More>
        )}
      </div>
    </li>
  );
}
