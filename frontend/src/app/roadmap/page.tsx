"use client";

import Link from "next/link";
import { dayRange, itemState } from "@/components/RoadmapDiagram";
import Shell, { TRACK_LINKS } from "@/components/Shell";
import { Loading, Problem } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle } from "@/hooks/usePage";
import { challengeApi } from "@/lib/api";
import type { TrackPlan } from "@/types";

const DAYS_PER_WEEK = 5;

/** All phases of the three tracks next to each other, drawn to the scale of their days. */
function Timeline({ plans }: { plans: TrackPlan[] }) {
  const total = Math.max(...plans.map((p) => p.phases[p.phases.length - 1].end));
  const weeks = Array.from({ length: Math.ceil(total / DAYS_PER_WEEK) }, (_, i) => i + 1);
  return (
    <div className="timeline mt-5">
      <span className="timeline-corner text-sm text-ink-2">Week</span>
      {weeks.map((w) => (
        <span
          key={w}
          className="timeline-week text-sm text-ink-2"
          style={{ "--start": (w - 1) * DAYS_PER_WEEK + 2, "--length": DAYS_PER_WEEK } as React.CSSProperties}
        >
          {w}
        </span>
      ))}
      {plans.map((plan, lane) => (
        <section key={plan.slug} data-track={plan.slug} className="contents">
          <h2 className="timeline-name text-sm font-semibold text-accent" style={{ "--lane": lane + 2 } as React.CSSProperties}>
            <Link href={`/track/${plan.slug}`} className="hover:underline">
              {TRACK_LINKS.find((t) => t.slug === plan.slug)?.label}
            </Link>
          </h2>
          {plan.phases.map((phase, i) => {
            const { state } = itemState(phase, phase.days);
            return (
              <Link
                key={phase.start}
                href={`/track/${plan.slug}#phase-${i + 1}`}
                data-state={state}
                className="timeline-bar"
                title={`${phase.title}, ${dayRange(phase).toLowerCase()}`}
                style={{
                  "--lane": lane + 2, "--start": phase.start + 1, "--length": phase.end - phase.start + 1,
                } as React.CSSProperties}
              >
                <span className="font-semibold">{phase.roadmap.short}</span>
                <span className="timeline-days">{phase.start}–{phase.end}</span>
                {state === "current" && <span className="now-mark">Now</span>}
              </Link>
            );
          })}
        </section>
      ))}
    </div>
  );
}

const VIDEO_USES = ["Start", "Practise", "Go deeper"];

/** Three full YouTube courses for each track. */
function Videos({ plans }: { plans: TrackPlan[] }) {
  return (
    <section className="mt-12">
      <h2 className="text-xl font-bold">Full video courses on YouTube</h2>
      <p className="mt-1 max-w-[68ch] text-ink-2">
        These are extra, and not part of your 6 hours. Your daily list stays your guide. Open a course when you want a
        longer explanation of a topic, and watch only the part that you need.
      </p>
      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        {plans.map((plan) => (
          <section key={plan.slug} data-track={plan.slug} className="block-card">
            <h3 className="block-head cursor-auto font-bold text-accent">{TRACK_LINKS.find((t) => t.slug === plan.slug)?.label}</h3>
            <ol className="divide-y divide-line px-4 pb-4">
              {plan.videos.map((video, i) => (
                <li key={video.url} className="py-3 last:pb-0">
                  <p className="text-sm text-ink-2">{VIDEO_USES[i]} · {video.when}</p>
                  <a
                    href={video.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-block py-1 font-semibold text-accent underline"
                  >
                    {video.title}
                  </a>
                  <p className="text-sm text-ink-2">{video.channel} · {video.size} · made in {video.made}</p>
                  <p className="mt-1">{video.why}</p>
                </li>
              ))}
            </ol>
          </section>
        ))}
      </div>
    </section>
  );
}

function Milestones({ plans }: { plans: TrackPlan[] }) {
  const all = plans
    .flatMap((plan) => plan.phases.flatMap((phase) =>
      [...phase.roadmap.rows.flat(), phase.roadmap.checkpoint]
        .filter((item) => item && item.kind !== "topic")
        .map((item) => ({ ...item!, plan, ...itemState(item!, phase.days) })),
    ))
    .sort((a, b) => a.start - b.start);
  return (
    <section className="mt-12">
      <h2 className="text-xl font-bold">Projects and mock interviews</h2>
      <p className="mt-1 text-ink-2">These show what you can really do. Plan a quiet block of time for each.</p>
      <ol className="mt-3 divide-y divide-line border-y border-line">
        {all.map((m) => (
          <li key={`${m.plan.slug}-${m.start}`} data-track={m.plan.slug}>
            <Link
              href={`/day/${m.day}#${m.plan.slug}`}
              className="grid min-h-12 grid-cols-[5.5rem_1fr] items-center gap-x-3 py-2 hover:bg-sunk sm:grid-cols-[7rem_1fr_9rem]"
            >
              <span className="text-sm text-ink-2">{dayRange(m)}</span>
              <span className="font-medium">{m.title}{m.state === "done" && " (done)"}</span>
              <span className="col-start-2 text-sm text-accent sm:col-start-3">
                {TRACK_LINKS.find((t) => t.slug === m.plan.slug)?.label}
              </span>
            </Link>
          </li>
        ))}
      </ol>
    </section>
  );
}

export default function RoadmapPage() {
  const { user } = useAuth();
  const { data, error, reload } = useLoad(
    user && "roadmap",
    () => Promise.all(TRACK_LINKS.map((t) => challengeApi.plan(t.slug))),
  );
  usePageTitle("Roadmap");

  return (
    <Shell>
      {error && <Problem error={error} onRetry={reload} />}
      {!data && !error && <Loading />}
      {data && (
        <>
          <h1 className="text-3xl font-bold">Roadmap</h1>
          <p className="mt-2 max-w-[68ch] text-ink-2">
            The three tracks run next to each other, and you study all of them every day. One week is {DAYS_PER_WEEK} study
            days and 1 practice day: 120 days in total. The numbers below are study days. Open a part to see its diagram.
          </p>
          <Timeline plans={data} />
          <Videos plans={data} />
          <Milestones plans={data} />
        </>
      )}
    </Shell>
  );
}
