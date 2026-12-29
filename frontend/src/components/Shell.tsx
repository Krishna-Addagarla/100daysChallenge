"use client";

/** Header plus login guard, used by every page behind the login. */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { useAuth } from "@/hooks/useAuth";
import type { TrackSlug } from "@/types";

export const TRACK_LINKS: { slug: TrackSlug; label: string }[] = [
  { slug: "agentic-ai", label: "Agentic AI" },
  { slug: "dsa", label: "DSA" },
  { slug: "system-design", label: "System Design" },
];

function toggleTheme() {
  const root = document.documentElement;
  const next = root.dataset.theme === "dark" ? "light" : "dark";
  root.dataset.theme = next;
  try {
    localStorage.setItem("theme", next);
  } catch {
    // Storage is blocked: the choice still applies until the page is reloaded.
  }
}

export default function Shell({ track, children }: { track?: string; children: React.ReactNode }) {
  const { user, status, logout, retry } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (status === "out") router.replace("/login");
  }, [status, router]);

  if (status === "offline") {
    return (
      <main className="mx-auto max-w-xl p-8">
        <h1 className="text-2xl font-bold">The backend is not running</h1>
        <p className="my-4 text-ink-2">
          Your progress is safe in the database. Start the backend on port 8000, then try again.
        </p>
        <button onClick={retry} className="btn">Try again</button>
      </main>
    );
  }
  if (!user) return <p className="p-8 text-ink-2">Loading…</p>;

  const links = [
    { href: "/dashboard", label: "Today", slug: undefined as string | undefined },
    ...TRACK_LINKS.map((t) => ({ href: `/track/${t.slug}`, label: t.label, slug: t.slug as string })),
  ];

  return (
    <div data-track={track}>
      <header className="border-b border-line bg-panel">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 px-4 sm:px-6">
          <nav aria-label="Main" className="-ml-2 flex min-w-0 overflow-x-auto">
            {links.map(({ href, label, slug }) => {
              const active = pathname.startsWith(href);
              return (
                <Link
                  key={href}
                  href={href}
                  data-track={slug}
                  aria-current={active ? "page" : undefined}
                  className={`flex min-h-12 items-center whitespace-nowrap border-b-3 px-2 sm:px-3 ${
                    active ? "border-accent font-semibold" : "border-transparent text-ink-2 hover:text-ink"
                  }`}
                >
                  {label}
                </Link>
              );
            })}
          </nav>
          <div className="ml-auto flex min-h-12 items-center gap-4 text-sm">
            <span className="hidden text-ink-2 sm:inline">{user.name}</span>
            <button onClick={toggleTheme} className="min-h-11 cursor-pointer text-ink-2 underline hover:text-ink">
              <span className="dark:hidden">Dark mode</span>
              <span className="hidden dark:inline">Light mode</span>
            </button>
            <button onClick={logout} className="min-h-11 cursor-pointer text-ink-2 underline hover:text-ink">
              Log out
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">{children}</main>
    </div>
  );
}
