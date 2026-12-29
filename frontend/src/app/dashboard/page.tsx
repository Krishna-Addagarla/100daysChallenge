"use client";

import Link from "next/link";
import Shell from "@/components/Shell";
import { Bar, DayGrid, Problem, Rich, hours, niceDate } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { useLoad } from "@/hooks/useLoad";
import { usePageTitle, useToday } from "@/hooks/usePage";
import { challengeApi } from "@/lib/api";
import type { Overview, TrackSummary } from "@/types";

function TrackCard({ track }: { track: TrackSummary }) {
  const { current, slug } = track;
  const done = new Set(track.done_days);
  return (
    <section data-track={slug} className="flex flex-col rounded-xl border border-line bg-panel p-5">
      <div className="flex items-baseline justify-between gap-3">
        <h2 className="font-semibold text-accent">
          <Link href={`/track/${slug}`} className="hover:underline">{track.title}</Link>
        </h2>
        <span className="whitespace-nowrap text-sm text-ink-2">
          {track.days_done} of {track.total_days} days
        </span>
      </div>
      <div className="mt-3">
        <DayGrid
          total={track.total_days}
          state={(d) => (done.has(d) ? "done" : d === current?.day ? "current" : "locked")}
        />
      </div>
      {current ? (
        <>
          <h3 className="mt-5 text-xl font-bold">
            Day {current.day}: <Rich text={current.title} />
          </h3>
          <p className="mt-2 text-ink-2"><Rich text={current.goal} /></p>
          <div className="mt-auto pt-5">
            <p className="mb-2 flex justify-between text-sm text-ink-2">
              <span>{current.ticked} of {current.total} ticked</span>
              <span>About {hours(current.minutes)}</span>
            </p>
            <Bar value={current.ticked} max={current.total} label={`${track.title}, day ${current.day}`} />
            <Link href={`/track/${slug}/day/${current.day}`} className="btn mt-4 w-full">
              {current.ticked ? "Continue" : "Start"} day {current.day}
            </Link>
            {track.finish_on && (
              <p className="mt-3 text-sm text-ink-2">
                At one day per day you finish on {niceDate(track.finish_on)}.
              </p>
            )}
          </div>
        </>
      ) : (
        <p className="mt-5 text-lg font-semibold">All {track.total_days} days finished.</p>
      )}
    </section>
  );
}

function Reviews({ data }: { data: Overview }) {
  if (!data.reviews.length) return null;
  return (
    <section className="mt-8 rounded-xl border border-line bg-panel p-5">
      <h2 className="text-lg font-bold">Revise today ({data.reviews.length})</h2>
      <p className="mt-1 text-ink-2">
        Answer the Prove questions from memory. Finished days return after 7 days, and once more 30 days later.
      </p>
      <ul className="mt-3 divide-y divide-line">
        {data.reviews.map((r) => (
          <li key={`${r.track}-${r.day}`} data-track={r.track}>
            <Link
              href={`/track/${r.track}/day/${r.day}#prove`}
              className="flex min-h-12 flex-wrap items-center gap-x-3 py-2 hover:underline"
            >
              <span className="font-semibold text-accent">{r.track_title}, day {r.day}</span>
              <span><Rich text={r.title} /></span>
              <span className="ml-auto text-sm text-ink-2">Revision {r.round} of 2</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function TodayPage() {
  const { user } = useAuth();
  const today = useToday();
  const { data, error, reload } = useLoad(user && `overview/${today}`, challengeApi.overview);
  usePageTitle("Today");
  const study = data?.tracks.reduce((sum, t) => sum + (t.current?.minutes ?? 0), 0) ?? 0;
  const revision = data?.review_minutes ?? 0;

  return (
    <Shell>
      {error && <Problem message={error} onRetry={reload} />}
      {!data && !error && <p className="text-ink-2">Loading…</p>}
      {data && (
        <>
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold">Today</h1>
              <p className="mt-1 text-ink-2">
                All three together take about {hours(study + revision)}
                {revision > 0 && `, including ${hours(revision)} of revision`}. Each track keeps its own day count.
              </p>
            </div>
            <dl className="flex gap-6 text-sm text-ink-2">
              {[
                ["Day streak", data.current_streak],
                ["Longest streak", data.longest_streak],
                ["Ticked today", data.ticked_today],
                ["Problems solved", data.problems_solved],
              ].map(([label, value]) => (
                <div key={label} className="flex flex-col-reverse">
                  <dt>{label}</dt>
                  <dd className="text-2xl font-bold text-ink">{value}</dd>
                </div>
              ))}
            </dl>
          </div>
          <div className="grid gap-5 lg:grid-cols-3">
            {data.tracks.map((t) => <TrackCard key={t.slug} track={t} />)}
          </div>
          <Reviews data={data} />
        </>
      )}
    </Shell>
  );
}
