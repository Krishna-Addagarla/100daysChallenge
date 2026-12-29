/** Small shared pieces. */

import type { DayStatus } from "@/types";

/** Renders `code` and **bold** inside curriculum text. */
export function Rich({ text }: { text: string }) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*)/).map((part, i) => {
    if (part.length > 2 && part.startsWith("`") && part.endsWith("`"))
      return <code key={i} className="inline-code">{part.slice(1, -1)}</code>;
    if (part.length > 4 && part.startsWith("**") && part.endsWith("**"))
      return <strong key={i}>{part.slice(2, -2)}</strong>;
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
      className="h-2 overflow-hidden rounded-full bg-sunk"
    >
      <div className="bar-fill h-full" style={{ width: `${max ? (value / max) * 100 : 0}%` }} />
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

export function Problem({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="rounded-lg border border-bad bg-panel p-4">
      <p className="text-bad">{message}</p>
      {onRetry && <button onClick={onRetry} className="btn btn-quiet mt-3">Try again</button>}
    </div>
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
