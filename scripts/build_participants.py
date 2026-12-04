"""Extract the public roster and produce a separate printable participant list.

Run with the bundled Python runtime:
  python scripts/build_participants.py /path/to/time_table_data_v1128.xlsx
Dependencies: openpyxl, reportlab. The source workbook is read only.
"""

import argparse
import json
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

import openpyxl
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]


def alphabetical(text):
    text = text.replace("Đ", "D").replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFKD", text)
                   if not unicodedata.combining(c)).casefold()


def extract(source):
    workbook = openpyxl.load_workbook(source, data_only=True, read_only=True)
    sheet = workbook["registration data"]
    rows = list(sheet.values)
    assert rows[0][:2] == ("Name", "Affiliation"), "Unexpected source columns"
    people = []
    # Correct known source spelling before publishing or generating the PDF.
    name_corrections = {"Junki Yoshikara": "Junki Yoshikawa"}
    # These two source names are written family-name first.
    family_first = {"ZHU QINGYING", "YAMAMOTO Taichi"}
    for row_number, row in enumerate(rows[1:], 2):
        if not any(row[:2]):
            continue
        assert all(isinstance(value, str) and value.strip() for value in row[:2]), (
            f"Missing name or affiliation at row {row_number}"
        )
        name, affiliation = (" ".join(value.split()) for value in row[:2])
        name = name_corrections.get(name, name)
        family = name.split()[0 if name in family_first else -1]
        people.append({"name": name, "affiliation": affiliation,
                       "sort_key": alphabetical(family + " " + name)})
    workbook.close()
    assert len({p["name"].casefold() for p in people}) == len(people), "Duplicate names"
    assert people, "Empty participant list"
    return sorted(people, key=lambda p: p["sort_key"])


def make_pdf(people, destination, edition):
    font_dir = (Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies"
                / "native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents"
                / "Resources/fonts/truetype")
    for font, filename in [("Roster", "DejaVuSans.ttf"),
                           ("RosterBold", "DejaVuSans-Bold.ttf")]:
        pdfmetrics.registerFont(TTFont(font, str(font_dir / filename)))
    destination.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(destination), pagesize=A4)
    pdf.setTitle("KOT3 Participant List")
    pdf.setAuthor("KOT3 Organizing Committee")
    width, height = A4
    margin = 36
    brand = colors.HexColor("#4c234a")
    ink = colors.HexColor("#30222e")
    cell = ParagraphStyle("cell", fontName="Roster", fontSize=9.5, leading=12,
                          textColor=ink)
    name_style = ParagraphStyle("name", parent=cell, fontName="RosterBold")
    header = ParagraphStyle("header", parent=name_style, textColor=colors.white)
    # Balanced, explicit pages keep the same clean header and avoid orphan rows.
    page_count = 2
    per_page = (len(people) + page_count - 1) // page_count
    for page in range(page_count):
        group = people[page * per_page:(page + 1) * per_page]
        pdf.setFillColor(brand)
        pdf.setFont("RosterBold", 11)
        pdf.drawString(margin, height - 34, "KOT3  |  KYOTO 2026")
        pdf.setFont("RosterBold", 24)
        pdf.drawString(margin, height - 63, "Participant List")
        pdf.setFillColor(ink)
        pdf.setFont("Roster", 9)
        pdf.drawString(margin, height - 81, "Koopman Operator Theory: Fundamentals, Approximations and Applications 3")
        pdf.drawString(margin, height - 96, "December 11-13, 2026  |  Kyoto University, Japan")
        pdf.setFont("Roster", 8.5)
        pdf.drawString(margin, height - 115,
                       f"{len(people)} participants  /  Alphabetical by family name  /  {edition}")
        data = [[Paragraph("Name", header), Paragraph("Affiliation", header)]]
        data += [[Paragraph(escape(p["name"]), name_style),
                  Paragraph(escape(p["affiliation"]), cell)] for p in group]
        table = Table(data, colWidths=[166, width - 2 * margin - 166])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), brand),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f3f7")]),
            ("LINEBELOW", (0, 1), (-1, -1), .35, colors.HexColor("#e4d7e1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]))
        _, table_height = table.wrap(width - 2 * margin, height)
        bottom = height - 130 - table_height
        assert bottom > 45, f"Page {page + 1} overflows: rebalance page sizes"
        table.drawOn(pdf, margin, bottom)
        pdf.setFillColor(brand)
        pdf.setFont("Roster", 8)
        pdf.drawString(margin, 30, "KOT3  /  Participant List")
        pdf.drawRightString(width - margin, 30, f"{page + 1} / {page_count}")
        pdf.showPage()
    pdf.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--edition", default="November 28, 2026")
    args = parser.parse_args()
    people = extract(args.source)
    payload = {"edition": args.edition, "people": people}
    (ROOT / "data/participants.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output = ROOT / "output/pdf/KOT3_participants.pdf"
    make_pdf(people, output, args.edition)
    print(f"Created {len(people)} participants and {output}")


if __name__ == "__main__":
    main()
