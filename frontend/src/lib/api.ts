/** Talks to the backend: adds the login token, renews it when it expires. */

import type { AuthResponse, DayDetail, Overview, Tokens, TrackPlan, User } from "@/types";

// Live, the website and the backend share one address. On your computer the backend is on port 8000.
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  (process.env.NODE_ENV === "production" ? "/api/v1" : "http://localhost:8000/api/v1");
const TOKEN_KEY = "challenge_access_token";
const REFRESH_KEY = "challenge_refresh_token";

export const hasSession = () =>
  typeof window !== "undefined" && localStorage.getItem(TOKEN_KEY) !== null;

export function setTokens(tokens: Tokens) {
  localStorage.setItem(TOKEN_KEY, tokens.access_token);
  localStorage.setItem(REFRESH_KEY, tokens.refresh_token);
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

/** status 0 means the backend could not be reached at all. */
export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function send(endpoint: string, options: RequestInit): Promise<Response> {
  try {
    return await fetch(`${API_BASE_URL}${endpoint}`, options);
  } catch {
    throw new ApiError(0, "Can't reach the backend. Check that it is running on port 8000.");
  }
}

let refreshing: Promise<boolean> | null = null;

async function renewToken(): Promise<boolean> {
  const refresh_token = localStorage.getItem(REFRESH_KEY);
  if (!refresh_token) return false;
  const response = await send("/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token }),
  });
  if (response.status === 401) return false;
  // A server problem is not a rejected login: keep the session and report the error
  if (!response.ok) throw new ApiError(response.status, "The backend had a problem. Please try again.");
  setTokens(await response.json());
  return true;
}

async function request<T>(method: string, endpoint: string, body?: unknown, retry = true): Promise<T> {
  const token = localStorage.getItem(TOKEN_KEY);
  if (!token && !endpoint.startsWith("/auth/")) {
    // Logged out in another tab
    window.location.href = "/login";
    throw new ApiError(401, "Please log in again.");
  }
  const response = await send(endpoint, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (response.status === 401 && token && retry) {
    refreshing ??= renewToken().finally(() => (refreshing = null));
    if (await refreshing) return request<T>(method, endpoint, body, false);
    clearTokens();
    window.location.href = "/login";
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    const detail = typeof data?.detail === "string" ? data.detail : data?.detail?.[0]?.msg;
    throw new ApiError(response.status, detail || "Something went wrong. Please try again.");
  }
  return response.json();
}

/** Today's date where the learner is, not in UTC. */
export function localToday(): string {
  const now = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

export const authApi = {
  register: (name: string, email: string, password: string) =>
    request<AuthResponse>("POST", "/auth/register", { name, email, password }),
  login: (email: string, password: string) =>
    request<AuthResponse>("POST", "/auth/login", { email, password }),
  me: () => request<User>("GET", "/auth/me"),
};

const dayPath = (track: string, day: number) => `/challenge/${track}/days/${day}`;

export const challengeApi = {
  overview: () => request<Overview>("GET", `/challenge/overview?today=${localToday()}`),
  plan: (track: string) => request<TrackPlan>("GET", `/challenge/${track}`),
  day: (track: string, day: number) => request<DayDetail>("GET", dayPath(track, day)),
  tick: (track: string, day: number, key: string, done: boolean) =>
    request<DayDetail>("PUT", `${dayPath(track, day)}/tasks`, { key, done, today: localToday() }),
  saveNotes: (track: string, day: number, notes: string) =>
    request<{ saved: boolean }>("PUT", `${dayPath(track, day)}/notes`, { notes }),
  review: (track: string, day: number) =>
    request<DayDetail>("POST", `${dayPath(track, day)}/review`, { today: localToday() }),
};
