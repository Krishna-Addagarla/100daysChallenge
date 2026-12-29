/** Shapes returned by the backend. Dates are "YYYY-MM-DD" strings. */

export interface User {
  id: string;
  email: string;
  name: string;
}

export interface Tokens {
  access_token: string;
  refresh_token: string;
}

export interface AuthResponse {
  user: User;
  tokens: Tokens;
}

export type TrackSlug = "agentic-ai" | "dsa" | "system-design";
export type DayStatus = "done" | "current" | "locked";

export interface TrackSummary {
  slug: TrackSlug;
  title: string;
  tagline: string;
  total_days: number;
  days_done: number;
  done_days: number[];
  finish_on: string | null;
  current: {
    day: number;
    title: string;
    goal: string;
    minutes: number;
    phase: string;
    ticked: number;
    total: number;
  } | null;
}

export interface Review {
  track: TrackSlug;
  track_title: string;
  day: number;
  title: string;
  due: string;
  round: number;
  minutes: number;
}

export interface Overview {
  tracks: TrackSummary[];
  reviews: Review[];
  review_minutes: number;
  current_streak: number;
  longest_streak: number;
  ticked_today: number;
  problems_solved: number;
}

export interface PlanDay {
  number: number;
  title: string;
  minutes: number;
  status: DayStatus;
  ticked: number;
  total: number;
}

export interface TrackPlan {
  slug: TrackSlug;
  title: string;
  tagline: string;
  current_day: number | null;
  phases: { title: string; outcome: string; start: number; end: number; days: PlanDay[] }[];
}

export interface Task {
  key: string;
  kind: "learn" | "solve" | "build" | "prove";
  title: string;
  detail: string;
  answer: string;
  number: number | null;
  url: string;
  difficulty: "" | "Easy" | "Medium" | "Hard";
  premium: boolean;
  redo: boolean;
  done: boolean;
}

export interface DayDetail {
  track: TrackSlug;
  track_title: string;
  phase_title: string;
  total_days: number;
  number: number;
  title: string;
  goal: string;
  minutes: number;
  pattern: string;
  tasks: Task[];
  resources: { title: string; url: string; note: string }[];
  status: DayStatus;
  current_day: number | null;
  notes: string;
  completed_on: string | null;
  review_due: string | null;
  reviews_done: number;
}
