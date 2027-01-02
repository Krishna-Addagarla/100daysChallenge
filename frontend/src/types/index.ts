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

export interface PlanDay {
  number: number;
  title: string;
  minutes: number;
  status: DayStatus;
  ticked: number;
  total: number;
}

/** One box of a roadmap diagram. `from` holds the columns of the row above that it builds on. */
export interface RoadmapItem {
  title: string;
  start: number;
  end: number;
  kind: "topic" | "mock" | "project";
}

export interface PlanPhase {
  title: string;
  outcome: string;
  start: number;
  end: number;
  days: PlanDay[];
  roadmap: {
    short: string;
    builds_on: string;
    rows: (RoadmapItem & { col: number; from: number[] })[][];
    checkpoint: RoadmapItem | null;
  };
}

/** A full video course on YouTube. Each track has three: start, practise, go deeper. */
export interface VideoCourse {
  title: string;
  channel: string;
  url: string;
  size: string;
  /** The year it was made: "2026" or "2023 to 2025". */
  made: string;
  when: string;
  why: string;
}

export interface TrackPlan {
  slug: TrackSlug;
  title: string;
  tagline: string;
  videos: VideoCourse[];
  phases: PlanPhase[];
}

export interface Resource {
  title: string;
  url: string;
  note: string;
}

export interface Task {
  key: string;
  kind: "learn" | "solve" | "build" | "prove" | "practice";
  title: string;
  detail: string;
  must: boolean;
  minutes: number;
  words: { term: string; meaning: string }[];
  lesson: string;
  learn: Resource | null;
  done_when: string;
  asks: string;
  /** `day` is there only when you revise. */
  questions: { question: string; answer: string; day?: number }[];
  number: number | null;
  url: string;
  difficulty: "" | "Easy" | "Medium" | "Hard";
  premium: boolean;
  redo: boolean;
}

/** One block of the to-do list: a track on a study day, or everything on a practice day. */
export interface Section {
  track: string;
  title: string;
  minutes: number;
  tasks: Task[];
  // Study days only
  day_title?: string;
  phase?: string;
  goal?: string;
  pattern?: string;
  pattern_note?: string;
  resources?: Resource[];
}

export interface StepRef {
  kind: "day" | "practice";
  number: number;
}

/** Where own topics and notes can be: a step of the path, or an extra day. */
export interface Place {
  kind: StepRef["kind"] | "extra";
  number: number;
}

/** What the learner fills in for an own topic. An empty `track` means none of the three. */
export interface TopicFields extends Place {
  title: string;
  track: TrackSlug | "";
  url: string;
  minutes: number;
}

export interface OwnTopic extends TopicFields {
  id: number;
  done: boolean;
}

export interface ExtraDay {
  number: number;
  title: string;
  notes: string;
  topics: OwnTopic[];
}

/** The part of a step that changes with every tick. */
export interface StepProgress {
  ticked: Record<string, string[]>;
  status: DayStatus;
  current: StepRef | null;
  week_steps: (StepRef & { status: DayStatus })[];
  left_over: { track: TrackSlug | "own"; day: number; title: string }[];
  steps_done: number;
  finish_on: string;
  streak: number;
  longest_streak: number;
  ticked_today: number;
  problems_solved: number;
  own_done: number;
  own_total: number;
}

export interface Step extends StepRef {
  index: number;
  total: number;
  week: number;
  week_title: string;
  aim: string;
  note: string;
  minutes: number;
  sections: Section[];
  own: OwnTopic[];
  notes: string;
  progress: StepProgress;
}
