"""
100-Day Challenge - content loader

The curriculum lives in plain Markdown under backend/challenge_content/<track>/*.md
so it is easy to read and edit. This module parses it, checks it, and keeps it in
memory. Only the learner's progress is stored in the database.

Each tickable item gets a stable `key` built from its title (or LeetCode number),
so rewording the description of an item never loses a tick. Renaming its title does.
"""

import json
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

CONTENT_DIR = Path(__file__).parent.parent.parent / "challenge_content"
TOTAL_DAYS = 100

TRACKS = {
    "agentic-ai": {
        "folder": "agentic_ai",
        "title": "Agentic AI Engineer",
        "tagline": "From how an LLM picks a token to shipping multi-agent systems",
    },
    "dsa": {
        "folder": "dsa",
        "title": "DSA with Python",
        "tagline": "Every data structure and pattern, one problem set a day",
    },
    "system-design": {
        "folder": "system_design",
        "title": "System Design",
        "tagline": "From a single request to planet-scale systems",
    },
}

SECTIONS = {"Learn", "Pattern", "Solve", "Build", "Prove", "Read"}


class ContentError(ValueError):
    """The Markdown curriculum is malformed."""


@dataclass
class Task:
    key: str
    kind: str  # learn | solve | build | prove
    title: str
    detail: str = ""
    answer: str = ""
    # LeetCode only
    number: int | None = None
    url: str = ""
    difficulty: str = ""
    premium: bool = False
    redo: bool = False


@dataclass
class Resource:
    title: str
    url: str
    note: str = ""


@dataclass
class Day:
    number: int
    title: str
    goal: str = ""
    minutes: int = 0
    phase: int = 0
    pattern: str = ""
    tasks: list[Task] = field(default_factory=list)
    resources: list[Resource] = field(default_factory=list)


@dataclass
class Phase:
    title: str
    outcome: str = ""
    start: int = 0
    end: int = 0


@dataclass
class Track:
    slug: str
    title: str
    tagline: str
    phases: list[Phase]
    days: list[Day]

    def day(self, number: int) -> Day | None:
        return self.days[number - 1] if 1 <= number <= len(self.days) else None


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:90]


@lru_cache
def _leetcode() -> dict[str, dict]:
    path = CONTENT_DIR / "leetcode.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


_ITEM = re.compile(r"^- \*\*(.+?)\*\*\s*(?:—\s*(.*))?$")
_SOLVE = re.compile(r"^- (redo )?(\d+)\s*(?:—\s*(.*))?$")
_READ = re.compile(r"^- \[(.+?)\]\((https?://\S+)\)\s*(?:—\s*(.*))?$")


def parse_markdown(text: str, source: str) -> tuple[list[Phase], list[Day]]:
    phases: list[Phase] = []
    days: list[Day] = []
    day: Day | None = None
    section = ""
    in_code = False

    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()

        def fail(message: str):
            raise ContentError(f"{source}:{line_no}: {message}: {line[:90]!r}")

        if section == "Pattern" and day:
            if line.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                day.pattern += line + "\n"
                continue
        if not line.strip():
            continue

        if line.startswith("# Phase: "):
            phases.append(Phase(title=line[9:].strip()))
            day, section = None, ""
        elif line.startswith("Outcome: ") and phases and day is None:
            phases[-1].outcome = line[9:].strip()
        elif line.startswith("## Day "):
            match = re.match(r"^## Day (\d+): (.+)$", line)
            if not match or not phases:
                fail("bad day heading, or day before any phase")
            day = Day(number=int(match[1]), title=match[2].strip(), phase=len(phases) - 1)
            days.append(day)
            section = ""
        elif line.startswith("### "):
            section = line[4:].strip()
            if section not in SECTIONS or day is None:
                fail("unknown section")
        elif day is None:
            fail("text outside a day")
        elif not section and line.startswith("Goal: "):
            day.goal = line[6:].strip()
        elif not section and line.startswith("Time: "):
            day.minutes = int(line[6:].split()[0])
        elif section in ("Learn", "Build"):
            match = _ITEM.match(line)
            if not match:
                fail("expected '- **Title** — detail'")
            kind = section.lower()
            day.tasks.append(
                Task(f"{kind}:{_slug(match[1])}", kind, match[1], match[2] or "")
            )
        elif section == "Solve":
            match = _SOLVE.match(line)
            if not match:
                fail("expected '- 217 — hint' or '- redo 217 — hint'")
            info = _leetcode().get(match[2])
            if info is None:
                fail("problem is not in leetcode.json (run tools/check_content.py --catalog)")
            redo = bool(match[1])
            day.tasks.append(
                Task(
                    key=f"{'redo' if redo else 'lc'}:{match[2]}",
                    kind="solve",
                    title=info["title"],
                    detail=match[3] or "",
                    number=int(match[2]),
                    url=f"https://leetcode.com/problems/{info['slug']}/",
                    difficulty=info["difficulty"],
                    premium=info["premium"],
                    redo=redo,
                )
            )
        elif section == "Prove":
            if line.startswith("- Q: "):
                question = line[5:].strip()
                day.tasks.append(Task(f"prove:{_slug(question)}", "prove", question))
            elif line.strip().startswith("A: ") and day.tasks and day.tasks[-1].kind == "prove":
                day.tasks[-1].answer = line.strip()[3:]
            else:
                fail("expected '- Q: ...' then '  A: ...'")
        elif section == "Read":
            match = _READ.match(line)
            if not match:
                fail("expected '- [Title](https://...) — note'")
            day.resources.append(Resource(match[1], match[2], match[3] or ""))
        else:
            fail("unexpected line")
    if in_code:
        raise ContentError(f"{source}: unclosed code block")
    return phases, days


def check_day(slug: str, day: Day) -> list[str]:
    """Quality rules: a day that is too thin is an error, not a warning."""
    problems = []
    count = {k: sum(t.kind == k for t in day.tasks) for k in ("learn", "solve", "build", "prove")}
    if not day.goal:
        problems.append("missing Goal")
    if not 20 <= day.minutes <= 300:
        problems.append("Time must be 20-300 minutes")
    if not day.resources:
        problems.append("no Read links")
    if count["prove"] < 2:
        problems.append("needs at least 2 Prove questions")
    if slug == "dsa":
        if count["solve"] < 1:
            problems.append("needs at least 1 problem")
    elif count["learn"] < 3 or count["build"] < 1:
        problems.append("needs at least 3 Learn and 1 Build")
    for task in day.tasks:
        if task.kind == "prove" and not task.answer:
            problems.append(f"no answer for {task.title[:50]!r}")
        if task.kind in ("learn", "build") and len(task.detail) < 60:
            problems.append(f"too shallow: {task.title[:50]!r}")
    keys = [t.key for t in day.tasks]
    problems += [f"duplicate item {k}" for k in {k for k in keys if keys.count(k) > 1}]
    return [f"{slug} day {day.number}: {p}" for p in problems]


def load_track(slug: str, strict: bool = True) -> Track:
    meta = TRACKS[slug]
    phases: list[Phase] = []
    days: list[Day] = []
    for path in sorted((CONTENT_DIR / meta["folder"]).glob("*.md")):
        new_phases, new_days = parse_markdown(path.read_text(encoding="utf-8"), path.name)
        for d in new_days:
            d.phase += len(phases)
        phases += new_phases
        days += new_days

    for index, phase in enumerate(phases):
        numbers = [d.number for d in days if d.phase == index]
        if numbers:
            phase.start, phase.end = min(numbers), max(numbers)

    if strict:
        expected = list(range(1, TOTAL_DAYS + 1))
        if [d.number for d in days] != expected:
            raise ContentError(f"{slug}: days must run 1..{TOTAL_DAYS} in order")
        errors = [e for d in days for e in check_day(slug, d)]
        if errors:
            raise ContentError("\n".join(errors))
    return Track(slug, meta["title"], meta["tagline"], phases, days)


@lru_cache
def get_tracks() -> dict[str, Track]:
    return {slug: load_track(slug) for slug in TRACKS}


def day_to_dict(day: Day) -> dict:
    return asdict(day)
