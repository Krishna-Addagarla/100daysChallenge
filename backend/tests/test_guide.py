"""The study-guide format: what to cover, where to learn it, and when it is done."""

import unittest

from app.services import challenge_content as cc

DAY = """# Phase: Start
## Day 1: Lists
Goal: Know lists.
Time: 30 minutes
### Learn
- **Slow and fast** — A list is a row of boxes.
  Word: index — the number of a box
  - Why `pop(0)` is slow
  - Why `pop()` is fast
  Learn: [Lists (Python docs)](https://example.com/lists#top) — read the first part
  Done: you can say which end is fast.
### Pattern
```python
x = [1]

x.pop()
```
**The idea:** take from the end.
### Solve
- 1 — Remember what you passed.
  Asks: find two numbers.
### Build
- **Timer** — Measure both.
  1. Run this.

  ```
  python -m timeit "[1].pop()"
  ```

  2. Compare.
  Done: you have two numbers.
"""


def parse(text=DAY):
    return cc.parse_markdown(text, "test.md")[1][0]


class GuideTest(unittest.TestCase):
    def test_every_part_is_read(self):
        day = parse()
        learn, solve, build = day.tasks
        self.assertEqual((learn.words[0].term, learn.words[0].meaning), ("index", "the number of a box"))
        self.assertEqual(learn.lesson, "- Why `pop(0)` is slow\n- Why `pop()` is fast")
        self.assertEqual((learn.learn.url, learn.learn.note), ("https://example.com/lists#top", "read the first part"))
        self.assertEqual(learn.done_when, "You can say which end is fast.")
        self.assertEqual((solve.detail, solve.asks), ("Remember what you passed.", "Find two numbers."))
        self.assertIn('```\npython -m timeit "[1].pop()"\n```', build.lesson)
        self.assertEqual((day.pattern, day.pattern_note), ("x = [1]\n\nx.pop()\n", "**The idea:** take from the end."))
        self.assertEqual(cc.check_guide("dsa", day), [])

    def test_missing_parts_are_reported(self):
        for line, part in (("  - Why `pop()` is fast\n", "points"), ("  Done: you can say which end is fast.\n", "Done"),
                           ("  Learn: [Lists (Python docs)](https://example.com/lists#top) — read the first part\n", "Learn"),
                           ("  Asks: find two numbers.\n", "Asks"), ("  2. Compare.\n", "steps"),
                           ("**The idea:** take from the end.\n", "Pattern")):
            self.assertIn(line, DAY)
            problems = cc.check_guide("dsa", parse(DAY.replace(line, "")))
            self.assertEqual(len(problems), 1, part)
            self.assertIn(part, problems[0])

    def test_a_badly_written_line_stops_with_its_line_number(self):
        with self.assertRaisesRegex(cc.ContentError, r"test\.md:7: expected 'Word"):
            parse(DAY.replace("Word: index — the", "Word: index the"))


if __name__ == "__main__":
    unittest.main()
