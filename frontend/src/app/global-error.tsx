"use client";

/** Shown only if the whole site fails, so it cannot use the site's styles. */
export default function GlobalError({ unstable_retry }: { error: Error; unstable_retry: () => void }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui", padding: "3rem 1.5rem", color: "#1e1f22", background: "#f2f3f5" }}>
        <title>Problem | 100 Days</title>
        <h1>The site has a problem</h1>
        <p>Your saved progress is safe.</p>
        <button onClick={() => unstable_retry()} style={{ minHeight: 44, padding: "0 1rem", font: "inherit" }}>
          Load it again
        </button>
      </body>
    </html>
  );
}
