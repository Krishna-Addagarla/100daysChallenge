"use client";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return (
    <main className="mx-auto max-w-xl p-8">
      <h1 className="text-2xl font-bold">This page hit an error</h1>
      <p className="my-4 text-ink-2">Your saved progress is not affected.</p>
      <button onClick={reset} className="btn">Load it again</button>
    </main>
  );
}
