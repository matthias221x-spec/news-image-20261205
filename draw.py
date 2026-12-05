#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

All stories verified as first reported / happening on Saturday 5 December
2026; see RESEARCH.md for the evidence per story. Pure PIL drawing:
no photos, no network, deterministic output.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
CARD = (255, 253, 246)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RED = (163, 22, 33)
RULE = (201, 194, 178)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, s, path, start, max_w, min_size=20):
    """Largest font size (<= start) at which s fits max_w on one line."""
    size = start
    while size > min_size and text_w(draw, s, font(path, size)) > max_w:
        size -= 2
    return font(path, size)


def draw_text_block(draw, x, y, lines, f, fill, leading=None):
    if leading is None:
        leading = int(f.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def card(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=2)


def kicker(draw, x, y, s, size=18):
    f = font(SANS_B, size)
    draw.text((x, y), s, font=f, fill=RED)
    return y + size + 8


# ---------------------------------------------------------------- visuals
def draw_clock_target(draw, x, y, w, h):
    """Clock face at 1 o'clock over a target ring: '1 PM CT'."""
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 2 - 6
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    draw.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14],
                 outline=MUTED, width=2)
    # hands: 1 o'clock (hour hand to 1, minute hand to 12)
    import math
    hx = cx + int(0.45 * r * math.sin(math.radians(30)))
    hy = cy - int(0.45 * r * math.cos(math.radians(30)))
    draw.line([(cx, cy), (hx, hy)], fill=INK, width=4)
    draw.line([(cx, cy), (cx, cy - int(0.7 * r))], fill=INK, width=3)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    f = font(SANS_B, 22)
    label = "1 PM CT"
    draw.text((cx - text_w(draw, label, f) / 2, cy + r + 4), label,
              font=f, fill=RED)


def draw_chessboard(draw, x, y, w, h):
    """4x4 corner of a chessboard with a king crown above one square."""
    n = 4
    sq = min(w, h) // n
    ox = x + (w - sq * n) // 2
    oy = y + (h - sq * n) // 2
    for r in range(n):
        for c in range(n):
            fill = INK if (r + c) % 2 == 0 else CARD
            draw.rectangle([ox + c * sq, oy + r * sq,
                            ox + (c + 1) * sq, oy + (r + 1) * sq],
                           fill=fill, outline=INK, width=1)
    # white king on a dark square: crown + base (scaled to square size)
    kx, ky = ox + sq, oy + sq
    m = max(2, sq // 6)
    draw.polygon([(kx + m, ky + sq - m), (kx + sq // 2, ky + m),
                  (kx + sq - m, ky + sq - m)], fill=CARD, outline=INK,
                 width=2)
    draw.rectangle([kx + m, ky + sq - m, kx + sq - m, ky + sq - 2],
                   fill=CARD, outline=INK, width=2)


def draw_falling_chart(draw, x, y, w, h, label):
    draw.line([(x, y + h - 6), (x + w, y + h - 6)], fill=MUTED, width=2)
    top = y + 4
    pts = [(x + int(w * i / 9),
            top + int((h - 30) * (0.10 + 0.80 * (i / 9) ** 2))
            + (0 if i % 2 else -3)) for i in range(10)]
    draw.line(pts, fill=RED, width=4, joint="curve")
    for px, py in pts[::3]:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
    f = font(SANS_B, 20)
    draw.text((x + 2, y + h - 28), label, font=f, fill=RED)


def draw_flu_bars(draw, x, y, w, h):
    """Rising bars: 17 -> 30 states high/very high. Fits in h px."""
    bars = [("LAST WK", 17, MUTED), ("THIS WK", 30, RED)]
    bw = 64
    gap = 44
    x0 = x + (w - 2 * bw - gap) // 2
    vf = font(SANS_B, 18)
    lf = font(SANS, 14)
    bar_max = h - vf.size - lf.size - 8
    for i, (lab, val, col) in enumerate(bars):
        bh = max(4, int(bar_max * val / 34))
        bx = x0 + i * (bw + gap)
        by = y + vf.size + 4
        draw.text((bx + bw // 2 - text_w(draw, str(val), vf) / 2, y),
                  str(val), font=vf, fill=col)
        draw.rectangle([bx, by + bar_max - bh, bx + bw, by + bar_max],
                       fill=col)
        draw.text((bx + bw // 2 - text_w(draw, lab, lf) / 2,
                   by + bar_max + 4), lab, font=lf, fill=MUTED)


def draw_ballot(draw, x, y, w, h):
    """Ballot box with a check mark."""
    bw, bh = int(w * 0.62), int(h * 0.55)
    x0 = x + (w - bw) // 2
    y0 = y + (h - bh) // 2 + 6
    draw.rectangle([x0, y0, x0 + bw, y0 + bh], outline=INK, width=3)
    draw.line([(x0, y0), (x0 + bw, y0)], fill=INK, width=3)
    slot = bw // 2
    draw.line([(x0 + bw // 2 - slot // 2, y0),
               (x0 + bw // 2 + slot // 2, y0)], fill=RED, width=5)
    # check mark above the slot
    draw.line([(x0 + bw // 2 - 22, y0 - 16), (x0 + bw // 2 - 4, y0 + 2)],
              fill=RED, width=5)
    draw.line([(x0 + bw // 2 - 4, y0 + 2), (x0 + bw // 2 + 26, y0 - 30)],
              fill=RED, width=5)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36
    x1 = W - mx

    # masthead
    title = "THE WORLD IN ONE DAY"
    tf = fit_font(d, title, SERIF_B, 58, x1 - mx)
    d.text(((W - text_w(d, title, tf)) / 2, 26), title, font=tf, fill=INK)
    rule(d, mx, 108, x1, width=3)
    date_s = "SATURDAY, 5 DECEMBER 2026"
    df = font(SANS_B, 24)
    d.text(((W - text_w(d, date_s, df)) / 2, 118), date_s, font=df, fill=RED)
    rule(d, mx, 152, x1, width=2, fill=RULE)

    # ---- lead: Fort Hood firing squad today
    ly, lh = 168, 252
    card(d, mx, ly, x1 - mx, lh)
    vx, vy, vw, vh = x1 - 250, ly + 30, 210, 180
    draw_clock_target(d, vx, vy, vw, vh)
    tx = mx + 24
    y = kicker(d, tx, ly + 18, "UNITED STATES  ·  FORT HOOD, TEXAS")
    hf = fit_font(d, "FIRING SQUAD TODAY", SERIF_B, 58, x1 - 250 - tx - 10)
    d.text((tx, y), "FIRING SQUAD TODAY", font=hf, fill=INK)
    y += hf.size + 14
    bf = font(SANS, 21)
    deck = ("The Supreme Court clears the way for Nidal Hasan, the 2009 "
            "Fort Hood shooter, to be put to death by firing squad at "
            "1 PM CT — the first US military firing squad since World War II, "
            "and the first military execution since 1961.")
    y = draw_text_block(d, tx, y, wrap(d, deck, bf, x1 - 250 - tx - 10),
                        bf, INK)
    sf = font(SANS_B, 18)
    d.text((tx, ly + lh - 34), "13 KILLED IN 2009  ·  1 PM CT TODAY",
           font=sf, fill=MUTED)

    # ---- row 2: chess | bitcoin
    ry, rh = 440, 232
    cw = (x1 - mx - 24) // 2
    strip_y = ry + rh - 76  # bottom visual strip (62 tall)
    # chess
    card(d, mx, ry, cw, rh)
    y = kicker(d, mx + 20, ry + 16, "SPORT  ·  GENEVA")
    hf = fit_font(d, "GAME 9 TODAY", SERIF_B, 40, cw - 40)
    d.text((mx + 20, y), "GAME 9 TODAY", font=hf, fill=INK)
    y += hf.size + 10
    bf = font(SANS, 19)
    deck = ("Sindarov leads Gukesh 5–3. He has White today — Gukesh "
            "must win to stay alive.")
    y = draw_text_block(d, mx + 20, y,
                        wrap(d, deck, bf, cw - 40), bf, INK)
    draw_chessboard(d, mx + 20, strip_y, 120, 62)
    sf = font(SANS_B, 17)
    d.text((mx + 152, strip_y + 22), "SINDAROV 5 – 3 GUKESH",
           font=sf, fill=MUTED)
    # bitcoin
    bx = mx + cw + 24
    card(d, bx, ry, cw, rh)
    y = kicker(d, bx + 20, ry + 16, "MARKETS  ·  THIS MORNING")
    hf = fit_font(d, "BITCOIN $48,500", SERIF_B, 40, cw - 40)
    d.text((bx + 20, y), "BITCOIN $48,500", font=hf, fill=INK)
    y += hf.size + 10
    bf = font(SANS, 19)
    deck = ("The slide goes on: Bitcoin near $48,500 this morning, still "
            "falling after this week's sharp sell-off.")
    y = draw_text_block(d, bx + 20, y,
                        wrap(d, deck, bf, cw - 40), bf, INK)
    draw_falling_chart(d, bx + 20, strip_y, cw - 40, 62, "THIS WEEK")

    # ---- row 3: flu | Eisenkot
    ry2, rh2 = 692, 232
    strip_y2 = ry2 + rh2 - 76
    card(d, mx, ry2, cw, rh2)
    y = kicker(d, mx + 20, ry2 + 16, "HEALTH  ·  UNITED STATES")
    hf = fit_font(d, "FLU SURGING", SERIF_B, 40, cw - 40)
    d.text((mx + 20, y), "FLU SURGING", font=hf, fill=INK)
    y += hf.size + 10
    bf = font(SANS, 19)
    deck = ("CDC: 30 states report high or very high flu — nearly double "
            "last week.")
    y = draw_text_block(d, mx + 20, y,
                        wrap(d, deck, bf, cw - 40), bf, INK)
    draw_flu_bars(d, mx + 20, strip_y2, 200, 62)
    sf = font(SANS_B, 17)
    d.text((mx + 232, strip_y2 + 10), "6.4M ILL THIS SEASON\n85,000 IN HOSPITAL",
           font=sf, fill=MUTED)
    # Eisenkot
    card(d, bx, ry2, cw, rh2)
    y = kicker(d, bx + 20, ry2 + 16, "ISRAEL  ·  JERUSALEM")
    hf = fit_font(d, "EISENKOT NEARS", SERIF_B, 36, cw - 40)
    d.text((bx + 20, y), "EISENKOT NEARS", font=hf, fill=INK)
    y += hf.size + 6
    hf2 = fit_font(d, "A GOVERNMENT", SERIF_B, 36, cw - 40)
    d.text((bx + 20, y), "A GOVERNMENT", font=hf2, fill=INK)
    y += hf2.size + 10
    bf = font(SANS, 19)
    deck = ("Eisenkot vows a new government next week. Sunday is his "
            "deadline.")
    y = draw_text_block(d, bx + 20, y,
                        wrap(d, deck, bf, cw - 40), bf, INK)
    sf = font(SANS_B, 17)
    d.text((bx + 20, ry2 + rh2 - 32),
           "TO REPLACE NETANYAHU  ·  TEL AVIV +3%",
           font=sf, fill=MUTED)

    # ---- ticker + footer
    rule(d, mx, 946, x1, width=2, fill=RULE)
    tf2 = font(SANS_B, 18)
    tick = "ALSO TODAY  —  WORLD SOIL DAY  ·  UN WATER CONFERENCE, ABU DHABI"
    d.text((mx, 956), tick, font=tf2, fill=MUTED)
    ff = font(SANS, 15)
    foot = ("All stories first reported or happening on Saturday 5 December 2026  ·  "
            "THE WORLD IN ONE DAY")
    d.text(((W - text_w(d, foot, ff)) / 2, 988), foot, font=ff, fill=MUTED)

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
