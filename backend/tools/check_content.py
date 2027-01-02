"""
Curriculum maintenance tool (run from the backend folder).

  python tools/check_content.py                 check all days and the 6-hour daily limit
  python tools/check_content.py FILE.md ...     check only these files
  python tools/check_content.py --links         also check that every Read link opens
  python tools/check_content.py --catalog FILE  rebuild leetcode.json from a problem dump
                                                (doocs/leetcode solution/result.json)
"""

import asyncio
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.services import challenge_content as cc  # noqa: E402
from app.services.challenge_plan import get_plan  # noqa: E402


def build_catalog(dump: Path) -> None:
    used = set()
    for path in (cc.CONTENT_DIR / "dsa").glob("*.md"):
        used |= set(re.findall(r"^- (?:redo )?(\d+)\b", path.read_text(encoding="utf-8"), re.M))
    catalog = {}
    for p in json.loads(dump.read_text(encoding="utf-8")):
        number = str(p["frontend_question_id"]).lstrip("0")
        if number in used:
            catalog[number] = {
                "title": p["title_en"],
                "slug": p["question_title_slug"],
                "difficulty": p["difficulty_en"],
                "premium": bool(p["paid_only"]),
                "tags": p["tags_en"],
            }
    out = cc.CONTENT_DIR / "leetcode.json"
    rows = sorted(catalog.items(), key=lambda kv: int(kv[0]))
    out.write_text(
        "{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in rows) + "\n}\n",
        encoding="utf-8",
    )
    print(f"leetcode.json: {len(catalog)} problems; not found: {sorted(used - set(catalog))}")


async def check_links(urls: list[str]) -> int:
    import httpx

    limit = asyncio.Semaphore(24)
    headers = {"User-Agent": "Mozilla/5.0 (link checker)"}

    async def one(client, url):
        async with limit:
            try:
                r = await client.get(url)
                # Some sites answer 200 for a missing page, so look at its title too
                title = re.search(r"<title[^>]*>(.*?)</title>", r.text[:200_000], re.S | re.I)
                if title and re.search(r"\b404\b|not found|page unavailable", title[1], re.I):
                    return url, 404
                if title and re.search(r"^\s*(sign in|log ?in)\b", title[1], re.I):
                    return url, "login page"
                # A page can open and still have nothing to read
                text = re.sub(r"(?is)<(script|style).*?</\1>|<[^>]+>", " ", r.text)
                is_page = "html" in r.headers.get("content-type", "") and "youtu" not in url
                if r.status_code == 200 and is_page and len(text.split()) < 150:
                    return url, 206
                return url, r.status_code
            except httpx.HTTPError as exc:
                return url, type(exc).__name__

    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=15) as client:
        results = await asyncio.gather(*(one(client, u) for u in urls))
    dead = [r for r in results if r[1] in (404, 410) or isinstance(r[1], str)]
    unsure = [r for r in results if r not in dead and r[1] != 200]
    for label, rows in (("DEAD", dead), ("COULD NOT CONFIRM (blocks scripts, or almost empty: open it in a browser)", unsure)):
        for url, status in sorted(rows):
            print(f"{label}: {status} {url}")
    print(f"links: {len(urls)} checked, {len(dead)} dead, {len(unsure)} unconfirmed")
    return len(dead)


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "--catalog":
        build_catalog(Path(args[1]))
        return 0
    files = [Path(a) for a in args if a.endswith(".md")]
    errors, urls = [], set()
    if files:
        groups = []
        for f in files:
            slug = next(s for s, m in cc.TRACKS.items() if m["folder"] == f.resolve().parent.name)
            _, days = cc.parse_markdown(f.read_text(encoding="utf-8"), f.name)
            groups.append((slug, days))
            errors += [e for d in days for e in cc.check_day(slug, d)]
            errors += [e for d in days for e in cc.check_guide(slug, d)]
    else:
        tracks = {s: cc.load_track(s) for s in cc.TRACKS}
        groups = [(s, t.days) for s, t in tracks.items()]
        _, steps = get_plan()  # also checks professor.md and the 6-hour limit
        professor = (cc.CONTENT_DIR / "professor.md").read_text(encoding="utf-8")
        urls |= set(re.findall(r"\]\((https?://[^)]+)\)", professor))
        ready = [f"{s} {sum(not cc.check_guide(s, d) for d in t.days)}" for s, t in tracks.items()]
        print(f"days in the study-guide style, out of 100: {', '.join(ready)}")
        for kind in ("day", "practice"):
            minutes = {s.number: s.minutes for s in steps if s.kind == kind}
            longest = max(minutes, key=minutes.get)
            print(f"{kind}: {len(minutes)}, avg {sum(minutes.values()) / len(minutes):.0f} min, "
                  f"longest is number {longest} with {minutes[longest]} min")

    for slug, days in groups:
        tasks = [t for d in days for t in d.tasks]
        kinds = Counter("redo" if t.redo else t.kind for t in tasks)
        words = sum(len(f"{t.title} {t.detail} {t.lesson} {t.done_when} {t.asks} {t.answer}".split()) for t in tasks)
        numbers = [d.number for d in days]
        print(f"{slug}: {len(days)} days ({min(numbers)}-{max(numbers)}), {dict(kinds)}, "
              f"{words} words, avg {sum(d.minutes for d in days) / len(days):.0f} min/day")
        solved = Counter(t.number for t in tasks if t.kind == "solve" and not t.redo)
        errors += [f"{slug}: problem {n} is new on {c} days" for n, c in solved.items() if c > 1]
        urls |= {r.url for d in days for r in d.resources}
        urls |= {t.learn.url for t in tasks if t.learn}
    for e in errors:
        print("ERROR", e)
    dead = asyncio.run(check_links(sorted(urls))) if "--links" in args else 0
    return 1 if errors or dead else 0


if __name__ == "__main__":
    sys.exit(main())
