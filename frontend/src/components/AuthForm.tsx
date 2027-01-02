"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ThemeButton } from "@/components/Shell";
import { useAuth } from "@/hooks/useAuth";
import { errorText } from "@/lib/api";

export default function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isNew = mode === "register";
  const { status, login, register } = useAuth();
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [visible, setVisible] = useState(false); // the password
  // Until the page is ready, a click would make the browser send the form itself and reload the page
  const ready = status !== "loading";

  useEffect(() => {
    if (status === "in") router.replace("/dashboard");
  }, [status, router]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const value = (name: string) => String(form.get(name) ?? "");
    setError("");
    setBusy(true);
    try {
      if (isNew) await register(value("name").trim(), value("email"), value("password"));
      else await login(value("email"), value("password"));
    } catch (e) {
      setError(errorText(e));
      setBusy(false);
    }
  }

  return (
    <div className="min-h-dvh">
      <header className="flex items-center justify-between border-b border-line bg-panel px-4 py-1.5 sm:px-6">
        <p className="text-lg font-bold">100 Days</p>
        <ThemeButton />
      </header>
      <main className="mx-auto w-full max-w-sm px-4 py-12">
        <h1 className="text-3xl font-bold">{isNew ? "Create your account" : "Log in"}</h1>
        <p className="mt-2 text-ink-2">
          {isNew ? "Your progress is saved to this account." : "Continue from the day you stopped at."}
        </p>
        {/* "post" keeps the password out of the address bar, whatever happens */}
        <form method="post" onSubmit={submit} className="mt-8 grid gap-5">
          {isNew && (
            <label className="grid gap-1 font-medium">
              Name
              <input name="name" className="field" autoComplete="name" minLength={2} maxLength={100} required />
            </label>
          )}
          <label className="grid gap-1 font-medium">
            Email
            <input name="email" type="email" className="field" autoComplete="email" required />
          </label>
          <label className="grid gap-1 font-medium">
            Password
            <input
              name="password"
              type={visible ? "text" : "password"}
              className="field"
              autoComplete={isNew ? "new-password" : "current-password"}
              minLength={8}
              required
            />
            {isNew && <span className="text-sm font-normal text-ink-2">At least 8 characters</span>}
          </label>
          <label className="-mt-2 flex min-h-11 w-fit cursor-pointer items-center gap-2">
            <input type="checkbox" className="size-5 accent-(--accent)" checked={visible} onChange={(e) => setVisible(e.target.checked)} />
            Show password
          </label>
          {error && <p role="alert" className="font-semibold text-bad">{error}</p>}
          <button className="btn btn-main" disabled={busy || !ready}>
            {busy ? (isNew ? "Creating your account…" : "Logging in…") : isNew ? "Create account" : "Log in"}
          </button>
        </form>
        <p className="mt-6 text-ink-2">
          {isNew ? "Already have an account? " : "New here? "}
          <Link href={isNew ? "/login" : "/register"} className="font-semibold text-accent underline">
            {isNew ? "Log in" : "Create an account"}
          </Link>
        </p>
      </main>
    </div>
  );
}
