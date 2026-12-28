import contextlib
import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills/job-search-and-apply/scripts/ats_docx.py"
spec = importlib.util.spec_from_file_location("ats_docx", SCRIPT)
ats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ats)

RESUME = """# Asha Testperson
asha@example.com | Pune, India

## Skills
- Manual testing, C++ & <b>APIs</b>

## Education
### B.Sc., Example College, Jun 2022 – May 2025
**Project:** tested a café app
"""


class AtsDocxTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def test_good_resume_with_title_and_keywords(self):
        words = self.dir / "k.txt"
        words.write_text("manual testing\nAPI\nC++\nSelenium\n", encoding="utf-8")
        text = RESUME.replace("asha@", "QA Trainee\nlinkedin.com/in/fake | +91 00000 00000 | asha@")
        code, out = self.make(text, "--resume", "--title", "QA Trainee", "--keywords", str(words))
        self.assertEqual(code, 0, out)
        self.assertNotIn("CHECK:", out)
        self.assertIn("EXACT KEYWORDS: 2 of 4", out)  # "APIs" is a variant of "API"

    def test_title_must_be_exact_and_near_the_top(self):
        code, out = self.make(RESUME.replace("- Manual", "- QA Trainee, Manual"), "--resume", "--title", "QA Trainee")
        self.assertIn("exact job title", out)

    def test_bad_dates_headings_and_symbols(self):
        for date in ("January 2020", "Jan 2020 - Mar 2023", "01/2020", "Jan 2020 – Current", "Sept 2020", "Jan '20"):
            self.assertIn("date format", self.make(RESUME + date, "--resume")[1], date)
        for date in ("Jan 2020 – Mar 2023", "May 2020 – Present", "Jun 2026"):
            self.assertNotIn("date format", self.make(RESUME + date, "--resume")[1], date)
        out = self.make(RESUME + "## My Journey\n\u260e 2024", "--resume")[1]
        for text in ("non-standard heading: My Journey", "icons or symbols", "year without a month: 2024"):
            self.assertIn(text, out)

    def test_hidden_text(self):
        self.make(RESUME)
        with zipfile.ZipFile(self.dir / "out.docx") as z:
            xml = z.read("word/document.xml").decode()
        for mark in ("<w:vanish/>", '<w:color w:val="FFFFFF"/>', '<w:sz w:val="2"/>'):
            with zipfile.ZipFile(self.dir / "bad.docx", "w") as z:
                z.writestr("word/document.xml", xml.replace("<w:rPr>", "<w:rPr>" + mark))
            self.assertTrue(any("hidden" in p for p in ats.check(self.dir / "bad.docx", False)[1]), mark)

    def make(self, text, *flags):
        source, target = self.dir / "in.md", self.dir / "out.docx"
        source.write_text(text, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ats.main(["build", str(source), str(target)])
            code = ats.main(["check", str(target), *flags])
        return code, out.getvalue()

    def test_text_survives_in_order(self):
        code, out = self.make(RESUME, "--resume")
        self.assertEqual(code, 0, out)
        wanted = ["Asha Testperson", "asha@example.com | Pune, India", "Skills",
                  "Manual testing, C++ & <b>APIs</b>", "Education", "Project: tested a café app"]
        places = [out.index(w) for w in wanted]
        self.assertEqual(places, sorted(places))
        self.assertNotIn("**", out)

    def test_missing_parts_and_placeholders(self):
        code, out = self.make("# Name\n## Skills\n[Company]", "--resume")
        self.assertEqual(code, 1)
        for text in ("no email", "no education", "placeholder"):
            self.assertIn(text, out)

    def test_table_is_reported(self):
        self.make(RESUME)
        with zipfile.ZipFile(self.dir / "out.docx") as z:
            xml = z.read("word/document.xml").decode()
        with zipfile.ZipFile(self.dir / "bad.docx", "w") as z:
            z.writestr("word/document.xml", xml.replace("<w:body>", "<w:body><w:tbl/>"))
        self.assertIn("table", ats.check(self.dir / "bad.docx", False)[1])


if __name__ == "__main__":
    unittest.main()
