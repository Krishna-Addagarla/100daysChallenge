"use client";

import { useEffect, useState } from "react";
import { localToday } from "@/lib/api";

/** Names the browser tab, so open tabs and history entries can be told apart. */
export function usePageTitle(title: string | undefined) {
  useEffect(() => {
    if (title) document.title = `${title.replace(/[`*]/g, "")} | 100 Days`;
  }, [title]);
}

/** Today's date. Changes when you come back to a page that was left open overnight. */
export function useToday(): string {
  const [today, setToday] = useState(localToday);
  useEffect(() => {
    const check = () => setToday(localToday());
    window.addEventListener("focus", check);
    document.addEventListener("visibilitychange", check);
    return () => {
      window.removeEventListener("focus", check);
      document.removeEventListener("visibilitychange", check);
    };
  }, []);
  return today;
}
