"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/hooks/useAuth";

export default function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isNew = mode === "register";
  const { status, login, register } = useAuth();
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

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
      setError(e instanceof Error ? e.message : "Something went wrong. Please try again.");
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-sm px-4 py-16">
      <h1 className="text-3xl font-bold">{isNew ? "Create your account" : "Log in"}</h1>
      <p className="mt-2 text-ink-2">
        {isNew ? "Your progress is saved to this account." : "Continue from the day you stopped at."}
      </p>
      <form onSubmit={submit} className="mt-8 grid gap-5">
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
            type="password"
            className="field"
            autoComplete={isNew ? "new-password" : "current-password"}
            minLength={8}
            required
          />
          {isNew && <span className="text-sm font-normal text-ink-2">At least 8 characters</span>}
        </label>
        {error && <p role="alert" className="text-bad">{error}</p>}
        <button className="btn" disabled={busy}>
          {busy ? "Please wait…" : isNew ? "Create account" : "Log in"}
        </button>
      </form>
      <p className="mt-6 text-ink-2">
        {isNew ? "Already have an account? " : "New here? "}
        <Link href={isNew ? "/login" : "/register"} className="font-semibold text-accent underline">
          {isNew ? "Log in" : "Create an account"}
        </Link>
      </p>
    </main>
  );
}
