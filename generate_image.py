#!/usr/bin/env python3
"""Draw entry.png for news-image-20261203: THE DAY IN NUMBERS.

A numbers-first ledger of Thursday 3 December 2026: one hero number, a band
of four big numbers, six dated story cards, three briefs, and a DATE CHECK
strip that dates every story. All shapes are filled rectangles; no strokes.
Data lives in headlines.json; sources in SOURCES.md.
"""
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "headlines.json")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 36
CW = W - 2 * MARGIN  # 952

PAPER = (247, 243, 234)
CARD = (255, 253, 248)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (107, 101, 88)
DIVIDER = (216, 210, 196)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_I = os.path.join(FONT_DIR, "DejaVuSerif-Italic.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

_fonts = {}


def load_font(path, size):
    """Load a font and log it BEFORE any drawing happens (GLM backlog)."""
    key = (path, size)
    if key not in _fonts:
        if not os.path.exists(path):
            raise SystemExit("FONT MISSING: %s" % path)
        _fonts[key] = ImageFont.truetype(path, size)
        print("font=%s size=%d len=%d" % (os.path.basename(path), size,
                                          os.path.getsize(path)))
    return _fonts[key]


def wrap(draw, text, font, max_w):
    """Word-wrap text to max_w pixels; fail loudly on an unbreakable word."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(w, font=font) > max_w:
                raise SystemExit("OVERFLOW word %r too wide for %dpx" % (w, max_w))
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, lines, x, y, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def fit_size(draw, text, path, start, max_w, floor=28):
    """Largest font size (<= start) at which text fits max_w on one line."""
    size = start
    while size > floor:
        f = load_font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f, size
        size -= 2
    raise SystemExit("OVERFLOW %r never fits %dpx" % (text, max_w))


def main():
    with open(DATA, encoding="utf-8") as fh:
        d = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)

    # --- fonts first: every font/size logged before the first draw call ---
    f_title = load_font(SERIF_B, 58)
    f_date = load_font(SANS_B, 24)
    f_sub = load_font(SERIF_I if os.path.exists(SERIF_I) else SERIF, 19)
    f_hero_num = load_font(SANS_B, 128)
    f_hero_cap = load_font(SANS_B, 15)
    f_head = load_font(SERIF_B, 34)
    f_detail = load_font(SERIF, 19)
    f_tag = load_font(SANS_B, 13)
    f_band_num = load_font(SANS_B, 52)
    f_band_head = load_font(SANS_B, 17)
    f_band_sub = load_font(SERIF, 14)
    f_card_tag = load_font(SANS_B, 12)
    f_card_head = load_font(SERIF_B, 21)
    f_card_body = load_font(SERIF, 15)
    f_brief = load_font(SERIF, 16)
    f_also = load_font(SANS_B, 14)
    f_foot = load_font(SERIF, 13)

    def rule(y, h, color=INK):
        dr.rectangle([MARGIN, y, W - MARGIN, y + h - 1], fill=color)

    def check_y(y, label):
        if y > 1022:
            raise SystemExit("OVERFLOW vertical: %s ends at y=%d" % (label, y))

    # --- top rule + masthead ---
    dr.rectangle([0, 0, W - 1, 5], fill=RED)
    y = 26
    t = d["masthead"]["title"]
    tw = dr.textlength(t, font=f_title)
    dr.text(((W - tw) / 2, y), t, font=f_title, fill=INK)
    y = 96
    t = d["masthead"]["dateline"]
    tw = dr.textlength(t, font=f_date)
    dr.text(((W - tw) / 2, y), t, font=f_date, fill=RED)
    y = 128
    t = d["masthead"]["sub"]
    tw = dr.textlength(t, font=f_sub)
    dr.text(((W - tw) / 2, y), t, font=f_sub, fill=GREY)
    rule(158, 2)

    # --- hero: one giant number, one story ---
    hero = d["hero"]
    num = hero["number"]
    nw = dr.textlength(num, font=f_hero_num)
    dr.text((MARGIN, 176), num, font=f_hero_num, fill=RED)
    cap = hero["number_caption"]
    dr.text((MARGIN, 312), cap, font=f_hero_cap, fill=GREY)
    hx = MARGIN + int(nw) + 28
    tag = "%s · %s" % (hero["region"], hero["event_date"])
    tw = dr.textlength(tag, font=f_tag)
    dr.text((W - MARGIN - tw, 186), tag, font=f_tag, fill=GREY)
    head_lines = wrap(dr, hero["headline"], f_head, W - MARGIN - hx)
    if len(head_lines) > 2:
        raise SystemExit("OVERFLOW hero headline: %d lines" % len(head_lines))
    y = draw_wrapped(dr, head_lines, hx, 184, f_head, INK, 40)
    det_lines = wrap(dr, hero["detail"], f_detail, W - MARGIN - hx)
    if len(det_lines) > 2:
        raise SystemExit("OVERFLOW hero detail: %d lines" % len(det_lines))
    draw_wrapped(dr, det_lines, hx, y + 8, f_detail, INK, 25)
    check_y(330, "hero")
    rule(336, 2)

    # --- number band: four big numbers ---
    band_y = 348
    tile_w = CW // 4
    for i, item in enumerate(d["numbers"]):
        x = MARGIN + i * tile_w
        if i:
            dr.rectangle([x - 1, band_y + 4, x, band_y + 168], fill=DIVIDER)
        tx = x + 14
        twd = tile_w - 28
        tag = "%s · %s" % (item["region"], item["event_date"])
        dr.text((tx, band_y + 8), tag, font=f_card_tag, fill=GREY)
        num_f, _ = fit_size(dr, item["number"], SANS_B, 52, twd)
        dr.text((tx, band_y + 30), item["number"], font=num_f, fill=RED)
        hl = wrap(dr, item["headline"], f_band_head, twd)
        if len(hl) > 2:
            raise SystemExit("OVERFLOW band headline %r: %d lines"
                             % (item["headline"], len(hl)))
        yy = draw_wrapped(dr, hl, tx, band_y + 92, f_band_head, INK, 21)
        sub = wrap(dr, item["detail"], f_band_sub, twd)
        if len(sub) > 2:
            raise SystemExit("OVERFLOW band detail %r: %d lines"
                             % (item["headline"], len(sub)))
        draw_wrapped(dr, sub, tx, yy + 4, f_band_sub, GREY, 17)
    check_y(band_y + 172, "band")
    rule(532, 2)

    # --- story grid: 3 x 2 cards ---
    grid_y = 544
    card_w = 306
    card_h = 150
    gap_x, gap_y = 17, 16
    for i, item in enumerate(d["grid"]):
        row, col = divmod(i, 3)
        x = MARGIN + col * (card_w + gap_x)
        y = grid_y + row * (card_h + gap_y)
        dr.rectangle([x, y, x + card_w - 1, y + card_h - 1], fill=CARD)
        dr.rectangle([x, y, x + card_w - 1, y + 2], fill=INK)
        tx = x + 14
        twd = card_w - 28
        tag = "%s · %s" % (item["region"], item["event_date"])
        dr.text((tx, y + 12), tag, font=f_card_tag, fill=GREY)
        hl = wrap(dr, item["headline"], f_card_head, twd)
        if len(hl) > 2:
            raise SystemExit("OVERFLOW card headline %r: %d lines"
                             % (item["headline"], len(hl)))
        yy = draw_wrapped(dr, hl, tx, y + 34, f_card_head, INK, 25)
        body = wrap(dr, item["detail"], f_card_body, twd)
        if len(body) > 3:
            raise SystemExit("OVERFLOW card detail %r: %d lines"
                             % (item["headline"], len(body)))
        draw_wrapped(dr, body, tx, yy + 4, f_card_body, INK, 19)
    check_y(grid_y + 2 * card_h + gap_y, "grid")

    # --- briefs ---
    by = 872
    dr.text((MARGIN, by), "ALSO", font=f_also, fill=RED)
    yy = by + 22
    for b in d["briefs"]:
        lines = wrap(dr, b, f_brief, CW)
        if len(lines) > 1:
            raise SystemExit("OVERFLOW brief: %r" % b)
        dr.text((MARGIN, yy), lines[0], font=f_brief, fill=INK)
        yy += 20
    check_y(yy, "briefs")
    rule(960, 2)

    # --- footer: DATE CHECK + sources ---
    fy = 970
    dc = wrap(dr, d["datecheck"], f_foot, CW)
    if len(dc) > 2:
        raise SystemExit("OVERFLOW datecheck: %d lines" % len(dc))
    fy = draw_wrapped(dr, dc, MARGIN, fy, f_foot, GREY, 16)
    src = wrap(dr, d["sources"], f_foot, CW)
    if len(src) > 1:
        raise SystemExit("OVERFLOW sources: %d lines" % len(src))
    fy = draw_wrapped(dr, src, MARGIN, fy + 2, f_foot, GREY, 16)
    check_y(fy, "footer")

    img.save(OUT, format="PNG")
    raw = open(OUT, "rb").read()
    print("entry.png bytes=%d sha256=%s dims=%dx%d"
          % (len(raw), hashlib.sha256(raw).hexdigest(), W, H))


if __name__ == "__main__":
    main()
