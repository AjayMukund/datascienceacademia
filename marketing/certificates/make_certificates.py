"""Course, internship and internship-project certificates: A4 landscape PDFs with a certificate number and a QR code.

    python marketing/certificates/make_certificates.py --new dec-2026-ml          start a batch file from the interns' list
    python marketing/certificates/make_certificates.py dec-2026-ml                make the PDFs + the SQL for approved rows

Everything personal stays in docs/private/certificates/ (git-ignored):
    <batch>.csv                   one row per certificate; fill in project_title, supervisor, issued; set approved = yes
    <batch>/<number>_<name>.pdf   the certificates, each with two empty digital-signature fields
    <batch>.sql                   the owner pastes this into Supabase BEFORE sending, so the QR codes work
    template/<kind>.svg|png       the designer's blank templates (course, internship, project). Without one, a plain
                                  stand-in marked DRAFT is drawn and the files go to <batch>-drafts/ instead.

Number: DSA/<CC|IC|PC>/<subject>/<YYMM of issue>/<running no.>-<5 random characters>. The random part stops people from
typing 001, 002, 003… into the Verify page and collecting names. Numbers are saved to the CSV and never change.
Wording rule: internships are "NEP 2020-aligned", never AICTE; no grades, no hours, no notary line.
"""
from __future__ import annotations

import csv
import datetime as dt
import html
import os
import re
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "marketing/offer-letters"))
PRIVATE = Path(os.environ.get("DSA_PRIVATE") or ROOT / "docs/private")
BASE = PRIVATE / "certificates"
INTERNS = PRIVATE / "internship/dec-2026-interns.csv"
LOGO = Path(os.environ.get("DSA_LOGO") or ROOT / "Logo Design/Final_PNG_Logo_RGB/DSA-Logo-Horizontal-Colour-OnLight-GoldDivider-RGB.png")
FONTS = ROOT / "tools/.fonts-ttf"
VERIFY_URL = "https://datascienceacademia.in/verify.html?cert="
UDYAM_NO = "UDYAM-TN-02-0166477"
SIGNATORIES = [("Advocate Chamundeeswari", "Managing Director"), ("Ajay Mukund S", "Founder & Director — Academic & Technology")]
FIELDS = ["cert_no", "kind", "name", "degree", "college", "title", "programme", "supervisor", "start", "end", "issued", "approved"]
KIND = {"course": "CC", "internship": "IC", "project": "PC"}
HEADING = {"course": "CERTIFICATE OF COMPLETION", "internship": "INTERNSHIP COMPLETION CERTIFICATE", "project": "PROJECT COMPLETION CERTIFICATE"}
SUBJECT = {
    "Python Programming": "PY", "SQL for Data Science": "SQL", "R Programming": "R", "Machine Learning": "ML",
    "Natural Language Processing": "NLP", "Feature Engineering & Model Selection": "FE", "Deep Learning": "DL",
    "Computer Vision": "CV", "Large Language Models": "LLM", "Generative AI": "GEN", "Reinforcement Learning": "RL",
    "MLOps & Model Deployment": "OPS", "Data Visualization": "DV", "Excel for Data Analysis": "XL", "Tableau": "TAB",
    "Power BI": "PBI", "Microsoft Azure": "AZ", "AWS for Data Science": "AWS",
}
CODE_CHARS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"      # no 0/O, 1/I/L
NAVY, GOLD, IVORY, INK = "#10263D", "#C9A970", "#F6F3EC", "#282D30"

# Changing text: kind → [(field, centre y in mm, size pt, weight, most lines)]. Match these to the designer's filled samples.
LAYOUT = {
    "course": [("name", 74, 28, 700, 1), ("title", 98, 20, 600, 2), ("line1", 121, 12, 400, 1)],
    "internship": [("name", 71, 28, 700, 1), ("line1", 82, 11, 400, 2), ("title", 101, 20, 600, 1), ("line2", 118, 12, 400, 1)],
    "project": [("name", 70, 28, 700, 1), ("line1", 81, 11, 400, 2), ("title", 102, 18, 600, 2), ("line2", 117, 12, 400, 1), ("line3", 125, 12, 400, 1)],
}
FIXED = {      # only drawn on the stand-in; the designer's template already contains these
    "course": [("This is to certify that", 62, 12), ("has successfully completed the course", 86, 12), ("conducted by Data Science Academia, Chennai,", 113, 12)],
    "internship": [("This is to certify that", 60, 12), ("has successfully completed an internship as a", 91, 12),
                   ("at Data Science Academia, Chennai,", 111, 12), ("NEP 2020-aligned, project-based internship", 127, 10)],
    "project": [("This is to certify that", 59, 12), ("has successfully completed the project", 90, 12)],
}


def d(value: str) -> dt.date:
    return dt.datetime.strptime(value.strip(), "%d %B %Y").date()


def show(value: str) -> str:
    x = d(value)
    return f"{x.day} {x:%B %Y}"


def subject(r: dict) -> str:
    text = r["title"] if r["kind"] != "project" else r["programme"]
    hit = SUBJECT.get(text.strip()) or next((v for k, v in sorted(SUBJECT.items(), key=lambda kv: -len(kv[0])) if text.startswith(k)), None)
    if not hit:
        raise SystemExit(f"No subject code for '{text}': add it to SUBJECT in make_certificates.py")
    return hit


def problems(r: dict) -> list[str]:
    need = {"course": ["name", "title", "start", "end", "issued"],
            "internship": ["name", "degree", "college", "title", "start", "end", "issued"],
            "project": ["name", "degree", "college", "title", "programme", "supervisor", "issued"]}
    if r["kind"] not in KIND:
        return [f"kind must be one of {', '.join(KIND)}"]
    out = [f"{f} is empty" for f in need[r["kind"]] if not r[f]]
    for f in ("start", "end", "issued"):
        if r[f]:
            try:
                d(r[f])
            except ValueError:
                out.append(f"{f} must look like 31 January 2027")
    if not out and r["kind"] == "course" and r["title"] not in SUBJECT:
        out.append(f"'{r['title']}' is not one of the 18 course names")
    if not out and r["start"] and r["end"]:
        if d(r["end"]) < d(r["start"]):
            out.append("end is before start")
        if d(r["issued"]) < d(r["end"]):
            out.append("issued before the end date")
    return out


def texts(r: dict) -> dict:
    t = {"name": r["name"], "title": r["title"]}
    who = f"{r['degree']}, {r['college']}"
    if r["kind"] == "course":
        t["line1"] = f"from {show(r['start'])} to {show(r['end'])}, including the course project."
    elif r["kind"] == "internship":
        t |= {"line1": who, "line2": f"from {show(r['start'])} to {show(r['end'])}."}
    else:
        t |= {"line1": who, "line2": f"as part of the {r['programme']}",
              "line3": f"at Data Science Academia, Chennai, under the guidance of {r['supervisor']}."}
    return t


def template_for(kind: str) -> Path | None:
    return next((p for p in (BASE / "template" / f"{kind}.{x}" for x in ("svg", "png")) if p.exists()), None)


def page_html(r: dict, template: Path | None) -> str:
    from make_offer_letters import data_uri, qr_svg
    e = html.escape
    at = lambda y, pt, body, w=400, c=INK, x=148.5, cls="", extra="": (
        f'<div class="t {cls}" {extra} style="left:{x}mm;top:{y}mm;font-size:{pt}pt;font-weight:{w};color:{c}">{body}</div>')
    out = []
    if template:
        out.append(f'<img class="bg" src="{data_uri(template, "image/svg+xml" if template.suffix == ".svg" else "image/png")}">')
    else:
        import make_offer_letters as letters
        letters.LOGO = LOGO
        out.append('<div class="b1"></div><div class="b2"></div><div class="draft">DRAFT</div>')
        out.append(f'<img class="logo" src="{letters.logo_uri()}">' if LOGO.exists() else "")
        out.append(at(47, 26, HEADING[r["kind"]], 700, NAVY))
        out += [at(y, pt, e(s)) for s, y, pt in FIXED[r["kind"]]]
        for x, (name, role) in zip((52, 245), SIGNATORIES):
            out += [f'<div class="line" style="left:{x - 28}mm"></div>', at(164, 11, e(name), 600, NAVY, x), at(170, 8.5, e(role), 400, INK, x)]
        out += [at(168, 8, "Scan to verify"), at(187, 8.5, f"Verify at datascienceacademia.in/verify.html &nbsp;·&nbsp; MSME Udyam Reg. No. {UDYAM_NO}")]
    t = texts(r)
    for f, y, pt, w, lines in LAYOUT[r["kind"]]:
        out.append(at(y, pt, e(t[f]), w, NAVY if w > 400 else INK, cls="fit", extra=f'data-f="{f}" data-lines="{lines}"'))
    out.append(f'<img class="qr" src="{qr_svg(VERIFY_URL + r["cert_no"].replace("/", "-"))}">')
    out.append(at(179, 10, f'Certificate No: <b>{e(r["cert_no"])}</b> &nbsp;·&nbsp; Date of issue: <b>{show(r["issued"])}</b>'))
    out += [f'<div class="sig" style="left:{x}mm"></div>' for x in (24, 217)]
    fonts = "".join(f"@font-face{{font-family:Outfit;font-weight:{w};src:url({data_uri(FONTS / f'outfit-{w}.ttf', 'font/ttf')})}}" for w in (400, 600, 700))
    return f"""<!doctype html><meta charset=utf-8><title>{e(HEADING[r['kind']].title())} – {e(r['name'])}</title><style>{fonts}
@page{{size:297mm 210mm;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font-family:Outfit}}
.p{{position:relative;width:297mm;height:210mm;overflow:hidden;background:{IVORY}}}.p>*{{position:absolute}}.bg{{inset:0;width:297mm;height:210mm}}
.t{{transform:translate(-50%,-50%);text-align:center;white-space:nowrap;line-height:1.2}}.t b{{font-weight:600;color:{NAVY}}}
.fit.wrap{{white-space:normal;width:240mm;text-wrap:balance}}
.b1{{inset:8mm;border:1.2mm solid {NAVY}}}.b2{{inset:11mm;border:.5mm solid {GOLD}}}.logo{{height:16mm;top:18mm;left:50%;transform:translateX(-50%)}}
.draft{{left:148.5mm;top:100mm;transform:translate(-50%,-50%) rotate(-24deg);font-size:130pt;font-weight:700;color:#10263d0d}}
.line{{top:159mm;width:56mm;border-top:.3mm solid {NAVY}}}.qr{{left:137mm;top:139.5mm;width:23mm;height:23mm}}.sig{{top:140mm;width:56mm;height:18mm}}
</style><div class=p>{''.join(out)}</div>"""


# Long text: wrap if the field may use more lines, otherwise shrink; report anything that still doesn't fit.
FIT_JS = """() => { const mm = 96/25.4, max = 240*mm, bad = [];
 for (const el of document.querySelectorAll('.fit')) {
   const lines = +el.dataset.lines; let pt = parseFloat(el.style.fontSize); const min = pt*0.7;
   if (el.scrollWidth > max && lines > 1) el.classList.add('wrap');
   const over = () => el.classList.contains('wrap') ? el.getBoundingClientRect().height > lines*pt*96/72*1.2+2 : el.scrollWidth > max;
   while (over() && pt > min) { pt -= .5; el.style.fontSize = pt+'pt'; }
   if (over()) bad.push(el.dataset.f + ' is too long'); }
 const r = [...document.querySelectorAll('.fit')].map(e => [e.dataset.f, e.getBoundingClientRect()]);
 for (let i=1;i<r.length;i++) if (r[i][1].top < r[i-1][1].bottom-1) bad.push(r[i-1][0]+' overlaps '+r[i][0]);
 return bad; }"""


def q(v: str | None) -> str:
    return "null" if not v else "'" + v.replace("'", "''") + "'"


def write_sql(path: Path, rows: list[dict]) -> None:
    date = lambda v: q(d(v).isoformat()) + "::date" if v else "null::date"
    vals = ",\n".join(f"  ({q(r['cert_no'])}, {q(r['kind'])}, {q(r['name'])}, {q(r['title'])}, {q(r['programme'] if r['kind'] == 'project' else '')}, "
                      f"{date(r['start'])}, {date(r['end'])}, {date(r['issued'])})" for r in rows)
    path.write_text((Path(__file__).parent / "register.sql").read_text(encoding="utf-8").replace("create table", "begin;\n\ncreate table", 1) + f"""
insert into public.issued_certificates (cert_no, kind, holder_name, title, programme, start_on, end_on, issued_on) values
{vals}
on conflict (cert_no) do update set kind = excluded.kind, holder_name = excluded.holder_name, title = excluded.title,
  programme = excluded.programme, start_on = excluded.start_on, end_on = excluded.end_on, issued_on = excluded.issued_on;

commit;

-- check: should list {len(rows)} certificate(s) from this file
select cert_no, kind, holder_name, issued_on, revoked from public.issued_certificates order by created_at desc, cert_no;
-- to withdraw one later: update public.issued_certificates set revoked = true where cert_no = 'DSA/IC/…';
""", encoding="utf-8", newline="\n")


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [{k: " ".join((row.get(k) or "").split()) for k in FIELDS} for row in csv.DictReader(f)]


def save(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:      # BOM so Excel shows names correctly
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def new_batch(path: Path) -> None:
    from make_offer_letters import site
    if path.exists():
        raise SystemExit(f"{path} already exists; not overwriting it.")
    b = site()["batch"]
    rows = []
    with INTERNS.open(encoding="utf-8", newline="") as f:
        people = list(csv.DictReader(f))
    for kind in ("internship", "project"):
        for p in people:
            rows.append(dict.fromkeys(FIELDS, "") | {
                "kind": kind, "name": p["name"], "degree": f"{p['degree']} {p['branch']}".strip(), "college": p["college"],
                "title": "Machine Learning Intern" if kind == "internship" else "", "programme": b["name"],
                "start": b["start_display"], "end": b["end_display"], "approved": "no"})
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, rows)
    print(f"{path}: {len(people)} interns, {len(rows)} rows, none approved yet")


def assign_numbers(rows: list[dict], every: list[str]) -> int:
    """Next running number per kind/subject/month, counted across ALL batch files so numbers never repeat."""
    n = 0
    for r in rows:
        if r["cert_no"]:
            continue
        head = f"DSA/{KIND[r['kind']]}/{subject(r)}/{d(r['issued']):%y%m}/"
        last = max((int(m[1]) for x in every if x.startswith(head) and (m := re.match(r"(\d+)-", x[len(head):]))), default=0)
        r["cert_no"] = f"{head}{last + 1:03d}-" + "".join(secrets.choice(CODE_CHARS) for _ in range(5))
        every.append(r["cert_no"])
        n += 1
    return n


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        raise SystemExit(__doc__)
    path = BASE / f"{args[0]}.csv"
    if "--new" in sys.argv:
        return new_batch(path)
    from make_offer_letters import add_signature_fields, is_signed
    from playwright.sync_api import sync_playwright
    rows = load(path)
    todo = [r for r in rows if r["approved"].lower() == "yes"]
    bad = [f"  {r['name'] or '(no name)'} [{r['kind']}]: {'; '.join(p)}" for r in todo if (p := problems(r))]
    if bad:
        raise SystemExit("Fix these rows first (nothing was made):\n" + "\n".join(bad))
    if not todo:
        raise SystemExit("No row has approved = yes.")
    every = [r["cert_no"] for f in BASE.glob("*.csv") for r in load(f) if r["cert_no"]]
    if assign_numbers(todo, every):
        save(path, rows)
    draft = [k for k in {r["kind"] for r in todo} if not template_for(k)]
    if draft:
        print("No designer template yet for:", ", ".join(sorted(draft)), "→ DRAFT copies, not for sending")
    warned = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1123, "height": 794})
        for r in todo:
            tpl = template_for(r["kind"])
            out = BASE / (args[0] if tpl else args[0] + "-drafts")
            out.mkdir(parents=True, exist_ok=True)
            pdf = out / (r["cert_no"].replace("/", "-") + "_" + re.sub(r"[^A-Za-z0-9]+", "-", r["name"]).strip("-") + ".pdf")
            if is_signed(pdf):
                print(f"{pdf.name}   (already digitally signed, kept as is)")
                continue
            pg.set_content(page_html(r, tpl))
            pg.evaluate("document.fonts.ready.then(() => 1)")
            issues = pg.evaluate(FIT_JS)
            boxes = pg.evaluate("[...document.querySelectorAll('.sig')].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")
            pg.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
            add_signature_fields(pdf, boxes, r["cert_no"], "certificate")
            warned += bool(issues)
            print(pdf.name + (f"   ⚠ {'; '.join(issues)}" if issues else ""))
        br.close()
    write_sql(BASE / f"{args[0]}.sql", todo)
    print(f"{len(todo)} certificate(s), {warned} with layout warnings. SQL → {BASE / (args[0] + '.sql')}")


if __name__ == "__main__":
    main()
