"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import Shell from "@/components/Shell";
import { DayGrid, Problem, Rich, hours } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle } from "@/hooks/usePage";
import { challengeApi } from "@/lib/api";

const STATUS_TEXT = { done: "Done", current: "Now", locked: "Locked" };

export default function TrackPage() {
  const { track } = useParams<{ track: string }>();
  const { user } = useAuth();
  const { data, error, reload } = useLoad(user && track, () => challengeApi.plan(track));
  usePageTitle(data?.title);
  const days = data?.phases.flatMap((p) => p.days) ?? [];

  return (
    <Shell track={track}>
      {error && <Problem message={error} onRetry={reload} />}
      {!data && !error && <p className="text-ink-2">Loading…</p>}
      {data && (
        <>
          <h1 className="text-3xl font-bold">{data.title}</h1>
          <p className="mt-1 text-ink-2">{data.tagline}</p>
          <div className="mt-5 max-w-2xl">
            <DayGrid total={days.length} state={(d) => days[d - 1].status} />
          </div>
          {data.current_day && (
            <Link href={`/track/${track}/day/${data.current_day}`} className="btn mt-5">
              Go to day {data.current_day}
            </Link>
          )}

          {data.phases.map((phase) => {
            const done = phase.days.filter((d) => d.status === "done").length;
            const isNow = phase.days.some((d) => d.status === "current");
            return (
              <details key={phase.start} open={isNow} className="mt-4 rounded-xl border border-line bg-panel">
                <summary className="cursor-pointer p-5">
                  <span className="text-lg font-bold">{phase.title}</span>
                  <span className="ml-3 text-sm text-ink-2">
                    Days {phase.start}–{phase.end}, {done} done
                  </span>
                  <span className="mt-1 block text-ink-2">{phase.outcome}</span>
                </summary>
                <ol className="divide-y divide-line border-t border-line">
                  {phase.days.map((d) => (
                    <li key={d.number}>
                      <Link
                        href={`/track/${track}/day/${d.number}`}
                        className="grid min-h-12 grid-cols-[2.5rem_1fr_auto] items-center gap-3 px-5 py-2 hover:bg-sunk"
                      >
                        <span className="font-bold text-accent">{d.number}</span>
                        <span className={d.status === "locked" ? "text-ink-2" : "font-medium"}>
                          <Rich text={d.title} />
                        </span>
                        <span className="text-right text-sm text-ink-2">
                          {d.status === "current" ? `${d.ticked} of ${d.total}` : STATUS_TEXT[d.status]}
                          <span className="hidden sm:inline">, {hours(d.minutes)}</span>
                        </span>
                      </Link>
                    </li>
                  ))}
                </ol>
              </details>
            );
          })}
        </>
      )}
    </Shell>
  );
}
