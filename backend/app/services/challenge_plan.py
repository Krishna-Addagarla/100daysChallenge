"""
The one path through the challenge: 5 study days, then 1 practice day, 20 times.

The lessons come from the three tracks. The professor's notes, the "must do" marks and the
practice days come from challenge_content/professor.md.
"""

import re
from dataclasses import dataclass, field
from functools import lru_cache

from app.services.challenge_content import CONTENT_DIR, TOTAL_DAYS, ContentError, Task, get_tracks

DAYS_PER_WEEK = 5
WEEKS = TOTAL_DAYS // DAYS_PER_WEEK
PRACTICE = "practice"  # the name under which ticks of practice days are saved
MINUTES_PER_QUESTION = 2
MAX_DAILY_MINUTES = 360


@dataclass
class Step:
    kind: str  # day | practice
    number: int
    week: int
    note: str = ""
    tasks: dict[str, list[Task]] = field(default_factory=dict)  # by track

    @property
    def index(self) -> int:
        """Position on the path, from 1 to 120."""
        practices_before = self.week - 1
        return self.number + practices_before if self.kind == "day" else self.week * (DAYS_PER_WEEK + 1)

    @property
    def minutes(self) -> int:
        if self.kind == "day":
            return sum(t.day(self.number).minutes for t in get_tracks().values())
        return sum(task.minutes for task in self.tasks[PRACTICE])


@dataclass
class Week:
    number: int
    title: str
    aim: str


def days_of_week(week: int) -> range:
    return range((week - 1) * DAYS_PER_WEEK + 1, week * DAYS_PER_WEEK + 1)


def weeks_to_revise(practice: int) -> list[int]:
    """The week before this one, and the week about a month ago. The first time: this week itself."""
    return [w for w in (practice - 1, practice - 5) if w >= 1] or [1]


def _practice_tasks(number: int, parts: dict[str, list[str]]) -> list[Task]:
    weeks = weeks_to_revise(number)
    days = [d for w in weeks for d in days_of_week(w)]
    questions = [q | {"day": d} for d in days for t in get_tracks().values() for q in t.day(d).tasks[-1].questions]
    title, _, detail = parts["Mock"][0].partition(" — ")
    return [
        Task(
            "open", PRACTICE, "Finish what is still open", minutes=45,
            detail="Start with the tasks that felt hard. If everything is done, repeat one problem you needed a hint for.",
        ),
        Task(
            "revise", PRACTICE, f"Revise week {' and week '.join(map(str, weeks))} from memory", must=True,
            minutes=5 * round(MINUTES_PER_QUESTION * len(questions) / 5), questions=questions,
            detail="Answer every question aloud, and only then open its answer. Note the ones you missed and repeat them at the end.",
        ),
        Task("mock", PRACTICE, title, detail, must=True, minutes=60),
        Task(
            "story", PRACTICE, "Prepare one story about yourself", parts["Story"][0], minutes=25,
            done_when="you can tell it in two minutes: the situation, what you did yourself, and the result.",
        ),
        Task(
            "check", PRACTICE, f"Checkpoint of week {number}", "Do these without notes.", must=True, minutes=15,
            lesson="\n".join(f"- {c}" for c in parts["Check"]), done_when=parts["Done"][0],
        ),
    ]


def read_professor(text: str) -> tuple[list[Week], list[Step]]:
    """Parse professor.md. Every problem names the place, so it is easy to find."""
    tracks = get_tracks()
    weeks: list[Week] = []
    steps: list[Step] = []
    for block in re.split(r"^(?=#{1,2} )", text, flags=re.M)[1:]:
        head, *lines = [line.strip() for line in block.strip().splitlines()]
        lines = [line for line in lines if line]
        if m := re.fullmatch(r"# Week (\d+): (.+)", head):
            weeks.append(Week(int(m[1]), m[2], " ".join(lines)))
            continue
        m = re.fullmatch(r"## (Day|Practice) (\d+)", head)
        if not m:
            raise ContentError(f"professor.md: unknown heading '{head}'")
        number, is_day = int(m[2]), m[1] == "Day"
        step = Step(m[1].lower(), number, (number - 1) // DAYS_PER_WEEK + 1 if is_day else number)
        step.note = " ".join(line for line in lines if not line.startswith("- "))
        parts: dict[str, list[str]] = {}
        for line in lines:
            if line.startswith("- "):
                name, _, value = line[2:].partition(": ")
                parts.setdefault(name, []).append(value.strip())
        if not step.note:
            raise ContentError(f"professor.md, {head}: the note is missing")
        if is_day:
            if set(parts) != set(tracks):
                raise ContentError(f"professor.md, {head}: needs one line for each track")
            for slug, track in tracks.items():
                tasks = track.day(number).tasks
                wanted = {int(n) for n in parts[slug][0].split()}
                if not wanted or not wanted <= set(range(1, len(tasks))):
                    raise ContentError(f"professor.md, {head}, {slug}: use numbers from 1 to {len(tasks) - 1}")
                for position, task in enumerate(tasks, 1):
                    task.must = task.kind == "prove" or position in wanted
                step.tasks[slug] = tasks
        else:
            if set(parts) != {"Mock", "Story", "Check", "Done"}:
                raise ContentError(f"professor.md, {head}: needs Mock, Story, Check and Done")
            step.tasks[PRACTICE] = _practice_tasks(number, parts)
        steps.append(step)

    if [w.number for w in weeks] != list(range(1, WEEKS + 1)):
        raise ContentError(f"professor.md: weeks must run from 1 to {WEEKS}")
    if [s.index for s in steps] != list(range(1, TOTAL_DAYS + WEEKS + 1)):
        raise ContentError("professor.md: write 5 days, then 1 practice, in order, 20 times")
    for step in steps:
        if step.minutes > MAX_DAILY_MINUTES:
            raise ContentError(f"{step.kind} {step.number}: {step.minutes} min, the limit is {MAX_DAILY_MINUTES}")
    return weeks, steps


@lru_cache
def get_plan() -> tuple[list[Week], list[Step]]:
    return read_professor((CONTENT_DIR / "professor.md").read_text(encoding="utf-8"))


def find_step(kind: str, number: int) -> Step | None:
    return next((s for s in get_plan()[1] if (s.kind, s.number) == (kind, number)), None)
