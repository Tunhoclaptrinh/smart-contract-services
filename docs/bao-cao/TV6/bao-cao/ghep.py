"""Generate the two Markdown, Word and PDF reports from the editable Markdown sources."""

from html import escape as esc
from pathlib import Path
import re
import struct
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from xuat_pdf import export_pdf


HERE = Path(__file__).resolve().parent
REPORTS = ("BaoCao_Microservices", "BaoCao_LTWNC")
INLINE = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)|`([^`]+)`|\*\*(.+?)\*\*|\*([^*]+)\*")
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}


def table_row(line):
    return [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip()[1:-1])]


def read_markdown(text):
    lines = iter(text.splitlines())
    for line in lines:
        if not line:
            continue
        if line.startswith("```"):
            code = []
            for row in lines:
                if row.startswith("```"):
                    break
                code.append(row)
            yield "code", code
        elif line.startswith("|"):
            head = table_row(line)
            next(lines)
            rows = []
            for row in lines:
                if not row.startswith("|"):
                    if row.strip():
                        raise ValueError(f"Missing blank line after table near {row!r}")
                    break
                cells = table_row(row)
                if len(cells) != len(head):
                    raise ValueError(f"Wrong number of columns in {row!r}")
                rows.append(cells)
            yield "table", (head, rows)
        elif match := re.fullmatch(r"!\[(.*)\]\(([^)]+)\)", line):
            yield "image", match.groups()
        elif match := re.match(r"^(#{1,3}) (.*)$", line):
            yield "heading", (len(match[1]), match[2])
        elif line.startswith("*Hình "):
            yield "caption", line
        else:
            yield "paragraph", line


def inline(text, plain, link, styled):
    end = 0
    result = []
    for m in INLINE.finditer(text):
        result.append(plain(text[end:m.start()]))
        if m[1] is not None:
            result.append(link(m[1], m[2]))
        else:
            style = next(i for i in (3, 4, 5) if m[i] is not None)
            result.append(styled(m[style], style))
        end = m.end()
    result.append(plain(text[end:]))
    return "".join(result)


def inline_html(text):
    def tag(value, style):
        name = {3: "code", 4: "strong", 5: "em"}[style]
        return f"<{name}>{esc(value)}</{name}>"

    def link(label, target):
        if not target.startswith(("https://", "http://", "#")):
            return esc(label)
        return f'<a href="{esc(target)}">{esc(label)}</a>'

    return inline(text, esc, link, tag)


CSS = """
@page { size: A4; margin: 17mm 16mm 16mm; @bottom-center { content: counter(page); font-size: 10pt } }
body { font-family: "Times New Roman", serif; color: #161b25; font-size: 11.5pt; line-height: 1.38; }
.cover { break-after: page; padding: 44mm 6mm 0; text-align: center; }
.cover h1 { font-size: 30pt; margin: 0 0 1.2em; line-height: 1.16; }
.cover p { margin: .7em 0; }
nav { break-after: page; } nav ol { padding-left: 24px; } nav li { margin: .6em 0; }
h2 { font-size: 20pt; margin: 1.05em 0 .46em; color: #183253; }
h3 { font-size: 14pt; margin: .85em 0 .4em; }
h2, h3 { break-after: avoid; }
p { margin: .4em 0 .68em; orphans: 2; widows: 2; overflow-wrap: anywhere; }
a { color: #244f7c; text-decoration: none; }
table { border-collapse: collapse; width: 100%; margin: .7em 0 1em; font-size: 9.5pt; }
thead { display: table-header-group; background: #eaf1f8; }
tr { break-inside: avoid; }
th, td { border: 1px solid #aebccc; padding: 5px 6px; vertical-align: top; overflow-wrap: anywhere; }
th { text-align: left; }
code, pre { font: .88em Consolas, monospace; overflow-wrap: anywhere; }
pre { background: #eff3f7; border-left: 3px solid #8398b1; padding: 8px; white-space: pre-wrap; break-inside: avoid; }
figure { margin: 12px 0 16px; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; max-height: 113mm; object-fit: contain; }
figcaption { font-size: 10pt; margin: .4em 1em; line-height: 1.25; }
"""


def to_html(blocks):
    headings = [title for tag, data in blocks if tag == "heading" for level, title in [data] if level == 2]
    parts = [f'<!doctype html><html lang="vi"><meta charset="utf-8"><style>{CSS}</style><body><section class="cover">']
    chapter = 0
    in_cover = True
    for i, (tag, value) in enumerate(blocks):
        if tag == "heading":
            level, title = value
            if level == 2:
                if in_cover:
                    toc = "".join(f'<li><a href="#ch{n}">{inline_html(t)}</a></li>' for n, t in enumerate(headings, 1))
                    parts.append(f"</section><nav><h2>Mục lục</h2><ol>{toc}</ol></nav>")
                    in_cover = False
                chapter += 1
                parts.append(f'<h2 id="ch{chapter}">{chapter}. {inline_html(title)}</h2>')
            else:
                parts.append(f"<h{level}>{inline_html(title)}</h{level}>")
        elif tag == "table":
            head, rows = value
            header = "".join(f"<th>{inline_html(cell)}</th>" for cell in head)
            body = "".join("<tr>" + "".join(f"<td>{inline_html(cell)}</td>" for cell in row) + "</tr>" for row in rows)
            parts.append(f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>")
        elif tag == "code":
            parts.append("<pre>" + esc("\n".join(value)) + "</pre>")
        elif tag == "image":
            alt, img = value
            image = (HERE / img).resolve().as_uri()
            caption = inline_html(blocks[i + 1][1]) if i + 1 < len(blocks) and blocks[i + 1][0] == "caption" else ""
            parts.append(f'<figure><img src="{image}" alt="{esc(alt)}"><figcaption>{caption}</figcaption></figure>')
        elif tag != "caption":
            parts.append(f"<p>{inline_html(value)}</p>")
    return "\n".join(parts) + "</body></html>"


def run(text, properties=""):
    return f'<w:r><w:rPr>{properties}</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>' if text else ""


def paragraph(content, style="", props=""):
    style = f'<w:pStyle w:val="{style}"/>' if style else ""
    return f"<w:p><w:pPr>{style}{props}</w:pPr>{content}</w:p>"


def png_size(path):
    with path.open("rb") as image:
        header = image.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Expected PNG image at {path}")
    return struct.unpack(">II", header[16:24])


def to_docx(blocks, out):
    with ZipFile(HERE / "mau.docx") as template:
        files = {name: template.read(name) for name in template.namelist()}
    rels = ET.fromstring(files["word/_rels/document.xml.rels"])
    for link in list(rels):
        if link.get("Type", "").endswith("/hyperlink"):
            rels.remove(link)
    package_ns = rels.tag.partition("}")[0] + "}"
    next_id = 100
    body = []

    def add_relation(kind, target, external=False):
        nonlocal next_id
        next_id += 1
        rid = f"rId{next_id}"
        attributes = {"Id": rid, "Type": NS["r"] + "/" + kind, "Target": target}
        if external:
            attributes["TargetMode"] = "External"
        ET.SubElement(rels, package_ns + "Relationship", attributes)
        return rid

    def word(text):
        def link(label, target):
            relation = add_relation("hyperlink", target, external=True)
            return f'<w:hyperlink r:id="{relation}">{run(label, "<w:color w:val=\'244F7C\'/><w:u w:val=\'single\'/>")}</w:hyperlink>'

        def styled(value, style):
            props = {3: '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/>',
                     4: "<w:b/>", 5: "<w:i/>"}[style]
            return run(value, props)

        return inline(text, run, link, styled)

    def image(alt, reference):
        path = (HERE / reference).resolve()
        width, height = png_size(path)
        scale = min(6_040_000 / width, 4_060_000 / height)
        width, height = round(width * scale), round(height * scale)
        filename = f"tv6-{next_id}.png"
        relation = add_relation("image", "media/" + filename)
        files["word/media/" + filename] = path.read_bytes()
        return paragraph(f'''<w:r><w:drawing><wp:inline>
          <wp:extent cx="{width}" cy="{height}"/><wp:docPr id="{next_id}" name="{filename}" descr="{esc(alt)}"/>
          <a:graphic><a:graphicData uri="{NS['pic']}"><pic:pic>
          <pic:nvPicPr><pic:cNvPr id="0" name="{filename}"/><pic:cNvPicPr/></pic:nvPicPr>
          <pic:blipFill><a:blip r:embed="{relation}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
          <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width}" cy="{height}"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
          </pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>''',
          props='<w:keepNext/><w:jc w:val="center"/>')

    def table(head, rows):
        width = 9600
        if len(head) == 5 and head[0] in {"Mã", "Lượt"}:
            weights = (0.11, 0.25, 0.22, 0.21, 0.21)
        elif len(head) == 2:
            weights = (0.32, 0.68)
        else:
            weights = (1 / len(head),) * len(head)
        sizes = [round(width * n) for n in weights]
        result = [f'<w:tbl><w:tblPr><w:tblStyle w:val="Table"/><w:tblW w:w="{width}" w:type="dxa"/>'
                  '<w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>'
                  + "".join(f'<w:gridCol w:w="{size}"/>' for size in sizes) + "</w:tblGrid>"]
        for i, row in enumerate([head, *rows]):
            result.append("<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if i == 0 else "") + "</w:trPr>")
            for cell, size in zip(row, sizes, strict=True):
                color = '<w:shd w:fill="EAF1F8"/>' if i == 0 else ""
                value = word("**" + cell + "**") if i == 0 else word(cell)
                result.append(f'<w:tc><w:tcPr><w:tcW w:w="{size}" w:type="dxa"/>{color}</w:tcPr>'
                              + paragraph(value, "Compact", '<w:spacing w:after="65"/><w:rPr><w:sz w:val="19"/></w:rPr>') + "</w:tc>")
            result.append("</w:tr>")
        return "".join(result) + "</w:tbl>"

    headings = [title for tag, value in blocks if tag == "heading" for level, title in [value] if level == 2]
    chapter = 0
    for tag, value in blocks:
        if tag == "heading":
            level, title = value
            if level == 1:
                body.append(paragraph(word(title), "Title", '<w:spacing w:before="2450" w:after="320"/><w:jc w:val="center"/>'))
            elif level == 2:
                if chapter == 0:
                    body.append(paragraph(run("Mục lục", "<w:b/>"), "Heading1", "<w:pageBreakBefore/>"))
                    body.extend(paragraph(word(f"{i}. {heading}")) for i, heading in enumerate(headings, 1))
                chapter += 1
                props = "<w:pageBreakBefore/>" if chapter == 1 else ""
                body.append(paragraph(word(f"{chapter}. {title}"), "Heading1", props))
            else:
                body.append(paragraph(word(title), "Heading2"))
        elif tag == "table":
            body.append(table(*value))
        elif tag == "image":
            body.append(image(*value))
        elif tag == "code":
            body.extend(paragraph(run(line or " ", '<w:sz w:val="18"/>'), "SourceCode", '<w:spacing w:after="0"/>') for line in value)
        elif tag == "caption":
            body.append(paragraph(word(value), "ImageCaption"))
        else:
            center = '<w:jc w:val="center"/>' if chapter == 0 else ""
            body.append(paragraph(word(value), props=center))

    sect = re.search(r"<w:sectPr[\s\S]+?</w:sectPr>", files["word/document.xml"].decode()).group()
    namespaces = " ".join(f'xmlns:{prefix}="{url}"' for prefix, url in NS.items())
    files["word/document.xml"] = (f'<?xml version="1.0" encoding="UTF-8"?>'
                                  f"<w:document {namespaces}><w:body>{''.join(body)}{sect}</w:body></w:document>").encode()
    files["word/_rels/document.xml.rels"] = ET.tostring(rels, encoding="utf-8", xml_declaration=True)
    types = ET.fromstring(files["[Content_Types].xml"])
    content_ns = types.tag.partition("}")[0] + "}"
    ET.SubElement(types, content_ns + "Default", {"Extension": "png", "ContentType": "image/png"})
    files["[Content_Types].xml"] = ET.tostring(types, encoding="utf-8", xml_declaration=True)
    title = blocks[0][1][1]
    files["docProps/core.xml"] = (f'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
                                 f' xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{esc(title)}</dc:title>'
                                 '<dc:creator>Trần Anh Sáng (TV6)</dc:creator></cp:coreProperties>').encode()
    with ZipFile(out, "w", ZIP_DEFLATED) as report:
        for name, content in files.items():
            report.writestr(name, content)


def build(name):
    source = (HERE / f"nguon_{name}.md").read_text(encoding="utf-8")
    blocks = list(read_markdown(source))
    (HERE / f"{name}.md").write_text(source, encoding="utf-8")
    to_docx(blocks, HERE / f"{name}.docx")
    with TemporaryDirectory(prefix="tv6-export-") as folder:
        html = Path(folder) / f"{name}.html"
        html.write_text(to_html(blocks), encoding="utf-8")
        export_pdf(html, HERE / f"{name}.pdf")
    print(f"{name}: Markdown, DOCX, PDF", flush=True)


if __name__ == "__main__":
    for report in sys.argv[1:] or REPORTS:
        if report not in REPORTS:
            raise SystemExit(f"Unknown report: {report}")
        build(report)
