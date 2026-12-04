#!/usr/bin/env python3
"""Build the S Square industrial catalogue from the supplied source materials.

Usage:
    python scripts/build_ssquare_catalogue.py

Requires Pillow and ReportLab. Space Grotesk and DejaVu Sans Mono are bundled
with their licenses in scripts/fonts; source images are documented in
scripts/catalogue_assets.
"""

from __future__ import annotations

import argparse
import html
import io
from pathlib import Path

from PIL import Image, ImageOps
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import createBarcodeDrawing
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "scripts" / "catalogue_assets"
BRAND = ROOT / "frontend" / "public" / "images"
OUTPUT_DEFAULT = ROOT / "docs" / "SSquare-Product-Catalogue-2026.pdf"

W, H = A4
MARGIN = 36
CONTENT_W = W - MARGIN * 2
PAGE_COUNT = 8

# A standalone print identity: charcoal, off-white, lime, cobalt and orange.
# This is not the website's palette or page layout.
BLACK = "#111316"
BLACK_2 = "#20242A"
WHITE = "#FFFFFF"
OFFWHITE = "#F6F7F4"
LIME = "#D9F23F"
COBALT = "#3048FF"
ORANGE = "#F15B35"
BLUE_PALE = "#E8ECFF"
LIME_PALE = "#F1F8C9"
GRAY = "#65717C"
DARK_GRAY = "#333B43"
LINE = "#D8DDE1"
LIGHT = "#EEF1F3"

FONT_REG = "SpaceGrotesk"
FONT_BOLD = "SpaceGrotesk-Bold"
FONT_MONO = "SS-Mono"
FONT_MONO_BOLD = "SS-Mono-Bold"

PHONE = "+91 75300 80040"
PHONE_LINK = "tel:+917530080040"
SALES_EMAIL = "sales@ssquareengg.com"
INFO_EMAIL = "info@ssquareengg.com"
WEBSITE = "https://www.ssquareengg.com"
WHATSAPP_URL = (
    "https://wa.me/917530080040?text="
    "Hello%20S%20Square%20Engineering%20Services%2C%20I%20would%20like%20to%20request%20a%20quote."
)
ADDRESS = [
    "58, Jeganathapuram, Avarampalayam Road",
    "Peelamedu, Coimbatore 641004",
    "Tamil Nadu, India",
]


def register_fonts() -> None:
    font_dir = ROOT / "scripts" / "fonts"
    required = [
        font_dir / "SpaceGrotesk-Regular.ttf",
        font_dir / "SpaceGrotesk-Bold.ttf",
        font_dir / "DejaVuSansMono.ttf",
        font_dir / "DejaVuSansMono-Bold.ttf",
    ]
    if not all(path.exists() for path in required):
        raise RuntimeError("Catalogue fonts are missing; see scripts/fonts.")
    pdfmetrics.registerFont(TTFont(FONT_REG, str(required[0])))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, str(required[1])))
    pdfmetrics.registerFont(TTFont(FONT_MONO, str(required[2])))
    pdfmetrics.registerFont(TTFont(FONT_MONO_BOLD, str(required[3])))
    pdfmetrics.registerFontFamily(
        FONT_REG,
        normal=FONT_REG,
        bold=FONT_BOLD,
        italic=FONT_REG,
        boldItalic=FONT_BOLD,
    )


def color(value: str):
    return HexColor(value)


def box(
    c: canvas.Canvas,
    x: float,
    top: float,
    width: float,
    height: float,
    fill: str | None = None,
    stroke: str | None = None,
    line_width: float = 0.7,
) -> None:
    c.saveState()
    c.setLineWidth(line_width)
    if fill:
        c.setFillColor(color(fill))
    if stroke:
        c.setStrokeColor(color(stroke))
    else:
        c.setStrokeColor(color(fill or WHITE))
    c.rect(x, H - top - height, width, height, fill=1 if fill else 0, stroke=1 if stroke else 0)
    c.restoreState()


def rule(
    c: canvas.Canvas,
    x1: float,
    top1: float,
    x2: float,
    top2: float,
    ink: str = LINE,
    width: float = 0.7,
) -> None:
    c.saveState()
    c.setStrokeColor(color(ink))
    c.setLineWidth(width)
    c.line(x1, H - top1, x2, H - top2)
    c.restoreState()


def text(
    c: canvas.Canvas,
    value: str,
    x: float,
    top: float,
    size: float = 9,
    ink: str = BLACK,
    font: str = FONT_REG,
    align: str = "left",
) -> None:
    c.saveState()
    c.setFillColor(color(ink))
    c.setFont(font, size)
    baseline = H - top - size
    if align == "right":
        c.drawRightString(x, baseline, value)
    elif align == "center":
        c.drawCentredString(x, baseline, value)
    else:
        c.drawString(x, baseline, value)
    c.restoreState()


def para(
    c: canvas.Canvas,
    value: str,
    x: float,
    top: float,
    width: float,
    size: float = 8.6,
    leading: float | None = None,
    ink: str = GRAY,
    font: str = FONT_REG,
    markup: bool = False,
    align: int = TA_LEFT,
) -> float:
    raw = value if markup else html.escape(value)
    raw = raw.replace("\n", "<br/>")
    style = ParagraphStyle(
        name="ssquare-copy",
        fontName=font,
        fontSize=size,
        leading=leading or size * 1.37,
        textColor=color(ink),
        alignment=align,
        spaceBefore=0,
        spaceAfter=0,
        allowWidows=0,
        allowOrphans=0,
        splitLongWords=1,
    )
    p = Paragraph(raw, style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, H - top - height)
    return top + height


def label(c: canvas.Canvas, value: str, x: float, top: float, ink: str = COBALT, size: float = 6.5) -> None:
    text(c, value.upper(), x, top, size, ink, FONT_MONO_BOLD)


def dot(c: canvas.Canvas, x: float, top: float, r: float, ink: str = LIME) -> None:
    c.saveState()
    c.setFillColor(color(ink))
    c.circle(x, H - top - r, r, fill=1, stroke=0)
    c.restoreState()


def logo(c: canvas.Canvas, x: float, top: float, width: float, dark: bool = False) -> None:
    path = BRAND / ("ssquare-logo-dark.png" if dark else "ssquare-logo.png")
    with Image.open(path) as im:
        height = width * im.height / im.width
    c.drawImage(str(path), x, H - top - height, width=width, height=height, mask="auto", preserveAspectRatio=True)


def image_box(
    c: canvas.Canvas,
    path: Path,
    x: float,
    top: float,
    width: float,
    height: float,
    *,
    caption: str | None = None,
    centering: tuple[float, float] = (0.5, 0.5),
    background: str = WHITE,
    stroke: str | None = None,
) -> None:
    if not path.exists():
        box(c, x, top, width, height, LIGHT, stroke or LINE)
        text(c, "IMAGE NOT FOUND", x + 10, top + height / 2, 7, GRAY, FONT_MONO)
        return
    cap_h = 19 if caption else 0
    image_h = height - cap_h
    target = (max(2, int(width * 2.2)), max(2, int(image_h * 2.2)))
    with Image.open(path) as source:
        rgba = source.convert("RGBA")
        matte = Image.new("RGBA", rgba.size, color=background)
        matte.alpha_composite(rgba)
        fitted = ImageOps.fit(
            matte.convert("RGB"),
            target,
            method=Image.Resampling.LANCZOS,
            centering=centering,
        )
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=92, optimize=True)
        buf.seek(0)
        c.drawImage(ImageReader(buf), x, H - top - image_h, width=width, height=image_h)
    if caption:
        box(c, x, top + image_h, width, cap_h, BLACK)
        dot(c, x + 10, top + image_h + 6.8, 2.1, LIME)
        text(c, caption.upper(), x + 17, top + image_h + 5, 5.7, WHITE, FONT_MONO_BOLD)
    if stroke:
        c.saveState()
        c.setStrokeColor(color(stroke))
        c.setLineWidth(0.7)
        c.rect(x, H - top - height, width, height, fill=0, stroke=1)
        c.restoreState()


def tag(c: canvas.Canvas, value: str, x: float, top: float, *, fill: str = LIME_PALE, ink: str = BLACK, size: float = 6.5, pad: float = 8, height: float = 19) -> float:
    width = pdfmetrics.stringWidth(value, FONT_BOLD, size) + pad * 2
    box(c, x, top, width, height, fill)
    text(c, value, x + pad, top + (height - size) / 2 - 0.2, size, ink, FONT_BOLD)
    return width


def bullet(c: canvas.Canvas, value: str, x: float, top: float, width: float, *, size: float = 7.6, ink: str = BLACK, accent: str = COBALT) -> float:
    box(c, x, top + 4, 4.3, 4.3, accent)
    return para(c, value, x + 12, top, width - 12, size=size, leading=size * 1.32, ink=ink)


def card(c: canvas.Canvas, x: float, top: float, width: float, height: float, title: str, detail: str, *, index: str | None = None, accent: str = COBALT, fill: str = WHITE, title_size: float = 8.7, copy_size: float = 7.1) -> None:
    box(c, x, top, width, height, fill, LINE)
    box(c, x, top, 4, height, accent)
    if index:
        label(c, index, x + 11, top + 9, accent, 5.8)
        title_top = top + 22
    else:
        title_top = top + 10
    text(c, title, x + 11, title_top, title_size, BLACK, FONT_BOLD)
    para(c, detail, x + 11, title_top + 17, width - 22, size=copy_size, leading=copy_size * 1.34, ink=GRAY)


def header(c: canvas.Canvas, section: str, page: int, *, dark: bool = False) -> None:
    fore = WHITE if dark else BLACK
    rule_color = "#4C535B" if dark else LINE
    text(c, "S SQUARE  /  INDUSTRIAL CATALOGUE", MARGIN, 20, 6.1, fore, FONT_MONO_BOLD)
    text(c, section.upper(), W - MARGIN, 20, 6.1, LIME if dark else COBALT, FONT_MONO, align="right")
    rule(c, MARGIN, 45, W - MARGIN, 45, rule_color, 0.65)
    box(c, MARGIN, 44, 42, 2, LIME if dark else COBALT)
    rule(c, MARGIN, 806, W - MARGIN, 806, rule_color, 0.65)
    text(c, "S SQUARE ENGINEERING SERVICES  ·  COIMBATORE", MARGIN, 815, 5.8, "#AAB3BB" if dark else GRAY, FONT_MONO)
    text(c, f"{page:02d}  /  {PAGE_COUNT:02d}", W - MARGIN, 815, 5.8, "#AAB3BB" if dark else GRAY, FONT_MONO, align="right")


def page_start(c: canvas.Canvas, key: str, outline_title: str, section: str, page: int, *, bg: str = OFFWHITE, dark: bool = False) -> None:
    c.bookmarkPage(key)
    c.addOutlineEntry(outline_title, key, level=0, closed=False)
    box(c, 0, 0, W, H, BLACK if dark else bg)
    header(c, section, page, dark=dark)


def heading(c: canvas.Canvas, kicker: str, title: str, deck: str | None = None, *, top: float = 69, size: float = 24, width: float = CONTENT_W, accent: str = COBALT) -> float:
    label(c, kicker, MARGIN, top, accent, 6.4)
    title_top = top + 15
    end = para(c, title, MARGIN, title_top, width, size=size, leading=size * 1.13, ink=BLACK, font=FONT_BOLD)
    if deck:
        end = para(c, deck, MARGIN, end + 6, width, size=8.3, leading=11.3, ink=GRAY)
    return end


def draw_qr(c: canvas.Canvas, x: float, top: float, size: float) -> None:
    drawing = createBarcodeDrawing("QR", value=WHATSAPP_URL, barWidth=size, barHeight=size, barLevel="H")
    renderPDF.draw(drawing, c, x, H - top - size)


def cover(c: canvas.Canvas) -> None:
    box(c, 0, 0, W, H, BLACK)
    box(c, 0, 0, 8, H, LIME)
    # A high-contrast cover built around S Square's three material divisions.
    logo(c, 36, 28, 164, dark=True)
    text(c, "CUSTOM COMPONENTS  /  2026", W - MARGIN, 37, 6.3, LIME, FONT_MONO, align="right")
    label(c, "S SQUARE  /  RUBBER + STEEL + ALUMINIUM", 36, 108, "#B8C3CD", 6.1)
    para(c, "RUBBER.<br/>STEEL.<br/>ALUMINIUM.", 36, 142, 258, size=37, leading=42, ink=WHITE, font=FONT_BOLD, markup=True)
    box(c, 36, 276, 48, 4, LIME)
    para(
        c,
        "Custom-made industrial components, shaped around your application.",
        36,
        296,
        253,
        size=9,
        leading=13.2,
        ink="#D8E0E5",
    )
    label(c, "S SQUARE ENGINEERING SERVICES  /  COIMBATORE, INDIA", 36, 354, COBALT, 5.9)

    image_box(
        c,
        ASSETS / "ssquare-turning.jpeg",
        316,
        96,
        243,
        236,
        caption="S SQUARE  /  MANUFACTURING PROFILE",
        centering=(0.52, 0.5),
        stroke="#4A5058",
    )
    image_box(
        c,
        ASSETS / "ssquare-steel.png",
        316,
        344,
        118,
        137,
        caption="STEEL  /  COMPONENTS",
        centering=(0.5, 0.5),
        stroke="#4A5058",
    )
    image_box(
        c,
        ASSETS / "ssquare-aluminium.png",
        441,
        344,
        118,
        137,
        caption="ALUMINIUM  /  TOOLING",
        centering=(0.5, 0.5),
        stroke="#4A5058",
    )

    category_cards = [
        ("01", "RUBBER COMPONENTS", "Seals · molded forms · custom parts", LIME),
        ("02", "STEEL COMPONENTS", "Machined · fabricated · assemblies", COBALT),
        ("03", "ALUMINIUM PARTS", "Profiles · sheets · tooling", ORANGE),
    ]
    gap = 8
    cw = (CONTENT_W - 2 * gap) / 3
    for i, (num, title_value, detail, accent) in enumerate(category_cards):
        x = MARGIN + i * (cw + gap)
        box(c, x, 536, cw, 91, BLACK_2, "#434B54")
        label(c, num, x + 11, 548, accent, 6)
        text(c, title_value, x + 11, 567, 7.4, WHITE, FONT_BOLD)
        para(c, detail, x + 11, 585, cw - 22, size=6.7, leading=8.8, ink="#BFC8CE")
    text(c, "CUSTOM MANUFACTURE AND SUPPLY  /  COIMBATORE, INDIA", 36, 655, 5.8, "#AAB3BB", FONT_MONO)
    text(c, "SSQUAREENGG.COM", W - MARGIN, 655, 5.8, "#AAB3BB", FONT_MONO, align="right")
    c.linkURL(WEBSITE, (W - 145, H - 651 - 12, W - MARGIN, H - 651), relative=0, thickness=0)
    c.showPage()

def page_company(c: canvas.Canvas) -> None:
    page_start(c, "company", "S Square Engineering Services", "COMPANY PROFILE", 2)
    heading_bottom = heading(
        c,
        "S SQUARE ENGINEERING SERVICES",
        "Manufacturing and supply, built around the part.",
        "S Square is a custom manufacturer and supplier specializing in rubber, steel and aluminium products for industrial, commercial and OEM clients.",
        size=23,
    )

    intro_top = heading_bottom + 10
    first_copy_bottom = para(
        c,
        "The company profile describes a project-led approach: combine manufacturing capability and technical review to shape components for specific operating requirements. Share a drawing, model or physical sample to start a requirement review.",
        MARGIN,
        intro_top,
        290,
        size=8.7,
        leading=12.4,
        ink=BLACK,
    )
    para(
        c,
        "The goal is a long-term manufacturing relationship—not a generic catalogue promise. Part definition, material, inspection needs and delivery scope are confirmed for each enquiry.",
        MARGIN,
        first_copy_bottom + 16,
        290,
        size=8.1,
        leading=11.4,
        ink=GRAY,
    )
    image_box(
        c,
        ASSETS / "ssquare-turning.jpeg",
        355,
        intro_top - 2,
        204,
        206,
        caption="S SQUARE PROFILE  /  REFERENCE IMAGE",
        centering=(0.52, 0.5),
    )

    lanes = [
        ("01", "RUBBER", "Molded, sealed and bonded parts", LIME),
        ("02", "STEEL", "Machined and fabricated components", COBALT),
        ("03", "ALUMINIUM", "Profiles, machined parts and tooling", ORANGE),
    ]
    gap = 9
    cw = (CONTENT_W - gap * 2) / 3
    for i, (num, title_value, detail, accent) in enumerate(lanes):
        x = MARGIN + i * (cw + gap)
        box(c, x, 400, cw, 105, WHITE, LINE)
        box(c, x, 400, cw, 5, accent)
        label(c, num + "  /  DIVISION", x + 12, 417, accent, 5.9)
        text(c, title_value, x + 12, 437, 12, BLACK, FONT_BOLD)
        para(c, detail, x + 12, 462, cw - 24, size=7.2, leading=9.4, ink=GRAY)

    box(c, MARGIN, 530, CONTENT_W, 205, BLACK, BLACK)
    label(c, "CATALOGUE MAP", MARGIN + 17, 548, LIME, 6)
    index = [
        ("P03", "Rubber components"),
        ("P04", "Steel parts and structures"),
        ("P05", "Aluminium parts and profiles"),
        ("P06", "How we work"),
        ("P07", "Enquiry brief"),
        ("P08", "Contact S Square"),
    ]
    for i, (page_ref, description) in enumerate(index):
        y = 570 + i * 25
        label(c, page_ref, MARGIN + 17, y, LIME if i == 0 else "#97A4AE", 5.8)
        text(c, description, MARGIN + 105, y - 2, 8.2, WHITE, FONT_BOLD)
        if i < len(index) - 1:
            rule(c, MARGIN + 105, y + 20, W - MARGIN - 17, y + 20, "#414950", 0.55)
    c.showPage()


def page_rubber(c: canvas.Canvas) -> None:
    page_start(c, "rubber", "S Square rubber products", "S SQUARE / RUBBER", 3)
    heading_bottom = heading(
        c,
        "CUSTOM COMPONENTS  /  01",
        "Rubber parts for sealing, movement and protection.",
        "Representative forms from the supplied S Square profile. Final compound and availability are confirmed for the application.",
        size=22,
    )
    layout_top = max(154, heading_bottom + 8)
    image_box(
        c,
        ASSETS / "ssquare-rubber.jpeg",
        MARGIN,
        layout_top,
        206,
        300,
        caption="PROFILE IMAGE  /  ILLUSTRATIVE REFERENCE",
        centering=(0.52, 0.5),
    )
    rx = 263
    gap = 8
    cw = (CONTENT_W - 206 - 16 - gap) / 2
    rubber_families = [
        ("GASKETS + WASHERS", "Flange, enclosure and custom-cut forms."),
        ("O-RINGS + SEALS", "Static, rotary and application profiles."),
        ("DIAPHRAGMS", "Flexible components for industrial applications."),
        ("MOLDED PARTS", "Boots, bellows, grommets and OEM shapes."),
        ("SHEETS + CORDS", "Industrial sheet and extruded cord formats."),
        ("BONDED PARTS", "Example configurations; compound and bond interface need review."),
    ]
    for i, (name, detail) in enumerate(rubber_families):
        row, col_idx = divmod(i, 2)
        card(c, rx + col_idx * (cw + gap), layout_top + row * 74, cw, 65, name, detail, index=f"R{i+1:02d}", accent=LIME, copy_size=6.5)

    label(c, "APPLICATION FOCUS", rx, 392, COBALT, 5.9)
    focus_areas = ["Sealing", "Movement", "Protection", "Isolation", "Assembly", "Custom form"]
    x = rx
    y = 412
    for i, focus in enumerate(focus_areas):
        width = tag(c, focus, x, y, fill=LIME_PALE if i % 2 == 0 else LIGHT, ink=BLACK, size=6.2, pad=6, height=18)
        x += width + 6
        if i == 2:
            x = rx
            y = 436
    box(c, rx, 471, W - MARGIN - rx, 96, BLUE_PALE)
    label(c, "BONDING OPTIONS", rx + 12, 484, COBALT, 5.8)
    para(
        c,
        "For bonded-part enquiries, share the metal insert, rubber compound, surface preparation, interface and operating conditions; confirm capability and availability with the quotation.",
        rx + 12,
        503,
        W - MARGIN - rx - 24,
        size=7.3,
        leading=10.0,
        ink=BLACK,
    )
    box(c, MARGIN, 596, CONTENT_W, 119, BLACK)
    label(c, "SELECTION INPUTS", MARGIN + 15, 612, LIME, 5.9)
    text(c, "Part function  /  application  /  material  /  finish  /  inspection  /  project scope", MARGIN + 15, 636, 8.3, WHITE, FONT_BOLD)
    para(c, "Material, form and acceptance requirements are confirmed for the specific application.", MARGIN + 15, 664, CONTENT_W - 30, size=7.2, leading=9.6, ink="#D1D9DF")
    c.showPage()


def page_steel(c: canvas.Canvas) -> None:
    page_start(c, "steel", "S Square steel products", "S SQUARE / STEEL", 4)
    heading_bottom = heading(
        c,
        "CUSTOM COMPONENTS  /  02",
        "Steel parts for custom assemblies and equipment.",
        "The profile and component range describe custom steel parts, fabricated structures and OEM sub-assemblies.",
        size=21.5,
    )
    image_top = max(151, heading_bottom + 8)
    image_box(
        c,
        ASSETS / "ssquare-steel.png",
        MARGIN,
        image_top,
        CONTENT_W,
        214,
        caption="PROFILE IMAGE  /  REPRESENTATIVE COMPONENTS",
        centering=(0.5, 0.52),
    )
    product_groups = [
        ("01  /  MACHINED PARTS", "Shafts, sleeves, collars, pins and other drawing-defined forms."),
        ("02  /  FABRICATED STRUCTURES", "Brackets, mounts, frames and supports for the specified assembly."),
        ("03  /  OEM COMPONENTS", "Custom components made to an approved drawing or sample."),
        ("04  /  SPECIAL-PURPOSE", "Assemblies and parts defined by the project requirement."),
    ]
    gap = 8
    cw = (CONTENT_W - gap) / 2
    for i, (title_value, detail) in enumerate(product_groups):
        row, col_idx = divmod(i, 2)
        x = MARGIN + col_idx * (cw + gap)
        y = image_top + 238 + row * 75
        box(c, x, y, cw, 65, WHITE, LINE)
        label(c, title_value, x + 12, y + 10, COBALT, 5.7)
        para(c, detail, x + 12, y + 28, cw - 24, size=7.0, leading=9.4, ink=BLACK)

    label(c, "SPECIFY AT QUOTE", MARGIN, 548, COBALT, 5.8)
    tags = ["Grade / standard", "Section / form", "Finish / treatment", "Load / corrosion"]
    x = MARGIN
    for value in tags:
        width = tag(c, value, x, 568, fill=LIGHT, ink=BLACK, size=6.5, pad=8, height=20)
        x += width + 7
    box(c, MARGIN, 614, CONTENT_W, 89, LIME_PALE)
    label(c, "QUOTE REVIEW", MARGIN + 13, 628, BLACK, 5.8)
    para(c, "Grade, load, corrosion exposure, heat, mating parts, finish and inspection needs should be defined against the approved drawing or sample.", MARGIN + 13, 647, CONTENT_W - 26, size=7.8, leading=10.7, ink=BLACK)
    c.showPage()


def page_aluminium(c: canvas.Canvas) -> None:
    page_start(c, "aluminium", "S Square aluminium products", "S SQUARE / ALUMINIUM", 5)
    heading(
        c,
        "CUSTOM COMPONENTS  /  03",
        "Aluminium parts, profiles and tooling.",
        "The supplied company profile shows aluminium profiles, sheets and machined components, alongside tooling examples.",
        size=24,
    )
    image_box(
        c,
        ASSETS / "ssquare-aluminium.png",
        MARGIN,
        151,
        226,
        284,
        caption="PROFILE IMAGE  /  REPRESENTATIVE TOOLING",
        centering=(0.5, 0.52),
    )
    right_x = 281
    items = [
        ("MACHINED COMPONENTS", "Housings, blocks, brackets and custom parts to drawing."),
        ("DIE MOLDS + CAVITIES", "Tooling designed to an approved model or sample."),
        ("PROFILES + SECTIONS", "Channels, guides and custom industrial profiles."),
        ("SHEETS + PLATES", "Plate forms for fixture bases and machine panels."),
        ("FIXTURE + OEM PARTS", "Bases, mounts and custom components defined by the project."),
    ]
    for i, (title_value, detail) in enumerate(items):
        card(c, right_x, 151 + i * 55, W - MARGIN - right_x, 48, title_value, detail, index=f"A{i+1:02d}", accent=COBALT, title_size=7.6, copy_size=6.3)
    box(c, MARGIN, 466, CONTENT_W, 91, BLACK)
    label(c, "SPECIFY MATERIAL + FINISH", MARGIN + 14, 480, LIME, 5.8)
    tag(c, "Alloy grade per drawing", MARGIN + 14, 502, fill=LIME, ink=BLACK, size=6.4, height=19)
    tag(c, "Stock form", MARGIN + 168, 502, fill="#343A42", ink=WHITE, size=6.4, height=19)
    tag(c, "Surface finish per brief", MARGIN + 277, 502, fill="#343A42", ink=WHITE, size=6.4, height=19)
    para(c, "Confirm stock, mounting interfaces, surface finish and inspection scope against the project brief.", MARGIN + 14, 532, CONTENT_W - 28, size=7, leading=9.2, ink="#D7DEE3")
    label(c, "DRAWING  /  MODEL  /  SAMPLE", MARGIN, 582, COBALT, 5.8)
    para(c, "To review aluminium work, share the application, mating components, functional surfaces, finish intent and project scope.", MARGIN, 601, CONTENT_W, size=8, leading=11, ink=BLACK)
    c.showPage()


def page_process(c: canvas.Canvas) -> None:
    page_start(c, "process", "How S Square works", "PROJECT APPROACH", 6)
    heading_bottom = heading(
        c,
        "FROM BRIEF TO COMPONENT",
        "A clear process. A part made for its purpose.",
        "S Square brings custom manufacturing and technical review together to shape components around each project requirement.",
        size=22,
    )
    steps = [
        ("01", "SHARE THE BRIEF", "Start with a drawing, model, sample or a note about the component's role.", LIME),
        ("02", "REVIEW THE APPLICATION", "Discuss the material, operating context and what the part needs to do.", COBALT),
        ("03", "PLAN THE APPROACH", "Clarify the suitable manufacturing route and the project scope.", ORANGE),
        ("04", "AGREE AND PROCEED", "Confirm the quotation, inspection expectations and delivery plan before work begins.", LIME),
    ]
    gap = 10
    cw = (CONTENT_W - gap) / 2
    card_top = max(154, heading_bottom + 12)
    card_h = 132
    row_gap = 14
    for i, (num, title_value, detail, accent) in enumerate(steps):
        row, col = divmod(i, 2)
        x = MARGIN + col * (cw + gap)
        y = card_top + row * (card_h + row_gap)
        card(c, x, y, cw, card_h, title_value, detail, index=num, accent=accent, title_size=9.0, copy_size=7.4)

    callout_top = card_top + 2 * (card_h + row_gap) + 8
    box(c, MARGIN, callout_top, CONTENT_W, 137, BLACK)
    label(c, "CUSTOM DOESN'T MEAN GUESSWORK", MARGIN + 15, callout_top + 17, LIME, 5.8)
    para(
        c,
        "Each requirement is reviewed before quotation. Material, manufacturing route, inspection expectations and delivery scope are discussed against the project brief—not assumed from a generic catalogue entry.",
        MARGIN + 15,
        callout_top + 41,
        CONTENT_W - 30,
        size=8.2,
        leading=11.5,
        ink=WHITE,
    )
    c.showPage()


def page_enquiry(c: canvas.Canvas) -> None:
    page_start(c, "enquiry", "Custom component enquiry", "PROJECT BRIEF", 7)
    heading(
        c,
        "BEFORE YOU SEND AN ENQUIRY",
        "A clear brief helps us find the right route.",
        "Use this checklist to organize a custom component enquiry. Project scope is agreed with S Square before quotation.",
        size=22,
    )

    routes = [
        (
            "RUBBER COMPONENTS",
            LIME,
            ["Drawing / model / sample", "Gasket, seal, molded or other form", "Application and mating context", "Material preference or grade", "Finish and project scope"],
        ),
        (
            "STEEL PARTS",
            COBALT,
            ["Drawing / model / sample", "Component's role in the assembly", "Material grade or standard", "Machining or fabrication needs", "Finish and inspection expectations"],
        ),
        (
            "ALUMINIUM PARTS",
            ORANGE,
            ["Profile, sheet, machined or tooling part", "Drawing / model / sample", "Application and mating components", "Alloy and finish preference", "Project scope and delivery plan"],
        ),
    ]
    gap = 8
    cw = (CONTENT_W - 2 * gap) / 3
    for i, (title_value, accent, items) in enumerate(routes):
        x = MARGIN + i * (cw + gap)
        box(c, x, 154, cw, 340, WHITE, LINE)
        box(c, x, 154, cw, 38, accent)
        text(c, title_value, x + 11, 166, 6.5, BLACK if accent != COBALT else WHITE, FONT_MONO_BOLD)
        y = 211
        for item in items:
            y = bullet(c, item, x + 12, y, cw - 24, size=7.1, ink=BLACK, accent=accent)
            y += 15
        rule(c, x + 12, 433, x + cw - 12, 433, LINE, 0.65)
        label(c, "ALSO INCLUDE", x + 12, 448, accent, 5.4)
        para(c, "Company / contact  ·  requested timeline  ·  delivery location", x + 12, 466, cw - 24, size=6.8, leading=9.1, ink=GRAY)

    box(c, MARGIN, 520, CONTENT_W, 131, BLACK)
    label(c, "QUOTATION BASIS", MARGIN + 15, 536, LIME, 5.8)
    para(
        c,
        "Material, manufacturing route, availability, inspection expectations, delivery and commercial terms are confirmed for each project. Product examples in this catalogue are representative; final scope is agreed at quotation.",
        MARGIN + 15,
        557,
        CONTENT_W - 30,
        size=8,
        leading=11.2,
        ink=WHITE,
    )
    text(c, "S SQUARE CUSTOM COMPONENTS  /  RUBBER · STEEL · ALUMINIUM", MARGIN, 681, 5.6, GRAY, FONT_MONO)
    c.showPage()


def page_contact(c: canvas.Canvas) -> None:
    page_start(c, "contact", "Contact S Square", "CONTACT / COIMBATORE", 8, bg=BLACK, dark=True)
    logo(c, MARGIN, 68, 178, dark=True)
    label(c, "S SQUARE ENGINEERING SERVICES", MARGIN, 136, LIME, 5.9)
    para(c, "Start with the drawing, the model or the product family.", MARGIN, 151, 310, size=20, leading=23, ink=WHITE, font=FONT_BOLD)
    para(c, "For a custom component, share a drawing, model or sample and tell us what the part needs to do.", MARGIN, 208, 325, size=8.4, leading=11.7, ink="#D1D9DF")

    label(c, "CALL", MARGIN, 280, LIME, 5.8)
    text(c, PHONE, MARGIN, 297, 11.5, WHITE, FONT_BOLD)
    c.linkURL(PHONE_LINK, (MARGIN, H - 295 - 20, MARGIN + 190, H - 295), relative=0, thickness=0)
    label(c, "EMAIL", MARGIN, 335, COBALT, 5.8)
    text(c, SALES_EMAIL, MARGIN, 353, 8.3, WHITE, FONT_REG)
    c.linkURL(f"mailto:{SALES_EMAIL}", (MARGIN, H - 351 - 18, MARGIN + 205, H - 351), relative=0, thickness=0)
    text(c, INFO_EMAIL, MARGIN, 377, 8.3, WHITE, FONT_REG)
    c.linkURL(f"mailto:{INFO_EMAIL}", (MARGIN, H - 375 - 18, MARGIN + 205, H - 375), relative=0, thickness=0)
    label(c, "ADDRESS", MARGIN, 433, LIME, 5.8)
    for i, value in enumerate(ADDRESS):
        text(c, value, MARGIN, 451 + i * 15, 7.2, WHITE, FONT_REG)
    text(c, "www.ssquareengg.com", MARGIN, 507, 7.7, "#D1D9DF", FONT_REG)
    c.linkURL(WEBSITE, (MARGIN, H - 505 - 18, MARGIN + 190, H - 505), relative=0, thickness=0)

    # QR card
    qx, qt, qw, qh = 377, 105, 182, 225
    box(c, qx, qt, qw, qh, WHITE, "#454C55")
    label(c, "SCAN  /  WHATSAPP", qx + 13, qt + 14, COBALT, 5.6)
    draw_qr(c, qx + 37, qt + 38, 108)
    text(c, "SQUARE ENQUIRY", qx + qw / 2, qt + 157, 7.3, BLACK, FONT_BOLD, align="center")
    text(c, "Open a chat with S Square", qx + qw / 2, qt + 176, 6.1, GRAY, FONT_MONO, align="center")
    c.linkURL(WHATSAPP_URL, (qx, H - qt - qh, qx + qw, H - qt), relative=0, thickness=0)

    box(c, 352, 364, 207, 154, BLACK_2, "#454C55")
    label(c, "S SQUARE COMPONENTS", 366, 379, LIME, 5.5)
    refs = ["Rubber parts and seals", "Steel parts and structures", "Aluminium profiles and components"]
    for i, value in enumerate(refs):
        dot(c, 369, 401 + i * 28, 2, [LIME, COBALT, ORANGE][i])
        para(c, value, 379, 397 + i * 28, 163, size=6.8, leading=8.8, ink=WHITE)

    para(
        c,
        "This catalogue summarizes S Square's supplied company profile. Product scope, materials, inspection expectations and delivery are agreed for each project. Confirm permission before reusing profile images.",
        MARGIN,
        602,
        CONTENT_W,
        size=6.7,
        leading=9.2,
        ink="#B9C3CA",
    )
    c.showPage()


def build(output: Path) -> None:
    register_fonts()
    output.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output), pagesize=A4, pageCompression=1)
    c.setTitle("S Square Engineering Services | Industrial Product Catalogue")
    c.setAuthor("S Square Engineering Services")
    c.setSubject("Custom rubber, steel and aluminium components")
    c.setKeywords("S Square, rubber, steel, aluminium, custom components, Coimbatore")
    c.setCreator("S Square Engineering Services")

    cover(c)
    page_company(c)
    page_rubber(c)
    page_steel(c)
    page_aluminium(c)
    page_process(c)
    page_enquiry(c)
    page_contact(c)
    c.save()
    print(f"Created {output} ({output.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT_DEFAULT, help=f"output path (default: {OUTPUT_DEFAULT})")
    args = parser.parse_args()
    build(args.output.expanduser().resolve())


if __name__ == "__main__":
    main()
