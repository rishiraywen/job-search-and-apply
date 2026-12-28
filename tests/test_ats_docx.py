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
### B.Sc., Example College, 2025
**Project:** tested a café app
"""


class AtsDocxTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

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
