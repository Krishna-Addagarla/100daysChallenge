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
class Resource:
    title: str
    url: str
    note: str = ""


@dataclass
class Word:
    term: str
    meaning: str


@dataclass
class Task:
    key: str
    kind: str  # learn | solve | build | prove | practice
    title: str
    detail: str = ""  # what it is, in plain words. For a problem: the hint
    words: list[Word] = field(default_factory=list)  # new words, explained
    lesson: str = ""  # Markdown: the points to cover, or the steps of an exercise
    learn: Resource | None = None  # the one place to learn it
    done_when: str = ""
    asks: str = ""  # LeetCode only: what the problem asks, in plain words
    answer: str = ""
    must: bool = False  # needed to go on to the next day
    minutes: int = 0  # an estimate, see set_minutes()
    questions: list[dict] = field(default_factory=list)  # question, answer, and the day when revising
    # LeetCode only
    number: int | None = None
    url: str = ""
    difficulty: str = ""
    premium: bool = False
    redo: bool = False


@dataclass
class Day:
    number: int
    title: str
    goal: str = ""
    minutes: int = 0
    phase: int = 0
    pattern: str = ""
    pattern_note: str = ""  # how the code works, step by step
    tasks: list[Task] = field(default_factory=list)
    resources: list[Resource] = field(default_factory=list)


@dataclass
class Phase:
    title: str
    outcome: str = ""
    start: int = 0
    end: int = 0
    roadmap: dict = field(default_factory=dict)  # the diagram of this phase, from roadmap.json


@dataclass
class Track:
    slug: str
    title: str
    tagline: str
    phases: list[Phase]
    days: list[Day]
    videos: list[dict] = field(default_factory=list)  # three full courses, from videos.json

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
_WORD = re.compile(r"^Word: (.+?) — (.+)$")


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
        # Lines indented by two spaces under an item belong to that item
        teaches = section in ("Learn", "Build", "Solve") and day and day.tasks
        if not line.strip():
            if teaches and day.tasks[-1].lesson:
                day.tasks[-1].lesson += "\n"
            elif section == "Pattern" and day and day.pattern_note:
                day.pattern_note += "\n"
            continue
        if teaches and line.startswith("  "):
            task, text = day.tasks[-1], line[2:]
            if text.startswith("Word: "):
                match = _WORD.match(text)
                if not match:
                    fail("expected 'Word: term — meaning'")
                task.words.append(Word(match[1], match[2]))
            elif text.startswith("Learn: "):
                match = _READ.match("- " + text[7:])
                if not match:
                    fail("expected 'Learn: [Title](https://...) — which part'")
                task.learn = Resource(match[1], match[2], match[3] or "")
            elif text.startswith("Done: "):
                task.done_when = text[6:7].upper() + text[7:]
            elif text.startswith("Asks: "):
                task.asks = text[6:7].upper() + text[7:]
            else:
                task.lesson += text + "\n"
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
        elif section == "Pattern":
            day.pattern_note += line + "\n"
        else:
            fail("unexpected line")
    if in_code:
        raise ContentError(f"{source}: unclosed code block")
    for day in days:
        day.pattern_note = day.pattern_note.strip()
        for task in day.tasks:
            task.lesson = task.lesson.strip()
            if task.lesson.count("```") % 2:
                raise ContentError(f"{source}: unclosed code block in {task.title!r}")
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


def check_guide(slug: str, day: Day) -> list[str]:
    """Every item must tell a beginner what to cover, where to learn it, and when it is done."""
    problems = []
    for task in day.tasks:
        name = repr(task.title[:50])
        points = re.findall(r"^- ", task.lesson, re.M)
        steps = re.findall(r"^\d+\. ", task.lesson, re.M)
        if task.kind == "learn":
            if not 2 <= len(points) <= 6:
                problems.append(f"{name} needs 2 to 6 points to cover, has {len(points)}")
            if not task.learn or not task.learn.note:
                problems.append(f"{name} needs 'Learn: [Title](url) — which part'")
        if task.kind == "build" and not 2 <= len(steps) <= 8:
            problems.append(f"{name} needs 2 to 8 numbered steps, has {len(steps)}")
        if task.kind in ("learn", "build") and not task.done_when:
            problems.append(f"{name} needs 'Done: ...'")
        if task.kind in ("learn", "build") and len(task.detail.split()) > 60:
            problems.append(f"{name}: the first line has {len(task.detail.split())} words, the limit is 60")
        if task.kind == "solve" and not task.asks:
            problems.append(f"{name} needs 'Asks: ...'")
    if day.pattern and not day.pattern_note:
        problems.append("the Pattern needs an explanation under the code")
    return [f"{slug} day {day.number}: {p}" for p in problems]


def join_questions(day: Day) -> None:
    """All Prove questions of a day are one task: answer them aloud."""
    asked = [t for t in day.tasks if t.kind == "prove"]
    title = f"Answer {len(asked)} questions aloud, without notes"
    questions = [{"question": t.title, "answer": t.answer} for t in asked]
    # Recalling an answer helps memory more than reading it again, so this is always a must
    prove = Task("prove", "prove", title, questions=questions, must=True)
    day.tasks = [t for t in day.tasks if t.kind != "prove"] + [prove]


def set_minutes(day: Day) -> None:
    """Divide the planned time of the day between its tasks.

    A task that starts with its own time ("35 minutes: ...") gets it, rounded to 5.
    The others share the rest, by kind and difficulty.
    """

    def stated(task: Task) -> int:
        found = re.match(r"(?:First )?(\d+) minutes\b", task.detail)
        return 5 * round(int(found[1]) / 5) if found else 0

    def weight(task: Task) -> int:
        if task.kind == "solve":
            return 12 if task.redo else {"Easy": 15, "Hard": 40}.get(task.difficulty, 25)
        return {"learn": 12, "build": 40}.get(task.kind) or 3 * len(task.questions)

    shared = [t for t in day.tasks if not stated(t)]
    rest = day.minutes - sum(stated(t) for t in day.tasks)
    if rest < 3 * len(shared):
        raise ContentError(f"day {day.number}: the times in the text leave only {rest} min for {len(shared)} tasks")
    unit = 5 if rest >= 5 * len(shared) else 1  # short topics, such as 4 minutes each
    total = sum(weight(t) for t in shared)
    used = weights = 0
    for task in day.tasks:
        if stated(task):
            task.minutes = stated(task)
            continue
        weights += weight(task)
        until = unit * round(weights * rest / total / unit)
        task.minutes, used = until - used, until  # so the tasks add up to the whole day


def read_roadmap(slug: str, phases: list[Phase], source: dict) -> None:
    """Give every phase its diagram: rows of topics, and the columns of the row above they build on."""
    drawn = source.get(slug, [])
    if len(drawn) != len(phases):
        raise ContentError(f"{slug}: roadmap.json has {len(drawn)} phases, the lessons have {len(phases)}")
    for phase, drawing in zip(phases, drawn):
        where = f"{slug} roadmap, {phase.title}"
        covered: list[int] = []

        def days_of(item: dict) -> dict:
            first, _, last = item["days"].partition("-")
            start, end = int(first), int(last or first)
            covered.extend(range(start, end + 1))
            kind = item.get("kind", "topic")
            if kind not in ("topic", "mock", "project"):
                raise ContentError(f"{where}: '{item['title']}' has the unknown kind '{kind}'")
            return {"title": item["title"], "start": start, "end": end, "kind": kind}

        rows: list[list[dict]] = []
        above: set[int] = set()
        for row in drawing["rows"]:
            columns = [n["col"] for n in row]
            if columns != sorted(set(columns)) or not set(columns) <= {1, 2, 3}:
                raise ContentError(f"{where}: a row needs different columns from 1 to 3, in order")
            for n in row:
                if not set(n.get("from", [])) <= above:
                    raise ContentError(f"{where}: '{n['title']}' has an arrow from an empty place")
            rows.append([days_of(n) | {"col": n["col"], "from": n.get("from", [])} for n in row])
            above = set(columns)
        checkpoint = days_of(drawing["checkpoint"]) if "checkpoint" in drawing else None
        if sorted(covered) != list(range(phase.start, phase.end + 1)):
            raise ContentError(f"{where}: every day from {phase.start} to {phase.end} must appear exactly once")
        phase.roadmap = {
            "short": drawing["short"],
            "builds_on": drawing["builds_on"],
            "rows": rows,
            "checkpoint": checkpoint,
        }


def read_videos(slug: str, source: dict) -> list[dict]:
    """The three full video courses of a track, in the order: start, practise, go deeper."""
    videos = source.get(slug, [])
    if len(videos) != 3:
        raise ContentError(f"{slug}: videos.json needs 3 courses, it has {len(videos)}")
    for video in videos:
        for name in ("title", "channel", "url", "size", "made", "when", "why"):
            if not video.get(name):
                raise ContentError(f"{slug} videos: '{video.get('title')}' has no '{name}'")
        if not re.fullmatch(r"20\d\d( to 20\d\d)?", video["made"]):
            raise ContentError(f"{slug} videos: '{video['title']}' needs the year it was made, like 2026 or 2023 to 2025")
        if not re.fullmatch(r"https://www\.youtube\.com/(playlist\?list=|watch\?v=)[\w-]+", video["url"]):
            raise ContentError(f"{slug} videos: '{video['title']}' needs the address of a YouTube video or playlist")
    return videos


def load_track(slug: str, strict: bool = True) -> Track:
    meta = TRACKS[slug]
    phases: list[Phase] = []
    days: list[Day] = []
    videos: list[dict] = []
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
        read_roadmap(slug, phases, json.loads((CONTENT_DIR / "roadmap.json").read_text(encoding="utf-8")))
        videos = read_videos(slug, json.loads((CONTENT_DIR / "videos.json").read_text(encoding="utf-8")))
        for day in days:
            join_questions(day)
            set_minutes(day)
    return Track(slug, meta["title"], meta["tagline"], phases, days, videos)


@lru_cache
def get_tracks() -> dict[str, Track]:
    return {slug: load_track(slug) for slug in TRACKS}


def day_to_dict(day: Day) -> dict:
    return asdict(day)
