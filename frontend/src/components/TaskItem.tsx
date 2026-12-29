"use client";

import { useId } from "react";
import { Rich } from "@/components/bits";
import type { Task } from "@/types";

const LEVEL_COLOR = { "": "", Easy: "text-good", Medium: "text-warn", Hard: "text-bad" };

function Reveal({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <details className="mt-1">
      <summary className="inline-flex min-h-9 cursor-pointer items-center text-accent underline">
        {label}
      </summary>
      <p className="mt-1 max-w-[68ch] rounded-lg bg-sunk p-3">{children}</p>
    </details>
  );
}

export default function TaskItem({
  task, locked, onTick,
}: { task: Task; locked: boolean; onTick: (done: boolean) => void }) {
  const id = useId();
  const video = `https://www.youtube.com/results?search_query=${encodeURIComponent(
    `leetcode ${task.number} ${task.title} python explained`,
  )}`;

  return (
    <li className="flex gap-3 py-4">
      <input
        id={id}
        type="checkbox"
        checked={task.done}
        disabled={locked}
        onChange={(e) => onTick(e.target.checked)}
        className="mt-0.5 size-6 shrink-0 cursor-pointer accent-(--accent) disabled:cursor-not-allowed"
      />
      <div className="min-w-0 flex-1">
        <label htmlFor={id} className={`font-semibold ${locked ? "" : "cursor-pointer"}`}>
          {task.number && <span className="mr-1.5 text-ink-2">{task.number}.</span>}
          <Rich text={task.title} />
        </label>

        {task.kind === "solve" ? (
          <>
            <p className="mt-1 flex flex-wrap items-center gap-x-4 text-sm">
              <span className={`font-semibold ${LEVEL_COLOR[task.difficulty]}`}>{task.difficulty}</span>
              {task.redo && <span className="text-ink-2">Solve again</span>}
              {task.premium && <span className="text-ink-2">LeetCode Premium</span>}
              <a href={task.url} target="_blank" rel="noreferrer" className="inline-flex min-h-9 items-center text-accent underline">
                Open on LeetCode
              </a>
              <a href={video} target="_blank" rel="noreferrer" className="inline-flex min-h-9 items-center text-accent underline">
                Find a video
              </a>
            </p>
            {task.redo ? (
              <p className="text-ink-2"><Rich text={task.detail} /></p>
            ) : (
              <Reveal label="Show hint"><Rich text={task.detail} /></Reveal>
            )}
          </>
        ) : task.kind === "prove" ? (
          <Reveal label="Show answer"><Rich text={task.answer} /></Reveal>
        ) : (
          <p className="mt-1 max-w-[68ch] text-ink-2"><Rich text={task.detail} /></p>
        )}
      </div>
    </li>
  );
}
