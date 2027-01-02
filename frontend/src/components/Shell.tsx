"use client";

/** Header plus login guard, used by every page behind the login. */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { Loading } from "@/components/bits";
import { useAuth } from "@/hooks/useAuth";
import { storage } from "@/lib/storage";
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
  storage.set("theme", next);
}

export function ThemeButton() {
  return (
    <button onClick={toggleTheme} className="nav-link cursor-pointer">
      <span className="dark:hidden">Dark<span className="sr-only"> mode</span></span>
      <span className="hidden dark:inline">Light<span className="sr-only"> mode</span></span>
    </button>
  );
}

export default function Shell({ track, children }: { track?: string; children: React.ReactNode }) {
  const { user, status, logout, retry } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (status === "out") router.replace("/login");
  }, [status, router]);

  const links = [
    { href: "/dashboard", label: "Today" },
    { href: "/roadmap", label: "Roadmap" },
    { href: "/extra", label: "Extra days" },
    ...TRACK_LINKS.map((t) => ({ href: `/track/${t.slug}`, label: t.label })),
  ];

  // The header stays in place while a page loads, so you can always go somewhere else
  return (
    <div data-track={track}>
      <header className="border-b border-line bg-panel">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 px-3 py-1.5 sm:px-6">
          <Link href="/dashboard" className="flex min-h-11 items-center px-1 text-lg font-bold">100 Days</Link>
          <nav aria-label="Main" className="order-last grid w-full grid-cols-3 gap-1 pb-1 sm:flex lg:order-none lg:w-auto lg:pb-0">
            {links.map(({ href, label }) => {
              const active = pathname.startsWith(href) || (href === "/dashboard" && /^\/(day|practice)\//.test(pathname));
              return <Link key={href} href={href} aria-current={active ? "page" : undefined} className="nav-link">{label}</Link>;
            })}
          </nav>
          <div className="ml-auto flex items-center text-sm">
            {user && <span className="mr-2 hidden max-w-40 truncate text-ink-2 sm:inline">{user.name}</span>}
            <ThemeButton />
            <button onClick={logout} className="nav-link cursor-pointer">Log out</button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
        {status === "offline" ? (
          <section role="alert" className="mx-auto max-w-xl rounded-xl border border-line bg-panel p-6">
            <h1 className="text-2xl font-bold">The server is not answering</h1>
            <p className="my-4 text-ink-2">
              Your progress is safe. {process.env.NODE_ENV === "production"
                ? "Check your internet connection, or wait a minute, and try again."
                : "Start the backend on port 8000, then try again."}
            </p>
            <button onClick={retry} className="btn btn-main">Try again</button>
          </section>
        ) : user ? children : <Loading />}
      </main>
    </div>
  );
}
