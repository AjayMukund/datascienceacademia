"""Digitally sign quotations and payment receipts with Ajay Mukund's eMudhra DSC token (same 3-line stamp as the offer letters).

    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/quotations/sign_quotation.py            sign every unsigned quotation
    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/quotations/sign_quotation.py <pdf>      sign just that one
    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/quotations/sign_quotation.py --check    validate the signatures

Plug in the "Ajay Mukund DSC Token" first. The script asks for the token PIN once (typed in your own terminal, never
stored or printed), signs the "Signature - Ajay Mukund S" field made by make_quotation.py, saves the PDF in place
and refreshes the copy in the "DSA Quotations" folder. Fields that already carry a signature are skipped.

Joint quotations ("joint_signature": true) also have a "Signature - Advocate Chamundeeswari" field: plug in the
"Chamundeeswari DSC Token" as well. Each token's PIN is asked once; Chamundeeswari signs first, then Ajay (incremental
saves, so both signatures stay valid), the same order as the offer letters.
"""
from __future__ import annotations

import datetime as dt
import getpass
import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUOTES = ROOT / "docs/private/quotations"
COPY_DIR = Path(r"E:\Projects\DSA Classes\DSA Quotations")
LOCATION = "Chennai, Tamil Nadu"
RECEIPT_COPY_DIR = Path(r"E:\Projects\DSA Classes\DSA Receipts")

# reuse the offer-letter signer's stamp style, token handling and constants, so both documents look the same
_spec = importlib.util.spec_from_file_location("olsign", ROOT / "marketing/offer-letters/sign_offer_letters.py")
ol = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ol)


def sign_field(path: Path, field: str, signer) -> None:
    from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
    from pyhanko.sign import signers
    when = dt.datetime.now(ol.IST)
    reason = "Issued: Payment Receipt" if is_receipt(path) else "Issued: Quotation"
    meta = signers.PdfSignatureMetadata(field_name=field, reason=reason, location=LOCATION)
    pdf_signer = signers.PdfSigner(meta, signer=signer, stamp_style=ol.stamp_style())
    with path.open("rb") as f:
        out = pdf_signer.sign_pdf(IncrementalPdfFileWriter(f, strict=False), appearance_text_params={
            "signer_name": ol.holder_name(signer.signing_cert), "when": when.strftime("%d %b %Y, %I:%M %p IST")})
    path.write_bytes(out.getvalue())


def is_receipt(path: Path) -> bool:
    return path.name.startswith("DSA_Receipt_")


def unsigned_fields(path: Path) -> list[str]:
    """Names of the empty signature fields, in signing order (known signers only)."""
    from pyhanko.pdf_utils.reader import PdfFileReader
    from pyhanko.sign.fields import enumerate_sig_fields
    with path.open("rb") as f:
        empty = {name for name, _, _ in enumerate_sig_fields(PdfFileReader(f, strict=False), filled_status=False)}
    return [field for field, _ in ol.SIGNERS if field in empty]


def quotations() -> list[Path]:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        return [Path(a).resolve() for a in args]
    return sorted([*QUOTES.glob("*/DSA_Quotation_*.pdf"), *QUOTES.glob("*/DSA_Receipt_*.pdf")])


def check() -> None:
    from pyhanko.pdf_utils.reader import PdfFileReader
    from pyhanko.sign.validation import validate_pdf_signature
    from pyhanko_certvalidator import ValidationContext
    vc = ValidationContext(allow_fetching=True)
    for p in quotations():
        with p.open("rb") as f:
            sigs = PdfFileReader(f, strict=False).embedded_signatures
            print(f"{p.name}: {len(sigs)} signature(s)")
            for s in sigs:
                st = validate_pdf_signature(s, vc)
                ok = st.intact and st.valid and st.trusted
                print(f"   {'OK ' if ok else 'BAD'} {s.signer_cert.subject.native['common_name']:30s} "
                      f"{s.self_reported_timestamp.astimezone(ol.IST):%d %b %Y %I:%M %p} IST  {st.summary()}")


def main() -> None:
    if "--check" in sys.argv:
        check()
        return
    from pyhanko.config.pkcs11 import TokenCriteria
    from pyhanko.sign.pkcs11 import open_pkcs11_session
    todo = {p: unsigned_fields(p) for p in quotations()}
    todo = {p: f for p, f in todo.items() if f}
    if not todo:
        print("Nothing to sign: every quotation and receipt already carries its signatures.")
        return
    print("To sign:", *[f"{p.name}  [{', '.join(f)}]" for p, f in todo.items()], sep="\n  ")
    for field, label in ol.SIGNERS:                       # Chamundeeswari first, then Ajay
        mine = [p for p, f in todo.items() if field in f]
        if not mine:
            continue
        pin = getpass.getpass(f"PIN for '{label}': ")
        with open_pkcs11_session(ol.PKCS11_LIB, token_criteria=TokenCriteria(label=label), user_pin=pin) as session:
            signer = ol.token_signer(session)
            for p in mine:
                sign_field(p, field, signer)
                print(f"  signed {p.name}  [{field}]")
    for p in todo:
        copy_dir = RECEIPT_COPY_DIR if is_receipt(p) else COPY_DIR
        if copy_dir.exists():
            shutil.copy2(p, copy_dir / p.name)
    print("Done. Check with: E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/quotations/sign_quotation.py --check")


if __name__ == "__main__":
    main()
