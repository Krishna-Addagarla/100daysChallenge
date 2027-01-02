"""
Run from the backend folder:  venv\\Scripts\\python -m unittest discover tests

Uses a temporary database, never your real one. To run the same tests on PostgreSQL, set
TEST_DATABASE_URL to an EMPTY test database.
"""

import json
import os
import re
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

_folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = (
    os.environ.get("TEST_DATABASE_URL")
    or f"sqlite+aiosqlite:///{Path(_folder.name).as_posix()}/test.db"
)
os.environ["DEBUG"] = "false"
os.environ["SECRET_KEY"] = "only-for-tests-" * 3
os.environ["ALLOWED_EMAILS"] = "*"

from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services.challenge_content import CONTENT_DIR, ContentError, get_tracks  # noqa: E402
from app.services.challenge_plan import get_plan, read_professor, weeks_to_revise  # noqa: E402
from app.services.challenge_progress import streaks  # noqa: E402

TODAY = datetime.now(timezone.utc).date()


class ChallengeTest(unittest.TestCase):
    users = 0

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app).__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.headers = self.new_user()

    def new_user(self):
        ChallengeTest.users += 1
        body = {"email": f"u{self.users}@example.com", "password": "test-pass-1", "name": "Test"}
        response = self.client.post("/api/v1/auth/register", json=body)
        self.assertEqual(response.status_code, 201, response.text)
        return {"Authorization": f"Bearer {response.json()['tokens']['access_token']}"}

    def call(self, method, path, expect=200, headers=None, **body):
        response = self.client.request(
            method, f"/api/v1/challenge{path}", headers=headers or self.headers, json=body or None
        )
        self.assertEqual(response.status_code, expect, response.text)
        return response.json()

    def step(self, kind="day", number=1, **kwargs):
        return self.call("GET", f"/steps/{kind}/{number}?today={TODAY}", **kwargs)

    def today(self):
        return self.call("GET", f"/today?today={TODAY}")

    def tick(self, kind, number, track, key, done=True, expect=200, today=TODAY):
        path = f"/steps/{kind}/{number}/ticks"
        return self.call("PUT", path, expect, track=track, key=key, done=done, today=str(today))

    def finish(self, kind, number, only_must=True, leave_out=(), today=TODAY):
        """Tick the must-do tasks (or all tasks) of a step, and return the last answer."""
        for section in self.step(kind, number)["sections"]:
            for task in section["tasks"]:
                if (task["must"] or not only_must) and task["key"] not in leave_out:
                    result = self.tick(kind, number, section["track"], task["key"], today=today)
        return result

    def test_every_step_opens(self):
        _, steps = get_plan()
        self.assertEqual([s.index for s in steps], list(range(1, 121)))
        for s in steps:
            data = self.step(s.kind, s.number)
            self.assertTrue(data["note"] and data["aim"])
            for section in data["sections"]:
                self.assertTrue(any(t["must"] for t in section["tasks"]))
                self.assertTrue(all(t["minutes"] >= 3 for t in section["tasks"]))
            self.assertEqual(len(data["progress"]["week_steps"]), 6)

    def test_no_step_is_longer_than_six_hours(self):
        for s in get_plan()[1]:
            self.assertLessEqual(s.minutes, 360, f"{s.kind} {s.number}")
            tasks = [t for group in s.tasks.values() for t in group]
            self.assertEqual(sum(t.minutes for t in tasks), s.minutes, f"tasks of {s.kind} {s.number}")
            must = sum(t.minutes for t in tasks if t.must)
            self.assertLessEqual(must, 300, f"must-do tasks of {s.kind} {s.number}")

    def test_a_task_shows_the_time_that_its_text_states(self):
        for track in get_tracks().values():
            for day in track.days:
                for task in day.tasks:
                    if found := re.match(r"(?:First )?(\d+) minutes\b", task.detail):
                        self.assertLessEqual(abs(task.minutes - int(found[1])), 2, f"{track.slug} {day.number}: {task.title}")

    def test_next_day_opens_when_the_must_do_tasks_are_done(self):
        self.assertEqual((self.today()["kind"], self.today()["number"]), ("day", 1))
        later = self.step("day", 2)["sections"][1]
        self.tick("day", 2, later["track"], later["tasks"][0]["key"], expect=409)
        almost = self.finish("day", 1, leave_out={"prove"})
        self.assertEqual((almost["status"], almost["steps_done"]), ("current", 0))
        done = self.finish("day", 1)
        self.assertEqual((done["status"], done["steps_done"]), ("done", 1))
        self.assertEqual(done["current"], {"kind": "day", "number": 2})
        self.assertEqual(self.today()["number"], 2)
        self.tick("day", 2, later["track"], later["tasks"][0]["key"])

    def test_practice_day_comes_after_five_days_and_lists_open_tasks(self):
        for n in range(1, 6):
            self.finish("day", n, only_must=n != 1)
        data = self.today()
        self.assertEqual((data["kind"], data["number"], data["index"]), ("practice", 1, 6))
        left = data["progress"]["left_over"]
        self.assertEqual({item["day"] for item in left}, {2, 3, 4, 5})  # day 1 is complete
        first = left[0]
        task = next(
            t for s in self.step("day", first["day"])["sections"] if s["track"] == first["track"]
            for t in s["tasks"] if t["title"] == first["title"]
        )
        self.tick("day", first["day"], first["track"], task["key"])
        self.assertNotIn(first, self.step("practice", 1)["progress"]["left_over"])
        self.assertEqual(self.finish("practice", 1)["current"], {"kind": "day", "number": 6})
        plan = self.call("GET", "/tracks/dsa")
        self.assertEqual(plan["phases"][0]["days"][5]["status"], "current")

    def test_revision_goes_back_a_week_and_a_month(self):
        self.assertEqual([weeks_to_revise(n) for n in (1, 2, 5, 6, 20)], [[1], [1], [4], [5, 1], [19, 15]])
        tasks = self.step("practice", 7)["sections"][0]["tasks"]
        asked = next(t for t in tasks if t["key"] == "revise")["questions"]
        self.assertEqual({q["day"] for q in asked}, {26, 27, 28, 29, 30, 6, 7, 8, 9, 10})

    def test_unticking_reopens_the_day(self):
        self.finish("day", 1)
        self.assertEqual(self.tick("day", 1, "dsa", "prove", done=False)["status"], "current")
        self.assertEqual(self.today()["number"], 1)

    def test_ticking_twice_or_at_the_same_moment_is_safe(self):
        dsa = next(s for s in self.step()["sections"] if s["track"] == "dsa")
        keys = [t["key"] for t in dsa["tasks"]] * 2
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda key: self.tick("day", 1, "dsa", key), keys))
        self.assertEqual(sorted(self.step()["progress"]["ticked"]["dsa"]), sorted(set(keys)))

    def test_users_cannot_see_each_others_progress(self):
        self.finish("day", 1)
        self.call("PUT", "/steps/day/1/notes", notes="private")
        other = self.step(headers=self.new_user())
        self.assertEqual((other["notes"], other["progress"]["steps_done"]), ("", 0))

    def test_notes_can_be_changed_and_do_not_need_an_open_day(self):
        for text in ("first", "look at Morris traversal"):
            self.call("PUT", "/steps/day/40/notes", notes=text)
        day = self.step("day", 40)
        self.assertEqual((day["notes"], day["progress"]["status"]), ("look at Morris traversal", "locked"))
        self.assertEqual(self.step("practice", 8)["notes"], "")

    def test_progress_numbers(self):
        self.finish("day", 1, only_must=False, today=TODAY - timedelta(days=1))
        now = self.step("day", 2)["progress"]
        self.assertEqual((now["steps_done"], now["problems_solved"]), (1, 3))
        self.assertEqual((now["streak"], now["ticked_today"]), (1, 0))
        self.assertEqual(now["finish_on"], str(TODAY + timedelta(days=118)))  # 119 left, with today

    def test_bad_requests(self):
        for path in ("/tracks/cooking", f"/steps/day/101?today={TODAY}", f"/steps/practice/21?today={TODAY}"):
            self.call("GET", path, 404)
        self.call("GET", f"/steps/week/1?today={TODAY}", 404)
        self.tick("day", 1, "dsa", "lc:999999", expect=404)
        self.tick("day", 1, "cooking", "prove", expect=404)
        self.tick("day", 1, "dsa", "prove", expect=422, today=date(2020, 1, 1))
        response = self.client.get(f"/api/v1/challenge/today?today={TODAY}")
        self.assertIn(response.status_code, (401, 403))

    def test_mistakes_in_the_professors_file_are_found(self):
        text = (CONTENT_DIR / "professor.md").read_text(encoding="utf-8")
        for old, new, message in (
            ("- dsa: 1 2 5 7\n", "- dsa: 1 2 5 70\n", "use numbers from"),
            ("- dsa: 1 2 5 7\n", "", "one line for each track"),
            ("## Day 3\n", "## Day 4\n", "in order"),
            ("# Week 2:", "# Week 3:", "weeks must run"),
            ("- Done: ", "- Finished: ", "needs Mock"),
        ):
            with self.subTest(message), self.assertRaisesRegex(ContentError, message):
                read_professor(text.replace(old, new, 1))
        read_professor(text)  # the marks of the real file again

    def test_login_ignores_capitals_and_tokens_can_be_renewed(self):
        def post(path, **body):
            return self.client.post(f"/api/v1/auth/{path}", json=body)

        account = {"email": "Capital@Example.com", "password": "test-pass-1"}
        self.assertEqual(post("register", name="Test", **account).status_code, 201)
        again = account | {"email": "capital@example.com"}
        self.assertEqual(post("register", name="Test", **again).status_code, 409)
        tokens = post("login", **again).json()["tokens"]
        renewed = post("refresh", refresh_token=tokens["refresh_token"])
        self.assertEqual(renewed.status_code, 200)
        self.call("GET", "/tracks/dsa", headers={"Authorization": f"Bearer {renewed.json()['access_token']}"})
        # An access token cannot be used to renew
        self.assertEqual(post("refresh", refresh_token=tokens["access_token"]).status_code, 401)

    def test_sign_up_is_closed_to_other_emails(self):
        body = {"email": "stranger@example.com", "password": "test-pass-1", "name": "Test"}
        with patch.object(settings, "ALLOWED_EMAILS", "me@example.com"):
            self.assertEqual(self.client.post("/api/v1/auth/register", json=body).status_code, 403)
            body["email"] = "ME@example.com"
            self.assertEqual(self.client.post("/api/v1/auth/register", json=body).status_code, 201)

    def test_every_error_is_a_sentence_and_never_a_crash(self):
        def post(path, **body):
            # As raw text, because the test client itself refuses broken Unicode
            return self.client.post(f"/api/v1{path}", content=json.dumps(body), headers=self.headers)

        account = {"name": "Test", "email": "odd@example.com", "password": "test-pass-1"}
        for response, status in (
            (post("/auth/register", **account | {"password": "zero\0character"}), 422),
            (post("/auth/register", **account | {"name": "   "}), 422),
            (post("/auth/register", **account | {"email": "no address"}), 422),
            (post("/auth/login", email="u1@example.com", password="zero\0character"), 422),
            (self.client.put("/api/v1/challenge/steps/day/1/notes", content='{"notes": "\\ud800"}', headers=self.headers), 422),
            (self.client.get(f"/api/v1/challenge/steps/day/abc?today={TODAY}", headers=self.headers), 404),
        ):
            with self.subTest(response.request.url.path, status=status):
                self.assertEqual(response.status_code, status, response.text)
                self.assertRegex(response.json()["detail"], r"^[A-Z].*\.$")
                self.assertNotIn("zero", response.text, "the answer repeats the password")

    def test_the_same_sign_up_twice_at_one_moment_makes_one_account(self):
        body = {"name": "Test", "email": "twice@example.com", "password": "test-pass-1"}
        with ThreadPoolExecutor(5) as pool:
            codes = pool.map(lambda _: self.client.post("/api/v1/auth/register", json=body).status_code, range(5))
        self.assertEqual(sorted(codes), [201, 409, 409, 409, 409])

    def test_a_server_problem_is_answered_in_words(self):
        origin = {"Origin": settings.FRONTEND_URL}
        with patch("app.api.challenge.progress.load_ticks", side_effect=RuntimeError("secret detail")):
            with self.assertLogs("uvicorn.error"):
                response = self.client.get("/api/v1/challenge/tracks/dsa", headers=self.headers | origin)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.headers["access-control-allow-origin"], settings.FRONTEND_URL)
        self.assertNotIn("secret", response.text)

    # The learner's own topics and extra days

    def add_topic(self, title="Bloom filters", kind="day", number=1, expect=201, **more):
        return self.call("POST", "/topics", expect, title=title, kind=kind, number=number, **more)

    def test_own_topics_are_tracked_like_the_others(self):
        topic = self.add_topic("  Bloom   filters ", url="example.com/bloom", track="dsa", minutes=45)
        self.assertEqual((topic["title"], topic["url"]), ("Bloom filters", "https://example.com/bloom"))
        self.assertEqual(self.step()["own"], [topic])
        done = self.call("PUT", f"/topics/{topic['id']}/done", done=True, today=str(TODAY))
        self.assertTrue(done["done"])
        progress = self.step()["progress"]
        self.assertEqual((progress["ticked_today"], progress["streak"]), (1, 1))
        self.assertEqual((progress["own_done"], progress["own_total"]), (1, 1))
        # Ticking again on another day keeps the first date
        self.call("PUT", f"/topics/{topic['id']}/done", done=True, today=str(TODAY - timedelta(days=1)))
        self.assertEqual(self.step()["progress"]["ticked_today"], 1)
        self.call("DELETE", f"/topics/{topic['id']}")
        self.assertEqual(self.step()["own"], [])

    def test_own_topics_never_block_the_path_and_can_be_moved(self):
        topic = self.add_topic(number=1)
        self.assertEqual(self.finish("day", 1)["status"], "done")
        for day in range(2, 6):
            self.finish("day", day)
        self.assertIn({"track": "own", "day": 1, "title": "Bloom filters"}, self.step("practice", 1)["progress"]["left_over"])
        moved = {"title": "Bloom filters", "kind": "day", "number": 50, "minutes": 30}
        self.call("PUT", f"/topics/{topic['id']}", **moved)
        self.assertEqual((self.step()["own"], len(self.step("day", 50)["own"])), ([], 1))
        # A topic on a later day can be ticked already
        self.call("PUT", f"/topics/{topic['id']}/done", done=True, today=str(TODAY))

    def test_extra_days(self):
        before = self.step()["progress"]["finish_on"]
        self.assertEqual(self.call("GET", "/extra"), [])
        first, second = (self.call("POST", "/extra", 201, title=t)["number"] for t in ("Kafka", "Rust"))
        self.assertEqual((first, second), (1, 2))
        self.assertEqual(self.step()["progress"]["finish_on"], str(date.fromisoformat(before) + timedelta(days=2)))
        topic = self.add_topic("Partitions", "extra", first)
        self.call("PUT", f"/topics/{topic['id']}/done", done=True, today=str(TODAY))
        self.assertEqual(self.step()["progress"]["finish_on"], str(date.fromisoformat(before) + timedelta(days=1)))
        self.call("PUT", f"/extra/{first}/notes", notes="read again")
        self.assertEqual(self.call("PUT", f"/extra/{first}", title="Kafka basics")["title"], "Kafka basics")
        day = self.call("GET", "/extra")[0]
        self.assertEqual((day["title"], day["notes"], len(day["topics"])), ("Kafka basics", "read again", 1))
        self.call("DELETE", f"/extra/{first}")
        self.assertEqual([d["number"] for d in self.call("GET", "/extra")], [second])
        self.call("PUT", f"/topics/{topic['id']}/done", 404, done=True, today=str(TODAY))

    def test_extra_days_added_at_one_moment_get_different_numbers(self):
        with ThreadPoolExecutor(3) as pool:
            days = list(pool.map(lambda t: self.call("POST", "/extra", 201, title=t), "abc"))
        self.assertEqual(sorted(d["number"] for d in days), [1, 2, 3])

    def test_wrong_own_topics_are_refused(self):
        for wrong in (
            {"title": "  "}, {"title": "x" * 201}, {"minutes": 0}, {"minutes": 999}, {"track": "cooking"},
            {"url": "javascript://example.com/%0aalert(1)"}, {"url": "data:text/html,hi"}, {"kind": "week"},
        ):
            with self.subTest(wrong):
                self.add_topic(expect=422, **wrong)
        self.add_topic(number=101, expect=404)
        self.add_topic(kind="extra", number=1, expect=404)
        with patch("app.services.own_topics.MAX_TOPICS", 1):
            self.add_topic()
            self.add_topic(expect=409)
        topic = self.step()["own"][0]
        stranger = self.new_user()
        self.call("DELETE", f"/topics/{topic['id']}", 404, headers=stranger)
        self.call("PUT", f"/topics/{topic['id']}/done", 404, headers=stranger, done=True, today=str(TODAY))
        self.call("DELETE", f"/topics/{2**40}", 404)
        self.assertEqual(self.step(headers=stranger)["own"], [])

    def test_streaks(self):
        d = lambda n: TODAY - timedelta(days=n)  # noqa: E731
        self.assertEqual(streaks(set(), TODAY), (0, 0))
        self.assertEqual(streaks({d(0), d(1), d(2)}, TODAY), (3, 3))
        self.assertEqual(streaks({d(1), d(2)}, TODAY), (2, 2))  # today is not over yet
        self.assertEqual(streaks({d(2), d(3), d(4)}, TODAY), (0, 3))


if __name__ == "__main__":
    unittest.main()
