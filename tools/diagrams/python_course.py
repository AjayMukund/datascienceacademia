"""Teaching diagrams for the Python Programming portal course → assets/lessons/python/diagrams/*.svg

    python tools/diagrams/python_course.py

Brand palette on white: navy text/lines, teal = data/values, gold = highlights. Fonts fall back to system fonts
because the SVGs are shown as <img> (page web fonts are not available inside them).
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "python" / "diagrams"
NAVY, TEAL, GOLD, IVORY, INK, MUTED = "#10263D", "#2E7A72", "#B08D4F", "#F6F3EC", "#282D30", "#5B6670"
TEAL_BG, GOLD_BG, NAVY_BG, RED = "#E6F1EF", "#F6EEDD", "#E8ECF1", "#B3261E"
SANS = "Outfit, 'Segoe UI', Roboto, Arial, sans-serif"
MONO = "'Fira Code', Consolas, 'Courier New', monospace"


def svg(w: int, h: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{NAVY}"/></marker>'
            f'<marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{GOLD}"/></marker></defs>'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>')


def t(x, y, s, size=15, fill=INK, weight=400, anchor="middle", mono=False, italic=False):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{" font-style=" + chr(34) + "italic" + chr(34) if italic else ""}>{escape(str(s))}</text>')


def box(x, y, w, h, fill=NAVY_BG, stroke=NAVY, rx=10, sw=1.6, dash=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
            f'{" stroke-dasharray=" + chr(34) + "6 5" + chr(34) if dash else ""}/>')


def line(x1, y1, x2, y2, color=NAVY, sw=1.8, arrow=True, dash=False, gold=False):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GOLD if gold else color}" stroke-width="{sw}"'
            f'{" stroke-dasharray=" + chr(34) + "5 4" + chr(34) if dash else ""}'
            f'{" marker-end=" + chr(34) + ("url(#ag)" if gold else "url(#a)") + chr(34) if arrow else ""}/>')


def path(d, color=NAVY, sw=1.8, arrow=True, gold=False):
    return (f'<path d="{d}" fill="none" stroke="{GOLD if gold else color}" stroke-width="{sw}"'
            f'{" marker-end=" + chr(34) + ("url(#ag)" if gold else "url(#a)") + chr(34) if arrow else ""}/>')


def diamond(cx, cy, w, h, label, fill=GOLD_BG):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    return f'<polygon points="{pts}" fill="{fill}" stroke="{GOLD}" stroke-width="1.8"/>' + t(cx, cy + 5, label, 14, NAVY, 600, mono=True)


def heading(w, s, sub=None):
    out = t(w / 2, 34, s, 19, NAVY, 700)
    if sub:
        out += t(w / 2, 56, sub, 13.5, MUTED)
    return out


# ── 1. variables are names that point to objects ────────────────────────────
def variables():
    W, H = 760, 330
    b = heading(W, "Variables are names that point to values", "name = value  →  Python creates the value, then sticks the name on it")
    rows = [("name", '"Priya"', "str"), ("age", "22", "int"), ("cgpa", "9.1", "float"), ("placed", "True", "bool")]
    for i, (n, v, ty) in enumerate(rows):
        y = 88 + i * 58
        b += box(70, y, 150, 40, GOLD_BG, GOLD) + t(145, y + 26, n, 16, NAVY, 600, mono=True)
        b += line(222, y + 20, 388, y + 20)
        b += box(392, y, 190, 40, TEAL_BG, TEAL) + t(487, y + 26, v, 16, NAVY, 600, mono=True)
        b += t(600, y + 26, f"type: {ty}", 13.5, MUTED, anchor="start", mono=True)
    b += t(145, 80, "NAMES", 11.5, GOLD, 700) + t(487, 80, "VALUES (objects in memory)", 11.5, TEAL, 700)
    return svg(W, H, b, "Variables are names that point to values")


# ── 2. list indexing & slicing ───────────────────────────────────────────────
def list_indexing():
    W, H = 760, 300
    items = ["Gold", "Silver", "Bronze", "Merit", "Finalist"]
    b = heading(W, "List indexing: count from 0, or from the end with negatives")
    x0, cw, y = 105, 110, 110
    b += t(x0 - 16, y - 18, "index", 12.5, NAVY, 600, anchor="end") + t(x0 - 16, y + 80, "negative", 12.5, GOLD, 600, anchor="end")
    for i, it in enumerate(items):
        x = x0 + i * cw
        hl = 2 <= i < 4
        b += box(x, y, cw - 8, 50, TEAL_BG if hl else NAVY_BG, TEAL if hl else NAVY, 8)
        b += t(x + (cw - 8) / 2, y + 31, f'"{it}"', 14.5, NAVY, 600, mono=True)
        b += t(x + (cw - 8) / 2, y - 12, i, 15, NAVY, 700, mono=True)
        b += t(x + (cw - 8) / 2, y + 76, i - 5, 15, GOLD, 700, mono=True)
    b += f'<path d="M{x0 + 2 * cw} 232 v10 h{2 * cw - 8} v-10" fill="none" stroke="{TEAL}" stroke-width="2"/>'
    b += t(x0 + 3 * cw - 4, 266, "rankings[2:4]  →  ['Bronze', 'Merit']   (stop index 4 is NOT included)", 14, TEAL, 600, mono=True)
    b += t(x0 + 4 * cw + 46, 286, "rankings[-1] → 'Finalist'", 13, GOLD, 600, mono=True)
    return svg(W, H, b, "List indexing and slicing")


# ── 3. if / elif / else flowchart ───────────────────────────────────────────
def if_elif_else():
    W, H = 760, 420
    b = heading(W, "if / elif / else — Python checks conditions top to bottom", "and runs only the FIRST block whose condition is True")
    b += box(300, 76, 160, 38, IVORY, NAVY, 19) + t(380, 100, "score = 78", 14.5, NAVY, 600, mono=True)
    conds = [("score >= 90", '"A"', 160), ("score >= 75", '"B"', 250), ("score >= 60", '"C"', 340)]
    b += line(380, 114, 380, 134)
    for i, (c, g, cy) in enumerate(conds):
        b += diamond(380, cy, 220, 56, c)
        b += line(490, cy, 560, cy, gold=True) + t(526, cy - 7, "True", 12, GOLD, 700)
        hit = i == 1
        b += box(564, cy - 20, 150, 40, TEAL_BG if hit else NAVY_BG, TEAL if hit else NAVY, 8, 2.4 if hit else 1.6)
        b += t(639, cy + 6, f"grade = {g}", 14, NAVY, 600, mono=True)
        if i < 2:
            b += line(380, cy + 28, 380, conds[i + 1][2] - 30) + t(392, cy + 50, "False", 12, MUTED, 700, anchor="start")
    b += line(380, 368, 380, 380) + t(392, 380, "False", 12, MUTED, 700, anchor="start")
    b += line(270, 340, 220, 340, arrow=False, color="#fff")
    b += box(150, 384, 200, 32, NAVY_BG, NAVY, 8) + t(250, 405, 'else:  grade = "F"', 13.5, NAVY, 600, mono=True)
    b += path("M380 368 Q 380 400 352 400")
    b += t(120, 250, "78 ≥ 90? No", 13, MUTED, anchor="middle") + t(120, 272, "78 ≥ 75? Yes → B", 13, TEAL, 700)
    b += t(120, 294, "(the rest is skipped)", 12, MUTED, italic=True)
    return svg(W, H, b, "if elif else flowchart")


# ── 4. for loop ──────────────────────────────────────────────────────────────
def for_loop():
    W, H = 760, 320
    b = heading(W, "A for loop takes each item in turn", "for score in scores:  — the loop variable is re-assigned on every pass")
    vals = [82, 45, 91, 67]
    for i, v in enumerate(vals):
        x = 80 + i * 110
        b += box(x + 20, 92, 90, 46, TEAL_BG, TEAL, 8) + t(x + 45, 121, v, 17, NAVY, 700, mono=True)
        b += t(x + 65, 84, f"pass {i + 1}", 12, MUTED)
        b += path(f"M{x + 65} 140 C {x + 65} 210, 560 190, 560 222", sw=1.4, gold=(i == 0))
    b += t(64, 121, "scores", 12.5, TEAL, 700, anchor="end", mono=True)
    b += box(500, 224, 210, 64, GOLD_BG, GOLD, 10)
    b += t(605, 248, "score = <next item>", 14, NAVY, 600, mono=True) + t(605, 272, "run the indented body", 13, NAVY)
    b += t(605, 308, "no items left → loop ends, code continues", 12.5, MUTED, italic=True)
    return svg(W, H, b, "How a for loop iterates")


# ── 5. function call ─────────────────────────────────────────────────────────
def function_call():
    W, H = 760, 300
    b = heading(W, "A function: inputs in, one result out", "def grade(score, pass_mark=40):  …  return result")
    b += box(40, 110, 170, 82, TEAL_BG, TEAL) + t(125, 140, "arguments", 12, TEAL, 700) + t(125, 166, "grade(78)", 16, NAVY, 700, mono=True)
    b += line(212, 151, 268, 151)
    b += box(272, 88, 240, 126, NAVY, NAVY, 14)
    b += t(392, 118, "def grade(score, pass_mark=40):", 11.5, IVORY, 600, mono=True)
    b += t(392, 146, "score = 78", 13.5, "#CFE6E2", mono=True) + t(392, 168, "pass_mark = 40 (default)", 12.5, "#CFE6E2", mono=True)
    b += t(392, 198, "local variables live here", 11.5, "#E8D7B4", italic=True)
    b += line(514, 151, 568, 151, gold=True)
    b += box(572, 110, 150, 82, GOLD_BG, GOLD) + t(647, 140, "return value", 12, GOLD, 700) + t(647, 166, '"B"', 18, NAVY, 700, mono=True)
    b += t(380, 262, "result = grade(78)   →   result is \"B\";  score and pass_mark disappear when the function ends", 13, MUTED, mono=True)
    return svg(W, H, b, "How a function call works")


# ── 6. class vs objects ──────────────────────────────────────────────────────
def class_objects():
    W, H = 760, 340
    b = heading(W, "A class is a blueprint; objects are things built from it")
    b += box(40, 80, 240, 216, NAVY, NAVY, 14)
    b += t(160, 110, "class Student", 16, IVORY, 700, mono=True)
    b += f'<line x1="60" y1="124" x2="260" y2="124" stroke="#3A5470"/>'
    b += t(60, 150, "attributes", 11.5, "#E8D7B4", 700, anchor="start")
    b += t(70, 174, "name, course, score", 13.5, IVORY, anchor="start", mono=True)
    b += t(60, 210, "methods", 11.5, "#E8D7B4", 700, anchor="start")
    b += t(70, 234, "grade()", 13.5, IVORY, anchor="start", mono=True) + t(70, 258, "summary()", 13.5, IVORY, anchor="start", mono=True)
    objs = [("s1", "Priya", "Python", 92), ("s2", "Arun", "SQL", 74)]
    for i, (v, n, c, s) in enumerate(objs):
        y = 88 + i * 112
        b += line(282, 188, 452, y + 44, gold=True)
        b += box(456, y, 264, 92, TEAL_BG, TEAL, 12)
        b += t(470, y + 26, f'{v} = Student("{n}", …)', 13.5, NAVY, 700, anchor="start", mono=True)
        b += t(470, y + 52, f'name="{n}"  course="{c}"', 12.5, INK, anchor="start", mono=True)
        b += t(470, y + 74, f"score={s}   s{i + 1}.grade() works", 12.5, INK, anchor="start", mono=True)
    b += t(370, 322, "One class, many objects — each object keeps its own attribute values", 13, MUTED, italic=True)
    return svg(W, H, b, "Class and objects")


# ── 7. inheritance ───────────────────────────────────────────────────────────
def inheritance():
    W, H = 760, 330
    b = heading(W, "Inheritance: child classes reuse and extend the parent")
    b += box(270, 74, 220, 86, NAVY, NAVY, 12)
    b += t(380, 102, "class Employee", 15, IVORY, 700, mono=True)
    b += t(380, 126, "name, salary", 12.5, "#CFE6E2", mono=True) + t(380, 146, "annual_pay()", 12.5, "#CFE6E2", mono=True)
    kids = [(70, "Manager(Employee)", "+ team_size", "annual_pay() + bonus"), (450, "Intern(Employee)", "+ college", "annual_pay() → stipend")]
    for x, n, a, m in kids:
        b += line(x + 120, 214, 380 + (-60 if x < 300 else 60), 162)
        b += box(x, 216, 240, 88, TEAL_BG, TEAL, 12)
        b += t(x + 120, 242, f"class {n}", 13.5, NAVY, 700, mono=True)
        b += t(x + 120, 266, a, 12.5, TEAL, 600, mono=True) + t(x + 120, 288, m, 12.5, GOLD, 600, mono=True)
    b += t(380, 196, "inherits", 12, MUTED, italic=True)
    b += t(380, 322, "teal = new in the child   ·   gold = parent method overridden (super() can still call the parent)", 12.5, MUTED)
    return svg(W, H, b, "Inheritance hierarchy")


# ── 8. try / except / else / finally ─────────────────────────────────────────
def exceptions():
    W, H = 760, 330
    b = heading(W, "try / except / else / finally — which blocks run?")
    b += box(300, 72, 160, 44, NAVY_BG, NAVY, 10) + t(380, 99, "try:", 15, NAVY, 700, mono=True)
    b += line(345, 118, 170, 178) + t(225, 146, "error raised", 12.5, RED, 700)
    b += line(415, 118, 590, 178) + t(540, 146, "no error", 12.5, TEAL, 700)
    b += box(70, 180, 200, 50, "#F9E6E4", RED, 10) + t(170, 210, "except ValueError:", 14, NAVY, 700, mono=True)
    b += box(490, 180, 200, 50, TEAL_BG, TEAL, 10) + t(590, 210, "else:", 14, NAVY, 700, mono=True)
    b += line(170, 232, 330, 268) + line(590, 232, 430, 268)
    b += box(300, 270, 160, 44, GOLD_BG, GOLD, 10) + t(380, 297, "finally:", 15, NAVY, 700, mono=True)
    b += t(380, 325, "finally ALWAYS runs — use it to close files and release resources", 12.5, MUTED, italic=True)
    return svg(W, H, b, "Exception handling flow")


# ── 9. broadcasting ──────────────────────────────────────────────────────────
def broadcasting():
    W, H = 760, 300
    b = heading(W, "NumPy broadcasting: the smaller array is stretched to fit", "prices (shape 2×3)  ×  rates (shape 3,)  →  result (shape 2×3)  — no loops")

    def grid(x, y, vals, fill, stroke, ghost_rows=()):
        out = ""
        for r, row in enumerate(vals):
            for c, v in enumerate(row):
                g = r in ghost_rows
                out += box(x + c * 58, y + r * 44, 54, 40, "#fff" if g else fill, stroke, 6, 1.4, dash=g)
                out += t(x + c * 58 + 27, y + r * 44 + 26, v, 14, MUTED if g else NAVY, 600, mono=True)
        return out
    b += grid(40, 100, [[100, 200, 300], [400, 500, 600]], NAVY_BG, NAVY) + t(127, 92, "prices", 12.5, NAVY, 700, mono=True)
    b += t(240, 150, "×", 30, NAVY, 700)
    b += grid(270, 100, [[1.1, 1.2, 1.5], [1.1, 1.2, 1.5]], GOLD_BG, GOLD, ghost_rows=(1,)) + t(357, 92, "rates", 12.5, GOLD, 700, mono=True)
    b += t(357, 210, "row copied virtually", 11.5, MUTED, italic=True)
    b += t(470, 150, "=", 30, NAVY, 700)
    b += grid(500, 100, [[110, 240, 450], [440, 600, 900]], TEAL_BG, TEAL) + t(587, 92, "result", 12.5, TEAL, 700, mono=True)
    b += t(380, 262, "Rule: compare shapes from the right; sizes must match or one of them must be 1", 13.5, NAVY, 600)
    return svg(W, H, b, "NumPy broadcasting")


# ── 10. DataFrame anatomy ────────────────────────────────────────────────────
def dataframe():
    W, H = 760, 330
    b = heading(W, "Anatomy of a pandas DataFrame")
    cols = ["Name", "City", "Python", "SQL"]
    rows = [["Priya", "Chennai", 92, 88], ["Arun", "Mumbai", 74, 81], ["Bala", "Delhi", 85, 69]]
    x0, y0, cw, rh = 150, 98, 120, 40
    for c, name in enumerate(cols):
        b += box(x0 + c * cw, y0, cw - 4, rh, NAVY, NAVY, 6) + t(x0 + c * cw + 58, y0 + 26, name, 14, IVORY, 700, mono=True)
    for r, row in enumerate(rows):
        b += box(x0 - 64, y0 + (r + 1) * rh + 4, 56, rh - 4, GOLD_BG, GOLD, 6) + t(x0 - 36, y0 + (r + 1) * rh + 28, r, 14, NAVY, 700, mono=True)
        for c, v in enumerate(row):
            hl = c == 2
            b += box(x0 + c * cw, y0 + (r + 1) * rh + 4, cw - 4, rh - 4, TEAL_BG if hl else "#fff", TEAL if hl else "#C9D1D9", 4, 1.2)
            b += t(x0 + c * cw + 58, y0 + (r + 1) * rh + 28, v, 13.5, NAVY, 400, mono=True)
    b += t(x0 + 2 * cw + 58, y0 + 4 * rh + 30, 'df["Python"]  → a Series (one column)', 13, TEAL, 700, mono=True)
    b += t(x0 + 1.5 * cw, 84, "column labels  →  df.columns", 12.5, NAVY, 600, mono=True)
    b += t(52, 190, "index", 12.5, GOLD, 700) + t(52, 208, "df.index", 11.5, GOLD, mono=True)
    b += t(380, 314, "df.shape → (3, 4)  ·  df.loc[0, \"City\"] → \"Chennai\"  ·  df.iloc[1, 2] → 74", 13, MUTED, mono=True)
    return svg(W, H, b, "Anatomy of a pandas DataFrame")


# ── 11. groupby split-apply-combine ─────────────────────────────────────────
def groupby():
    W, H = 760, 330
    b = heading(W, "groupby = split → apply → combine", 'df.groupby("City")["Score"].mean()')
    data = [("Chennai", 90), ("Mumbai", 70), ("Chennai", 80), ("Mumbai", 60)]
    for i, (c, s) in enumerate(data):
        y = 90 + i * 44
        fill = TEAL_BG if c == "Chennai" else GOLD_BG
        b += box(30, y, 180, 38, fill, TEAL if c == "Chennai" else GOLD, 6) + t(120, y + 25, f"{c}  {s}", 14, NAVY, 600, mono=True)
    b += t(120, 80, "1. data", 12.5, NAVY, 700)
    b += line(214, 160, 270, 130) + line(214, 160, 270, 222)
    b += box(274, 96, 170, 76, TEAL_BG, TEAL, 8) + t(359, 124, "Chennai", 13.5, NAVY, 700, mono=True) + t(359, 150, "90, 80", 14, NAVY, mono=True)
    b += box(274, 188, 170, 76, GOLD_BG, GOLD, 8) + t(359, 216, "Mumbai", 13.5, NAVY, 700, mono=True) + t(359, 242, "70, 60", 14, NAVY, mono=True)
    b += t(359, 86, "2. split", 12.5, NAVY, 700)
    b += line(446, 134, 500, 134) + line(446, 226, 500, 226)
    b += t(530, 138, "mean", 13, MUTED, italic=True) + t(530, 230, "mean", 13, MUTED, italic=True) + t(530, 86, "3. apply", 12.5, NAVY, 700)
    b += line(560, 134, 600, 160) + line(560, 226, 600, 196)
    b += box(604, 140, 130, 76, NAVY, NAVY, 8) + t(669, 168, "Chennai  85", 13, IVORY, 600, mono=True) + t(669, 194, "Mumbai   65", 13, IVORY, 600, mono=True)
    b += t(669, 130, "4. combine", 12.5, NAVY, 700)
    b += t(380, 306, "Swap .mean() for .sum(), .count(), .max() or .agg([...]) — the split and combine stay the same", 13, MUTED, italic=True)
    return svg(W, H, b, "groupby split apply combine")


# ── 12. Matplotlib figure anatomy ───────────────────────────────────────────
def mpl_anatomy():
    W, H = 760, 400
    b = heading(W, "Parts of a Matplotlib figure", "fig, ax = plt.subplots()  — the Figure is the page, each Axes is one chart on it")
    b += box(40, 72, 680, 300, "#FBFAF7", GOLD, 12, 2, dash=True) + t(58, 94, "Figure  (fig)", 13, GOLD, 700, anchor="start")
    b += box(150, 108, 460, 220, "#fff", NAVY, 6, 1.6)
    b += t(380, 130, "ax.set_title(\"Course Enrolments\")", 13, NAVY, 700, mono=True)
    bars = [120, 90, 150, 70]
    for i, v in enumerate(bars):
        b += f'<rect x="{220 + i * 85}" y="{300 - v}" width="50" height="{v}" fill="{TEAL}" opacity="{.55 + .1 * i}"/>'
    b += line(200, 300, 590, 300, arrow=False) + line(200, 300, 200, 142, arrow=False)
    for i in range(4):
        b += line(200, 300 - i * 50, 194, 300 - i * 50, arrow=False)
    b += t(395, 320, "ax.set_xlabel(\"Course\")", 12, NAVY, mono=True)
    b += f'<text x="172" y="225" font-family="{MONO}" font-size="12" fill="{NAVY}" text-anchor="middle" transform="rotate(-90 172 225)">ax.set_ylabel(…)</text>'
    b += box(500, 146, 100, 30, "#fff", "#9AA5B1", 4, 1) + f'<rect x="510" y="155" width="14" height="12" fill="{TEAL}"/>' + t(560, 166, "legend", 11.5, NAVY, anchor="middle")
    b += t(628, 165, "ax.legend()", 12, GOLD, 600, anchor="start", mono=True) + line(626, 160, 604, 160, gold=True)
    b += t(110, 300, "ticks", 12, GOLD, 600) + line(130, 296, 190, 296, gold=True)
    b += t(632, 255, "Axes (ax)", 13, NAVY, 700, anchor="start") + line(630, 250, 612, 250)
    b += t(380, 392, "Set everything on ax — it scales to dashboards with many Axes: fig, axes = plt.subplots(2, 2)", 12.5, MUTED, italic=True)
    return svg(W, H, b, "Parts of a Matplotlib figure")


# ── 13. dictionary key → value ───────────────────────────────────────────────
def dictionary():
    W, H = 760, 300
    b = heading(W, "A dictionary maps unique keys to values", 'student = {"name": "Priya", "city": "Chennai", "score": 92}')
    pairs = [('"name"', '"Priya"'), ('"city"', '"Chennai"'), ('"score"', "92")]
    for i, (k, v) in enumerate(pairs):
        y = 84 + i * 58
        b += box(120, y, 170, 42, GOLD_BG, GOLD, 8) + t(205, y + 27, k, 15, NAVY, 700, mono=True)
        b += line(292, y + 21, 420, y + 21)
        b += box(424, y, 200, 42, TEAL_BG, TEAL, 8) + t(524, y + 27, v, 15, NAVY, 600, mono=True)
    b += t(205, 76, "KEYS (unique, immutable)", 11.5, GOLD, 700) + t(524, 76, "VALUES (anything)", 11.5, TEAL, 700)
    b += t(380, 276, 'student["city"] → "Chennai"   ·   student.get("phone", "N/A") → "N/A" (no KeyError)', 13, MUTED, mono=True)
    return svg(W, H, b, "Dictionary keys and values")


DIAGRAMS = {
    "variables": variables, "list-indexing": list_indexing, "if-elif-else": if_elif_else, "for-loop": for_loop,
    "function-call": function_call, "class-objects": class_objects, "inheritance": inheritance, "exceptions": exceptions,
    "broadcasting": broadcasting, "dataframe": dataframe, "groupby": groupby, "matplotlib-anatomy": mpl_anatomy,
    "dictionary": dictionary,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(len(DIAGRAMS), "diagrams ->", OUT)
