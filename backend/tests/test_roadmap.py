"""The roadmap diagrams must match the lessons, in the portal and in docs/ROADMAP.md."""

import copy
import json
import unittest

from app.services.challenge_content import CONTENT_DIR, ContentError, get_tracks, read_roadmap, read_videos
from tools.make_roadmap import IMAGES, OUT, build, pictures


class RoadmapTest(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((CONTENT_DIR / "roadmap.json").read_text(encoding="utf-8"))
        self.phases = copy.deepcopy(get_tracks()["dsa"].phases)

    def refuse(self, text):
        with self.assertRaisesRegex(ContentError, text):
            read_roadmap("dsa", self.phases, self.source)

    def test_every_day_is_on_the_roadmap_once(self):
        for track in get_tracks().values():
            seen = []
            for phase in track.phases:
                items = [n for row in phase.roadmap["rows"] for n in row]
                items += [phase.roadmap["checkpoint"]] if phase.roadmap["checkpoint"] else []
                seen += [d for n in items for d in range(n["start"], n["end"] + 1)]
            self.assertEqual(sorted(seen), list(range(1, 101)), track.slug)

    def test_missing_day_is_refused(self):
        self.source["dsa"][0]["rows"][1][1]["days"] = "3"
        self.refuse("every day from 1 to 12")

    def test_arrow_from_nowhere_is_refused(self):
        self.source["dsa"][0]["rows"][1][0]["from"] = [3]
        self.refuse("arrow from an empty place")

    def test_two_boxes_in_one_place_are_refused(self):
        self.source["dsa"][0]["rows"][1][1]["col"] = 1
        self.refuse("different columns")

    def test_missing_phase_is_refused(self):
        self.source["dsa"].pop()
        self.refuse("has 6 phases")

    def test_every_track_has_three_video_courses(self):
        urls = [v["url"] for track in get_tracks().values() for v in track.videos]
        self.assertEqual(len(urls), 9)
        self.assertEqual(len(set(urls)), 9, "a course is listed twice")

    def test_bad_video_lists_are_refused(self):
        good = get_tracks()["dsa"].videos
        other_site = [*good[:2], good[2] | {"url": "https://example.com/watch?v=1"}]
        for videos, message in (
            (good[:2], "needs 3 courses"), (other_site, "YouTube"), ([*good[:2], good[2] | {"why": ""}], "no 'why'"),
            ([*good[:2], good[2] | {"made": "new"}], "year it was made"),
        ):
            with self.subTest(message), self.assertRaisesRegex(ContentError, message):
                read_videos("dsa", {"dsa": videos})

    def test_the_document_is_up_to_date(self):
        self.assertEqual(OUT.read_text(encoding="utf-8"), build(), "run tools/make_roadmap.py again")
        for name, svg in pictures().items():
            self.assertEqual((IMAGES / name).read_text(encoding="utf-8"), svg, "run tools/make_roadmap.py again")


if __name__ == "__main__":
    unittest.main()
