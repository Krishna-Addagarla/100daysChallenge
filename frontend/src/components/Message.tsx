/** A full page with one message and a way to go on. */

import Link from "next/link";

export default function Message({ title, text, children }: { title: string; text: string; children?: React.ReactNode }) {
  return (
    <main className="mx-auto max-w-xl px-4 py-16">
      <div className="rounded-xl border border-line bg-panel p-6 sm:p-8">
        <h1 className="text-2xl font-bold">{title}</h1>
        <p className="mt-3 text-ink-2">{text}</p>
        <div className="mt-6 flex flex-wrap gap-3">
          {children}
          {/* A full page load on purpose: it also clears whatever went wrong */}
          <a href="/dashboard" className="btn">Go to today</a>
          <Link href="/roadmap" className="btn btn-quiet">Open the roadmap</Link>
        </div>
      </div>
    </main>
  );
}
