"""Course quotations (A4 PDF, 2 pages) for one-to-one / custom training enquiries.

    python marketing/quotations/make_quotation.py docs/private/quotations/<folder>/quotation.json
    python marketing/quotations/make_quotation.py --all          every quotation.json under docs/private/quotations/

Each quotation is described by a quotation.json (git-ignored, under docs/private/quotations/, since it holds customer
details). Copy an existing one, change the customer, items, instalments, terms and syllabus, then run this script.

Output, next to the JSON: <file>.pdf, plus a copy in the "DSA Quotations" folder (QUOTATION_COPY_DIR below).
Page 1 carries an empty digital-signature field "Signature - Ajay Mukund S" over the space above the name. Sign it with
marketing/quotations/sign_quotation.py (DSC token) or in Adobe Reader. A PDF that's already signed is never overwritten:
change the ref (e.g. PY-001 → PY-001-R1) or delete the signed file first.

Content rules: no GST wording anywhere; the fee is "inclusive of all charges". Amounts are summed from the items, and the
instalments (if any) must add up to the total, or the script stops. Fields may contain simple HTML (<b>, <br>).
Optional labels for per-participant quotes: amount_col, total_label, words_suffix (e.g. " per participant"),
value_note (a highlighted line under the total, e.g. the per-hour / per-month breakdown).
Needs: playwright (Chromium) and pypdf, as for marketing/offer-letters/make_offer_letters.py.
"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUOTES = ROOT / "docs/private/quotations"
QUOTATION_COPY_DIR = Path(r"E:\Projects\DSA Classes\DSA Quotations")
LOGO = ROOT / "assets/brand/logo-h-dark-master.png"
FONT = ROOT / "assets/fonts/outfit-var.woff2"

ORG = {
    "line1": "Data Science Wing of Sai Chamundeeswari Academy &nbsp;·&nbsp; MSME Udyam Reg. No. UDYAM-TN-02-0166477",
    "line2": "Ph.D.-led AI institute &nbsp;·&nbsp; Chennai &nbsp;·&nbsp; Est. 2019",
    "email": "info@datascienceacademia.in", "phone": "+91 91764 98814", "web": "datascienceacademia.in",
    "address": "No. 52/1A, First Floor, Madambakkam Main Road, Rajakilpakkam, Chennai, Tamil Nadu 600073, India",
}
SIGNATORY = ("Ajay Mukund S", "Founder &amp; Director, Academic &amp; Technology")
SIG_FIELD = "Signature - Ajay Mukund S"
# "joint_signature": true in a quotation.json adds the Managing Director as a second signer (as on the offer letters).
# Field names match marketing/offer-letters/sign_offer_letters.py, so sign_quotation.py can pick the right token.
CO_SIGNATORY = ("Advocate Chamundeeswari", "Managing Director")

CSS = """
@font-face{font-family:'Outfit';src:url('%(font)s') format('woff2');font-weight:100 900;font-display:block}
:root{--navy:#10263D;--teal:#499A91;--tealT:#2E7A72;--gold:#C9A970;--goldT:#7A5C24;--ivory:#F6F3EC;--char:#282D30;--mute:#5E6670;--line:#E2DCCD}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Outfit','Segoe UI',Arial,sans-serif;color:var(--char);font-size:8.9pt;line-height:1.38;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;background:#fff;break-after:page}
.page:last-child{break-after:auto}
.hd{background:var(--navy);height:26mm;padding:0 18mm;display:flex;align-items:center;justify-content:space-between;position:relative}
.hd:after{content:"";position:absolute;left:0;right:0;bottom:-1.3mm;height:1.3mm;background:linear-gradient(90deg,var(--teal) 0 60%%,var(--gold) 60%% 100%%)}
.hd img{height:12.5mm}
.hd .org{color:#C3CED8;font-size:7pt;line-height:1.55;margin-top:.8mm}
.hd .ct{text-align:right;color:#fff;font-size:8pt;line-height:1.7}
.wrap{position:absolute;left:18mm;right:18mm;top:31mm;bottom:17mm}
.ft{position:absolute;left:18mm;right:18mm;bottom:9mm;border-top:.3mm solid var(--line);padding-top:2.5mm;font-size:6.8pt;color:var(--mute);display:flex;justify-content:space-between;white-space:nowrap}
h1{font-size:18pt;font-weight:700;color:var(--navy);letter-spacing:.02em;margin-bottom:2mm}
h1.course{font-size:17pt;letter-spacing:0}
h2{font-size:11pt;font-weight:600;color:var(--navy);margin:3mm 0 1.5mm}
.lab{font-size:7.4pt;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--tealT);margin-bottom:1.6mm}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10mm}
.cust b{font-size:10.5pt;color:var(--navy)}
.det{display:grid;grid-template-columns:auto 1fr;row-gap:1.1mm;column-gap:6mm}
.det span:nth-child(even){text-align:right}
.det .qn{font-weight:700;color:var(--navy)}
.subj{font-weight:600;color:var(--navy);margin:2.5mm 0 1.8mm;font-size:10pt}
table{width:100%%;border-collapse:collapse}
th{background:var(--navy);color:#fff;font-weight:500;text-align:left;padding:1.7mm 3mm;font-size:8.6pt}
td{padding:1.8mm 3mm;vertical-align:top;border-bottom:.3mm solid var(--line)}
.r{text-align:right}
.items td:first-child{width:8mm}.items td:nth-child(3){width:30mm}.items td:last-child{width:28mm}
.items b{color:var(--navy)}
.sum td{border:0;padding:1.2mm 3mm}
.tot td{background:var(--ivory);font-weight:700;color:var(--navy);font-size:10.5pt;border-top:.4mm solid var(--navy);padding:2mm 3mm}
.words{margin:2mm 0 0}
.inst{display:grid;grid-template-columns:repeat(%(ninst)d,1fr);gap:4mm}
.inst div{background:var(--ivory);border-left:1.2mm solid var(--teal);border-radius:0 2mm 2mm 0;padding:2.2mm 4mm;display:grid;grid-template-columns:auto 1fr;column-gap:4mm;align-items:center}
.inst div:nth-child(2n){border-left-color:var(--gold)}
.inst .lab{grid-column:1/3;margin:0}
.inst b{font-size:13pt;color:var(--navy)}
.inst small{font-size:8.2pt;color:var(--mute);line-height:1.3}
ol{padding-left:4.5mm}
ol li{margin-bottom:.8mm;padding-left:1mm}
ol b{color:var(--navy)}
.sig{display:grid;grid-template-columns:1fr 1fr;gap:10mm;align-items:end}
.sig .box{height:15mm}
.sig.joint{grid-template-columns:46mm 1fr;gap:5mm}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:6mm}
.pair .who{font-size:8.4pt;white-space:nowrap}
.sig .who b{color:var(--navy);font-size:10.5pt}
.sig .muted{color:var(--mute)}
.chips{display:grid;grid-template-columns:repeat(4,1fr);background:var(--ivory);border-radius:2mm;padding:2.5mm 4mm;gap:4mm;margin:2mm 0 0}
.chips p{font-size:8.8pt}
.syl td{padding:1.6mm 3mm}
.syl td:first-child{width:11mm;font-weight:700;color:var(--navy)}
.syl td:nth-child(2){width:44mm;font-weight:600;color:var(--navy)}
.syl tr:nth-child(odd) td{background:#FAF8F3}
.out{display:grid;grid-template-columns:1fr 1fr;gap:1mm 8mm;list-style:none}
.out li:before{content:"•";color:var(--gold);font-weight:700;margin-right:2mm}
.note{color:var(--mute);font-size:8.4pt;margin-top:2mm}
.value{margin:2mm 0 0;background:var(--ivory);border-left:1.2mm solid var(--gold);border-radius:0 2mm 2mm 0;padding:2mm 4mm;font-size:9pt}
.value b{color:var(--navy)}
"""

ONES = "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen".split()
TENS = "_ _ Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()


def words(n: int) -> str:
    """Indian numbering in words: 125000 → 'One Lakh Twenty-Five Thousand'."""
    def two(x):
        return ONES[x] if x < 20 else TENS[x // 10] + ("-" + ONES[x % 10] if x % 10 else "")

    def three(x):
        return (ONES[x // 100] + " Hundred" + (" " + two(x % 100) if x % 100 else "")) if x >= 100 else two(x)
    parts = []
    for div, name in ((10**7, "Crore"), (10**5, "Lakh"), (1000, "Thousand")):
        if n >= div:
            parts.append(f"{three(n // div)} {name}")
            n %= div
    if n:
        parts.append(three(n))
    return " ".join(parts) or "Zero"


def inr(n: float, sym: bool = False) -> str:
    """Indian digit grouping: 125000 → 1,25,000.00"""
    whole, frac = f"{n:.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return ("₹" if sym else "") + ",".join(groups + [tail]) + "." + frac


def header() -> str:
    o = ORG
    return (f'<div class="hd"><div><img src="{LOGO.as_uri()}" alt="Data Science Academia">'
            f'<div class="org">{o["line1"]}<br>{o["line2"]}</div></div>'
            f'<div class="ct">{o["email"]}<br>{o["phone"]}<br>{o["web"]}</div></div>')


def footer(ref: str, page: int, pages: int) -> str:
    return f'<div class="ft"><span>{ORG["address"]}</span><span>Quotation {ref} &nbsp;·&nbsp; Page {page} of {pages}</span></div>'


def build_html(q: dict) -> str:
    items = q["items"]
    total = sum(i["amount"] for i in items)
    inst = q.get("instalments") or []
    if inst and abs(sum(i["amount"] for i in inst) - total) > 0.001:
        raise SystemExit(f"Instalments add up to {sum(i['amount'] for i in inst)}, but the items total {total}.")
    ref, c = q["ref"], q["customer"]
    pages = 2 if q.get("course") else 1

    rows = "".join(
        f'<tr><td>{n}</td><td><b>{i["title"]}</b><br>{i["description"]}</td><td>{i["duration"]}</td>'
        f'<td class="r">{inr(i["amount"])}</td></tr>' for n, i in enumerate(items, 1))
    sub_label = q.get("subtotal_label", "Sub-total")
    inst_html = ""
    if inst:
        boxes = "".join(f'<div><span class="lab">{i["label"]}</span><b>₹{inr(i["amount"])[:-3]}</b><small>{i["due"]}</small></div>' for i in inst)
        inst_html = f'<h2>Payment Schedule</h2><div class="inst">{boxes}</div>'
    terms = "".join(f"<li><b>{k}:</b> {v}</li>" for k, v in q["terms"])
    contact = f'<div class="muted">For any clarification, please contact<br><b style="color:var(--navy)">{ORG["email"]}</b><br>{ORG["phone"]}</div>'
    if q.get("joint_signature"):
        signers = "".join(f'<div class="who"><div class="box sigbox" data-name="{html.unescape(n)}"></div><b>{n}</b><br><span class="muted">{r}</span></div>'
                          for n, r in (CO_SIGNATORY, SIGNATORY))
        sig_html = (f'<div class="sig joint">{contact}<div><div class="who">For <b>Data Science Academia</b></div>'
                    f'<div class="pair">{signers}</div></div></div>')
    else:
        sig_html = (f'<div class="sig">{contact}<div class="who">For <b>Data Science Academia</b>'
                    f'<div class="box sigbox" id="sigbox" data-name="{html.unescape(SIGNATORY[0])}"></div><b>{SIGNATORY[0]}</b><br>'
                    f'<span class="muted">{SIGNATORY[1]}</span></div></div>')
    value_html = f'<p class="value">{q["value_note"]}</p>' if q.get("value_note") else ""
    cust = "<br>".join([f'<b>{c["name"]}</b>'] + c.get("lines", []))

    page1 = f"""<div class="page">{header()}<div class="wrap">
  <h1>QUOTATION</h1>
  <div class="two">
    <div class="cust"><div class="lab">Quotation for</div>{cust}</div>
    <div><div class="lab">Quotation details</div><div class="det">
      <span>Quotation No.</span><span class="qn">{ref}</span>
      <span>Date</span><span>{q["date"]}</span>
      <span>Valid until</span><span>{q["valid_until"]}</span>
      <span>Currency</span><span>Indian Rupee (INR)</span></div></div>
  </div>
  <div class="subj">Subject: {q["subject"]}</div>
  <table class="items">
    <tr><th>#</th><th>Description</th><th>Duration</th><th class="r">{q.get("amount_col", "Amount (₹)")}</th></tr>{rows}
    <tr class="sum"><td></td><td class="r" colspan="2">{sub_label}</td><td class="r">{inr(total)}</td></tr>
    <tr class="tot"><td></td><td class="r" colspan="2">{q.get("total_label", "Total Payable")}</td><td class="r">{inr(total, True)}</td></tr>
  </table>
  <p class="words"><b>Amount in words:</b> Indian Rupees {words(round(total))} Only{q.get("words_suffix", "")}.</p>
  {value_html}
  {inst_html}
  <h2>Terms &amp; Conditions</h2><ol>{terms}</ol>
  {sig_html}
</div>{footer(ref, 1, pages)}</div>"""

    page2 = ""
    if q.get("course"):
        k = q["course"]
        chips = "".join(f'<div><div class="lab">{a}</div><p>{b}</p></div>' for a, b in k["chips"])
        syl = "".join(f"<tr><td>{w}</td><td>{m}</td><td>{t}</td></tr>" for w, m, t in k["syllabus"])
        outs = "".join(f"<li>{o}</li>" for o in k["outcomes"])
        project = f'<h2>{k["project_title"]}</h2><p>{k["project"]}</p>' if k.get("project") else ""
        page2 = f"""<div class="page">{header()}<div class="wrap">
  <h1 class="course">{k["title"]}</h1>
  <p style="color:var(--mute)">{k["intro"]}</p>
  <div class="chips">{chips}</div>
  <h2>{k.get("syllabus_title", "Syllabus")}</h2>
  <table class="syl"><tr><th>{k.get("syllabus_col", "Week")}</th><th>Module</th><th>Topics</th></tr>{syl}</table>
  {project}
  <h2>Learning Outcomes</h2><ul class="out">{outs}</ul>
  <p class="note">{k.get("note", "")}</p>
</div>{footer(ref, 2, pages)}</div>"""

    css = CSS % {"font": FONT.as_uri(), "ninst": max(len(inst), 1)}
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Quotation {html.escape(ref)}</title>'
            f"<style>{css}</style></head><body>{page1}{page2}</body></html>")


def is_signed(pdf: Path) -> bool:
    if not pdf.exists():
        return False
    from pypdf import PdfReader
    return any(f.get("/V") is not None for f in (PdfReader(pdf).get_fields() or {}).values() if f.get("/FT") == "/Sig")


def add_signature_field(pdf: Path, box: list, ref: str, meta: dict) -> None:
    """One empty signature field for Ajay Mukund S (quotations and receipts)."""
    add_signature_fields(pdf, [(SIGNATORY[0].replace("&amp;", "&"), box)], ref, meta)


def add_signature_fields(pdf: Path, signers: list, ref: str, meta: dict) -> None:
    """Empty /FT /Sig field per (name, box) over the signature spaces on page 1 (CSS px at 96 dpi → PDF points)."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, TextStringObject
    w = PdfWriter(clone_from=PdfReader(pdf))
    page = w.pages[0]
    ph = float(page.mediabox.height)
    k = 72 / 96
    refs = []
    for name, (x1, y1, x2, y2) in signers:
        rect = [x1 * k, ph - y2 * k, x2 * k, ph - y1 * k]
        field = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/FT"): NameObject("/Sig"),
            NameObject("/T"): TextStringObject(f"Signature - {name}"),
            NameObject("/TU"): TextStringObject(f"{name} - digitally sign {ref}"),
            NameObject("/Rect"): ArrayObject(NumberObject(round(v)) for v in rect),
            NameObject("/F"): NumberObject(4), NameObject("/P"): page.indirect_reference,
        })
        ref_obj = w._add_object(field)
        page.setdefault(NameObject("/Annots"), ArrayObject()).append(ref_obj)
        refs.append(ref_obj)
    w._root_object[NameObject("/AcroForm")] = DictionaryObject({NameObject("/Fields"): ArrayObject(refs)})
    w.add_metadata(meta)
    with open(pdf, "wb") as f:
        w.write(f)


def make(spec: Path, pg) -> None:
    q = json.loads(spec.read_text(encoding="utf-8"))
    pdf = spec.with_name(q["file"] + ".pdf")
    if is_signed(pdf):
        print(f"{pdf.name}   (already digitally signed, kept as is)")
        return
    src = spec.with_name("_render.html")
    src.write_text(build_html(q), encoding="utf-8")
    pg.goto(src.as_uri())
    pg.wait_for_timeout(400)
    overflow = pg.evaluate("""[...document.querySelectorAll('.page')].map((p, i) => {
        const w = p.querySelector('.wrap'), f = p.querySelector('.ft');
        const last = [...w.querySelectorAll('*')].reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), 0);
        return last > f.getBoundingClientRect().top - 2 ? i + 1 : 0; }).filter(Boolean)""")
    boxes = pg.evaluate("[...document.querySelectorAll('.sigbox')].map(e => { const r = e.getBoundingClientRect(); "
                        "return [e.dataset.name, [r.left, r.top, r.right, r.bottom]]; })")
    pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
    title = (q.get("course", {}).get("title") or q["subject"]).split("—")[-1].strip()
    add_signature_fields(pdf, boxes, q["ref"], {"/Title": f"Quotation {q['ref']}: {title}".replace("—", "-"),
                                         "/Author": "Data Science Academia", "/Subject": f"Quotation {q['ref']}"})
    pg.screenshot(path=str(spec.with_name(q["file"] + ".png")), full_page=True)
    src.unlink()
    note = f"   ⚠ content runs into the footer on page {', '.join(map(str, overflow))}: shorten the text" if overflow else ""
    print(f"{pdf.relative_to(ROOT)}{note}")
    if QUOTATION_COPY_DIR.exists():
        shutil.copy2(pdf, QUOTATION_COPY_DIR / pdf.name)
        print(f"   copied to {QUOTATION_COPY_DIR}")


def main() -> None:
    from playwright.sync_api import sync_playwright
    specs = sorted(QUOTES.glob("*/quotation.json")) if "--all" in sys.argv else [Path(a).resolve() for a in sys.argv[1:]]
    if not specs:
        raise SystemExit(__doc__)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 794, "height": 1123})
        for spec in specs:
            make(spec, pg)
        br.close()


if __name__ == "__main__":
    main()
