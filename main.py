#!/usr/bin/env python3
"""The Passport Page of a Country That Isn't There.

Draws, entirely with code (Pillow, no network, deterministic), an open
passport spread for the invented Republic of Caldara -- a small volcanic
island nation in the mid-Atlantic. Left page: visas/stamps. Right page:
the data page with a drawn portrait, bilingual fields, an endorsement
and a machine-readable zone with correct ICAO check digits.

Writes /output/entry.png (1024x726, well under 1 MiB).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 726
OUT = "/output/entry.png"

# --- palette: a working document, not a poster ---------------------------
PAPER = (245, 241, 232)
PAPER_EDGE = (216, 208, 189)
INK = (38, 36, 30)
INK_SOFT = (74, 70, 60)
LABEL = (110, 104, 88)
RULE = (150, 142, 120)
TEAL = (23, 84, 88)
TEAL_DARK = (16, 58, 62)
TEAL_FAINT = (214, 226, 222)
GOLD = (176, 138, 58)
STAMP_BLUE = (32, 62, 130)
STAMP_PURPLE = (104, 48, 120)
STAMP_RED = (168, 36, 30)
STAMP_TEAL = (16, 96, 92)
MRZ_STRIP = (238, 232, 218)

LIB = "/usr/share/fonts/truetype/liberation/"
DEJ = "/usr/share/fonts/truetype/dejavu/"


def font(kind, size):
    """kind: serif, serif_b, sans, sans_b, mono. Liberation first, DejaVu fallback."""
    names = {
        "serif": ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"],
        "serif_b": ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"],
        "serif_i": ["LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf"],
        "sans": ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
        "sans_b": ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
        "mono": ["LiberationMono-Regular.ttf", "DejaVuSansMono.ttf"],
    }
    for name in names[kind]:
        for base in (LIB, DEJ):
            path = os.path.join(base, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tracked(draw, xy, text, fnt, fill, spacing=2):
    """Draw text with letter-spacing; returns width used."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x - xy[0] - spacing


def text_w(draw, text, fnt, spacing=0):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=fnt) + spacing
    return w - spacing if text else 0


def center(draw, cx, y, text, fnt, fill, spacing=2):
    w = text_w(draw, text, fnt, spacing)
    tracked(draw, (cx - w / 2, y), text, fnt, fill, spacing)


# --- ICAO 9303 check digits ----------------------------------------------
def check_digit(s):
    weights = (7, 3, 1)
    total = 0
    for i, ch in enumerate(s):
        if ch == "<":
            v = 0
        elif ch.isdigit():
            v = int(ch)
        else:
            v = ord(ch) - 55  # A=10 ... Z=35
        total += v * weights[i % 3]
    return str(total % 10)


def mrz_lines():
    line1 = "P<CDA" + "MENDES" + "<<" + "ANA<LUCIA"
    line1 = line1 + "<" * (44 - len(line1))
    doc = "CD4829137"
    birth = "910314"
    expiry = "340502"
    personal = "<" * 14
    body = (
        doc + check_digit(doc)
        + "CDA"
        + birth + check_digit(birth)
        + "F"
        + expiry + check_digit(expiry)
        + personal + check_digit(personal)
    )
    # position 44: composite check over positions 1-10, 14-20, 22-28, 29-43
    # (sex, position 21, is excluded)
    composite_src = (doc + check_digit(doc)
                     + birth + check_digit(birth)
                     + expiry + check_digit(expiry)
                     + personal + check_digit(personal))
    line2 = body + check_digit(composite_src)
    assert len(line1) == 44 and len(line2) == 44, (line1, line2)
    return line1, line2


# --- paper + security printing -------------------------------------------
def paper_base():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # page edge frame
    d.rectangle([10, 10, W - 11, H - 11], outline=PAPER_EDGE, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=RULE, width=1)
    # centre gutter: spine shadow and fold line
    for i in range(7):
        d.line([(512 - 7 + i, 18), (512 - 7 + i, H - 18)],
               fill=(225 + i * 2, 220 + i * 2, 205 + i * 2))
    d.line([(512, 18), (512, H - 18)], fill=(198, 190, 168))
    return img, d


def guilloche(d, x0, y0, x1, y1, color=(196, 190, 168), step=26):
    """Fine wavy security lines across a page region."""
    y = y0 + 8
    while y < y1 - 4:
        pts = []
        x = x0
        while x <= x1:
            pts.append((x, y + 3 * math.sin((x - x0) / 46.0)))
            x += 6
        d.line(pts, fill=color, width=1)
        y += step


def rosette(d, cx, cy, r, color=(196, 190, 168)):
    for k in range(1, 5):
        d.ellipse([cx - r * k / 4, cy - r * k / 4, cx + r * k / 4, cy + r * k / 4],
                  outline=color, width=1)
    for a in range(0, 360, 15):
        rad = math.radians(a)
        d.line([(cx, cy),
                (cx + r * math.cos(rad), cy + r * math.sin(rad))],
               fill=color, width=1)


# --- coat of arms ---------------------------------------------------------
def emblem(d, cx, cy, r):
    """Circular emblem: gold ring, teal field, white petrel over three waves,
    black peak behind. Drawn with plain polygons."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TEAL, outline=GOLD, width=3)
    d.ellipse([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], outline=(232, 220, 180), width=1)
    # black volcanic peak
    d.polygon([(cx - r * 0.62, cy + r * 0.42), (cx, cy - r * 0.42),
               (cx + r * 0.62, cy + r * 0.42)], fill=(28, 26, 24))
    d.polygon([(cx - r * 0.16, cy - r * 0.10), (cx, cy - r * 0.42),
               (cx + r * 0.16, cy - r * 0.10)], fill=(245, 241, 232))
    # three waves
    for j, wy in enumerate((0.30, 0.48, 0.66)):
        y = cy + r * wy
        pts = []
        x = cx - r * 0.86
        while x <= cx + r * 0.86:
            pts.append((x, y + 3.5 * math.sin((x - cx) / 13.0 + j)))
            x += 4
        d.line(pts, fill=(245, 241, 232), width=3)
    # white petrel: stylised gull in flight
    bx, by = cx, cy - r * 0.52
    d.polygon([(bx - 26, by + 2), (bx - 8, by - 9), (bx, by), (bx + 8, by - 9),
               (bx + 26, by + 2), (bx + 8, by + 2), (bx, by + 7),
               (bx - 8, by + 2)], fill=(245, 241, 232))
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(245, 241, 232))


# --- portrait ---------------------------------------------------------------
SKIN = (198, 141, 100)
SKIN_DARK = (176, 118, 80)
SKIN_LIGHT = (214, 162, 122)
HAIR = (43, 33, 24)
HAIR_HI = (74, 56, 40)
JACKET = (24, 66, 70)
SHIRT = (240, 236, 224)


def portrait(img, x0, y0, w, h):
    """Flat-illustration passport portrait of Ana Lucia Mendes, drawn in code.
    Coordinates are relative to the photo box."""
    p = Image.new("RGB", (w, h), (196, 205, 198))
    d = ImageDraw.Draw(p)
    # backdrop: soft vertical wash, lighter behind the head
    for yy in range(h):
        t = yy / h
        d.line([(0, yy), (w, yy)],
               fill=(int(206 - 22 * t), int(214 - 20 * t), int(206 - 18 * t)))
    d.ellipse([w * 0.18, -h * 0.28, w * 0.82, h * 0.62], fill=(216, 222, 214))
    cx = w / 2
    # shoulders / jacket
    d.polygon([(w * 0.06, h), (w * 0.16, h * 0.80), (w * 0.34, h * 0.72),
               (w * 0.66, h * 0.72), (w * 0.84, h * 0.80), (w * 0.94, h)],
              fill=JACKET)
    # shirt V and collar
    d.polygon([(w * 0.42, h * 0.72), (cx, h * 0.86), (w * 0.58, h * 0.72),
               (w * 0.58, h * 0.78), (cx, h * 0.92), (w * 0.42, h * 0.78)],
              fill=SHIRT)
    d.polygon([(w * 0.42, h * 0.72), (cx, h * 0.84), (w * 0.46, h * 0.74)],
              fill=(226, 221, 207))
    d.polygon([(w * 0.58, h * 0.72), (cx, h * 0.84), (w * 0.54, h * 0.74)],
              fill=(226, 221, 207))
    # neck with a soft shadow under the chin (two light steps, no hard bar)
    d.rectangle([cx - w * 0.075, h * 0.60, cx + w * 0.075, h * 0.76], fill=SKIN)
    d.rectangle([cx - w * 0.075, h * 0.60, cx + w * 0.075, h * 0.635],
                fill=(188, 128, 88))
    d.rectangle([cx - w * 0.075, h * 0.635, cx + w * 0.075, h * 0.655],
                fill=(196, 136, 96))
    # hair back mass (bob to the shoulders)
    d.ellipse([cx - w * 0.30, h * 0.02, cx + w * 0.30, h * 0.74], fill=HAIR)
    d.polygon([(cx - w * 0.30, h * 0.30), (cx - w * 0.20, h * 0.30),
               (cx - w * 0.26, h * 0.78), (cx - w * 0.34, h * 0.72)], fill=HAIR)
    d.polygon([(cx + w * 0.30, h * 0.30), (cx + w * 0.20, h * 0.30),
               (cx + w * 0.26, h * 0.78), (cx + w * 0.34, h * 0.72)], fill=HAIR)
    # face: oval with a soft jaw
    d.ellipse([cx - w * 0.205, h * 0.10, cx + w * 0.205, h * 0.60], fill=SKIN)
    d.polygon([(cx - w * 0.19, h * 0.42), (cx - w * 0.10, h * 0.64),
               (cx + w * 0.10, h * 0.64), (cx + w * 0.19, h * 0.42)], fill=SKIN)
    # cheek shading, right side
    d.ellipse([cx + w * 0.06, h * 0.30, cx + w * 0.205, h * 0.55],
              fill=(190, 130, 92))
    d.ellipse([cx - w * 0.205, h * 0.10, cx + w * 0.205, h * 0.60],
              outline=SKIN_DARK, width=1)
    # ears
    d.ellipse([cx - w * 0.235, h * 0.33, cx - w * 0.185, h * 0.43], fill=SKIN)
    d.ellipse([cx + w * 0.185, h * 0.33, cx + w * 0.235, h * 0.43], fill=SKIN)
    # fringe: swept hair over the forehead, side part, curved hairline
    d.pieslice([cx - w * 0.215, h * 0.06, cx + w * 0.215, h * 0.42],
               180, 360, fill=HAIR)
    d.polygon([(cx - w * 0.215, h * 0.26), (cx - w * 0.13, h * 0.13),
               (cx + w * 0.02, h * 0.155), (cx + w * 0.14, h * 0.20),
               (cx + w * 0.215, h * 0.26), (cx + w * 0.19, h * 0.315),
               (cx + w * 0.08, h * 0.245), (cx - w * 0.06, h * 0.225),
               (cx - w * 0.17, h * 0.27)], fill=HAIR)
    d.arc([cx - w * 0.16, h * 0.10, cx + w * 0.10, h * 0.30], 200, 330,
          fill=HAIR_HI, width=3)
    # eyebrows
    d.arc([cx - w * 0.155, h * 0.315, cx - w * 0.035, h * 0.375], 200, 340,
          fill=(58, 40, 26), width=4)
    d.arc([cx + w * 0.035, h * 0.315, cx + w * 0.155, h * 0.375], 200, 340,
          fill=(58, 40, 26), width=4)
    # eyes
    for s in (-1, 1):
        ex = cx + s * w * 0.095
        ey = h * 0.385
        d.ellipse([ex - w * 0.038, ey - h * 0.016, ex + w * 0.038, ey + h * 0.016],
                  fill=(250, 246, 238))
        d.ellipse([ex - w * 0.016, ey - h * 0.015, ex + w * 0.016, ey + h * 0.015],
                  fill=(46, 30, 20))
        d.ellipse([ex - w * 0.006, ey - h * 0.006, ex + w * 0.006, ey + h * 0.006],
                  fill=(12, 8, 6))
        d.arc([ex - w * 0.038, ey - h * 0.018, ex + w * 0.038, ey + h * 0.014],
              180, 360, fill=(46, 30, 20), width=2)
    # nose: hint of bridge and nostrils
    d.line([(cx + w * 0.008, h * 0.40), (cx + w * 0.004, h * 0.485)],
           fill=SKIN_DARK, width=2)
    d.arc([cx - w * 0.028, h * 0.475, cx + w * 0.028, h * 0.505], 0, 180,
          fill=SKIN_DARK, width=2)
    # lips: muted rose, closed smile
    d.polygon([(cx - w * 0.055, h * 0.545), (cx, h * 0.535), (cx + w * 0.055, h * 0.545),
               (cx + w * 0.035, h * 0.560), (cx, h * 0.565), (cx - w * 0.035, h * 0.560)],
              fill=(164, 92, 74))
    d.line([(cx - w * 0.05, h * 0.548), (cx + w * 0.05, h * 0.548)],
           fill=(120, 58, 46), width=2)
    # soft blush
    d.ellipse([cx - w * 0.17, h * 0.44, cx - w * 0.07, h * 0.50], fill=(206, 140, 110))
    d.ellipse([cx + w * 0.07, h * 0.44, cx + w * 0.17, h * 0.50], fill=(206, 140, 110))
    img.paste(p, (x0, y0))
    return


# --- stamps ------------------------------------------------------------------
def stamp_rect(d, box, lines, color, angle, size=13, pad=10, shape="rect"):
    """Draw one ink stamp on its own layer, rotate it, paste with alpha."""
    w, h = box[2] - box[0], box[3] - box[1]
    layer = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    cx, cy = (w + 40) / 2, (h + 40) / 2
    f_b = font("sans_b", size)
    f_r = font("sans", size - 1)
    if shape == "circle":
        ld.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                   outline=color + (215,), width=3)
        ld.ellipse([cx - w / 2 + 7, cy - h / 2 + 7, cx + w / 2 - 7, cy + h / 2 - 7],
                   outline=color + (215,), width=1)
    else:
        ld.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                             radius=8, outline=color + (215,), width=3)
        ld.rounded_rectangle([cx - w / 2 + 5, cy - h / 2 + 5, cx + w / 2 - 5, cy + h / 2 - 5],
                             radius=5, outline=color + (160,), width=1)
    total = sum((ld.textbbox((0, 0), t, font=f_b if i == 0 else f_r)[3]
                 - ld.textbbox((0, 0), t, font=f_b if i == 0 else f_r)[1]) + 4
                for i, t in enumerate(lines))
    y = cy - total / 2
    for i, t in enumerate(lines):
        f = f_b if i in (0, 1) else f_r
        tw = ld.textlength(t, font=f)
        ld.text((cx - tw / 2, y), t, font=f, fill=color + (225,))
        y += (ld.textbbox((0, 0), t, font=f)[3]
              - ld.textbbox((0, 0), t, font=f)[1]) + 4
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    return layer, (box[0] - 20, box[1] - 20)


def visa_page(img, d):
    guilloche(d, 24, 24, 496, 700)
    rosette(d, 256, 380, 150, color=(210, 204, 182))
    center(d, 256, 34, "VISAS", font("sans_b", 15), INK_SOFT, spacing=6)
    center(d, 256, 54, "VISTOS", font("sans", 9), LABEL, spacing=4)
    d.line([(96, 74), (416, 74)], fill=RULE, width=1)

    stamps = [
        # (box, lines, colour, angle)
        ((52, 96, 252, 176), ["PORTUGAL", "LISBOA", "ENTRY  18 JUN 2024"],
         STAMP_BLUE, -7),
        ((272, 92, 472, 168), ["PORTUGAL", "LISBOA", "EXIT  02 JUL 2024"],
         STAMP_PURPLE, 5),
        ((52, 216, 272, 296), ["SPAIN", "SANTA CRUZ DE TENERIFE", "ENTRY  11 SEP 2024"],
         STAMP_BLUE, -4),
        ((288, 216, 478, 292), ["MOROCCO", "CASABLANCA", "ENTRY  05 FEB 2025"],
         STAMP_BLUE, 6),
        ((300, 316, 470, 384), ["MOROCCO", "CASABLANCA", "EXIT  19 FEB 2025"],
         STAMP_PURPLE, -3),
        ((52, 336, 262, 416), ["CABO VERDE", "PRAIA", "ENTRY  23 NOV 2025"],
         STAMP_BLUE, -6),
        ((300, 420, 452, 572), ["PORTO", "CALDARA", "ARRIVAL", "30 NOV 2025"],
         STAMP_TEAL, 0),
        ((52, 452, 262, 522), ["HARBOUR DUES PAID", "EUR 12.00", "30 NOV 2025"],
         STAMP_RED, 3),
    ]
    # circular arrival stamp drawn as a circle
    for box, lines, color, angle in stamps:
        shape = "circle" if lines[2] == "ARRIVAL" else "rect"
        layer, pos = stamp_rect(d, box, lines, color, angle, shape=shape)
        img.paste(layer, pos, layer)

    # handwritten-style annotation, blue ink
    note = Image.new("RGBA", (420, 40), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.text((0, 0), "Thumbprint on file \u2014 see page 14.",
            font=font("serif_i", 16), fill=(40, 60, 140, 220))
    note = note.rotate(-2, resample=Image.BICUBIC, expand=True)
    img.paste(note, (66, 556), note)

    center(d, 256, 636, "This passport contains 32 pages.", font("sans", 9),
           LABEL)
    center(d, 256, 652, "Este passaporte cont\u00e9m 32 p\u00e1ginas.",
           font("sans", 9), LABEL)
    d.text((472, 690), "14", font=font("sans", 10), fill=LABEL)


# --- data page ---------------------------------------------------------------
def signature(d, x0, y0, x1, y1):
    """A looping blue-ink signature scribble, drawn as a smooth polyline."""
    pts = []
    x = x0
    while x <= x1:
        t = (x - x0) / (x1 - x0)
        y = y0 + (y1 - y0) * t + 5 * math.sin(t * 21.0) * (1 - t * 0.6) \
            - 4 * math.sin(t * 9.0)
        pts.append((x, y))
        x += 3
    d.line(pts, fill=(34, 52, 128), width=2)
    # second, tighter stroke crossing the first, like a real flourish
    pts2 = []
    x = x0 + 12
    while x <= x1 - 10:
        t = (x - x0) / (x1 - x0)
        y = y0 + 6 + 3 * math.sin(t * 31.0 + 1.2) - 2 * t
        pts2.append((x, y))
        x += 3
    d.line(pts2, fill=(34, 52, 128), width=1)
    d.line([(x0 + 8, y1 - 2), (x1 - 6, y1 - 2)], fill=(34, 52, 128), width=1)


def data_page(img, d):
    guilloche(d, 528, 24, 1000, 700)

    # header: emblem + country name
    emblem(d, 768, 78, 46)
    center(d, 768, 132, "REPUBLIC OF CALDARA", font("serif_b", 23), INK, spacing=2)
    center(d, 768, 160, "REP\u00daBLICA DE CALDARA  \u00b7  PASSPORT \u2014 PASSAPORTE",
           font("sans_b", 10), INK_SOFT, spacing=2)
    d.line([(560, 182), (976, 182)], fill=RULE, width=1)
    d.line([(560, 185), (976, 185)], fill=RULE, width=1)

    # portrait, framed
    px0, py0, pw, ph = 548, 198, 196, 246
    portrait(img, px0, py0, pw, ph)
    d.rectangle([px0 - 2, py0 - 2, px0 + pw + 2, py0 + ph + 2], outline=INK, width=2)
    d.rectangle([px0 + 4, py0 + 4, px0 + pw - 4, py0 + ph - 4],
                outline=(255, 255, 255), width=1)
    # holder's signature beneath the photo
    signature(d, px0 + 6, 462, px0 + pw - 6, 478)
    d.line([(px0, 482), (px0 + pw, 482)], fill=RULE, width=1)
    center(d, px0 + pw / 2, 486, "Holder's signature / Assinatura",
           font("sans", 8), LABEL)

    # personal data, right of the photo
    fields = [
        ("Type / Tipo", "P"),
        ("Code / C\u00f3digo", "CDA"),
        ("Passport No. / Passaporte N.\u00ba", "CD 4829137"),
        ("Surname / Apelido", "MENDES"),
        ("Given names / Nomes", "ANA L\u00daCIA"),
        ("Nationality / Nacionalidade", "CALDARIAN"),
        ("Date of birth / Nascimento", "14 MAR 1991"),
        ("Place of birth / Local nasc.", "PORTO CALDARA"),
        ("Sex / Sexo", "F"),
        ("Date of issue / Emiss\u00e3o", "02 MAY 2024"),
        ("Date of expiry / Validade", "02 MAY 2034"),
        ("Authority / Autoridade", "MINISTRY OF THE INTERIOR"),
    ]
    fx, fy = 768, 196
    for i, (label, value) in enumerate(fields):
        y = fy + i * 24
        d.text((fx, y), label, font=font("sans", 9), fill=LABEL)
        d.text((fx, y + 10), value, font=font("sans_b", 13), fill=INK)
    # place of issue line under authority
    d.text((fx, fy + 12 * 24 + 2), "PORTO CALDARA",
           font=font("sans_b", 13), fill=INK)

    # endorsement: the telling detail of paperwork
    ey0, ey1 = 508, 566
    d.rectangle([548, ey0, 976, ey1], outline=TEAL, width=2)
    d.rectangle([551, ey0 + 3, 973, ey1 - 3], outline=(180, 196, 190), width=1)
    d.text((560, ey0 + 7), "ENDORSEMENT  /  AVERBA\u00c7\u00c3O",
           font=font("sans_b", 10), fill=TEAL_DARK)
    d.text((560, ey0 + 24),
           "Holder is licensed Second Mate, Caldara merchant fleet, and",
           font=font("sans", 11), fill=INK)
    d.text((560, ey0 + 40),
           "endorsed for research-vessel crew, Caldara Marine Institute.",
           font=font("sans", 11), fill=INK)

    # machine-readable zone
    mz0, mz1 = 588, 668
    d.rectangle([548, mz0, 976, mz1], fill=MRZ_STRIP)
    d.rectangle([548, mz0, 976, mz1], outline=RULE, width=1)
    l1, l2 = mrz_lines()
    f_mrz = font("mono", 15)  # 44 chars x ~9px = ~396px, fits the 416px strip
    d.text((560, mz0 + 10), l1, font=f_mrz, fill=INK)
    d.text((560, mz0 + 42), l2, font=f_mrz, fill=INK)

    # microtext strip + footer
    micro = ("REPUBLIC OF CALDARA \u00b7 MARE NOS ALIT \u00b7 " * 6)
    d.text((560, 678), micro[:98], font=font("sans", 6), fill=(150, 142, 120))
    d.text((548, 700), "CD4829137", font=font("sans", 10), fill=LABEL)
    d.text((940, 700), "15", font=font("sans", 10), fill=LABEL)


def main():
    img, d = paper_base()
    visa_page(img, d)
    data_page(img, d)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, {size} bytes")
    assert img.size[0] <= 1024 and img.size[1] <= 1024
    assert size <= 1_048_576


if __name__ == "__main__":
    main()
