#!/usr/bin/env python3
"""Render an approved Research Spotlight as the final Word document.

The final document follows the layout the curators use (SpotlightSummaries-<Surname><Year>):

    Corresponding authors   (Heading 1)  one line per author: name, email, ORCID
    Citation                (bold label) "Initial. Surname et al., Journal Vol, page (Year). DOI: ..."
    Web link                (bold label) the DOI URL
    Short summary           (Heading 1)  one paragraph
    Long summary            (Heading 1)  three or four paragraphs

Input is a markdown file with one "## " section per block above, in that order. Markdown
links [text](url) and bare http(s) URLs become real hyperlinks; *text* becomes italic.

Usage:
    python3 build_spotlight_doc.py final.md SpotlightSummaries-Iengar2026.docx

Standard library only (no python-docx).
"""
import re
import sys
import zipfile
from xml.sax.saxutils import escape

SECTIONS = ["Corresponding authors", "Citation", "Web link", "Short summary", "Long summary"]
HEADINGS = {"Corresponding authors", "Short summary", "Long summary"}  # the rest are bold labels

TOKEN = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)|(https?://[^\s)]+)|\*([^*]+)\*")


def parse(md):
    sections, current = {}, None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            current = m.group(1)
            if current not in SECTIONS:
                sys.exit(f"Unknown section '{current}'. Expected: {', '.join(SECTIONS)}")
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    missing = [s for s in SECTIONS if s not in sections]
    if missing:
        sys.exit(f"Missing section(s): {', '.join(missing)}")
    out = {}
    for name, lines in sections.items():
        paras, buf = [], []
        for line in lines + [""]:
            text = re.sub(r"^\s*[-*]\s+", "", line).strip()
            if name == "Corresponding authors" and text:
                paras.append(text)  # one author per line
            elif text:
                buf.append(text)
            elif buf:
                paras.append(" ".join(buf))
                buf = []
        out[name] = paras
    return out


class Doc:
    def __init__(self):
        self.body, self.rels = [], []

    def _run(self, text, bold=False, italic=False, link=False):
        props = ""
        if link:
            props += '<w:rStyle w:val="Hyperlink"/>'
        if bold:
            props += "<w:b/>"
        if italic:
            props += "<w:i/>"
        props = f"<w:rPr>{props}</w:rPr>" if props else ""
        return f'<w:r>{props}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

    def _inline(self, text, bold=False):
        xml, pos = [], 0
        for m in TOKEN.finditer(text):
            if m.start() > pos:
                xml.append(self._run(text[pos:m.start()], bold))
            if m.group(4) is not None:
                xml.append(self._run(m.group(4), bold, italic=True))
            else:
                label, url = (m.group(1), m.group(2)) if m.group(2) else (m.group(3), m.group(3))
                rid = f"rId{len(self.rels) + 10}"
                self.rels.append((rid, url))
                xml.append(f'<w:hyperlink r:id="{rid}">{self._run(label, bold, link=True)}</w:hyperlink>')
            pos = m.end()
        if pos < len(text):
            xml.append(self._run(text[pos:], bold))
        return "".join(xml)

    def para(self, text, style=None, bold=False):
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        self.body.append(f"<w:p>{ppr}{self._inline(text, bold)}</w:p>")

    def save(self, path):
        ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
              'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
        document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {ns}><w:body>'
                    + "".join(self.body)
                    + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" '
                      'w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
                      "</w:body></w:document>")
        rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                + "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                          f'relationships/hyperlink" Target="{escape(url, {chr(34): "&quot;"})}" TargetMode="External"/>'
                          for rid, url in self.rels)
                + "</Relationships>")
        styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                  '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" '
                  'w:eastAsia="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-US"/></w:rPr>'
                  '</w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/>'
                  '</w:pPr></w:pPrDefault></w:docDefaults>'
                  '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
                  '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:keepLines/>'
                  '<w:spacing w:before="400" w:after="120"/><w:outlineLvl w:val="0"/></w:pPr>'
                  '<w:rPr><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr></w:style>'
                  '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/>'
                  '<w:rPr><w:color w:val="1155CC"/><w:u w:val="single"/></w:rPr></w:style></w:styles>')
        types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                 "</Types>")
        root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                     'relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", types)
            z.writestr("_rels/.rels", root_rels)
            z.writestr("word/document.xml", document)
            z.writestr("word/_rels/document.xml.rels", rels)
            z.writestr("word/styles.xml", styles)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sec = parse(open(sys.argv[1], encoding="utf-8").read())
    doc = Doc()
    doc.para("Corresponding authors", style="Heading1")
    for line in sec["Corresponding authors"]:
        doc.para(line)
    for label in ("Citation", "Web link"):
        doc.para(label, bold=True)
        for p in sec[label]:
            doc.para(p)
    for heading in ("Short summary", "Long summary"):
        doc.para(heading, style="Heading1")
        for p in sec[heading]:
            doc.para(p)
    doc.save(sys.argv[2])
    words = lambda name: len(re.sub(r"\]\([^)]*\)", "]", " ".join(sec[name])).split())
    print(f"wrote {sys.argv[2]}: short {words('Short summary')} words, "
          f"long {words('Long summary')} words in {len(sec['Long summary'])} paragraphs")


if __name__ == "__main__":
    main()
