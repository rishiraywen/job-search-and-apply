#!/usr/bin/env python3
"""Build and check simple one-column Word files that screening software can read. Standard library only."""
import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
PREFIXES = (("### ", "Heading2"), ("## ", "Heading1"), ("# ", "Title"), ("- ", "ListBullet"), ("* ", "ListBullet"))
BAD_LAYOUT = {"tbl": "table", "drawing": "image or text box", "pict": "image or text box",
              "txbxContent": "text box", "headerReference": "page header", "footerReference": "page footer"}

HEADINGS = {"summary", "professional summary", "skills", "technical skills", "work experience", "experience",
            "professional experience", "projects", "education", "certifications"}
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
YEAR = r"(?:19|20)\d{2}"
BAD_DATES = re.compile(
    rf"\b(?:January|February|March|April|June|July|August|Sept(?:ember)?|October|November|December)\.? {YEAR}\b"
    rf"|\b{MONTH}\. ?{YEAR}\b|\b{MONTH}[a-z]* ?'\d{{2}}\b|\b\d{{1,2}}[/.-]{YEAR}\b"
    rf"|\b{MONTH} {YEAR}(?: ?(?:-|—|to) ?|–| –(?! )|(?<! )– )(?:{MONTH} {YEAR}|Present|Current|Now)\b"
    rf"|\b{MONTH} {YEAR} – (?:Current|Now|Today|present)\b")
SYMBOLS = re.compile("[\u2190-\u21ff\u2300-\u23ff\u2500-\u27bf\u2b00-\u2bff\ue000-\uf8ff\U0001f000-\U0001faff]")


def style(name, label, size, before, after, extra="", bold=False, ppr=""):
    return (f'<w:style w:type="paragraph" w:styleId="{name}"><w:name w:val="{label}"/>'
            f'<w:basedOn w:val="Normal"/><w:pPr>{extra}<w:spacing w:before="{before}" w:after="{after}"/>{ppr}</w:pPr>'
            f'<w:rPr>{"<w:b/>" if bold else ""}<w:sz w:val="{size}"/></w:rPr></w:style>')


STYLES = (f'{HEAD}<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr>'
          '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>'
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
          '<w:pPr><w:spacing w:after="80"/></w:pPr></w:style>'
          + style("Title", "Title", 32, 0, 40, bold=True)
          + style("Heading1", "heading 1", 25, 180, 60, "<w:keepNext/>", True, '<w:outlineLvl w:val="0"/>')
          + style("Heading2", "heading 2", 22, 100, 20, "<w:keepNext/>", True, '<w:outlineLvl w:val="1"/>')
          + style("ListBullet", "List Bullet", 22, 0, 30, '<w:numPr><w:numId w:val="1"/></w:numPr>')
          + '</w:styles>')
NUMBERING = (f'{HEAD}<w:numbering xmlns:w="{W}"><w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/>'
             '<w:numFmt w:val="bullet"/><w:lvlText w:val="&#8226;"/><w:lvlJc w:val="left"/>'
             '<w:pPr><w:ind w:left="360" w:hanging="260"/></w:pPr></w:lvl></w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')
OFFICE = "application/vnd.openxmlformats-officedocument.wordprocessingml"
TYPES = (f'{HEAD}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         f'<Override PartName="/word/document.xml" ContentType="{OFFICE}.document.main+xml"/>'
         f'<Override PartName="/word/styles.xml" ContentType="{OFFICE}.styles+xml"/>'
         f'<Override PartName="/word/numbering.xml" ContentType="{OFFICE}.numbering+xml"/></Types>')


def rels(*pairs):
    body = "".join(f'<Relationship Id="rId{i}" Type="{R}/{kind}" Target="{target}"/>'
                   for i, (kind, target) in enumerate(pairs, 1))
    return f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>'


def paragraph(line):
    name = None
    for prefix, candidate in PREFIXES:
        if line.startswith(prefix):
            name, line = candidate, line[len(prefix):].strip()
            break
    line = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", line)
    ppr = f'<w:pPr><w:pStyle w:val="{name}"/></w:pPr>' if name else ""
    runs = ""
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", line)):
        if part:
            runs += f'<w:r>{"<w:rPr><w:b/></w:rPr>" if i % 2 else ""}<w:t xml:space="preserve">{escape(part)}</w:t></w:r>'
    return f"<w:p>{ppr}{runs}</w:p>"


def build(source, target):
    lines = [line.strip() for line in Path(source).read_text(encoding="utf-8-sig").splitlines()]
    body = "".join(paragraph(line) for line in lines if line)
    document = (f'{HEAD}<w:document xmlns:w="{W}"><w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1000" w:header="500" w:footer="500" w:gutter="0"/>'
                '</w:sectPr></w:body></w:document>')
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", rels(("officeDocument", "word/document.xml")))
        z.writestr("word/_rels/document.xml.rels", rels(("styles", "styles.xml"), ("numbering", "numbering.xml")))
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/numbering.xml", NUMBERING)


def words(root):
    """Text of each paragraph with its style, in reading order."""
    for p in root.iter(f"{{{W}}}p"):
        found = p.find(f"{{{W}}}pPr/{{{W}}}pStyle")
        text = "".join((e.text or "") if e.tag == f"{{{W}}}t" else " " for e in p.iter()
                       if e.tag in (f"{{{W}}}t", f"{{{W}}}tab", f"{{{W}}}br"))
        yield ("" if found is None else found.get(f"{{{W}}}val")), text


def has(text, term):
    return len(re.findall(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.I))


def hidden(root):
    for run in root.iter(f"{{{W}}}rPr"):
        vanish, color, size = (run.find(f"{{{W}}}{t}") for t in ("vanish", "color", "sz"))
        if vanish is not None and vanish.get(f"{{{W}}}val") not in ("0", "false"):
            return True
        if color is not None and color.get(f"{{{W}}}val", "").upper() == "FFFFFF":
            return True
        if size is not None and int(float(size.get(f"{{{W}}}val", "22"))) < 12:
            return True
    return False


def check(path, resume, title=None):
    with zipfile.ZipFile(path) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    paragraphs = list(words(root))
    text = "\n".join(line for _, line in paragraphs).strip()
    tags = {e.tag.split("}")[-1] for e in root.iter()}
    problems = sorted({label for tag, label in BAD_LAYOUT.items() if tag in tags})
    if any(int(c.get(f"{{{W}}}num", "1")) > 1 for c in root.iter(f"{{{W}}}cols")):
        problems.append("more than one column")
    if re.search(r"\[[^\]]*\]|\bTODO\b|\bX{3,}\b", text):
        problems.append("unfilled placeholder")
    if not text:
        problems.append("no readable text")
    if hidden(root):
        problems.append("hidden, white or tiny text")
    if SYMBOLS.search(text):
        problems.append("icons or symbols: " + " ".join(sorted(set(SYMBOLS.findall(text)))))
    notes = []
    if resume:
        if not re.search(r"[^\s@]+@[^\s@]+\.\w+", text):
            problems.append("no email address")
        for heading in ("skills", "education"):
            if not re.search(rf"^{heading}\b", text, re.I | re.M):
                problems.append(f"no {heading} heading")
        problems += [f"non-standard heading: {line}" for name, line in paragraphs
                     if name == "Heading1" and line.strip().lower() not in HEADINGS]
        problems += [f"date format: {d}" for d in BAD_DATES.findall(text)]
        rest = re.sub(rf"\b{MONTH} {YEAR}\b", "", BAD_DATES.sub("", text))
        notes += [f"year without a month: {y}" for y in sorted(set(re.findall(rf"\b{YEAR}\b", rest)))]
        if not re.search(r"\+?\d[\d ()-]{7,}\d", text):
            notes.append("no phone number found")
        if "linkedin.com/" not in text.lower():
            notes.append("no LinkedIn link found")
    if title:
        top = []
        for _, line in paragraphs:
            if line.strip().lower() in HEADINGS and "summary" not in line.lower():
                break
            top.append(line)
        if not has("\n".join(top), title):
            problems.insert(0, f"exact job title not in the header or summary: {title}")
    return text, problems, notes


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("build")
    c.add_argument("source")
    c.add_argument("target")
    c = sub.add_parser("check")
    c.add_argument("path")
    c.add_argument("--resume", action="store_true", help="also apply the resume rules")
    c.add_argument("--title", help="exact job title from the posting")
    c.add_argument("--keywords", help="text file with one keyword per line")
    a = p.parse_args(argv)
    if a.command == "build":
        build(a.source, a.target)
        print(f"BUILT {a.target}")
        return 0
    text, problems, notes = check(a.path, a.resume, a.title)
    print(text)
    print("\nWORDS:", len(text.split()))
    if a.keywords:
        terms = dict.fromkeys(t.strip() for t in Path(a.keywords).read_text(encoding="utf-8-sig").splitlines() if t.strip())
        counts = {t: has(text, t) for t in terms}
        for term, count in counts.items():
            print(f"KEYWORD {'found' if count else 'NOT EXACT'}: {term}" + (f" x{count}" if count else ""))
        print(f"EXACT KEYWORDS: {sum(map(bool, counts.values()))} of {len(counts)}")
    if notes:
        print("CHECK: " + "; ".join(notes))
    print("PROBLEMS: " + "; ".join(problems) if problems else "LAYOUT OK. Now compare every fact with the original resume.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
