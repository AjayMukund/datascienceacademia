"""Internship Offer Letters (A4 PDF, one per intern) for the Machine Learning Internship batch.

    python marketing/offer-letters/make_offer_letters.py [interns.csv]

Reads the interns from docs/private/internship/dec-2026-interns.csv (git-ignored — it holds personal data) and writes
docs/private/internship/offer-letters/<ref>_<name>.pdf plus a PNG preview of each. Nothing personal is committed.
Batch facts (dates, schedule) come from SITE["batch"] in tools/build.py, so they always match the website.
Owner choices (30 Nov 2026): no fee or payment details; two signatories (designations as on the About page);
a verification QR code per letter; the MSME line as on the About page (Udyam number added once the owner supplies it).
Wording rule: paid internships are "NEP 2020-aligned" / "credit-ready" — never AICTE-aligned (see the brand notes).

Verification: each intern row has a verify_id (UUID). The QR opens verify.html?letter=<verify_id>, which calls the Supabase
function verify_offer_letter. The script also writes docs/private/sql/offer-letters.sql — the owner pastes it into Supabase
(it creates the table + function once and upserts these letters) BEFORE the letters are sent, so the QR codes work.
"""
from __future__ import annotations

import base64
import csv
import uuid
import html
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/private/internship/offer-letters"
CSV = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/private/internship/dec-2026-interns.csv"
LOGO = ROOT / "Logo Design/Final_PNG_Logo_RGB/DSA-Logo-Horizontal-Colour-OnLight-GoldDivider-RGB.png"
FONTS = ROOT / "tools/.fonts-ttf"

ISSUE_DATE = "30 November 2026"
SENDER_EMAIL = "internships@datascienceacademia.in"
# (name, designation, signature image). Put each signature as a PNG (transparent or white background) in
# docs/private/internship/signatures/ — git-ignored; a missing image leaves a blank space above the line.
SIG_DIR = ROOT / "docs/private/internship/signatures"
SIGNATORIES = [   # names and designations exactly as on datascienceacademia.in/about.html
    ("Advocate Chamundeeswari", "Managing Director", SIG_DIR / "chamundeeswari.png"),
    ("Ajay Mukund S", "Founder & Director — Academic & Technology", SIG_DIR / "ajay-mukund.png"),
]
MSME_LINE = "Data Science Wing of Sai Chamundeeswari Academy"   # same wording as the DSA invoices
UDYAM_NO = "UDYAM-TN-02-0166477"   # Sai Chamundeeswari Academy's MSME (Udyam) registration
VERIFY_URL = "https://datascienceacademia.in/verify.html?letter="
SQL_OUT = ROOT / "docs/private/sql/offer-letters.sql"

NAVY, TEAL, TEAL_TXT, GOLD, GOLD_TXT, IVORY, INK, MUTED = "#10263D", "#499A91", "#2E7A72", "#C9A970", "#6E5420", "#F6F3EC", "#282D30", "#5B6670"


def site() -> dict:
    """Read SITE from tools/build.py without running the site build."""
    src = (ROOT / "tools/build.py").read_text(encoding="utf-8")
    start = src.index("SITE = {")
    end = src.index("\n}\n", start) + 2
    ns: dict = {"dt": __import__("datetime")}
    exec(src[start:end], ns)
    return ns["SITE"]


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def logo_uri() -> str:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None          # the designer's master PNG is 20,737 px wide
    im = Image.open(LOGO)
    im.thumbnail((1400, 1400))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def qr_svg(url: str) -> str:
    import segno
    b = io.BytesIO()
    segno.make(url, error="m").save(b, kind="svg", scale=4, border=0, dark=NAVY, xmldecl=False, svgns=True)
    return "data:image/svg+xml;base64," + base64.b64encode(b.getvalue()).decode()


def letter_html(p: dict, s: dict, logo: str) -> str:
    b = s["batch"]
    a = s["address"]
    e = {k: html.escape(v) for k, v in p.items()}
    vurl = VERIFY_URL + p["verify_id"]
    sig = ""
    for name, role, img in SIGNATORIES:
        mark = (f'<img class="sig" src="{data_uri(img, "image/png")}" alt="">' if img.exists() else '<div class="sig-space"></div>')
        sig += f'<div class="signer">{mark}<div class="sigline"></div><div class="signame">{html.escape(name)}</div><div class="sigrole">{html.escape(role)}</div></div>'
    fonts = "".join(
        f"@font-face{{font-family:'{fam}';font-weight:{w};src:url({data_uri(FONTS / f, 'font/ttf')}) format('truetype');}}"
        for fam, w, f in [("Outfit", 400, "outfit-400.ttf"), ("Outfit", 600, "outfit-600.ttf"), ("Outfit", 700, "outfit-700.ttf")])
    rows = [
        ("Duration", f"{b['start_display']} – {b['end_display']} (2 months)"),
        ("Mode", "Online — live sessions, not recorded"),
        ("Schedule", html.escape(b["schedule"])),
        ("Structure", "Month 1: live machine learning training · Month 2: an end-to-end group project"),
        ("Supervision", "Guided throughout by the Internship Supervisor"),
    ]
    table = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Offer Letter – {e['name']}</title><style>
{fonts}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: Outfit, 'Segoe UI', Arial, sans-serif; color: {INK}; font-size: 9.7pt; line-height: 1.42; }}
.page {{ width: 210mm; height: 297mm; position: relative; padding: 11mm 17mm 0; overflow: hidden; background: #fff; }}
.topbar {{ position: absolute; top: 0; left: 0; right: 0; height: 4mm; background: {NAVY}; }}
.topbar::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: -1.2mm; height: 1.2mm; background: {GOLD}; }}
header {{ display: flex; justify-content: space-between; align-items: center; margin-top: 3mm; }}
header img {{ height: 16mm; }}
.contact {{ text-align: right; font-size: 8.3pt; color: {MUTED}; line-height: 1.55; border-right: 0.8mm solid {GOLD}; padding-right: 3.5mm; }}
.contact .org {{ color: {NAVY}; font-weight: 700; font-size: 9pt; letter-spacing: .02em; }}
.contact .reg {{ color: {GOLD_TXT}; font-weight: 600; letter-spacing: .03em; }}
.rule {{ height: 0.4mm; background: {GOLD}; margin: 4mm 0 3.5mm; opacity: .7; }}
.meta {{ display: flex; justify-content: space-between; font-size: 9.2pt; color: {MUTED}; }}
.meta b {{ color: {NAVY}; font-weight: 600; }}
h1 {{ margin: 4.5mm 0 0.5mm; font-size: 17pt; letter-spacing: .14em; color: {NAVY}; font-weight: 700; text-align: center; }}
.kicker {{ text-align: center; color: {GOLD_TXT}; font-size: 8.6pt; letter-spacing: .28em; font-weight: 600; text-transform: uppercase; }}
.to {{ margin-top: 4.5mm; font-size: 9.7pt; line-height: 1.45; }}
.to .name {{ font-size: 12pt; font-weight: 700; color: {NAVY}; }}
.subject {{ margin: 3.5mm 0 2.4mm; font-weight: 600; color: {NAVY}; }}
p {{ margin: 0 0 2.2mm; text-align: justify; }}
table {{ width: 100%; border-collapse: collapse; margin: 1.5mm 0 3mm; font-size: 9.2pt; }}
th, td {{ padding: 1.35mm 3mm; vertical-align: top; border-bottom: 0.25mm solid #E4DED1; }}
th {{ width: 33mm; text-align: left; color: {NAVY}; font-weight: 600; background: {IVORY}; }}
tr:first-child th, tr:first-child td {{ border-top: 0.6mm solid {NAVY}; }}
.cols {{ display: flex; gap: 6mm; margin: 1mm 0 3mm; }}
.box {{ flex: 1; background: {IVORY}; border-left: 1.2mm solid {TEAL}; padding: 2.2mm 3.2mm; font-size: 8.8pt; }}
.box.gold {{ border-left-color: {GOLD}; }}
.box h3 {{ margin: 0 0 1.2mm; font-size: 9.6pt; color: {NAVY}; letter-spacing: .04em; }}
.box ul {{ margin: 0; padding-left: 4.2mm; }}
.box li {{ margin: 0.5mm 0; }}
.sign {{ margin-top: 2mm; display: flex; justify-content: space-between; align-items: flex-end; }}
.signer {{ width: 72mm; }}
.signer .sigrole {{ white-space: nowrap; font-size: 8.4pt; }}
.sig {{ height: 14mm; max-width: 55mm; object-fit: contain; display: block; margin: 0 0 1mm; }}
.sig-space {{ height: 18mm; }}   /* room for the eMudhra DSC stamp */
.sigline {{ border-top: 0.3mm solid {NAVY}; width: 55mm; margin-bottom: 1.2mm; }}
.signame {{ font-weight: 700; color: {NAVY}; }}
.sigrole {{ font-size: 9pt; color: {MUTED}; }}
.verify {{ margin-top: 2.5mm; padding-top: 1.8mm; border-top: 0.25mm solid #E4DED1; font-size: 7.6pt; color: {MUTED}; }}
.qr {{ width: 24mm; text-align: center; font-size: 7pt; color: {MUTED}; letter-spacing: .04em; }}
.qr img {{ width: 21mm; height: 21mm; display: block; margin: 0 auto 0.8mm; }}
.mono {{ color: {NAVY}; font-weight: 600; }}
footer {{ position: absolute; left: 0; right: 0; bottom: 0; background: {NAVY}; color: #E9E4D8; font-size: 7.8pt;
          padding: 3.2mm 17mm; display: flex; justify-content: space-between; align-items: center; }}
footer b {{ color: {GOLD}; font-weight: 600; }}
</style></head><body><div class="page">
<div class="topbar"></div>
<header>
  <img src="{logo}" alt="Data Science Academia">
  <div class="contact">
    <span class="org">{html.escape(MSME_LINE)}</span><br>
    <span class="reg">MSME Udyam Reg. No. {html.escape(UDYAM_NO)}</span><br>
    {SENDER_EMAIL} · {s['phone']}<br>
    datascienceacademia.in
  </div>
</header>
<div class="rule"></div>
<div class="meta"><span>Ref: <b>{e['ref']}</b></span><span>Date: <b>{e.get('issued') or ISSUE_DATE}</b></span></div>

<h1>INTERNSHIP OFFER LETTER</h1>
<div class="kicker">Machine Learning Internship · {html.escape(b['months_display'])}</div>

<div class="to">
  To<br>
  <span class="name">{e['name']}</span><br>
  {e['degree']} {e['branch']} · {e['year']}<br>
  {e['college']}, {e['university']}
</div>

<div class="subject">Subject: Offer of internship — Machine Learning Intern</div>

<p>Dear {e['name']},</p>
<p>We are pleased to offer you a place as a <b>Machine Learning Intern</b> in the {html.escape(b['name'])} of
Data Science Academia. Your registration has been received and your place in the batch is confirmed. The internship is
project-based and NEP 2020-aligned, and is designed to meet typical university internship-credit requirements.</p>
<table>{table}</table>

<div class="cols">
  <div class="box"><h3>On completion you will receive</h3><ul>
    <li>Internship Completion Certificate</li>
    <li>Project Completion Certificate</li>
    <li>Project Documentation</li></ul></div>
  <div class="box gold"><h3>What we ask of you</h3><ul>
    <li>Attend every live session on time</li>
    <li>Complete the exercises and group project</li>
    <li>Submit your own work; respect everyone</li></ul></div>
</div>

<p>{late_joiner_line(e, b) or f"Your joining link and timetable will be sent to this email address and your WhatsApp number before the first session on <b>{b['start_display']}</b>."} Please reply to this email to confirm that you accept this offer. For any questions,
write to {SENDER_EMAIL} or call/WhatsApp {s['phone']}.</p>
<p>We look forward to learning and building with you.</p>

<div>Warm regards,<br>For <b>Data Science Academia</b></div>
<div class="sign">{sig}<div class="qr"><img src="{qr_svg(vurl)}" alt="Verification QR code"><div>Scan to verify</div></div></div>
<div class="verify">Verify at <span class="mono">datascienceacademia.in/verify.html</span> · Letter ID <span class="mono">{e['verify_id']}</span></div>

<footer><span><b>Data Science Academia</b></span><span>{html.escape(a['street'])}, {html.escape(a['locality'])} – {a['postal']}, {html.escape(a['region'])}</span></footer>
</div></body></html>"""


def q(v: str) -> str:
    return "'" + v.replace("'", "''") + "'"


def late_joiner_line(e: dict, b: dict) -> str:
    """For letters issued after the batch has started, the 'before the first session on …' sentence is replaced."""
    import datetime as dt
    issued = (e.get("issued") or "").strip()
    if not issued:
        return ""
    if dt.datetime.strptime(issued, "%d %B %Y") < dt.datetime.strptime(b["start_display"], "%d %B %Y"):
        return ""
    return ("The batch is already under way, so your joining link and timetable will be sent to this email address and "
            "your WhatsApp number straight away, for you to join from the next live session.")


def write_sql(people: list[dict], s: dict) -> None:
    import datetime as dt
    b = s["batch"]
    def issued(p: dict) -> str:   # optional per-row "issued" column (e.g. "4 December 2026"); else ISSUE_DATE
        return dt.datetime.strptime((p.get("issued") or "").strip() or ISSUE_DATE, "%d %B %Y").date().isoformat()
    rows = ",\n".join(
        f"  ({q(p['verify_id'])}::uuid, {q(p['ref'])}, {q(p['name'])}, {q(b['name'])}, "
        f"{q(b['start_display'] + ' – ' + b['end_display'])}, {q(issued(p))}::date)" for p in people)
    SQL_OUT.parent.mkdir(parents=True, exist_ok=True)
    SQL_OUT.write_text(f"""-- Offer-letter verification (generated by marketing/offer-letters/make_offer_letters.py)
-- Paste into Supabase → SQL Editor → Run, BEFORE emailing the letters (their QR codes look these rows up).
-- Safe to re-run: creates the table/function once and upserts the letters below.
begin;

create table if not exists public.offer_letters (
  id          uuid primary key,
  ref         text not null unique,
  intern_name text not null,
  programme   text not null,
  period      text not null,
  issued_on   date not null,
  revoked     boolean not null default false,
  created_at  timestamptz not null default now()
);
alter table public.offer_letters enable row level security;   -- no policies: the table is never read directly

-- Public lookup by exact letter ID only (like verify_certificate): no listing, no search.
create or replace function public.verify_offer_letter(letter_id uuid)
returns json language sql stable security definer set search_path = public as $$
  select json_build_object('letter_id', id, 'ref', ref, 'intern_name', intern_name,
                           'programme', programme, 'period', period, 'issued_on', issued_on)
  from public.offer_letters where id = letter_id and not revoked;
$$;
revoke all on function public.verify_offer_letter(uuid) from public;
grant execute on function public.verify_offer_letter(uuid) to anon, authenticated;

insert into public.offer_letters (id, ref, intern_name, programme, period, issued_on) values
{rows}
on conflict (id) do update set ref = excluded.ref, intern_name = excluded.intern_name, programme = excluded.programme,
  period = excluded.period, issued_on = excluded.issued_on;

commit;

-- check: should list {len(people)} letter(s)
select ref, intern_name, issued_on, revoked from public.offer_letters order by ref;
-- to withdraw a letter later: update public.offer_letters set revoked = true where ref = 'DSA/INT/ML/…';
""", encoding="utf-8", newline="\n")
    print("SQL →", SQL_OUT.relative_to(ROOT))


def is_signed(pdf: Path) -> bool:
    if not pdf.exists():
        return False
    from pypdf import PdfReader
    return any(f.get("/V") is not None for f in (PdfReader(pdf).get_fields() or {}).values() if f.get("/FT") == "/Sig")


def add_signature_fields(pdf: Path, boxes: list, ref: str) -> None:
    """Put one empty digital-signature field (/FT /Sig) over each signature space, so Adobe Reader / the eMudhra signer
    show "click to sign" there. Boxes come from the rendered page in CSS px (96 dpi) → PDF points, origin bottom-left."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject, TextStringObject
    w = PdfWriter(clone_from=PdfReader(pdf))
    page = w.pages[0]
    ph = float(page.mediabox.height)
    fields = ArrayObject()
    for (name, role, _), (x1, y1, x2, y2) in zip(SIGNATORIES, boxes):
        k = 72 / 96
        rect = [x1 * k, ph - y2 * k, (x1 + 56 / 25.4 * 96) * k, ph - (y1 - 1) * k]   # 56 mm wide, sits on the line
        field = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/FT"): NameObject("/Sig"),
            NameObject("/T"): TextStringObject(f"Signature - {name}"),
            NameObject("/TU"): TextStringObject(f"{name}, {role} — digitally sign offer letter {ref}".replace("—", "-")),
            NameObject("/Rect"): ArrayObject(NumberObject(round(v)) for v in rect),   # whole points (pyHanko needs ints)
            NameObject("/F"): NumberObject(4), NameObject("/P"): page.indirect_reference,
        })
        ref_obj = w._add_object(field)
        page.setdefault(NameObject("/Annots"), ArrayObject()).append(ref_obj)
        fields.append(ref_obj)
    w._root_object[NameObject("/AcroForm")] = DictionaryObject({NameObject("/Fields"): fields})
    with open(pdf, "wb") as f:
        w.write(f)


def main() -> None:
    from playwright.sync_api import sync_playwright
    s = site()
    logo = logo_uri()
    with CSV.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        people = list(reader)
    # Give every new row a Letter ID (UUID) and save it back to the private CSV, so reruns keep the same QR + DB record.
    if "verify_id" not in fieldnames:
        fieldnames.append("verify_id")
    new_ids = [p for p in people if not (p.get("verify_id") or "").strip()]
    for p in new_ids:
        p["verify_id"] = str(uuid.uuid4())
    if new_ids:
        with CSV.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(people)
        print(f"Saved {len(new_ids)} new Letter ID(s) to {CSV}")
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        for p in people:
            stem = p["ref"].replace("/", "-") + "_" + re.sub(r"[^A-Za-z0-9]+", "-", p["name"]).strip("-")
            if is_signed(OUT / f"{stem}.pdf"):          # never overwrite a letter that already carries a DSC signature
                print(f"{stem}.pdf   (already digitally signed — kept as is)")
                continue
            src = OUT / f"{stem}.html"
            src.write_text(letter_html(p, s, logo), encoding="utf-8")
            pg.goto(src.as_uri())
            pg.wait_for_timeout(300)
            overflow = pg.evaluate("document.querySelector('.verify').getBoundingClientRect().bottom > document.querySelector('footer').getBoundingClientRect().top - 4")
            boxes = pg.evaluate("[...document.querySelectorAll('.signer .sig-space, .signer .sig')].map(e => {"
                                "const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")
            pg.pdf(path=str(OUT / f"{stem}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
            add_signature_fields(OUT / f"{stem}.pdf", boxes, p["ref"])
            pg.screenshot(path=str(OUT / f"{stem}.png"), full_page=True)
            src.unlink()
            print(f"{stem}.pdf" + ("   ⚠ content overflows the page" if overflow else ""))
        br.close()
    write_sql(people, s)


if __name__ == "__main__":
    main()
