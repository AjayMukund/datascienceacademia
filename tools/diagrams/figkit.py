"""Reusable teaching-diagram layouts in the DSA brand style (white card, navy text/lines, teal = data, gold = highlight).

Each layout takes plain data and returns an SVG string 760 px wide; the height grows with the content.
Used by tools/diagrams/lesson_figures.py (specs per course in tools/diagrams/figspecs/<prefix>.py).

Layouts
  flow(title, sub, steps, foot)                 numbered steps left→right, wrapping to further rows
  compare(title, sub, cols, foot)               2–4 side-by-side cards with bullet points
  table(title, sub, header, rows, foot, mono)   a grid; mono = set of column indexes shown in code font
  tree(title, sub, root, branches, foot)        root box → child boxes, each with a short list underneath
  code(title, sub, lines, notes, foot, lang)    a code panel on the left, numbered call-outs on the right
  cycle(title, sub, steps, foot)                steps around a loop (3–6 steps)
  layers(title, sub, items, foot)               stacked bands, top to bottom (architectures, hierarchies)
"""
from __future__ import annotations

from xml.sax.saxutils import escape

NAVY, TEAL, GOLD, INK, MUTED = "#10263D", "#2E7A72", "#9C7A3C", "#282D30", "#5B6670"
TEAL_BG, GOLD_BG, NAVY_BG, RED, RED_BG = "#E6F1EF", "#F6EEDD", "#E8ECF1", "#B3261E", "#FBEAE8"
SANS = "Outfit, 'Segoe UI', Roboto, Arial, sans-serif"
MONO = "'Fira Code', Consolas, 'Courier New', monospace"
TONES = {"navy": (NAVY, NAVY_BG), "teal": (TEAL, TEAL_BG), "gold": (GOLD, GOLD_BG), "red": (RED, RED_BG)}
W = 760
NBSP = " "   # code text keeps its indentation and padded spaces


# ── primitives ────────────────────────────────────────────────────────────────
def _w(s: str, size: float, mono: bool = False) -> float:
    """Rough rendered width of a string in px (good enough for wrapping)."""
    if mono:
        return len(s) * size * 0.6
    narrow = sum(1 for c in s if c in "il.,:;'|!()[]{} ftrj")
    wide = sum(1 for c in s if c in "MWmw@%")
    return (len(s) - narrow - wide) * size * 0.53 + narrow * size * 0.3 + wide * size * 0.8


def wrap(s: str, width: float, size: float, mono: bool = False) -> list[str]:
    out: list[str] = []
    for para in str(s).split("\n"):
        line = ""
        words = []
        for word in para.split(" "):       # split a word that is wider than the box at a sensible character
            while _w(word, size, mono) * 1.06 > width and len(word) > 8:
                cut = max(4, int(len(word) * width / (_w(word, size, mono) * 1.06)) - 1)
                pref = max((word.rfind(ch, 0, cut) for ch in "(_.,=/"), default=-1)
                cut = pref + 1 if pref > 3 else cut
                words.append(word[:cut]); word = word[cut:]
            words.append(word)
        for word in words:
            cand = (line + " " + word).strip()
            if _w(cand, size, mono) * 1.06 <= width or not line:
                line = cand
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def t(x, y, s, size=14, fill=INK, weight=400, anchor="middle", mono=False, italic=False):
    it = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO if mono else SANS}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{it}>{escape(str(s).replace(" ", NBSP) if mono else str(s))}</text>')


def tlines(x, y, lines, size=13, fill=INK, weight=400, anchor="middle", mono=False, lh=1.32):
    return "".join(t(x, y + i * size * lh, ln, size, fill, weight, anchor, mono) for i, ln in enumerate(lines))


def rect(x, y, w, h, fill=NAVY_BG, stroke=NAVY, rx=10, sw=1.5, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def arrow(x1, y1, x2, y2, color=NAVY, sw=1.7, gold=False):
    m = "ag" if gold else "a"
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD if gold else color}" '
            f'stroke-width="{sw}" marker-end="url(#{m})"/>')


def pathd(d, color=NAVY, sw=1.7, gold=False, end=True):
    m = f' marker-end="url(#{"ag" if gold else "a"})"' if end else ""
    return f'<path d="{d}" fill="none" stroke="{GOLD if gold else color}" stroke-width="{sw}"{m}/>'


def doc(h: float, body: str, title: str) -> str:
    h = int(h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-label="{escape(title)}" xml:space="preserve"><title>{escape(title)}</title><defs>'
            f'<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{NAVY}"/></marker>'
            f'<marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{GOLD}"/></marker></defs>'
            f'<rect width="{W}" height="{h}" fill="#fff"/>{body}</svg>')


def header(title: str, sub: str | None) -> tuple[str, float]:
    b = t(W / 2, 34, title, 19, NAVY, 700)
    y = 50
    if sub:
        ls = wrap(sub, W - 80, 13.5)
        b += tlines(W / 2, 56, ls, 13.5, MUTED)
        y = 56 + len(ls) * 17.8
    return b, y + 14


def footer(foot: str | None, y: float) -> tuple[str, float]:
    if not foot:
        return "", y + 18
    ls = wrap(foot, W - 80, 13)
    return tlines(W / 2, y + 26, ls, 13, MUTED), y + 26 + len(ls) * 17.2 + 8


def _tone(i: int, tone: str | None, default=("navy", "teal", "gold")) -> tuple[str, str]:
    return TONES[tone or default[i % len(default)]]


# ── layouts ───────────────────────────────────────────────────────────────────
def flow(title, sub, steps, foot=None, per_row=None, tones=None, numbered=True):
    """steps: list of (heading, body) — body may be '' ; tones: optional list of tone names per step."""
    n = len(steps)
    per = per_row or (n if n <= 4 else (3 if n in (5, 6, 9) else 4))
    gap = 34
    bw = (W - 60 - gap * (per - 1)) / per
    hb, y0 = header(title, sub)
    # box height = tallest content
    bodies = [wrap(b, bw - 22, 12.5) if b else [] for _, b in steps]
    heads = [wrap(h, bw - 22, 14) for h, _ in steps]
    bh = max(18 + len(hl) * 18 + (6 + len(bl) * 16.5 if bl else 0) + 14 for hl, bl in zip(heads, bodies)) + (16 if numbered else 0)
    rows = (n + per - 1) // per
    b = hb
    for i in range(n):
        r, c = divmod(i, per)
        if r % 2 == 1:          # snake: odd rows run right→left so arrows stay short
            c = per - 1 - c
        x = 30 + c * (bw + gap)
        y = y0 + r * (bh + 40)
        col, bg = TONES[(tones[i] if tones else None) or ("teal" if i == n - 1 and n > 2 else "navy")]
        b += rect(x, y, bw, bh, bg, col, 10, 1.6)
        yy = y + 24
        if numbered:
            b += f'<circle cx="{x + 18:.1f}" cy="{y + 18:.1f}" r="11" fill="{col}"/>' + t(x + 18, y + 22.5, str(i + 1), 12, "#fff", 700)
            yy = y + 44
        b += tlines(x + bw / 2, yy, heads[i], 14, NAVY, 700)
        yy += len(heads[i]) * 18 + 6
        b += tlines(x + bw / 2, yy, bodies[i], 12.5, INK)
        if i < n - 1:
            r2, c2 = divmod(i + 1, per)
            if r2 == r:
                if r % 2 == 0:
                    b += arrow(x + bw + 3, y + bh / 2, x + bw + gap - 3, y + bh / 2)
                else:
                    b += arrow(x - 3, y + bh / 2, x - gap + 3, y + bh / 2)
            else:
                b += arrow(x + bw / 2, y + bh + 3, x + bw / 2, y + bh + 37)
    fb, h = footer(foot, y0 + rows * bh + (rows - 1) * 40)
    return doc(h, b + fb, title)


def compare(title, sub, cols, foot=None):
    """cols: list of (name, tone, [points], verdict-or-None)."""
    n = len(cols)
    gap = 22
    cw = (W - 60 - gap * (n - 1)) / n
    hb, y0 = header(title, sub)
    size = 12.5 if n <= 3 else 12
    content = []
    for name, tone, pts, *rest in cols:
        verdict = rest[0] if rest else None
        nl = wrap(name, cw - 20, 15)
        pl = [wrap(p, cw - 36, size) for p in pts]
        vl = wrap(verdict, cw - 24, 12.5) if verdict else []
        content.append((nl, pl, vl, tone))
    ch = max(14 + len(nl) * 19 + 12 + sum(len(p) * size * 1.32 + 8 for p in pl) + (len(vl) * 16.5 + 18 if vl else 0) + 10
             for nl, pl, vl, _ in content)
    b = hb
    for i, (nl, pl, vl, tone) in enumerate(content):
        col, bg = _tone(i, tone)
        x = 30 + i * (cw + gap)
        hh = 14 + len(nl) * 19
        b += rect(x, y0, cw, ch, "#fff", col, 10, 1.6)
        b += f'<path d="M{x:.1f} {y0 + 10:.1f}a10 10 0 0 1 10-10h{cw - 20:.1f}a10 10 0 0 1 10 10v{hh - 10:.1f}h{-cw:.1f}z" fill="{bg}" stroke="{col}" stroke-width="1.6"/>'
        b += tlines(x + cw / 2, y0 + 22, nl, 15, col if tone != "navy" else NAVY, 700)
        yy = y0 + hh + 22
        for p in pl:
            b += f'<circle cx="{x + 16:.1f}" cy="{yy - 4.5:.1f}" r="3" fill="{col}"/>'
            b += tlines(x + 26, yy, p, size, INK, anchor="start")
            yy += len(p) * size * 1.32 + 8
        if vl:
            b += f'<line x1="{x + 12:.1f}" y1="{y0 + ch - len(vl) * 16.5 - 22:.1f}" x2="{x + cw - 12:.1f}" y2="{y0 + ch - len(vl) * 16.5 - 22:.1f}" stroke="{col}" stroke-opacity=".35"/>'
            b += tlines(x + cw / 2, y0 + ch - len(vl) * 16.5 - 4, vl, 12.5, col, 600)
    fb, h = footer(foot, y0 + ch)
    return doc(h, b + fb, title)


def table(title, sub, header_row, rows, foot=None, mono=(), widths=None, highlight=None):
    """highlight: index of a column to tint teal."""
    n = len(header_row)
    tw = W - 60
    ws = widths or [tw / n] * n
    s = tw / sum(ws)
    ws = [w * s for w in ws]
    hb, y0 = header(title, sub)
    b = hb
    hh = 34
    b += rect(30, y0, tw, hh, NAVY, NAVY, 8, 1)
    x = 30
    for j, hcell in enumerate(header_row):
        b += t(x + 12, y0 + 22, hcell, 12.5, "#fff", 700, anchor="start")
        x += ws[j]
    y = y0 + hh
    for i, row in enumerate(rows):
        cells = [wrap(c, ws[j] - 22, 12.5, j in mono) for j, c in enumerate(row)]
        rh = max(len(c) for c in cells) * 16.5 + 16
        b += f'<rect x="30" y="{y:.1f}" width="{tw}" height="{rh:.1f}" fill="{"#FBFAF7" if i % 2 else "#fff"}"/>'
        x = 30
        for j, c in enumerate(cells):
            if highlight == j:
                b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{ws[j]:.1f}" height="{rh:.1f}" fill="{TEAL_BG}"/>'
            b += tlines(x + 12, y + 21, c, 12.5, NAVY if j == 0 else INK, 600 if j == 0 else 400, "start", j in mono)
            x += ws[j]
        b += f'<line x1="30" y1="{y + rh:.1f}" x2="{30 + tw}" y2="{y + rh:.1f}" stroke="#E4DED1"/>'
        y += rh
    b += f'<rect x="30" y="{y0:.1f}" width="{tw}" height="{y - y0:.1f}" rx="8" fill="none" stroke="{NAVY}" stroke-opacity=".35"/>'
    fb, h = footer(foot, y)
    return doc(h, b + fb, title)


def tree(title, sub, root, branches, foot=None, tones=None, arrows=True):
    """branches: list of (name, [leaves])."""
    n = len(branches)
    gap = 16
    bw = (W - 60 - gap * (n - 1)) / n
    hb, y0 = header(title, sub)
    b = hb
    rl = wrap(root, 340, 15)
    rh = 20 + len(rl) * 19
    b += rect(W / 2 - 180, y0, 360, rh, NAVY, NAVY, 10, 1)
    b += tlines(W / 2, y0 + 24, rl, 15, "#fff", 700)
    cy = y0 + rh + 46
    heads = [wrap(nm, bw - 16, 13.5) for nm, _ in branches]
    hh = max(len(h) for h in heads) * 17.5 + 18
    leaves = [[wrap(l, bw - 26, 12) for l in ls] for _, ls in branches]
    lh = max(sum(len(x) * 15.6 + 6 for x in ls) for ls in leaves) + 16 if any(leaves) else 0
    for i, (hd, ls) in enumerate(zip(heads, leaves)):
        x = 30 + i * (bw + gap)
        col, bg = _tone(i, tones[i] if tones else None, ("teal", "gold", "navy"))
        b += pathd(f"M{W / 2:.1f} {y0 + rh:.1f} C {W / 2:.1f} {y0 + rh + 26:.1f}, {x + bw / 2:.1f} {cy - 26:.1f}, {x + bw / 2:.1f} {cy - 3:.1f}", end=arrows)
        b += rect(x, cy, bw, hh, bg, col, 9, 1.6)
        b += tlines(x + bw / 2, cy + 22, hd, 13.5, NAVY, 700)
        if ls:
            b += rect(x, cy + hh + 8, bw, lh, "#fff", col, 9, 1, dash=True)
            yy = cy + hh + 28
            for l in ls:
                b += tlines(x + 12, yy, l, 12, INK, anchor="start")
                yy += len(l) * 15.6 + 6
    fb, h = footer(foot, cy + hh + (lh + 8 if any(leaves) else 0))
    return doc(h, b + fb, title)


def code(title, sub, lines, notes, foot=None, panel_w=400):
    """lines: code lines; notes: list of (line_index, note) — numbered call-outs pointing at those lines."""
    hb, y0 = header(title, sub)
    b = hb
    lh = 21
    size = 13 if max(len(l) for l in lines) * 13 * 0.6 < panel_w - 30 else 11.5
    ph = len(lines) * lh + 28
    b += f'<rect x="30" y="{y0:.1f}" width="{panel_w}" height="{ph:.1f}" rx="10" fill="{NAVY}"/>'
    for i, ln in enumerate(lines):
        b += t(48, y0 + 26 + i * lh, ln, size, "#EAE3D2", 400, "start", True)
    nx = 30 + panel_w + 34
    nw = W - nx - 30
    ny = y0
    for k, (li, note) in enumerate(notes):
        nl = wrap(note, nw - 46, 12.5)
        nh = len(nl) * 16.5 + 14
        ty = y0 + 21 + li * lh + 7 * sum(1 for j, _ in notes[:k] if j == li)
        cy = max(ny + nh / 2, ty)
        top = cy - nh / 2
        b += pathd(f"M{30 + panel_w - 6} {ty:.1f} L {nx - 6} {cy:.1f}", GOLD, 1.4, gold=True)
        b += f'<circle cx="{30 + panel_w - 14}" cy="{ty:.1f}" r="9" fill="{GOLD}"/>' + t(30 + panel_w - 14, ty + 4, str(k + 1), 11, "#fff", 700)
        b += rect(nx, top, nw, nh, GOLD_BG, GOLD, 8, 1.2)
        b += f'<circle cx="{nx + 16}" cy="{top + 15:.1f}" r="9" fill="{GOLD}"/>' + t(nx + 16, top + 19, str(k + 1), 11, "#fff", 700)
        b += tlines(nx + 32, top + 19, nl, 12.5, INK, anchor="start")
        ny = top + nh + 10
    fb, h = footer(foot, max(y0 + ph, ny - 10))
    return doc(h, b + fb, title)


def cycle(title, sub, steps, foot=None):
    """steps: list of (heading, body) placed around an ellipse, clockwise from the top."""
    import math
    n = len(steps)
    hb, y0 = header(title, sub)
    cx, rx, ry = W / 2, 250, 120 if n <= 4 else 135
    cy = y0 + ry + 46
    bw, b = 190, hb
    b += f'<ellipse cx="{cx}" cy="{cy:.1f}" rx="{rx - 40}" ry="{ry - 30}" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-dasharray="6 6"/>'
    pos = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a), a))
    for i, (hd, bd) in enumerate(steps):
        x, y, a = pos[i]
        hl = wrap(hd, bw - 16, 13.5)
        bl = wrap(bd, bw - 16, 12) if bd else []
        bh = len(hl) * 17.5 + len(bl) * 15.6 + 22
        col, bg = TONES["teal" if i == 0 else "navy"]
        b += rect(x - bw / 2, y - bh / 2, bw, bh, bg, col, 10, 1.6)
        b += tlines(x, y - bh / 2 + 21, hl, 13.5, NAVY, 700)
        b += tlines(x, y - bh / 2 + 21 + len(hl) * 17.5 + 2, bl, 12, INK)
        a2 = -math.pi / 2 + 2 * math.pi * (i + 0.5) / n
        ax, ay = cx + (rx - 40) * math.cos(a2), cy + (ry - 30) * math.sin(a2)
        tx, ty = -math.sin(a2), math.cos(a2)
        b += f'<path d="M{ax - tx * 9 - math.cos(a2) * 0:.1f} {ay - ty * 9:.1f} l {tx * 9 + (-ty) * 5:.1f} {ty * 9 + tx * 5:.1f} l {tx * 9 - (-ty) * 5:.1f} {ty * 9 - tx * 5:.1f}" fill="none" stroke="{GOLD}" stroke-width="2"/>'
    fb, h = footer(foot, cy + ry + 46)
    return doc(h, b + fb, title)


def layers(title, sub, items, foot=None):
    """items: list of (name, description, tone) drawn as full-width bands, top to bottom, with arrows between."""
    hb, y0 = header(title, sub)
    b, y = hb, y0
    for i, (name, desc, *tone) in enumerate(items):
        col, bg = TONES[(tone[0] if tone else None) or ("teal" if i == 0 else "navy")]
        dl = wrap(desc, W - 30 - 250 - 16, 12.5)
        bh = max(44, len(dl) * 16.5 + 20)
        b += rect(30, y, W - 60, bh, bg, col, 10, 1.5)
        nl = wrap(name, 190, 14)
        b += tlines(48, y + bh / 2 - (len(nl) - 1) * 9 + 5, nl, 14, NAVY, 700, "start")
        b += tlines(250, y + bh / 2 - (len(dl) - 1) * 8.25 + 4.5, dl, 12.5, INK, anchor="start")
        y += bh
        if i < len(items) - 1:
            b += arrow(W / 2, y + 2, W / 2, y + 20)
            y += 22
    fb, h = footer(foot, y)
    return doc(h, b + fb, title)
