"""Build the printable KOT3 program from the website JSON data."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
PROGRAM_PATH = ROOT / "data/program.json"
SPEAKERS_PATH = ROOT / "data/speakers.json"
LOGO_PATH = ROOT / "assets/media/logo/logo_001.png"
OUTPUT_PATH = ROOT / "output/pdf/KOT3_program.pdf"

PAGE_WIDTH, PAGE_HEIGHT = landscape(A4)
LEFT = 38
RIGHT = 38
CONTENT_WIDTH = PAGE_WIDTH - LEFT - RIGHT

PURPLE = colors.HexColor("#5A1F52")
DARK_PURPLE = colors.HexColor("#3C1737")
RED = colors.HexColor("#D93025")
TEXT = colors.HexColor("#312B31")
MUTED = colors.HexColor("#6E6870")
PALE = colors.HexColor("#F5F0F4")
PALE_ALT = colors.HexColor("#FAF8FA")
RULE = colors.HexColor("#D4C6D1")

NOTICE = (
    "Tentative program as of November 29. It is subject to change. "
    "Please note that the duration listed for each oral presentation includes a 5-minute Q&A."
)


def register_fonts() -> None:
    font_dir = Path("/System/Library/Fonts/Supplemental")
    pdfmetrics.registerFont(TTFont("Arial", font_dir / "Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", font_dir / "Arial Bold.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Italic", font_dir / "Arial Italic.ttf"))


register_fonts()

BODY = ParagraphStyle(
    "Body",
    fontName="Arial",
    fontSize=7.8,
    leading=9.2,
    textColor=TEXT,
    spaceAfter=0,
)
BODY_SMALL = ParagraphStyle("BodySmall", parent=BODY, fontSize=7.2, leading=8.3)
TIME = ParagraphStyle("Time", parent=BODY, fontName="Arial-Bold", textColor=PURPLE)
TABLE_HEADER = ParagraphStyle(
    "TableHeader", parent=BODY, fontName="Arial-Bold", textColor=colors.white
)
POSTER = ParagraphStyle("Poster", parent=BODY_SMALL, fontSize=7.0, leading=8.0)


def load_data():
    program = json.loads(PROGRAM_PATH.read_text(encoding="utf-8"))
    speaker_rows = json.loads(SPEAKERS_PATH.read_text(encoding="utf-8"))
    return program, {row["name"]: row for row in speaker_rows}


def time_label(item: dict) -> str:
    return f'{item["start"]} - {item["end"]}' if item.get("end") else item["start"]


def speaker_html(name: str, speakers: dict) -> str:
    speaker = speakers[name]
    return (
        f'<font color="{PURPLE.hexval()}">{escape(name)}</font> '
        f'<font color="{MUTED.hexval()}">({escape(speaker.get("affiliation") or "")})</font><br/>'
        f'{escape(speaker.get("title") or "TBA")}'
    )


def event_html(item: dict) -> str:
    text = escape(item.get("label", ""))
    if item.get("note"):
        text += f'<br/><font color="{MUTED.hexval()}">{escape(item["note"])}</font>'
    if item.get("type") == "poster":
        text += f'<br/><font color="{MUTED.hexval()}">Poster presentations are listed on the next page.</font>'
    return text


def draw_header(pdf: canvas.Canvas, subtitle: str) -> None:
    pdf.drawImage(
        str(LOGO_PATH), LEFT + 8, PAGE_HEIGHT - 79,
        width=160, height=58, mask="auto", preserveAspectRatio=True,
    )
    pdf.setFillColor(DARK_PURPLE)
    pdf.setFont("Arial-Bold", 18)
    pdf.drawString(255, PAGE_HEIGHT - 44, "PROGRAM")
    pdf.setFillColor(MUTED)
    pdf.setFont("Arial", 9.5)
    pdf.drawString(255, PAGE_HEIGHT - 67, "Koopman Operator Theory: Fundamentals, Approximations and Applications 3")
    pdf.drawString(255, PAGE_HEIGHT - 84, subtitle)
    pdf.setFillColor(RED)
    pdf.setFont("Arial-Bold", 7.6)
    pdf.drawString(255, PAGE_HEIGHT - 101, NOTICE)
    pdf.setStrokeColor(RED)
    pdf.setLineWidth(1)
    pdf.line(LEFT, PAGE_HEIGHT - 111, LEFT + 195, PAGE_HEIGHT - 111)
    pdf.setStrokeColor(PURPLE)
    pdf.line(LEFT + 195, PAGE_HEIGHT - 111, PAGE_WIDTH - RIGHT, PAGE_HEIGHT - 111)


def draw_section_bar(pdf: canvas.Canvas, left_text: str, right_text: str, y: float) -> None:
    pdf.setFillColor(PURPLE)
    pdf.rect(LEFT, y, CONTENT_WIDTH, 34, stroke=0, fill=1)
    pdf.setFillColor(colors.white)
    pdf.setFont("Arial-Bold", 12.5)
    pdf.drawString(LEFT + 17, y + 11, left_text)
    pdf.setFont("Arial-Bold", 12.0)
    pdf.drawRightString(PAGE_WIDTH - RIGHT - 17, y + 11, right_text)


def draw_footer(pdf: canvas.Canvas, page_number: int) -> None:
    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(0.5)
    pdf.line(LEFT, 38, PAGE_WIDTH - RIGHT, 38)
    pdf.setFillColor(MUTED)
    pdf.setFont("Arial", 6.5)
    pdf.drawString(LEFT, 25, "KOT3 - Kyoto University - December 11-13, 2026 - All times JST")
    pdf.drawCentredString(PAGE_WIDTH / 2, 25, "y-susuki.github.io/kot3/#program")
    pdf.drawRightString(PAGE_WIDTH - RIGHT, 25, f"Page {page_number}")


def make_schedule_table(items: list[dict], speakers: dict) -> Table:
    rows = [[Paragraph("TIME", TABLE_HEADER), Paragraph("PROGRAM", TABLE_HEADER)]]
    for item in items:
        content = speaker_html(item["speaker"], speakers) if item.get("type") == "speaker" else event_html(item)
        rows.append([Paragraph(time_label(item), TIME), Paragraph(content, BODY)])
    table = Table(rows, colWidths=[94, CONTENT_WIDTH - 94], repeatRows=1, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK_PURPLE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.45, RULE),
        ("LINEAFTER", (0, 0), (0, -1), 0.45, RULE),
    ]
    for row in range(1, len(rows)):
        style.append(("BACKGROUND", (0, row), (-1, row), PALE if row % 2 else PALE_ALT))
    table.setStyle(TableStyle(style))
    return table


def draw_schedule_page(
    pdf: canvas.Canvas,
    page_number: int,
    section_title: str,
    date_title: str,
    subtitle: str,
    items: list[dict],
    speakers: dict,
) -> None:
    draw_header(pdf, subtitle)
    bar_y = PAGE_HEIGHT - 146
    draw_section_bar(pdf, section_title, date_title, bar_y)
    table = make_schedule_table(items, speakers)
    _, height = table.wrap(CONTENT_WIDTH, bar_y - 50)
    table.drawOn(pdf, LEFT, bar_y - 8 - height)
    draw_footer(pdf, page_number)
    pdf.showPage()


def poster_cell(number: int, name: str, speakers: dict) -> Paragraph:
    speaker = speakers[name]
    return Paragraph(
        f'<font color="{PURPLE.hexval()}">P{number:02d}&nbsp;&nbsp;{escape(name)}</font> '
        f'<font color="{MUTED.hexval()}">({escape(speaker.get("affiliation") or "")})</font><br/>'
        f'{escape(speaker.get("title") or "TBA")}',
        POSTER,
    )


def draw_poster_page(pdf: canvas.Canvas, page_number: int, item: dict, speakers: dict) -> None:
    pdf.setFillColor(MUTED)
    pdf.setFont("Arial", 9)
    pdf.drawString(255, PAGE_HEIGHT - 35, "Poster Session")
    bar_y = PAGE_HEIGHT - 83
    draw_section_bar(pdf, "DAY 1 | POSTER SESSION", "Friday, December 11, 18:00 - 20:00", bar_y)
    pdf.setFillColor(MUTED)
    pdf.setFont("Arial-Italic", 8)
    pdf.drawString(LEFT + 12, bar_y - 17, item.get("note", ""))
    cells = [poster_cell(i + 1, name, speakers) for i, name in enumerate(item["speakers"])]
    rows = [[cells[i], cells[i + 1] if i + 1 < len(cells) else ""] for i in range(0, len(cells), 2)]
    table = Table(rows, colWidths=[CONTENT_WIDTH / 2, CONTENT_WIDTH / 2], hAlign="LEFT")
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.45, RULE),
    ]
    for row in range(len(rows)):
        style.append(("BACKGROUND", (0, row), (-1, row), PALE if row % 2 == 0 else PALE_ALT))
    table.setStyle(TableStyle(style))
    _, height = table.wrap(CONTENT_WIDTH, bar_y - 75)
    table.drawOn(pdf, LEFT, bar_y - 45 - height)
    draw_footer(pdf, page_number)
    pdf.showPage()


def main() -> None:
    program, speakers = load_data()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(OUTPUT_PATH), pagesize=landscape(A4))
    pdf.setTitle("KOT3 Program")
    pdf.setAuthor("KOT3 Organizing Committee")
    pdf.setSubject("Workshop timetable including presentation titles")

    day1, day2, day3 = program
    poster_item = next(item for item in day1["items"] if item.get("type") == "poster")
    lunch_index = next(i for i, item in enumerate(day2["items"]) if item.get("label") == "Lunch break")

    draw_schedule_page(pdf, 1, "DAY 1", day1["date_label"] + ", 2026", day1["date_label"] + ", 2026", day1["items"], speakers)
    draw_poster_page(pdf, 2, poster_item, speakers)
    draw_schedule_page(pdf, 3, "DAY 2 | MORNING", day2["date_label"] + ", 2026", day2["date_label"] + ", 2026 - Morning", day2["items"][: lunch_index + 1], speakers)
    draw_schedule_page(pdf, 4, "DAY 2 | AFTERNOON & EVENING", day2["date_label"] + ", 2026", day2["date_label"] + ", 2026 - Afternoon & Evening", day2["items"][lunch_index + 1 :], speakers)
    draw_schedule_page(pdf, 5, "DAY 3", day3["date_label"] + ", 2026", day3["date_label"] + ", 2026", day3["items"], speakers)
    pdf.save()


if __name__ == "__main__":
    main()
