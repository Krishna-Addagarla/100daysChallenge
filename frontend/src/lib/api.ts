/** Talks to the backend: adds the login token, renews it when it expires. */

import { storage } from "@/lib/storage";
import type {
  AuthResponse, ExtraDay, OwnTopic, Place, Step, StepProgress, StepRef, Tokens, TopicFields, TrackPlan, User,
} from "@/types";

// Live, the website and the backend share one address. On your computer the backend is on port 8000.
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  (process.env.NODE_ENV === "production" ? "/api/v1" : "http://localhost:8000/api/v1");
const TOKEN_KEY = "challenge_access_token";
const REFRESH_KEY = "challenge_refresh_token";

export const hasSession = () => storage.get(TOKEN_KEY) !== null;

export function setTokens(tokens: Tokens) {
  storage.set(TOKEN_KEY, tokens.access_token);
  storage.set(REFRESH_KEY, tokens.refresh_token);
}

export function clearTokens() {
  storage.remove(TOKEN_KEY);
  storage.remove(REFRESH_KEY);
}

/** status 0 means the backend could not be reached at all. */
export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

/** A sentence for the learner, whatever went wrong. */
export const errorText = (error: unknown) =>
  error instanceof ApiError ? error.message : "Something went wrong. Please try again.";

const NO_ANSWER =
  process.env.NODE_ENV === "production"
    ? "The server is not answering. Please try again in a minute."
    : "Can't reach the backend. Check that it is running on port 8000.";

async function send(endpoint: string, options: RequestInit): Promise<Response> {
  try {
    // Without a limit, a button could say "please wait" forever
    return await fetch(`${API_BASE_URL}${endpoint}`, { ...options, signal: AbortSignal.timeout?.(30_000) });
  } catch {
    throw new ApiError(0, NO_ANSWER);
  }
}

/** The answer as data. Something between us and the backend can also send a web page instead. */
async function read<T>(response: Response): Promise<T> {
  try {
    return await response.json();
  } catch {
    throw new ApiError(0, NO_ANSWER);
  }
}

let refreshing: Promise<boolean> | null = null;

async function renewToken(): Promise<boolean> {
  const refresh_token = storage.get(REFRESH_KEY);
  if (!refresh_token) return false;
  const response = await send("/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token }),
  });
  if (response.status === 401) return false;
  // A server problem is not a rejected login: keep the session and report the error
  if (!response.ok) throw new ApiError(response.status, "The server had a problem. Please try again in a minute.");
  setTokens(await read<Tokens>(response));
  return true;
}

async function request<T>(method: string, endpoint: string, body?: unknown, retry = true): Promise<T> {
  // Logging in starts fresh. An old session must not turn "wrong password" into a page reload
  const signingIn = endpoint === "/auth/login" || endpoint === "/auth/register";
  const token = signingIn ? null : storage.get(TOKEN_KEY);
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
    const detail = typeof data?.detail === "string" ? data.detail : "Something went wrong. Please try again.";
    throw new ApiError(response.status, detail);
  }
  return read<T>(response);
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

const stepPath = ({ kind, number }: StepRef) => `/challenge/steps/${kind}/${number}`;

export const challengeApi = {
  today: () => request<Step>("GET", `/challenge/today?today=${localToday()}`),
  step: (step: StepRef) => request<Step>("GET", `${stepPath(step)}?today=${localToday()}`),
  plan: (track: string) => request<TrackPlan>("GET", `/challenge/tracks/${track}`),
  tick: (step: StepRef, track: string, key: string, done: boolean) =>
    request<StepProgress>("PUT", `${stepPath(step)}/ticks`, { track, key, done, today: localToday() }),
  saveNotes: ({ kind, number }: Place, notes: string) =>
    request<{ saved: boolean }>(
      "PUT", kind === "extra" ? `/challenge/extra/${number}/notes` : `${stepPath({ kind, number })}/notes`, { notes },
    ),
  // The learner's own topics and extra days
  addTopic: (fields: TopicFields) => request<OwnTopic>("POST", "/challenge/topics", fields),
  changeTopic: (id: number, fields: TopicFields) => request<OwnTopic>("PUT", `/challenge/topics/${id}`, fields),
  tickTopic: (id: number, done: boolean) =>
    request<OwnTopic>("PUT", `/challenge/topics/${id}/done`, { done, today: localToday() }),
  deleteTopic: (id: number) => request<{ deleted: boolean }>("DELETE", `/challenge/topics/${id}`),
  extraDays: () => request<ExtraDay[]>("GET", "/challenge/extra"),
  addExtraDay: (title: string) => request<ExtraDay>("POST", "/challenge/extra", { title }),
  renameExtraDay: (number: number, title: string) =>
    request<{ title: string }>("PUT", `/challenge/extra/${number}`, { title }),
  deleteExtraDay: (number: number) => request<{ deleted: boolean }>("DELETE", `/challenge/extra/${number}`),
};
