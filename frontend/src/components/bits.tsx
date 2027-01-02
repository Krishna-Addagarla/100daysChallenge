/** Small shared pieces. */

import Link from "next/link";
import type { ApiError } from "@/lib/api";
import type { DayStatus } from "@/types";

/** Renders `code`, **bold** and [links](https://...) inside curriculum text. */
export function Rich({ text }: { text: string }) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\(https?:\/\/[^\s)]+\))/).map((part, i) => {
    if (part.length > 2 && part.startsWith("`") && part.endsWith("`"))
      return <code key={i} className="inline-code">{part.slice(1, -1)}</code>;
    if (part.length > 4 && part.startsWith("**") && part.endsWith("**"))
      return <strong key={i}>{part.slice(2, -2)}</strong>;
    const link = /^\[(.+)\]\((https?:.+)\)$/.exec(part);
    if (link)
      return <a key={i} href={link[2]} target="_blank" rel="noreferrer" className="text-accent underline">{link[1]}</a>;
    return part;
  });
}

export function Bar({ value, max, label }: { value: number; max: number; label: string }) {
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuenow={value}
      aria-valuemin={0}
      aria-valuemax={max}
      className="h-2.5 overflow-hidden rounded-full bg-sunk"
    >
      <div className="bar-fill h-full" data-full={value >= max || undefined} style={{ width: `${max ? (value / max) * 100 : 0}%` }} />
    </div>
  );
}

export function DayGrid({ total, state }: { total: number; state: (day: number) => DayStatus }) {
  const days = Array.from({ length: total }, (_, i) => i + 1);
  const done = days.filter((d) => state(d) === "done").length;
  return (
    <div className="day-grid" role="img" aria-label={`${done} of ${total} days finished`}>
      {days.map((d) => <span key={d} className="day-cell" data-state={state(d)} title={`Day ${d}`} />)}
    </div>
  );
}

/** What went wrong, and the button that helps: try again, or go to a page that exists. */
export function Problem({ error, onRetry }: { error: ApiError; onRetry: () => void }) {
  const missing = error.status === 404;
  return (
    <div role="alert" className="rounded-xl border-2 border-bad bg-panel p-4 sm:p-5">
      <p className="font-semibold text-bad">{error.message}</p>
      <div className="mt-3 flex flex-wrap gap-2">
        {missing
          ? <Link href="/dashboard" className="btn btn-main">Go to today</Link>
          : <button onClick={onRetry} className="btn btn-main">Try again</button>}
        {missing && <Link href="/roadmap" className="btn btn-quiet">Open the roadmap</Link>}
      </div>
    </div>
  );
}

/** Keeps the place of the page while it loads, so nothing jumps. */
export function Loading() {
  return (
    <div role="status" className="mx-auto max-w-3xl motion-safe:animate-pulse">
      <span className="sr-only">Loading…</span>
      <div className="ghost h-44" />
      <div className="ghost mt-5 h-24" />
      <div className="ghost mt-5 h-64" />
    </div>
  );
}

/** A tick box with a large area to press. */
export function Check({ id, checked, disabled, title, onChange }: {
  id: string; checked: boolean; disabled?: boolean; title?: string; onChange: (checked: boolean) => void;
}) {
  return (
    <label title={title} className={`-ml-2.5 grid size-11 shrink-0 place-items-center ${disabled ? "cursor-not-allowed" : "cursor-pointer"}`}>
      <input
        id={id}
        type="checkbox"
        checked={checked}
        disabled={disabled}
        onChange={(e) => onChange(e.target.checked)}
        className="size-6 cursor-[inherit] accent-(--accent)"
      />
    </label>
  );
}

export function niceDate(iso: string) {
  return new Date(`${iso}T00:00:00`).toLocaleDateString(undefined, {
    day: "numeric", month: "long", year: "numeric",
  });
}

export function hours(minutes: number) {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return [h && `${h} h`, m && `${m} min`].filter(Boolean).join(" ") || "0 min";
}
