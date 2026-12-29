"use client";

export default function GlobalError({ reset }: { error: Error; reset: () => void }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui", padding: "2rem" }}>
        <h1>The app hit an error</h1>
        <p>Your saved progress is not affected.</p>
        <button onClick={reset}>Load it again</button>
      </body>
    </html>
  );
}
