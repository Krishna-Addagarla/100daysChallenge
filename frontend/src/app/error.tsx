"use client";

import Message from "@/components/Message";

export default function ErrorPage({ unstable_retry }: { error: Error; unstable_retry: () => void }) {
  return (
    <Message title="This page has a problem" text="Your saved progress is safe. Load the page again, or go back to today's list.">
      <button onClick={() => unstable_retry()} className="btn btn-main">Load it again</button>
    </Message>
  );
}
