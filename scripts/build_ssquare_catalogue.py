#!/usr/bin/env python3
"""Build the S Square Engineering Services product & capability catalogue.

Usage:
    python scripts/build_ssquare_catalogue.py

Requires Pillow and ReportLab (see scripts/requirements-catalogue.txt).
All product imagery is explicitly labelled illustrative in the PDF.
"""

from __future__ import annotations

import argparse
import html
import io
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageOps
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import createBarcodeDrawing
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DEFAULT = ROOT / "docs" / "SSquare-Product-Catalogue-2026.pdf"
ASSETS = ROOT / "frontend" / "public" / "images"

W, H = A4
MARGIN = 42
CONTENT_W = W - (2 * MARGIN)

# Warm paper, graphite, and S Square red make the brochure feel connected to the
# supplied logo while keeping a quiet engineering-led visual system.
INK = "#1D2422"
DARK = "#17201D"
DARK_2 = "#24332C"
GREEN = "#395344"
RED = "#B6222D"
RED_PALE = "#F5E7E5"
PAPER = "#F4F2EC"
PAPER_LIGHT = "#FAF9F5"
WHITE = "#FFFFFF"
LINE = "#D8D5CC"
MUTED = "#6F746F"
SAGE = "#E7EBE3"
SAGE_DARK = "#D8E0D5"
COPPER = "#B87355"

PHONE = "+91 75300 80040"
PHONE_LINK = "tel:+917530080040"
SALES_EMAIL = "sales@ssquareengg.com"
INFO_EMAIL = "info@ssquareengg.com"
WEBSITE = "https://www.ssquareengg.com"
WHATSAPP_URL = (
    "https://wa.me/917530080040?text="
    "Hello%20S%20Square%20Engineering%20Services%2C%20I%20would%20like%20to%20request%20a%20quote."
)
ADDRESS_LINES = [
    "58, Jeganathapuram, Avarampalayam Road",
    "Peelamedu, Coimbatore 641004",
    "Tamil Nadu, India",
]

FONT_REGULAR = "DV"
FONT_BOLD = "DV-Bold"
FONT_MONO = "DV-Mono"
FONT_MONO_BOLD = "DV-Mono-Bold"


def register_fonts() -> None:
    """Embed a Unicode-capable font when the standard DejaVu fonts are present."""
    font_root = Path("/usr/share/fonts/truetype/dejavu")
    regular = font_root / "DejaVuSans.ttf"
    bold = font_root / "DejaVuSans-Bold.ttf"
    mono = font_root / "DejaVuSansMono.ttf"
    mono_bold = font_root / "DejaVuSansMono-Bold.ttf"

    if all(p.exists() for p in (regular, bold, mono, mono_bold)):
        pdfmetrics.registerFont(TTFont(FONT_REGULAR, str(regular)))
        pdfmetrics.registerFont(TTFont(FONT_BOLD, str(bold)))
        pdfmetrics.registerFont(TTFont(FONT_MONO, str(mono)))
        pdfmetrics.registerFont(TTFont(FONT_MONO_BOLD, str(mono_bold)))
        pdfmetrics.registerFontFamily(
            FONT_REGULAR,
            normal=FONT_REGULAR,
            bold=FONT_BOLD,
            italic=FONT_REGULAR,
            boldItalic=FONT_BOLD,
        )
        pdfmetrics.registerFontFamily(
            FONT_MONO,
            normal=FONT_MONO,
            bold=FONT_MONO_BOLD,
            italic=FONT_MONO,
            boldItalic=FONT_MONO_BOLD,
        )
    else:
        # Built-in fonts keep the script runnable on minimal systems. The text
        # in this catalogue is kept within the standard Latin repertoire.
        globals()["FONT_REGULAR"] = "Helvetica"
        globals()["FONT_BOLD"] = "Helvetica-Bold"
        globals()["FONT_MONO"] = "Courier"
        globals()["FONT_MONO_BOLD"] = "Courier-Bold"


def C(value: str) -> colors.Color:
    return HexColor(value)


def top_y(top: float) -> float:
    """Convert a top-origin coordinate to ReportLab's bottom-origin coordinate."""
    return H - top


def rect(
    c: canvas.Canvas,
    x: float,
    top: float,
    width: float,
    height: float,
    fill: str | None = None,
    stroke: str | None = None,
    radius: float = 0,
    line_width: float = 0.8,
) -> None:
    c.saveState()
    c.setLineWidth(line_width)
    if fill:
        c.setFillColor(C(fill))
    if stroke:
        c.setStrokeColor(C(stroke))
    else:
        c.setStrokeColor(C(fill or WHITE))
    y = H - top - height
    if radius:
        c.roundRect(
            x,
            y,
            width,
            height,
            radius,
            stroke=1 if stroke else 0,
            fill=1 if fill else 0,
        )
    else:
        c.rect(
            x,
            y,
            width,
            height,
            stroke=1 if stroke else 0,
            fill=1 if fill else 0,
        )
    c.restoreState()


def line(
    c: canvas.Canvas,
    x1: float,
    top1: float,
    x2: float,
    top2: float,
    color: str = LINE,
    width: float = 0.8,
) -> None:
    c.saveState()
    c.setStrokeColor(C(color))
    c.setLineWidth(width)
    c.line(x1, top_y(top1), x2, top_y(top2))
    c.restoreState()


def text(
    c: canvas.Canvas,
    value: str,
    x: float,
    top: float,
    size: float = 10,
    color: str = INK,
    font: str = FONT_REGULAR,
    align: str = "left",
) -> None:
    c.saveState()
    c.setFillColor(C(color))
    c.setFont(font, size)
    y = H - top - size
    if align == "right":
        c.drawRightString(x, y, value)
    elif align == "center":
        c.drawCentredString(x, y, value)
    else:
        c.drawString(x, y, value)
    c.restoreState()


def paragraph(
    c: canvas.Canvas,
    value: str,
    x: float,
    top: float,
    width: float,
    size: float = 9.4,
    leading: float | None = None,
    color: str = INK,
    font: str = FONT_REGULAR,
    align: int = TA_LEFT,
    markup: bool = False,
) -> float:
    raw = value if markup else html.escape(value)
    raw = raw.replace("\n", "<br/>")
    style = ParagraphStyle(
        name="catalogue-body",
        fontName=font,
        fontSize=size,
        leading=leading or size * 1.42,
        textColor=C(color),
        alignment=align,
        spaceAfter=0,
        spaceBefore=0,
        allowWidows=0,
        allowOrphans=0,
        splitLongWords=1,
    )
    p = Paragraph(raw, style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, H - top - height)
    return top + height


def label(
    c: canvas.Canvas,
    value: str,
    x: float,
    top: float,
    color: str = RED,
    size: float = 7.2,
) -> None:
    text(c, value.upper(), x, top, size=size, color=color, font=FONT_MONO_BOLD)


def dot(c: canvas.Canvas, x: float, top: float, radius: float, color: str) -> None:
    c.saveState()
    c.setFillColor(C(color))
    c.circle(x, H - top - radius, radius, stroke=0, fill=1)
    c.restoreState()


def image_box(
    c: canvas.Canvas,
    path: Path,
    x: float,
    top: float,
    width: float,
    height: float,
    *,
    caption: str | None = "ILLUSTRATIVE VISUAL",
    centering: tuple[float, float] = (0.5, 0.5),
    border: str | None = None,
) -> None:
    if not path.exists():
        rect(c, x, top, width, height, fill=SAGE, stroke=border or LINE)
        text(c, "IMAGE PLACEHOLDER", x + 12, top + height / 2, 7, MUTED, FONT_MONO)
        return

    caption_h = 20 if caption else 0
    draw_h = height - caption_h
    target_px = (max(1, int(width * 2)), max(1, int(draw_h * 2)))
    with Image.open(path) as source:
        source = source.convert("RGB")
        fitted = ImageOps.fit(
            source,
            target_px,
            method=Image.Resampling.LANCZOS,
            centering=centering,
        )
        buffer = io.BytesIO()
        fitted.save(buffer, format="JPEG", quality=90, optimize=True)
        buffer.seek(0)
        c.drawImage(
            ImageReader(buffer),
            x,
            H - top - draw_h,
            width=width,
            height=draw_h,
            preserveAspectRatio=False,
        )

    if caption:
        rect(c, x, top + draw_h, width, caption_h, fill=DARK_2)
        dot(c, x + 11, top + draw_h + 6.1, 2.1, RED)
        text(
            c,
            caption,
            x + 18,
            top + draw_h + 5.2,
            size=6.4,
            color=WHITE,
            font=FONT_MONO_BOLD,
        )
    if border:
        c.saveState()
        c.setStrokeColor(C(border))
        c.setLineWidth(0.8)
        c.rect(x, H - top - height, width, height, stroke=1, fill=0)
        c.restoreState()


def logo(c: canvas.Canvas, x: float, top: float, width: float, dark: bool = False) -> None:
    path = ASSETS / ("ssquare-logo-dark.png" if dark else "ssquare-logo.png")
    if not path.exists():
        text(c, "S SQUARE", x, top, 17, WHITE if dark else RED, FONT_BOLD)
        return
    with Image.open(path) as im:
        aspect = im.height / im.width
    height = width * aspect
    c.drawImage(
        str(path),
        x,
        H - top - height,
        width=width,
        height=height,
        mask="auto",
        preserveAspectRatio=True,
    )


def image_caption_note(c: canvas.Canvas, x: float, top: float, width: float) -> None:
    dot(c, x + 3, top + 4, 2.2, RED)
    text(
        c,
        "Product imagery is illustrative; final geometry is confirmed to drawing/sample.",
        x + 11,
        top,
        size=7.1,
        color=MUTED,
        font=FONT_MONO,
    )


def header(c: canvas.Canvas, right: str, *, dark: bool = False) -> None:
    fg = "#F5F2EC" if dark else INK
    rule = "#45534D" if dark else LINE
    text(c, "S SQUARE ENGINEERING SERVICES", MARGIN, 24, 7.2, fg, FONT_MONO_BOLD)
    text(c, right.upper(), W - MARGIN, 24, 7.2, fg, FONT_MONO, align="right")
    line(c, MARGIN, 48, W - MARGIN, 48, rule, 0.75)


def footer(c: canvas.Canvas, page: int) -> None:
    line(c, MARGIN, 801, W - MARGIN, 801, LINE, 0.75)
    text(
        c,
        "S SQUARE ENGINEERING SERVICES  ·  COIMBATORE, INDIA",
        MARGIN,
        812,
        6.8,
        MUTED,
        FONT_MONO,
    )
    text(
        c,
        f"{page:02d}  /  10",
        W - MARGIN,
        812,
        6.8,
        MUTED,
        FONT_MONO,
        align="right",
    )


def page_base(c: canvas.Canvas, right: str, page: int, *, bg: str = PAPER) -> None:
    rect(c, 0, 0, W, H, fill=bg)
    header(c, right)
    footer(c, page)


def bookmark(c: canvas.Canvas, key: str, title: str, level: int = 0) -> None:
    c.bookmarkPage(key)
    c.addOutlineEntry(title, key, level=level, closed=False)


def internal_link(c: canvas.Canvas, key: str, x: float, top: float, w: float, h: float) -> None:
    c.linkRect(
        "",
        key,
        (x, H - top - h, x + w, H - top),
        relative=0,
        thickness=0,
    )


def url_link(c: canvas.Canvas, url: str, x: float, top: float, w: float, h: float) -> None:
    c.linkURL(
        url,
        (x, H - top - h, x + w, H - top),
        relative=0,
        thickness=0,
    )


def page_heading(
    c: canvas.Canvas,
    eyebrow: str,
    title_value: str,
    description: str | None = None,
    *,
    title_top: float = 82,
    title_size: float = 26,
    width: float = CONTENT_W,
) -> float:
    label(c, eyebrow, MARGIN, 67)
    text(c, title_value, MARGIN, title_top, title_size, INK, FONT_BOLD)
    end = title_top + title_size + 5
    if description:
        end = paragraph(
            c,
            description,
            MARGIN,
            end + 5,
            width,
            size=9.3,
            leading=13.7,
            color=MUTED,
        )
    return end


def card(c: canvas.Canvas, x: float, top: float, w: float, h: float, *, bg: str = WHITE, border: str = LINE, radius: float = 3) -> None:
    rect(c, x, top, w, h, fill=bg, stroke=border, radius=radius, line_width=0.65)


def draw_bullet(c: canvas.Canvas, value: str, x: float, top: float, width: float, *, size: float = 8.7, color: str = INK, marker: str = RED) -> float:
    rect(c, x, top + 5, 4, 4, fill=marker)
    return paragraph(c, value, x + 12, top, width - 12, size=size, leading=size * 1.4, color=color)


def draw_range_item(
    c: canvas.Canvas,
    x: float,
    top: float,
    width: float,
    title_value: str,
    detail: str,
    *,
    height: float,
    bg: str = WHITE,
) -> None:
    card(c, x, top, width, height, bg=bg, border=LINE, radius=3)
    rect(c, x, top, 3, height, fill=RED)
    text(c, title_value, x + 11, top + 8, 9.0, INK, FONT_BOLD)
    paragraph(
        c,
        detail,
        x + 11,
        top + 23,
        width - 21,
        size=7.4,
        leading=10.1,
        color=MUTED,
    )


def stat_card(c: canvas.Canvas, x: float, top: float, w: float, value: str, title_value: str, *, bg: str = WHITE) -> None:
    card(c, x, top, w, 83, bg=bg, border=LINE, radius=3)
    value_size = 22 if len(value) <= 4 else 11.5
    value_top = top + (10 if len(value) <= 4 else 17)
    text(c, value, x + 12, value_top, value_size, RED, FONT_BOLD)
    text(c, title_value.upper(), x + 12, top + 48, 6.7, INK, FONT_MONO_BOLD)


def make_cover(c: canvas.Canvas) -> None:
    rect(c, 0, 0, W, H, fill=DARK)
    rect(c, 0, 0, 7, H, fill=RED)
    # A restrained geometric line motif references the gear icon without
    # introducing a fake product drawing.
    c.saveState()
    c.setStrokeColor(C("#33433B"))
    c.setLineWidth(0.65)
    for i in range(5):
        c.circle(520, H - 54, 50 + i * 18, stroke=1, fill=0)
    c.restoreState()

    logo(c, 42, 32, 176, dark=True)
    label(c, "PRODUCT & CAPABILITY GUIDE  /  2026", 42, 111, color="#E8A4A4", size=7.3)
    paragraph(
        c,
        "Precision parts.<br/>Built around<br/>your process.",
        42,
        159,
        235,
        size=26,
        leading=33,
        color=WHITE,
        font=FONT_BOLD,
        markup=True,
    )
    paragraph(
        c,
        "Custom rubber, steel and aluminium components made to your drawing or sample.",
        43,
        291,
        218,
        size=10.3,
        leading=15.4,
        color="#D4DBD5",
    )
    line(c, 43, 362, 190, 362, RED, 2.0)
    label(c, "RUBBER  /  STEEL  /  ALUMINIUM", 43, 379, color="#F5F2EC", size=7.3)

    image_box(
        c,
        ASSETS / "hero-manufacturing.jpg",
        282,
        157,
        272,
        302,
        caption="ILLUSTRATIVE VISUAL",
        centering=(0.52, 0.56),
        border="#42524A",
    )
    rect(c, 282, 476, 272, 65, fill=DARK_2)
    label(c, "MADE FOR YOUR APPLICATION", 297, 489, color="#F0A4A5", size=6.5)
    paragraph(
        c,
        "Geometry, grade, finish and inspection scope are agreed for each project.",
        297,
        505,
        238,
        size=8.2,
        leading=11.4,
        color="#E4E8E1",
    )

    line(c, 42, 620, W - 42, 620, "#45534D", 0.8)
    cover_cols = [
        (42, "01  RUBBER", "Seals · molded parts · bonded components"),
        (225, "02  STEEL", "Machined · fabricated · OEM assemblies"),
        (408, "03  ALUMINIUM", "6061 · profiles · die molds"),
    ]
    for x, title_value, detail in cover_cols:
        label(c, title_value, x, 643, color="#E8A4A4", size=6.7)
        paragraph(c, detail, x, 660, 142, size=7.7, leading=10.7, color="#E3E8E2")

    line(c, 42, 748, W - 42, 748, "#45534D", 0.8)
    text(c, "COIMBATORE, TAMIL NADU, INDIA", 42, 766, 7.2, "#E3E8E2", FONT_MONO)
    text(c, "SSQUAREENGG.COM", W - 42, 766, 7.2, "#E3E8E2", FONT_MONO, align="right")
    text(c, "Illustrative product imagery · Project-specific quotation", 42, 788, 6.7, "#AEB8B0", FONT_MONO)
    url_link(c, WEBSITE, W - 155, 762, 115, 16)
    c.showPage()


def page_company(c: canvas.Canvas) -> None:
    bookmark(c, "company", "S Square at a glance")
    page_base(c, "COMPANY  /  01", 2)
    page_heading(
        c,
        "ENGINEERING PARTNER",
        "Precision starts with the brief.",
        "S Square Engineering Services designs, manufactures and supplies custom rubber, steel and aluminium components for industrial, commercial and OEM requirements.",
        title_size=25,
    )

    gap = 10
    stat_w = (CONTENT_W - 2 * gap) / 3
    stat_card(c, MARGIN, 202, stat_w, "20+", "Years of experience", bg=WHITE)
    stat_card(c, MARGIN + stat_w + gap, 202, stat_w, "03", "Material disciplines", bg=SAGE)
    stat_card(c, MARGIN + 2 * (stat_w + gap), 202, stat_w, "Coimbatore", "Tamil Nadu · India", bg=WHITE)

    label(c, "A PROJECT-LED APPROACH", MARGIN, 322)
    text(c, "From first conversation to agreed specification.", MARGIN, 339, 14, INK, FONT_BOLD)

    steps = [
        ("01", "Understand", "Application, function, quantity and operating conditions."),
        ("02", "Review", "Drawing, sample, material and interface details."),
        ("03", "Confirm", "Quote, finish, inspection scope and schedule."),
        ("04", "Deliver", "Manufacture, verify and coordinate dispatch."),
    ]
    gap = 8
    sw = (CONTENT_W - 3 * gap) / 4
    for index, (num, title_value, detail) in enumerate(steps):
        x = MARGIN + index * (sw + gap)
        card(c, x, 371, sw, 137, bg=WHITE, border=LINE, radius=3)
        text(c, num, x + 11, 382, 15, RED, FONT_MONO_BOLD)
        text(c, title_value, x + 11, 407, 10.2, INK, FONT_BOLD)
        paragraph(c, detail, x + 11, 427, sw - 22, size=7.6, leading=10.8, color=MUTED)

    label(c, "WHO WE SUPPORT", MARGIN, 545)
    text(c, "Industrial  /  Commercial  /  OEM", MARGIN, 565, 15, INK, FONT_BOLD)
    paragraph(
        c,
        "Custom manufacturing is specification-led, not an off-the-shelf promise. Each enquiry is reviewed against the part, intended service and required quantity.",
        MARGIN,
        592,
        326,
        size=9.0,
        leading=13.5,
        color=MUTED,
    )
    card(c, 399, 548, 154, 144, bg=GREEN, border=GREEN, radius=3)
    label(c, "START WITH", 414, 564, color="#E6B1A9", size=6.7)
    paragraph(
        c,
        "A drawing, 3D model or physical sample.",
        414,
        583,
        124,
        size=12,
        leading=16,
        color=WHITE,
        font=FONT_BOLD,
    )
    paragraph(
        c,
        "Share the application and what the component needs to do.",
        414,
        638,
        124,
        size=7.5,
        leading=10.5,
        color="#E1E8E1",
    )
    c.showPage()


def page_range_overview(c: canvas.Canvas) -> None:
    bookmark(c, "range", "Product range")
    page_base(c, "PRODUCT RANGE  /  02", 3)
    page_heading(
        c,
        "THREE MATERIAL DISCIPLINES",
        "Three materials. One engineering partner.",
        "Explore representative component families. Every item is custom-made to an agreed drawing, sample and project specification.",
        title_size=20.5,
    )

    card_top = 166
    card_h = 438
    gap = 10
    cw = (CONTENT_W - 2 * gap) / 3
    divisions = [
        {
            "key": "rubber_range",
            "image": "division-rubber.jpg",
            "title": "Rubber",
            "tag": "DIVISION 01  /  PAGES 04–05",
            "desc": "Flexible, molded and bonded components for sealing and movement.",
            "items": ["Gaskets & washers", "O-rings & profiles", "Diaphragms", "Rubber-to-metal parts"],
            "link": "Explore rubber range  →",
        },
        {
            "key": "steel_range",
            "image": "division-steel.jpg",
            "title": "Steel",
            "tag": "DIVISION 02  /  PAGE 06",
            "desc": "Custom machined and fabricated steel parts for industrial assemblies.",
            "items": ["Shafts & bushings", "Flanges & fittings", "Brackets & frames", "OEM sub-assemblies"],
            "link": "Explore steel range  →",
        },
        {
            "key": "aluminium_range",
            "image": "division-aluminium.jpg",
            "title": "Aluminium",
            "tag": "DIVISION 03  /  PAGE 07",
            "desc": "Lightweight components, profiles, sheets and aluminium tooling.",
            "items": ["6061 machined parts", "Die molds & cavities", "Profiles & sheets", "Anodized / painted options"],
            "link": "Explore aluminium range  →",
        },
    ]
    for idx, division in enumerate(divisions):
        x = MARGIN + idx * (cw + gap)
        card(c, x, card_top, cw, card_h, bg=WHITE, border=LINE, radius=4)
        image_box(
            c,
            ASSETS / division["image"],
            x,
            card_top,
            cw,
            173,
            caption="ILLUSTRATIVE VISUAL",
        )
        label(c, division["tag"], x + 13, card_top + 186, color=RED, size=5.6)
        text(c, division["title"], x + 13, card_top + 204, 18, INK, FONT_BOLD)
        paragraph(c, division["desc"], x + 13, card_top + 232, cw - 26, size=7.8, leading=11.0, color=MUTED)
        y = card_top + 282
        for item in division["items"]:
            y = draw_bullet(c, item, x + 13, y, cw - 25, size=7.3, color=INK)
            y += 7
        line(c, x + 13, card_top + card_h - 39, x + cw - 13, card_top + card_h - 39, LINE, 0.7)
        text(c, division["link"], x + 13, card_top + card_h - 26, 7.2, RED, FONT_BOLD)
        internal_link(c, division["key"], x, card_top, cw, card_h)

    rect(c, MARGIN, 633, CONTENT_W, 112, fill=GREEN, radius=4)
    label(c, "BUILT AROUND YOUR APPLICATION", MARGIN + 18, 650, color="#E9B1A9", size=6.8)
    paragraph(
        c,
        "The right material and component geometry depend on the job. Send a drawing or sample with the intended use; S Square will review the requirement and confirm what can be quoted.",
        MARGIN + 18,
        670,
        CONTENT_W - 36,
        size=10,
        leading=14.2,
        color=WHITE,
    )
    c.showPage()


def page_rubber(c: canvas.Canvas) -> None:
    bookmark(c, "rubber_range", "Rubber products")
    page_base(c, "DIVISION 01  /  RUBBER", 4)
    page_heading(
        c,
        "CUSTOM RUBBER COMPONENTS",
        "Flexible components. Reliable sealing.",
        "Molded, cut and bonded rubber parts developed around your sealing interface, movement and operating environment.",
        title_size=24,
    )

    image_box(
        c,
        ASSETS / "division-rubber.jpg",
        MARGIN,
        169,
        229,
        224,
        caption="ILLUSTRATIVE VISUAL",
        centering=(0.52, 0.5),
    )
    label(c, "COMPONENT FAMILIES", 287, 170, color=RED)
    gap = 8
    item_w = (CONTENT_W - 229 - 16 - gap) / 2
    item_x = 287
    items = [
        ("Gaskets & washers", "Flange, enclosure and custom-cut forms."),
        ("O-rings & seals", "Static, rotary and application-specific profiles."),
        ("Diaphragms", "Custom flex parts for valves, pumps and actuators."),
        ("Molded parts", "Boots, bellows, bumpers and OEM geometries."),
        ("Sheets & cords", "Industrial sheet and extruded cord formats."),
        ("Bonded components", "Rubber-to-metal seals, mounts and inserts."),
    ]
    for i, (title_value, detail) in enumerate(items):
        col = i % 2
        row = i // 2
        draw_range_item(
            c,
            item_x + col * (item_w + gap),
            188 + row * 68,
            item_w,
            title_value,
            detail,
            height=60,
            bg=WHITE,
        )

    rect(c, MARGIN, 410, 229, 121, fill=SAGE, radius=3)
    label(c, "DESIGNED AROUND THE SEAL", MARGIN + 13, 424, color=GREEN, size=6.3)
    paragraph(
        c,
        "Part shape, mating surfaces, movement and media help determine the compound and build. Share the working conditions—not only the outside dimensions.",
        MARGIN + 13,
        444,
        203,
        size=8.1,
        leading=11.5,
        color=INK,
    )

    label(c, "AVAILABLE ELASTOMER FAMILIES", 287, 411, color=RED, size=6.6)
    materials = [
        "Viton (FKM)",
        "Silicone",
        "NBR / Nitrile",
        "HNBR",
        "EPDM",
        "Neoprene",
        "Natural Rubber",
    ]
    chip_x = 287
    chip_y = 433
    for index, material in enumerate(materials):
        width = pdfmetrics.stringWidth(material, FONT_REGULAR, 7.0) + 19
        if chip_x + width > W - MARGIN:
            chip_x = 287
            chip_y += 29
        rect(c, chip_x, chip_y, width, 21, fill=WHITE, stroke=LINE, radius=8, line_width=0.6)
        text(c, material, chip_x + 9, chip_y + 6, 7.0, INK, FONT_REGULAR)
        chip_x += width + 6

    rect(c, MARGIN, 556, CONTENT_W, 165, fill=WHITE, stroke=LINE, radius=3)
    label(c, "RUBBER-TO-METAL BONDING", MARGIN + 16, 573, color=RED)
    text(c, "When the seal and the structure work as one.", MARGIN + 16, 592, 13.2, INK, FONT_BOLD)
    paragraph(
        c,
        "Bonded seal and mount options can pair an elastomer with a metal insert. Available combinations in the S Square range include metal-to-Viton, metal-to-HNBR, metal-to-EPDM and Neoprene bonded seals.",
        MARGIN + 16,
        618,
        300,
        size=8.4,
        leading=12.1,
        color=MUTED,
    )
    card(c, 408, 578, 128, 111, bg=RED_PALE, border=RED_PALE, radius=3)
    label(c, "COLOUR OPTIONS", 420, 593, color=RED, size=6.4)
    paragraph(
        c,
        "Bahama Blue, Blue Pearl and custom shades can be discussed for suitable compounds.",
        420,
        612,
        103,
        size=8,
        leading=11.2,
        color=INK,
    )
    image_caption_note(c, MARGIN, 758, CONTENT_W)
    c.showPage()


def page_compounds(c: canvas.Canvas) -> None:
    bookmark(c, "rubber_materials", "Rubber material selector")
    page_base(c, "DIVISION 01  /  MATERIALS", 5)
    page_heading(
        c,
        "RUBBER MATERIAL SELECTOR",
        "Choose the compound around the service.",
        "Broad selection cues only. Actual suitability depends on the exact compound, exposure, design and agreed test requirements.",
        title_size=22,
    )

    compound_cards = [
        ("Viton (FKM)", "For fuel, oil, chemical and elevated-temperature sealing discussions."),
        ("Silicone", "For thermal stability, flexibility and weather-exposed profiles or diaphragms."),
        ("NBR / Nitrile", "Often considered for petroleum oils, hydraulic fluids and grease service."),
        ("HNBR", "Consider where oil service and abrasion are part of the requirement."),
        ("EPDM", "For water, steam and outdoor weather-sealing applications."),
        ("Neoprene", "For weathering, refrigerant and general industrial sealing needs."),
        ("Natural Rubber", "For selected parts where elasticity and abrasion resilience matter."),
    ]
    gap_x, gap_y = 10, 9
    cw = (CONTENT_W - gap_x) / 2
    row_h = 92
    for idx, (material, detail) in enumerate(compound_cards[:6]):
        row, col = divmod(idx, 2)
        x = MARGIN + col * (cw + gap_x)
        y = 163 + row * (row_h + gap_y)
        card(c, x, y, cw, row_h, bg=WHITE, border=LINE, radius=3)
        dot(c, x + 16, y + 17, 3.1, RED if col == 0 else GREEN)
        text(c, material, x + 28, y + 9, 10.3, INK, FONT_BOLD)
        paragraph(c, detail, x + 14, y + 34, cw - 28, size=8.2, leading=11.2, color=MUTED)

    material, detail = compound_cards[6]
    card(c, MARGIN, 466, CONTENT_W, 73, bg=WHITE, border=LINE, radius=3)
    dot(c, MARGIN + 16, 482, 3.1, RED)
    text(c, material, MARGIN + 28, 474, 10.3, INK, FONT_BOLD)
    paragraph(c, detail, MARGIN + 14, 498, CONTENT_W - 28, size=8.2, leading=11.2, color=MUTED)

    rect(c, MARGIN, 550, CONTENT_W, 82, fill=RED_PALE, radius=3)
    label(c, "CUSTOM COLOUR", MARGIN + 16, 565, color=RED, size=6.4)
    paragraph(
        c,
        "Bahama Blue, Blue Pearl and other custom shades can be discussed where the selected compound allows.",
        MARGIN + 16,
        585,
        CONTENT_W - 32,
        size=9,
        leading=12.8,
        color=INK,
    )

    rect(c, MARGIN, 646, CONTENT_W, 112, fill=GREEN, radius=3)
    label(c, "WHAT TO CONFIRM", MARGIN + 16, 661, color="#E7B7AD", size=6.4)
    paragraph(
        c,
        "Operating media · temperature range · pressure · movement / cycle · required hardness · mating surface · dimensions · quantity",
        MARGIN + 16,
        681,
        CONTENT_W - 32,
        size=9.1,
        leading=13,
        color=WHITE,
        font=FONT_BOLD,
    )
    text(c, "No universal temperature, pressure or chemical-compatibility limit is implied by this guide.", MARGIN + 16, 728, 7.1, "#DFE6DF", FONT_MONO)
    c.showPage()


def page_steel(c: canvas.Canvas) -> None:
    bookmark(c, "steel_range", "Steel products")
    page_base(c, "DIVISION 02  /  STEEL", 6)
    page_heading(
        c,
        "CUSTOM STEEL COMPONENTS",
        "Strength, geometry and the right grade.",
        "Custom stainless and steel parts for industrial equipment, mechanical assemblies and OEM requirements.",
        title_size=23,
    )

    image_box(
        c,
        ASSETS / "division-steel.jpg",
        MARGIN,
        166,
        224,
        225,
        caption="ILLUSTRATIVE VISUAL",
        centering=(0.5, 0.55),
    )
    label(c, "REPRESENTATIVE COMPONENT FAMILIES", 284, 167, color=RED, size=6.0)
    steel_items = [
        ("Machined parts", "Turned shafts, bushings, sleeves, spacers, collars and pins."),
        ("Fluid hardware", "Flanges, couplings, valve bodies, blocks and fittings."),
        ("Fabricated parts", "Brackets, mounts, frames and structural components."),
        ("OEM assemblies", "Special-purpose fasteners, metal retainers and sub-assemblies."),
    ]
    for idx, (title_value, detail) in enumerate(steel_items):
        draw_range_item(
            c,
            284,
            185 + idx * 53,
            W - MARGIN - 284,
            title_value,
            detail,
            height=46,
            bg=WHITE,
        )

    label(c, "MATERIALS & PROJECT INPUTS", MARGIN, 423)
    tags = ["Stainless steel", "Carbon / alloy steel", "Sheet & structural steel", "Metal inserts for bonded seals"]
    x = MARGIN
    y = 445
    for tag in tags:
        width = pdfmetrics.stringWidth(tag, FONT_REGULAR, 7.2) + 19
        if x + width > W - MARGIN:
            x = MARGIN
            y += 30
        rect(c, x, y, width, 22, fill=SAGE, stroke=SAGE, radius=8, line_width=0.5)
        text(c, tag, x + 9, y + 6, 7.2, GREEN, FONT_REGULAR)
        x += width + 7

    rect(c, MARGIN, 514, CONTENT_W, 166, fill=WHITE, stroke=LINE, radius=3)
    label(c, "SPECIFICATION-LED", MARGIN + 16, 531, color=RED)
    text(c, "Grade, finish and fit are reviewed together.", MARGIN + 16, 551, 13.2, INK, FONT_BOLD)
    paragraph(
        c,
        "The service environment and assembly interface help determine material selection. Share the expected load, corrosion exposure, temperature, mating part and drawing revision so the steel grade, finish and inspection scope can be reviewed for quotation.",
        MARGIN + 16,
        579,
        CONTENT_W - 32,
        size=8.5,
        leading=12.2,
        color=MUTED,
    )
    line(c, MARGIN + 16, 635, W - MARGIN - 16, 635, LINE, 0.65)
    mini = [
        ("GRADE", "Service, grade & condition"),
        ("INTERFACE", "Load & mating part"),
        ("ACCEPTANCE", "Finish & inspection scope"),
    ]
    mini_w = (CONTENT_W - 32) / 3
    for i, (mini_title, mini_detail) in enumerate(mini):
        mx = MARGIN + 16 + i * mini_w
        label(c, mini_title, mx, 644, color=RED, size=5.6)
        paragraph(c, mini_detail, mx, 658, mini_w - 12, size=6.6, leading=8.3, color=MUTED)
    image_caption_note(c, MARGIN, 758, CONTENT_W)
    c.showPage()


def page_aluminium(c: canvas.Canvas) -> None:
    bookmark(c, "aluminium_range", "Aluminium products")
    page_base(c, "DIVISION 03  /  ALUMINIUM", 7)
    page_heading(
        c,
        "CUSTOM ALUMINIUM COMPONENTS",
        "Lightweight thinking. Considered geometry.",
        "Aluminium parts and tooling developed to balance geometry, weight, finish and the needs of the assembly.",
        title_size=22,
    )

    image_box(
        c,
        ASSETS / "division-aluminium.jpg",
        MARGIN,
        166,
        224,
        225,
        caption="ILLUSTRATIVE VISUAL",
        centering=(0.5, 0.52),
    )
    label(c, "REPRESENTATIVE COMPONENT FAMILIES", 284, 167, color=RED, size=6.0)
    aluminium_items = [
        ("6061 machined parts", "Housings, blocks, brackets and custom-machined components."),
        ("Die molds & cavities", "Aluminium tooling designed to an approved model or sample."),
        ("Profiles & sections", "Custom channels, guides and industrial profile requirements."),
        ("Sheets & baseplates", "Cut sheets, plates, fixture bases and machine panels."),
    ]
    for idx, (title_value, detail) in enumerate(aluminium_items):
        draw_range_item(
            c,
            284,
            185 + idx * 53,
            W - MARGIN - 284,
            title_value,
            detail,
            height=46,
            bg=WHITE,
        )

    label(c, "MATERIAL & FINISH OPTIONS", MARGIN, 423)
    tags = ["Aluminium Grade 6061", "Tooling billet", "Profiles & sheets", "Anodized / painted finishes"]
    x = MARGIN
    y = 445
    for tag in tags:
        width = pdfmetrics.stringWidth(tag, FONT_REGULAR, 7.2) + 19
        if x + width > W - MARGIN:
            x = MARGIN
            y += 30
        rect(c, x, y, width, 22, fill=SAGE, stroke=SAGE, radius=8, line_width=0.5)
        text(c, tag, x + 9, y + 6, 7.2, GREEN, FONT_REGULAR)
        x += width + 7

    rect(c, MARGIN, 514, CONTENT_W, 166, fill=WHITE, stroke=LINE, radius=3)
    label(c, "LIGHTWEIGHT COMPONENTS & TOOLING", MARGIN + 16, 531, color=RED)
    text(c, "Bring the model, mating details and finish intent.", MARGIN + 16, 551, 13.2, INK, FONT_BOLD)
    paragraph(
        c,
        "Share the required grade, part envelope, mounting interfaces, working environment and any anodizing or painted-finish requirements. Exact geometry, stock, tolerances and inspection are confirmed against the approved drawing and quotation.",
        MARGIN + 16,
        579,
        CONTENT_W - 32,
        size=8.5,
        leading=12.2,
        color=MUTED,
    )
    line(c, MARGIN + 16, 635, W - MARGIN - 16, 635, LINE, 0.65)
    mini = [
        ("INPUT", "Grade, model & stock"),
        ("FINISH", "Anodized / painted options"),
        ("VERIFY", "Fit & inspection scope"),
    ]
    mini_w = (CONTENT_W - 32) / 3
    for i, (mini_title, mini_detail) in enumerate(mini):
        mx = MARGIN + 16 + i * mini_w
        label(c, mini_title, mx, 644, color=RED, size=5.6)
        paragraph(c, mini_detail, mx, 658, mini_w - 12, size=6.6, leading=8.3, color=MUTED)
    image_caption_note(c, MARGIN, 758, CONTENT_W)
    c.showPage()


def page_selection_guide(c: canvas.Canvas) -> None:
    bookmark(c, "selection", "Material selection and RFQ checklist")
    page_base(c, "ENGINEERING GUIDE  /  04", 8)
    page_heading(
        c,
        "A BETTER STARTING POINT",
        "Give the material the right context.",
        "Use these prompts to shape an enquiry. Final grade, geometry and acceptance criteria are agreed for your application.",
        title_size=23,
    )

    table_top = 160
    col_material = 108
    col_parts = 185
    row_h = 71
    table_rows = [
        (
            "RUBBER",
            "Seals · gaskets · diaphragms · bonded parts",
            "Media, temperature, pressure, movement, hardness and mating surfaces.",
            RED,
        ),
        (
            "STEEL",
            "Shafts · fittings · brackets · assemblies",
            "Load, corrosion exposure, grade, finish, interfaces and inspection.",
            GREEN,
        ),
        (
            "ALUMINIUM",
            "6061 parts · profiles · sheets · die molds",
            "Weight, mounting, thermal needs, grade and finish requirements.",
            COPPER,
        ),
    ]
    rect(c, MARGIN, table_top, CONTENT_W, 24, fill=DARK_2)
    label(c, "MATERIAL", MARGIN + 12, table_top + 7, color=WHITE, size=6.1)
    label(c, "EXAMPLE PARTS", MARGIN + col_material + 12, table_top + 7, color=WHITE, size=6.1)
    label(c, "DISCUSS FOR SELECTION", MARGIN + col_material + col_parts + 12, table_top + 7, color=WHITE, size=6.1)
    for i, (material, parts, selection, accent) in enumerate(table_rows):
        y = table_top + 24 + i * row_h
        rect(c, MARGIN, y, CONTENT_W, row_h, fill=WHITE, stroke=LINE, line_width=0.55)
        rect(c, MARGIN, y, 4, row_h, fill=accent)
        text(c, material, MARGIN + 13, y + 13, 8.3, accent, FONT_MONO_BOLD)
        paragraph(c, parts, MARGIN + col_material + 10, y + 12, col_parts - 17, size=7.6, leading=10.3, color=INK)
        paragraph(c, selection, MARGIN + col_material + col_parts + 10, y + 11, CONTENT_W - col_material - col_parts - 20, size=7.4, leading=10.2, color=MUTED)

    label(c, "RFQ CHECKLIST", MARGIN, 421)
    text(c, "The details that help us review the part.", MARGIN, 439, 12.2, INK, FONT_BOLD)
    checks = [
        ("01", "Drawing / sample", "Revision, 2D / 3D file or reference sample."),
        ("02", "Material", "Grade, compound, hardness or approved equivalent."),
        ("03", "Quantity", "Order quantity and expected repeat / batch needs."),
        ("04", "Operating conditions", "Media, temperature, load, movement and environment."),
        ("05", "Fit & finish", "Dimensions, tolerance, surface and mating details."),
        ("06", "Acceptance & delivery", "Inspection, records, packing, destination and timing."),
    ]
    gx = 9
    gw = (CONTENT_W - gx) / 2
    gh = 55
    for idx, (num, title_value, detail) in enumerate(checks):
        row, col = divmod(idx, 2)
        x = MARGIN + col * (gw + gx)
        y = 463 + row * (gh + 7)
        card(c, x, y, gw, gh, bg=WHITE, border=LINE, radius=2)
        text(c, num, x + 10, y + 8, 8, RED, FONT_MONO_BOLD)
        text(c, title_value, x + 34, y + 6, 8.3, INK, FONT_BOLD)
        paragraph(c, detail, x + 34, y + 23, gw - 45, size=6.9, leading=9.2, color=MUTED)

    rect(c, MARGIN, 657, CONTENT_W, 102, fill=RED_PALE, radius=3)
    label(c, "A NOTE ON SPECIFICATIONS", MARGIN + 14, 672, color=RED, size=6.2)
    paragraph(
        c,
        "This guide is not a technical datasheet. It does not set universal size limits, tolerances, material operating ranges, certifications or compliance claims. Confirm part-specific requirements against the approved drawing, sample and quotation.",
        MARGIN + 14,
        691,
        CONTENT_W - 28,
        size=8.1,
        leading=11.5,
        color=INK,
    )
    c.showPage()


def page_quality(c: canvas.Canvas) -> None:
    bookmark(c, "quality", "Quality, quotation and delivery")
    page_base(c, "PROJECT FLOW  /  05", 9)
    page_heading(
        c,
        "FROM REQUIREMENT TO DISPATCH",
        "Build clarity into every order.",
        "The scope is agreed before production: what is being made, how it will be checked and how delivery will be coordinated.",
        title_size=24,
    )

    steps = [
        ("01", "Enquire", "Send a drawing, sample and application details."),
        ("02", "Review", "Confirm material, geometry, quantity and interfaces."),
        ("03", "Quote", "Agree price, schedule, finish and inspection scope."),
        ("04", "Produce", "Manufacture to the approved specification."),
        ("05", "Coordinate", "Verify agreed requirements and plan dispatch."),
    ]
    xgap = 8
    sw = (CONTENT_W - 4 * xgap) / 5
    top = 186
    # Connecting line sits behind the number markers.
    line(c, MARGIN + 17, top + 17, W - MARGIN - 17, top + 17, SAGE_DARK, 2)
    for i, (num, title_value, detail) in enumerate(steps):
        x = MARGIN + i * (sw + xgap)
        dot(c, x + 17, top + 7, 10, RED if i == 0 else GREEN)
        text(c, num, x + 17, top + 8, 6.2, WHITE, FONT_MONO_BOLD, align="center")
        text(c, title_value, x, top + 37, 9.1, INK, FONT_BOLD)
        paragraph(c, detail, x, top + 57, sw - 4, size=7.3, leading=10.2, color=MUTED)

    # Two practical assurance panels.
    card(c, MARGIN, 326, 247, 203, bg=WHITE, border=LINE, radius=3)
    label(c, "QUALITY & INSPECTION", MARGIN + 15, 343, color=RED, size=6.5)
    text(c, "Acceptance is part of the brief.", MARGIN + 15, 364, 12.5, INK, FONT_BOLD)
    paragraph(
        c,
        "Share the approved drawing revision, critical dimensions, finish expectations and any documentation required. The available inspection scope, method and acceptance criteria are reviewed and confirmed during quotation.",
        MARGIN + 15,
        389,
        217,
        size=8.1,
        leading=11.6,
        color=MUTED,
    )
    y = 459
    for item in ["Dimensional and material requirements", "Requested records; availability confirmed in quote"]:
        y = draw_bullet(c, item, MARGIN + 15, y, 217, size=7.1, color=INK)
        y += 5

    right_x = MARGIN + 264
    card(c, right_x, 326, 247, 203, bg=SAGE, border=SAGE, radius=3)
    label(c, "DELIVERY COORDINATION", right_x + 15, 343, color=GREEN, size=6.5)
    text(c, "Timing follows the project scope.", right_x + 15, 364, 12.5, INK, FONT_BOLD)
    paragraph(
        c,
        "Destination, packing, dispatch method and schedule are confirmed in the quotation. Courier transit estimates, where applicable, begin after dispatch and are separate from manufacturing lead time.",
        right_x + 15,
        389,
        217,
        size=8.1,
        leading=11.6,
        color=MUTED,
    )
    y = 459
    for item in ["Destination coverage and freight cost", "Required date and project schedule"]:
        y = draw_bullet(c, item, right_x + 15, y, 217, size=7.1, color=INK, marker=GREEN)
        y += 5

    rect(c, MARGIN, 560, CONTENT_W, 152, fill=DARK_2, radius=3)
    label(c, "WHAT YOUR ENQUIRY SHOULD RESOLVE", MARGIN + 16, 577, color="#E8B0A8", size=6.3)
    paragraph(
        c,
        "Part definition  ·  material / grade  ·  quantity  ·  process or finish  ·  inspection / documentation  ·  agreed schedule  ·  delivery destination",
        MARGIN + 16,
        598,
        CONTENT_W - 32,
        size=10,
        leading=15,
        color=WHITE,
        font=FONT_BOLD,
    )
    paragraph(
        c,
        "Certification, tolerance and operating-limit claims are not assumed. Share project-specific requirements so they can be reviewed before a commitment is made.",
        MARGIN + 16,
        644,
        CONTENT_W - 32,
        size=8.1,
        leading=11.6,
        color="#DFE5DF",
    )
    c.showPage()


def draw_qr(c: canvas.Canvas, x: float, top: float, size: float) -> None:
    drawing = createBarcodeDrawing(
        "QR",
        value=WHATSAPP_URL,
        barWidth=size,
        barHeight=size,
        barLevel="H",
    )
    renderPDF.draw(drawing, c, x, H - top - size)


def page_contact(c: canvas.Canvas) -> None:
    bookmark(c, "contact", "Request a quotation")
    rect(c, 0, 0, W, H, fill=DARK)
    rect(c, 0, 0, W, 8, fill=RED)
    logo(c, 42, 30, 174, dark=True)
    label(c, "S SQUARE ENGINEERING SERVICES  /  COIMBATORE", 42, 106, color="#E8A4A4", size=6.8)
    paragraph(
        c,
        "Have a part<br/>to quote?",
        42,
        134,
        293,
        size=29,
        leading=35,
        color=WHITE,
        font=FONT_BOLD,
        markup=True,
    )
    paragraph(
        c,
        "Share a drawing, 3D model or sample. Include what the part needs to do, how many you need and where it needs to go.",
        43,
        221,
        286,
        size=9.6,
        leading=14.3,
        color="#D4DBD5",
    )

    # WhatsApp QR block, intentionally high contrast and labelled.
    rect(c, 369, 125, 184, 211, fill=WHITE, radius=4)
    draw_qr(c, 402, 139, 118)
    label(c, "SCAN TO CHAT ON WHATSAPP", 461, 270, color=GREEN, size=6.1)
    text(c, "Request a project quote", 461, 289, 8.1, INK, FONT_BOLD, align="center")
    url_link(c, WHATSAPP_URL, 369, 125, 184, 211)

    line(c, 42, 381, W - 42, 381, "#45534D", 0.8)
    label(c, "CONTACT", 42, 401, color="#E8A4A4", size=6.5)
    text(c, PHONE, 42, 422, 11, WHITE, FONT_BOLD)
    url_link(c, PHONE_LINK, 42, 418, 160, 20)
    text(c, SALES_EMAIL, 42, 451, 9.3, "#F1F0E8", FONT_REGULAR)
    url_link(c, f"mailto:{SALES_EMAIL}", 42, 447, 190, 18)
    text(c, INFO_EMAIL, 42, 474, 9.3, "#F1F0E8", FONT_REGULAR)
    url_link(c, f"mailto:{INFO_EMAIL}", 42, 470, 190, 18)
    text(c, "www.ssquareengg.com", 42, 497, 9.3, "#F1F0E8", FONT_REGULAR)
    url_link(c, WEBSITE, 42, 493, 190, 18)

    label(c, "VISIT", 315, 401, color="#E8A4A4", size=6.5)
    for i, address in enumerate(ADDRESS_LINES):
        text(c, address, 315, 422 + i * 17, 8.3, "#F1F0E8", FONT_REGULAR)
    text(c, "Monday–Saturday", 315, 478, 7.1, "#C2CCC4", FONT_MONO)

    rect(c, 42, 549, CONTENT_W, 159, fill=DARK_2, stroke="#45534D", radius=3)
    label(c, "FOR A FASTER REVIEW", 58, 566, color="#E8A4A4", size=6.5)
    checklist = [
        ("Drawing / sample", "with revision or key dimensions"),
        ("Material & quantity", "grade / compound and expected batch"),
        ("Application", "media, load, temperature or movement"),
        ("Finish & acceptance", "surface, inspection and documents"),
        ("Delivery", "destination and required date"),
    ]
    col_xs = [58, 313]
    for idx, (title_value, detail) in enumerate(checklist):
        col, row = divmod(idx, 3)
        x = col_xs[col]
        y = 592 + row * 31
        dot(c, x + 3, y + 3, 2.5, RED)
        text(c, title_value, x + 11, y - 3, 7.7, WHITE, FONT_BOLD)
        text(c, detail, x + 11, y + 11, 6.7, "#CAD3CB", FONT_REGULAR)

    line(c, 42, 747, W - 42, 747, "#45534D", 0.8)
    paragraph(
        c,
        "All product visuals in this guide are illustrative. Confirm exact material, dimensions, tolerance, finish, inspection and delivery requirements against an approved drawing/sample and quotation.",
        42,
        764,
        CONTENT_W,
        size=7.0,
        leading=10,
        color="#BFC9C1",
    )
    text(c, "PRODUCT & CAPABILITY GUIDE  ·  DECEMBER 2026", 42, 807, 6.5, "#8F9B92", FONT_MONO)
    c.showPage()


def build(output: Path) -> None:
    register_fonts()
    output.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output), pagesize=A4, pageCompression=1)
    c.setTitle("S Square Engineering Services | Product & Capability Guide")
    c.setAuthor("S Square Engineering Services")
    c.setSubject("Custom rubber, steel and aluminium components made to drawing or sample")
    c.setKeywords("S Square, Coimbatore, rubber, steel, aluminium, engineering, components")
    c.setCreator("S Square Engineering Services")

    make_cover(c)
    page_company(c)
    page_range_overview(c)
    page_rubber(c)
    page_compounds(c)
    page_steel(c)
    page_aluminium(c)
    page_selection_guide(c)
    page_quality(c)
    page_contact(c)

    c.save()
    print(f"Created {output} ({output.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_DEFAULT,
        help=f"output PDF path (default: {OUTPUT_DEFAULT})",
    )
    args = parser.parse_args()
    build(args.output.expanduser().resolve())


if __name__ == "__main__":
    main()
