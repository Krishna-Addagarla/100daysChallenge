"""
Writes docs/ROADMAP.md and its pictures in docs/images/ from the lesson plan, roadmap.json and videos.json.

Run from the backend folder:  venv\\Scripts\\python tools\\make_roadmap.py
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.challenge_content import Track, get_tracks  # noqa: E402

OUT = Path(__file__).parent.parent.parent / "docs" / "ROADMAP.md"
IMAGES = OUT.parent / "images"
DAYS_PER_WEEK = 5

WIDTH, MARGIN, BOX, GAP = 960, 24, 62, 38
INK, INK_2 = "#1e1f22", "#4e5058"
COLORS = {"agentic-ai": "#4752c4", "dsa": "#18733c", "system-design": "#b81f72"}
SHORT_NAMES = {"agentic-ai": "Agentic AI", "dsa": "DSA", "system-design": "System Design"}

INTRO = """# Roadmap

Written by `backend/tools/make_roadmap.py` from `roadmap.json`, `videos.json` and the lessons in
`backend/challenge_content/`.
Change those, then run the script again. Don't edit this file by hand.

The pictures are in `docs/images/`, as `.svg` (sharp at every size) and as `.png` (easy to share or print).

**How to read them**

- A box is one topic, with its days.
- An arrow goes from a topic to the next one that builds on it.
- A filled box with a thick border is a project. A dashed box is a mock interview.
- You don't have to choose a path: follow the day numbers, and every topic comes at the right time.
"""


def days(item: dict) -> str:
    if item["start"] == item["end"]:
        return f"Day {item['start']}"
    return f"Days {item['start']}-{item['end']}"


def text(x: float, y: float, words: str, size: int = 15, anchor: str = "middle", weight: int = 400, color: str = INK) -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'fill="{color}">{escape(words)}</text>'
    )


def picture(width: int, height: int, title: str, parts: list[str]) -> str:
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img">',
            f"<title>{escape(title)}</title>",
            f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
            *parts,
            "</svg>\n",
        ]
    )


def box(x: float, y: float, width: float, height: float, item: dict, color: str) -> str:
    look = {
        "topic": f'rx="8" fill="#ffffff" stroke="{color}" stroke-width="1.5"',
        "project": f'rx="8" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-width="3"',
        "mock": f'rx="{height / 2:g}" fill="{color}" fill-opacity="0.08" stroke="{color}" stroke-width="1.5" stroke-dasharray="6 4"',
    }[item["kind"]]
    middle = x + width / 2
    return "".join(
        [
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" {look}/>',
            text(middle, y + height / 2 - 4, item["title"], weight=600),
            text(middle, y + height / 2 + 17, days(item), 13, color=INK_2),
        ]
    )


def track_picture(track: Track) -> str:
    """All phases of one track below each other, with arrows between topics that build on each other."""
    color = COLORS[track.slug]
    parts = [text(MARGIN, 44, f"{track.title}: roadmap", 26, "start", 700)]
    y = 70.0
    for p, phase in enumerate(track.phases, 1):
        drawing = phase.roadmap
        rows, checkpoint = drawing["rows"], drawing["checkpoint"]
        inner = 78 + len(rows) * BOX + (len(rows) - 1) * GAP + (GAP + BOX if checkpoint else 0) + 20
        if p > 1:
            parts.append(arrow(WIDTH / 2, y - 26, WIDTH / 2, y, color, 3))
        parts.append(
            f'<rect x="{MARGIN}" y="{y:g}" width="{WIDTH - 2 * MARGIN}" height="{inner}" rx="14" '
            f'fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-opacity="0.4"/>'
        )
        parts.append(text(MARGIN + 20, y + 32, f"{p}. {phase.title}", 19, "start", 700, color))
        builds_on = f". Builds on {drawing['builds_on']}" if drawing["builds_on"] else ""
        parts.append(text(MARGIN + 20, y + 54, f"Days {phase.start}-{phase.end}{builds_on}", 14, "start", color=INK_2))

        column = (WIDTH - 2 * MARGIN) / 3
        center = lambda col: MARGIN + column * (col - 0.5)  # noqa: E731
        top = lambda r: y + 78 + r * (BOX + GAP)  # noqa: E731, B023
        for r, row in enumerate(rows):
            for item in row:
                for col in item["from"]:
                    parts.append(arrow(center(col), top(r - 1) + BOX, center(item["col"]), top(r), color))
                below = rows[r + 1 :]
                leads_on = below and any(item["col"] in n["from"] for n in below[0])
                blocked = any(n["col"] == item["col"] for later in below for n in later)
                if checkpoint and not leads_on and not blocked:
                    parts.append(arrow(center(item["col"]), top(r) + BOX, center(item["col"]), top(len(rows)), color))
        for r, row in enumerate(rows):
            parts += [box(center(n["col"]) - column / 2 + 10, top(r), column - 20, BOX, n, color) for n in row]
        if checkpoint:
            parts.append(box(MARGIN + 10, top(len(rows)), WIDTH - 2 * MARGIN - 20, BOX, checkpoint, color))
        y += inner + 26
    return picture(WIDTH, round(y), f"{track.title} roadmap", parts)


def arrow(x1: float, y1: float, x2: float, y2: float, color: str, width: float = 1.5) -> str:
    bend = (y2 - y1) / 2
    return (
        f'<path d="M{x1:g} {y1:g}C{x1:g} {y1 + bend:g} {x2:g} {y2 - bend:g} {x2:g} {y2 - 7:g}" fill="none" '
        f'stroke="{color}" stroke-width="{width}"/>'
        f'<path d="M{x2 - 5:g} {y2 - 8:g}H{x2 + 5:g}L{x2:g} {y2:g}Z" fill="{color}"/>'
    )


def overview_picture() -> str:
    """The phases of all three tracks next to each other, to the scale of their days."""
    left, day, lane, top = 130, 10.6, 74, 96
    tracks = list(get_tracks().values())
    total = len(tracks[0].days)
    width, height = round(left + total * day + 20), top + len(tracks) * lane + 46
    parts = [text(20, 44, "The roadmap: 20 weeks, three tracks side by side", 26, "start", 700)]
    for week in range(1, total // DAYS_PER_WEEK + 1):
        x = left + (week - 1) * DAYS_PER_WEEK * day
        parts.append(f'<path d="M{x:g} {top - 22}V{top + len(tracks) * lane}" stroke="#dcdfe4"/>')
        parts.append(text(x + DAYS_PER_WEEK * day / 2, top - 8, str(week), 13, color=INK_2))
    parts.append(text(20, top - 8, "Week", 13, "start", color=INK_2))
    for i, track in enumerate(tracks):
        y, color = top + i * lane, COLORS[track.slug]
        parts.append(text(20, y + 40, SHORT_NAMES[track.slug], 15, "start", 700, color))
        for phase in track.phases:
            x, w = left + (phase.start - 1) * day, (phase.end - phase.start + 1) * day
            parts.append(
                f'<rect x="{x + 1:g}" y="{y + 5}" width="{w - 2:g}" height="{lane - 10}" rx="7" fill="#ffffff"/>'
                f'<rect x="{x + 1:g}" y="{y + 5}" width="{w - 2:g}" height="{lane - 10}" rx="7" fill="{color}" '
                f'fill-opacity="0.14" stroke="{color}" stroke-width="1.5"/>'
            )
            parts.append(text(x + w / 2, y + 34, phase.roadmap["short"], 13, weight=600))
            parts.append(text(x + w / 2, y + 53, f"{phase.start}-{phase.end}", 12, color=INK_2))
    parts.append(
        text(20, height - 16, "One week is 5 study days and 1 practice day: 100 + 20 = 120 days. The numbers are study days.",
             14, "start", color=INK_2)
    )
    return picture(width, height, "Roadmap of all three tracks", parts)


def pictures() -> dict[str, str]:
    return {"roadmap-overview.svg": overview_picture()} | {
        f"roadmap-{slug}.svg": track_picture(track) for slug, track in get_tracks().items()
    }


def topic_of(track: Track, first: int, last: int) -> str:
    """The topics that are studied from day `first` to day `last`, in the order of the days."""
    items = [
        item
        for phase in track.phases
        for group in [*phase.roadmap["rows"], [phase.roadmap["checkpoint"]]]
        for item in group
        if item and item["start"] <= last and item["end"] >= first
    ]
    return "; ".join(i["title"] for i in sorted(items, key=lambda i: i["start"]))


def build() -> str:
    tracks = get_tracks()
    lines = [INTRO, "## All three tracks, week by week", ""]
    lines += ["![All three tracks over 20 weeks](images/roadmap-overview.svg)", ""]
    lines += [f"One week is {DAYS_PER_WEEK} study days, then one practice day. You study all three tracks every day.", ""]
    lines += ["| Week | Days | " + " | ".join(t.title for t in tracks.values()) + " |", "|---|---|---|---|---|"]
    total = len(next(iter(tracks.values())).days)
    for week, first in enumerate(range(1, total + 1, DAYS_PER_WEEK), 1):
        last = first + DAYS_PER_WEEK - 1
        cells = " | ".join(topic_of(t, first, last) for t in tracks.values())
        lines.append(f"| {week} | {first}-{last} | {cells} |")
    for track in tracks.values():
        lines += ["", f"## {track.title}", "", f"{track.tagline}.", ""]
        lines += [f"![{track.title} roadmap](images/roadmap-{track.slug}.svg)", ""]
        lines += ["| Part | Days | Builds on | After it |", "|---|---|---|---|"]
        for p, phase in enumerate(track.phases, 1):
            builds_on = phase.roadmap["builds_on"] or "nothing, start here"
            lines.append(f"| {p}. {phase.title} | {phase.start}-{phase.end} | {builds_on} | {phase.outcome} |")
        lines += ["", "**Three full video courses.** They are extra, and not part of the 6 hours a day.", ""]
        lines += ["| Use it to | Course | Made in | Length | Helps | Why |", "|---|---|---|---|---|---|"]
        for use, v in zip(("Start", "Practise", "Go deeper"), track.videos):
            lines.append(f"| {use} | [{v['title']} ({v['channel']})]({v['url']}) | {v['made']} | {v['size']} | {v['when']} | {v['why']} |")
    return "\n".join(lines) + "\n"


def find_browser() -> str | None:
    """Edge or Chrome can turn the pictures into PNG files without any extra package."""
    folders = [os.environ.get(name, "") for name in ("ProgramFiles(x86)", "ProgramFiles")]
    programs = [Path(f) / p for f in folders if f for p in
                ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe")]
    found = [str(p) for p in programs if p.exists()]
    return found[0] if found else shutil.which("google-chrome") or shutil.which("chromium")


def export_png(browser: str, source: Path, svg: str) -> None:
    width, height = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
    target = source.with_suffix(".png")
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run(
            [browser, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
             f"--user-data-dir={profile}", f"--window-size={width},{height}", f"--screenshot={target}", source.as_uri()],
            check=True, capture_output=True, timeout=60,
        )
    if not target.exists():
        raise SystemExit(f"{target.name} could not be written")


if __name__ == "__main__":
    IMAGES.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    for name, svg in pictures().items():
        (IMAGES / name).write_text(svg, encoding="utf-8")
    print(f"{OUT.name} and {len(pictures())} pictures written")
    browser = find_browser()
    if browser:
        for name, svg in pictures().items():
            export_png(browser, IMAGES / name, svg)
        print("PNG copies written")
    else:
        print("No Edge or Chrome found: the PNG copies were not updated")
