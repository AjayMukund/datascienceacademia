"""Payment receipts (A4 PDF, 1 page) for course fees, in the same style as the quotations.

    python marketing/quotations/make_receipt.py docs/private/quotations/<folder>/receipt-1.json
    python marketing/quotations/make_receipt.py --all          every receipt*.json under docs/private/quotations/

Each receipt is described by a receipt*.json next to the customer's quotation.json (git-ignored, since it holds customer
and payment details). Copy an existing one, change the ref, payment and items, then run this script.

Output, next to the JSON: <file>.pdf + .png, plus a copy in the "DSA Receipts" folder (RECEIPT_COPY_DIR below).
Like the quotations, page 1 carries an empty "Signature - Ajay Mukund S" field: sign it with
marketing/quotations/sign_quotation.py <pdf>. A signed receipt is never overwritten.

Content rules: no GST wording anywhere. "fee_total" and "paid_before" give the fee summary (balance = total - paid so far).
"""
from __future__ import annotations

import html
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUOTES = ROOT / "docs/private/quotations"
RECEIPT_COPY_DIR = Path(r"E:\Projects\DSA Classes\DSA Receipts")

# reuse the quotation generator's styles, header, number formatting and signature field
_spec = importlib.util.spec_from_file_location("mq", Path(__file__).with_name("make_quotation.py"))
mq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mq)

EXTRA_CSS = """
.paid{display:inline-block;border:.5mm solid var(--teal);color:var(--tealT);border-radius:1.5mm;padding:.6mm 3mm;
  font-size:8pt;font-weight:700;letter-spacing:.16em;margin-left:4mm;vertical-align:middle}
.pay{display:grid;grid-template-columns:repeat(4,1fr);background:var(--ivory);border-radius:2mm;padding:3mm 4mm;gap:4mm}
.pay p{font-size:9.4pt;color:var(--navy);font-weight:600}
.bal{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.bal div{background:var(--ivory);border-left:1.2mm solid var(--teal);border-radius:0 2mm 2mm 0;padding:2.2mm 4mm}
.bal div:last-child{border-left-color:var(--gold)}
.bal b{display:block;font-size:13pt;color:var(--navy)}
.bal small{font-size:8.2pt;color:var(--mute)}
.thanks{font-size:10pt;color:var(--navy);font-weight:600;margin:4mm 0 2mm}
"""


def footer(ref: str) -> str:
    return f'<div class="ft"><span>{mq.ORG["address"]}</span><span>Receipt {ref} &nbsp;·&nbsp; Page 1 of 1</span></div>'


def build_html(r: dict) -> str:
    items = r["items"]
    received = sum(i["amount"] for i in items)
    ref, c, p = r["ref"], r["customer"], r["payment"]
    paid_to_date = r.get("paid_before", 0) + received
    balance = r["fee_total"] - paid_to_date
    if balance < 0:
        raise SystemExit(f"Paid to date ({paid_to_date}) is more than the total fee ({r['fee_total']}).")

    rows = "".join(f'<tr><td>{n}</td><td><b>{i["title"]}</b><br>{i["description"]}</td>'
                   f'<td class="r">{mq.inr(i["amount"])}</td></tr>' for n, i in enumerate(items, 1))
    cust = "<br>".join([f'<b>{c["name"]}</b>'] + c.get("lines", []))
    pay = "".join(f'<div><div class="lab">{k}</div><p>{v}</p></div>' for k, v in p["fields"])
    notes = "".join(f"<li>{n}</li>" for n in r.get("notes", []))
    bal_due = f'<small>{r.get("balance_due", "")}</small>' if balance else "<small>Fully paid</small>"

    page = f"""<div class="page">{mq.header()}<div class="wrap">
  <h1>PAYMENT RECEIPT<span class="paid">PAID</span></h1>
  <div class="two">
    <div class="cust"><div class="lab">Received from</div>{cust}</div>
    <div><div class="lab">Receipt details</div><div class="det">
      <span>Receipt No.</span><span class="qn">{ref}</span>
      <span>Receipt date</span><span>{r["date"]}</span>
      <span>Against quotation</span><span>{r["quotation"]}</span>
      <span>Currency</span><span>Indian Rupee (INR)</span></div></div>
  </div>
  <div class="subj">Subject: {r["subject"]}</div>
  <table class="items">
    <tr><th>#</th><th>Description</th><th class="r">Amount (₹)</th></tr>{rows}
    <tr class="tot"><td></td><td class="r">Amount Received</td><td class="r">{mq.inr(received, True)}</td></tr>
  </table>
  <p class="words"><b>Amount in words:</b> Indian Rupees {mq.words(round(received))} Only.</p>
  <h2>Payment Details</h2><div class="pay">{pay}</div>
  <h2>Fee Summary</h2><div class="bal">
    <div><span class="lab">Total course fee</span><b>₹{mq.inr(r["fee_total"])[:-3]}</b><small>As per quotation {r["quotation"]}</small></div>
    <div><span class="lab">Received to date</span><b>₹{mq.inr(paid_to_date)[:-3]}</b><small>Including this receipt</small></div>
    <div><span class="lab">Balance payable</span><b>₹{mq.inr(balance)[:-3]}</b>{bal_due}</div></div>
  {f'<h2>Notes</h2><ol>{notes}</ol>' if notes else ''}
  <p class="thanks">Received with thanks.</p>
  <div class="sig">
    <div class="muted">For any clarification, please contact<br><b style="color:var(--navy)">{mq.ORG["email"]}</b><br>{mq.ORG["phone"]}</div>
    <div class="who">For <b>Data Science Academia</b><div class="box" id="sigbox"></div><b>{mq.SIGNATORY[0]}</b><br><span class="muted">{mq.SIGNATORY[1]}</span></div>
  </div>
</div>{footer(ref)}</div>"""
    css = mq.CSS % {"font": mq.FONT.as_uri(), "ninst": 1} + EXTRA_CSS
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Receipt {html.escape(ref)}</title>'
            f"<style>{css}</style></head><body>{page}</body></html>")


def make(spec: Path, pg) -> None:
    r = json.loads(spec.read_text(encoding="utf-8"))
    pdf = spec.with_name(r["file"] + ".pdf")
    if mq.is_signed(pdf):
        print(f"{pdf.name}   (already digitally signed, kept as is)")
        return
    src = spec.with_name("_render.html")
    src.write_text(build_html(r), encoding="utf-8")
    pg.goto(src.as_uri())
    pg.wait_for_timeout(400)
    overflow = pg.evaluate("""(() => { const w = document.querySelector('.wrap'), f = document.querySelector('.ft');
        const last = [...w.querySelectorAll('*')].reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), 0);
        return last > f.getBoundingClientRect().top - 2; })()""")
    box = pg.evaluate("(() => { const r = document.getElementById('sigbox').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })()")
    pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
    mq.add_signature_field(pdf, box, r["ref"], {"/Title": f"Payment Receipt {r['ref']}", "/Author": "Data Science Academia",
                                                "/Subject": f"Receipt {r['ref']} against quotation {r['quotation']}"})
    pg.screenshot(path=str(spec.with_name(r["file"] + ".png")), full_page=True)
    src.unlink()
    print(f"{pdf.relative_to(ROOT)}{'   ⚠ content runs into the footer: shorten the text' if overflow else ''}")
    RECEIPT_COPY_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pdf, RECEIPT_COPY_DIR / pdf.name)
    print(f"   copied to {RECEIPT_COPY_DIR}")


def main() -> None:
    from playwright.sync_api import sync_playwright
    specs = sorted(QUOTES.glob("*/receipt*.json")) if "--all" in sys.argv else [Path(a).resolve() for a in sys.argv[1:]]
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
