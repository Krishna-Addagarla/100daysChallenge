"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect } from "react";
import RoadmapDiagram from "@/components/RoadmapDiagram";
import Shell from "@/components/Shell";
import { DayGrid, Loading, Problem, Rich, hours } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle } from "@/hooks/usePage";
import { challengeApi } from "@/lib/api";

const STATUS_TEXT = { done: "Done", current: "Now", locked: "Later" };

export default function TrackPage() {
  const { track } = useParams<{ track: string }>();
  const { user } = useAuth();
  const { data, error, reload } = useLoad(user && track, () => challengeApi.plan(track));
  usePageTitle(data?.title);
  const days = data?.phases.flatMap((p) => p.days) ?? [];
  const now = days.find((d) => d.status === "current");

  // A link such as #phase-3 can only work once the phases are on the page
  const loaded = data !== undefined;
  useEffect(() => {
    if (loaded && location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, [loaded]);

  return (
    <Shell track={track}>
      {error && <Problem error={error} onRetry={reload} />}
      {!data && !error && <Loading />}
      {data && (
        <>
          <h1 className="text-3xl font-bold">{data.title}</h1>
          <p className="mt-1 text-ink-2">{data.tagline}</p>
          <div className="mt-5 max-w-2xl">
            <DayGrid total={days.length} state={(d) => days[d - 1].status} />
          </div>
          {now && (
            <Link href={`/day/${now.number}#${track}`} className="btn btn-main mt-5">
              Go to day {now.number}
            </Link>
          )}
          <p className="mt-5 max-w-[68ch] text-ink-2">
            Follow the day numbers. Yellow is where you are now, green is done. An arrow means that the lower topic builds
            on the upper one. Press a box to open it.
          </p>

          {data.phases.map((phase, i) => {
            const done = phase.days.filter((d) => d.status === "done").length;
            return (
              <section
                key={phase.start}
                id={`phase-${i + 1}`}
                aria-labelledby={`phase-${i + 1}-title`}
                className="mt-6 scroll-mt-4 rounded-xl border border-line bg-panel p-4 sm:p-6"
              >
                <h2 id={`phase-${i + 1}-title`} className="text-xl font-bold">{i + 1}. {phase.title}</h2>
                <p className="mt-1 text-sm text-ink-2">
                  Days {phase.start}–{phase.end}, {done} done
                  {phase.roadmap.builds_on && `. Builds on ${phase.roadmap.builds_on}`}
                </p>
                <p className="mb-6 mt-2 max-w-[68ch]">{phase.outcome}</p>
                <RoadmapDiagram phase={phase} track={track} />
                <details className="mt-5">
                  <summary className="inline-flex min-h-11 cursor-pointer items-center text-accent underline">
                    Show all {phase.days.length} days
                  </summary>
                  <ol className="divide-y divide-line border-y border-line">
                    {phase.days.map((d) => (
                      <li key={d.number}>
                        <Link
                          href={`/day/${d.number}#${track}`}
                          className="grid min-h-12 grid-cols-[2.5rem_1fr_auto] items-center gap-3 px-2 py-2 hover:bg-sunk"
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
              </section>
            );
          })}
        </>
      )}
    </Shell>
  );
}
