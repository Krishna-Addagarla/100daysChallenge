/** The diagram of one phase: topics as boxes, and arrows to the topics that build on them. */

import Link from "next/link";
import type { DayStatus, PlanPhase, RoadmapItem } from "@/types";

const BOX = 96; // height of a box
const GAP = 44; // space for the arrows between two rows
const COLUMNS = 3;

const top = (row: number) => row * (BOX + GAP);
const middle = (col: number) => ((col - 0.5) / COLUMNS) * 100; // in percent of the width

export function dayRange({ start, end }: { start: number; end: number }) {
  return start === end ? `Day ${start}` : `Days ${start}–${end}`;
}

/** Done, being studied now, or still to come. `day` is where a click should lead. */
export function itemState(item: { start: number; end: number }, days: PlanPhase["days"]) {
  const own = days.filter((d) => d.number >= item.start && d.number <= item.end);
  const open = own.find((d) => d.status !== "done");
  const state: DayStatus = !open ? "done" : own.some((d) => d.status === "current") ? "current" : "locked";
  return { state, day: open?.number ?? item.start };
}

const STATE_TEXT: Record<DayStatus, string> = { done: "Done: ", current: "Now: ", locked: "" };

function Box({
  item, phase, track, hint, className = "", style,
}: { item: RoadmapItem; phase: PlanPhase; track: string; hint?: string; className?: string; style?: React.CSSProperties }) {
  const { state, day } = itemState(item, phase.days);
  const range = dayRange(item);
  return (
    <Link
      href={`/day/${day}#${track}`}
      data-state={state}
      data-kind={item.kind}
      className={`roadmap-box ${className}`}
      style={style}
    >
      <span className="font-semibold">{item.title}</span>
      <span className="text-xs sm:text-sm">
        {STATE_TEXT[state]}<span className="whitespace-nowrap">{state === "locked" ? range : range.toLowerCase()}</span>
      </span>
      {hint && <span className="sr-only">{hint}</span>}
    </Link>
  );
}

export default function RoadmapDiagram({ phase, track }: { phase: PlanPhase; track: string }) {
  const { rows, checkpoint } = phase.roadmap;
  const height = top(rows.length) - (checkpoint ? 0 : GAP);
  const lines: { key: string; path: string }[] = [];
  const heads = new Map<string, { left: number; top: number }>();

  function connect(fromRow: number, fromCol: number, toCol: number, end: number) {
    const x1 = middle(fromCol), x2 = middle(toCol), y1 = top(fromRow) + BOX, bend = (end - y1) / 2;
    lines.push({
      key: `${fromRow}-${fromCol}-${toCol}-${end}`,
      path: `M ${x1} ${y1} C ${x1} ${y1 + bend}, ${x2} ${end - bend}, ${x2} ${end - 6}`,
    });
    heads.set(`${x2}-${end}`, { left: x2, top: end });
  }

  rows.forEach((row, r) => row.forEach((item) => {
    item.from.forEach((col) => connect(r - 1, col, item.col, top(r)));
    // The last topic of a column leads to the project or mock interview at the end
    const below = rows.slice(r + 1);
    const leadsOn = below[0]?.some((next) => next.from.includes(item.col));
    const blocked = below.some((next) => next.some((other) => other.col === item.col));
    if (checkpoint && !leadsOn && !blocked) connect(r, item.col, item.col, height);
  }));

  return (
    <div className="max-w-3xl">
      <div className="relative" style={{ height }}>
        <svg
          aria-hidden
          viewBox={`0 0 100 ${height}`}
          preserveAspectRatio="none"
          className="absolute inset-0 size-full"
        >
          {lines.map((l) => <path key={l.key} d={l.path} className="roadmap-line" />)}
        </svg>
        {[...heads].map(([key, h]) => (
          <span key={key} aria-hidden className="roadmap-head" style={{ left: `${h.left}%`, top: h.top }} />
        ))}
        {rows.map((row, r) => row.map((item) => {
          const needs = rows[r - 1]?.filter((n) => item.from.includes(n.col)).map((n) => n.title) ?? [];
          return (
            <Box
              key={item.title}
              item={item}
              phase={phase}
              track={track}
              hint={needs.length ? `Builds on ${needs.join(" and ")}` : undefined}
              className="absolute -translate-x-1/2"
              style={{ left: `${middle(item.col)}%`, top: top(r), height: BOX, width: `calc(${100 / COLUMNS}% - 10px)` }}
            />
          );
        }))}
      </div>
      {checkpoint && <Box item={checkpoint} phase={phase} track={track} className="mx-[5px] min-h-14 py-2" />}
    </div>
  );
}
