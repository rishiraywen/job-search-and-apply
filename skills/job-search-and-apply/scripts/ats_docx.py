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


def check(path, resume):
    with zipfile.ZipFile(path) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    text = "\n".join("".join(t.text or "" for t in p.iter(f"{{{W}}}t")) for p in root.iter(f"{{{W}}}p")).strip()
    tags = {e.tag.split("}")[-1] for e in root.iter()}
    problems = sorted({label for tag, label in BAD_LAYOUT.items() if tag in tags})
    if any(int(c.get(f"{{{W}}}num", "1")) > 1 for c in root.iter(f"{{{W}}}cols")):
        problems.append("more than one column")
    if re.search(r"\[[^\]]*\]|\bTODO\b|\bX{3,}\b", text):
        problems.append("unfilled placeholder")
    if not text:
        problems.append("no readable text")
    if resume:
        if not re.search(r"[^\s@]+@[^\s@]+\.\w+", text):
            problems.append("no email address")
        for heading in ("skills", "education"):
            if not re.search(rf"^{heading}\b", text, re.I | re.M):
                problems.append(f"no {heading} heading")
    return text, problems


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
    c.add_argument("--resume", action="store_true", help="also look for resume sections")
    a = p.parse_args(argv)
    if a.command == "build":
        build(a.source, a.target)
        print(f"BUILT {a.target}")
        return 0
    text, problems = check(a.path, a.resume)
    print(text)
    print("\nWORDS:", len(text.split()))
    print("PROBLEMS: " + "; ".join(problems) if problems else "LAYOUT OK. Now compare every fact with the original resume.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
