"""Run from the repository root: python -m unittest discover tests"""
import contextlib
import csv
import importlib.util
import io
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills/job-search-and-apply/scripts/tracker.py"
spec = importlib.util.spec_from_file_location("tracker", SCRIPT)
tracker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tracker)


class TrackerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = temp.name

    def run_cmd(self, *args, ok=True):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tracker.main(["--dir", self.dir, *map(str, args)])
        self.assertEqual(code, 0 if ok else 1, out.getvalue())
        return out.getvalue()

    def add(self, n=1, **over):
        job = {"company": f"Fake Co {n}", "role": "QA Engineer", "location": "Pune, India",
               "link": f"https://jobs.example.com/{n}", "live": "Live", "score": 80,
               "date-posted": date.today().isoformat(), **over}
        return self.run_cmd("add", *[x for k, v in job.items() for x in ("--" + k, v)])

    def auto(self, limit=5):
        self.run_cmd("start-run", "--mode", "auto", "--limit", limit, "--min-score", 70, "--roles",
                     "QA Engineer;Tester", "--locations", "India", "--sites", "example.com", "--confirmed")

    def rows(self):
        with open(Path(self.dir) / "tracker.csv", newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))

    def test_duplicates(self):
        self.add(1)
        self.assertIn("DUPLICATE", self.add(1, link="https://www.jobs.example.com/1/?utm_source=x"))
        self.assertIn("DUPLICATE", self.add(1, link="https://portal.example.org/9"))
        self.assertIn("NEW", self.add(1, link="https://jobs.example.com/view?gh_jid=5", location="Delhi, India"))
        self.assertIn("NEW", self.add(1, link="https://jobs.example.com/view?gh_jid=6", location="Goa, India"))

    def test_different_requisitions_are_not_duplicates(self):
        self.add(1, **{"job-id": "R1"})
        self.assertIn("NEW", self.add(1, link="https://jobs.example.com/2", **{"job-id": "R2"}))

    def test_flags(self):
        old = (date.today() - timedelta(days=31)).isoformat()
        self.assertIn("over 30 days", self.add(1, **{"date-posted": old}))
        for n, days, text in ((2, 181, "may be forgotten"), (3, -2, "in the future")):
            when = (date.today() - timedelta(days=days)).isoformat()
            self.assertIn(text, self.add(n, **{"date-posted": when}))
        out = self.run_cmd("add", "--company", "No Date Co", "--role", "QA", "--location", "Pune",
                           "--link", "https://jobs.example.com/x", "--live", "Live")
        self.assertIn("undated", out)

    def test_closed_and_unconfirmed_blocked(self):
        self.add(1, live="Closed")
        self.add(2, live="Unconfirmed")
        self.auto()
        self.assertIn("Closed", self.run_cmd("begin", 1, ok=False))
        self.assertIn("not Live", self.run_cmd("begin", 2, ok=False))

    def test_stale_check_blocked(self):
        self.add(1)
        t = tracker.Tracker(self.dir)
        t.rows[0]["date_checked"] = "2020-01-01"
        t.save()
        self.auto()
        self.assertIn("not checked today", self.run_cmd("begin", 1, ok=False))
        self.run_cmd("update", 1, "--live", "Live")
        self.assertIn("ALLOW", self.run_cmd("begin", 1))

    def test_review_needs_yes_each_time(self):
        self.add(1)
        self.run_cmd("start-run")
        self.assertIn("not approved", self.run_cmd("begin", 1, ok=False))
        self.assertIn("ALLOW", self.run_cmd("begin", 1, "--approved"))

    def test_auto_needs_all_rules_and_yes(self):
        self.assertIn("missing", self.run_cmd("start-run", "--mode", "auto", "--limit", 2, ok=False))
        self.assertIn("get a yes", self.run_cmd("start-run", "--mode", "auto", "--limit", 2, "--min-score", 70,
                                                "--roles", "QA", "--locations", "India", "--sites", "a.com", ok=False))

    def test_auto_rules(self):
        self.add(1, score=60)
        self.add(2, role="Accountant")
        self.add(3, location="Paris, France")
        self.add(4, link="https://notexample.com/4")
        self.add(5, location="Indianapolis")
        self.auto()
        for job, text in ((1, "score"), (2, "role"), (3, "location"), (4, "site"), (5, "location")):
            self.assertIn(text, self.run_cmd("begin", job, ok=False))

    def test_limit(self):
        for n in (1, 2, 3):
            self.add(n)
        self.auto(limit=2)
        for n in (1, 2):
            self.run_cmd("begin", n)
            out = self.run_cmd("result", n, "submitted", "--proof", "Thank you")
        self.assertIn("limit of 2 reached", out)
        self.assertIn("limit", self.run_cmd("begin", 3, ok=False))

    def test_submitted_needs_proof(self):
        self.add(1)
        self.auto()
        self.run_cmd("begin", 1)
        self.assertIn("proof", self.run_cmd("result", 1, "submitted", ok=False))
        self.assertIn("proof", self.run_cmd("update", 1, "--status", "Submitted", ok=False))
        self.assertEqual(self.rows()[0]["status"], "Unclear")

    def test_unclear_not_retried_and_two_stop_run(self):
        for n in (1, 2, 3):
            self.add(n)
        self.auto()
        self.run_cmd("begin", 1)
        self.run_cmd("result", 1, "unclear")
        self.assertIn("status is Unclear", self.run_cmd("begin", 1, ok=False))
        self.run_cmd("update", 1, "--status", "Prepared", ok=False)
        self.run_cmd("begin", 2)
        self.assertIn("STOP", self.run_cmd("result", 2, "failed"))
        self.assertIn("run stopped", self.run_cmd("begin", 3, ok=False))

    def test_needs_me_frees_slot_and_is_not_failure(self):
        for n in (1, 2, 3):
            self.add(n)
        self.auto(limit=1)
        for n in (1, 2):
            self.run_cmd("begin", n)
            self.assertNotIn("STOP", self.run_cmd("result", n, "needs-me", "--notes", "CAPTCHA"))
        self.assertIn("ALLOW", self.run_cmd("begin", 3))

    def test_crash_leaves_unclear_and_blocks_next(self):
        self.add(1)
        self.add(2)
        self.auto()
        self.run_cmd("begin", 1)
        self.assertEqual(self.rows()[0]["status"], "Unclear")
        self.assertIn("record the result", self.run_cmd("begin", 2, ok=False))

    def test_stop(self):
        self.add(1)
        self.auto()
        self.run_cmd("stop", "--reason", "candidate said stop")
        self.assertIn("candidate said stop", self.run_cmd("begin", 1, ok=False))

    def test_followup_due_after_seven_days(self):
        self.add(1)
        self.run_cmd("update", 1, "--status", "Submitted", "--proof", "Ref 1")
        self.assertIn("Nothing", self.run_cmd("followups"))
        self.assertEqual(self.rows()[0]["follow_up_date"], (date.today() + timedelta(days=7)).isoformat())
        t = tracker.Tracker(self.dir)
        t.rows[0]["follow_up_date"] = date.today().isoformat()
        t.save()
        self.assertIn("Fake Co 1", self.run_cmd("followups"))

    def test_older_tracker_without_cover_letter_still_opens(self):
        self.add(1)
        path = Path(self.dir) / "tracker.csv"
        path.write_text(path.read_text(encoding="utf-8-sig").replace("cover_letter,", "").replace(",,,,,\n", ",,,,\n"),
                        encoding="utf-8")
        self.run_cmd("update", 1, "--cover-letter", "letter.docx")
        self.assertEqual(self.rows()[0]["cover_letter"], "letter.docx")

    def test_refuses_git_folder_and_neutralises_formulas(self):
        self.add(1, company="=HYPERLINK(1)")
        self.assertTrue(self.rows()[0]["company"].startswith("'="))
        (Path(self.dir) / ".git").mkdir()
        self.assertIn("Git repository", self.run_cmd("list", ok=False))


if __name__ == "__main__":
    unittest.main()
