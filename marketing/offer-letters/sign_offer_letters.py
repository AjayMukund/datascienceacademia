"""Digitally sign the offer letters with the eMudhra DSC tokens, using a branded 3-line signature stamp.

    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/offer-letters/sign_offer_letters.py            sign every unsigned letter
    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/offer-letters/sign_offer_letters.py --preview  sample stamps, NOT a real signature

Plug in both tokens first. The script asks for each token's PIN once (typed in your terminal, never stored or printed),
signs the "Signature - Advocate Chamundeeswari" field with Chamundeeswari's token and then the "Signature - Ajay Mukund S"
field with Ajay's token, and saves each letter in place (incremental saves, so both signatures stay valid).
Letters that already carry a signature are skipped.

Stamp: exactly three lines — "Digitally signed by" / the certificate holder's name / date and time in IST — in Outfit
SemiBold, brand navy, with reason and location recorded in the signature. Needs: pyhanko[pkcs11,opentype] (in
E:\\dsa-scratch\\pdfvenv) and the HyperSecu HYP2003 driver that eMudhra installs (C:\\Windows\\System32\\HYP2003csp11IND.dll).
"""
from __future__ import annotations

import datetime as dt
import getpass
import sys
from pathlib import Path

from pyhanko import stamp
from pyhanko.pdf_utils import layout, text
from pyhanko.pdf_utils.font.opentype import GlyphAccumulatorFactory
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.sign import signers

ROOT = Path(__file__).resolve().parents[2]
LETTERS = ROOT / "docs/private/internship/offer-letters"
PATTERN = "DSA-INT-*.pdf"
PKCS11_LIB = r"C:\Windows\System32\HYP2003csp11IND.dll"
FONT = ROOT / "tools/.fonts-ttf/outfit-600.ttf"
NAVY = (0x10 / 255, 0x26 / 255, 0x3D / 255)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# signature field (as created by make_offer_letters.py) → token label on the eMudhra token
SIGNERS = [
    ("Signature - Advocate Chamundeeswari", "Chamundeeswari DSC Token"),
    ("Signature - Ajay Mukund S", "Ajay Mukund DSC Token"),
]
REASON = "Issued: Internship Offer Letter"
LOCATION = "Chennai, Tamil Nadu"


def stamp_style() -> stamp.TextStampStyle:
    return stamp.TextStampStyle(
        stamp_text="Digitally signed by\n%(signer_name)s\n%(when)s",
        text_box_style=text.TextBoxStyle(font=GlyphAccumulatorFactory(str(FONT)), font_size=9, leading=12, text_color=NAVY,
                                      box_layout_rule=layout.SimpleBoxLayoutRule(x_align=layout.AxisAlignment.ALIGN_MIN, y_align=layout.AxisAlignment.ALIGN_MIN, margins=layout.Margins(0, 0, 0, 5))),
        border_width=0,
        background=None,
        # flush left with the printed name below, sitting just above the signature line
        inner_content_layout=layout.SimpleBoxLayoutRule(x_align=layout.AxisAlignment.ALIGN_MIN, y_align=layout.AxisAlignment.ALIGN_MIN,
                                                        margins=layout.Margins(0, 0, 3, 0)),
    )


def holder_name(cert) -> str:
    return " ".join(w.capitalize() for w in cert.subject.native["common_name"].split())


def sign_field(path: Path, field: str, signer: signers.Signer) -> None:
    when = dt.datetime.now(IST)
    meta = signers.PdfSignatureMetadata(field_name=field, reason=REASON, location=LOCATION)
    pdf_signer = signers.PdfSigner(meta, signer=signer, stamp_style=stamp_style())
    with path.open("rb") as f:
        w = IncrementalPdfFileWriter(f, strict=False)
        out = pdf_signer.sign_pdf(w, appearance_text_params={
            "signer_name": holder_name(signer.signing_cert),
            "when": when.strftime("%d %b %Y, %I:%M %p IST")})
    path.write_bytes(out.getvalue())


def is_signed(path: Path) -> bool:
    with path.open("rb") as f:
        return bool(PdfFileReader(f, strict=False).embedded_signatures)


def token_signer(session):
    """Pick the signing certificate on the token (the one whose key usage allows digital signature / non-repudiation)."""
    import pkcs11
    from asn1crypto import x509
    from pyhanko.sign.pkcs11 import PKCS11Signer
    best = None
    for obj in session.get_objects({pkcs11.Attribute.CLASS: pkcs11.ObjectClass.CERTIFICATE}):
        cert = x509.Certificate.load(obj[pkcs11.Attribute.VALUE])
        usage = set(cert.key_usage_value.native) if cert.key_usage_value else set()
        if {"digital_signature", "non_repudiation"} & usage:
            best = obj[pkcs11.Attribute.ID]
    if best is None:
        raise SystemExit("No signing certificate found on the token.")
    return PKCS11Signer(session, cert_id=best, key_id=best)


def preview() -> None:
    """Sign COPIES of one letter with a throwaway self-signed certificate per name, to show the stamp layout."""
    from cryptography import x509 as cx
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID
    from pyhanko.sign.signers import SimpleSigner
    import tempfile
    src = Path(sys.argv[sys.argv.index("--preview") + 1])                 # an UNSIGNED letter PDF
    out = src.with_name("PREVIEW-stamp-not-a-real-signature.pdf")
    out.write_bytes(src.read_bytes())
    for field, label in SIGNERS:
        name = {"Chamundeeswari DSC Token": "CHAMUNDEESWARI RAMACHANDRAN", "Ajay Mukund DSC Token": "AJAY MUKUND SENTHIL KUMAR"}[label]
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        subj = cx.Name([cx.NameAttribute(NameOID.COMMON_NAME, name)])
        now = dt.datetime.now(dt.timezone.utc)
        cert = (cx.CertificateBuilder().subject_name(subj).issuer_name(subj).public_key(key.public_key())
                .serial_number(cx.random_serial_number()).not_valid_before(now).not_valid_after(now + dt.timedelta(days=1))
                .sign(key, hashes.SHA256()))
        d = Path(tempfile.mkdtemp())
        (d / "k.pem").write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        (d / "c.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        sign_field(out, field, SimpleSigner.load(str(d / "k.pem"), str(d / "c.pem")))
    print("preview →", out)


def check() -> None:
    """Validate every signature in every letter: intact, trusted (eMudhra chain, fetched online), what changed after it."""
    from pyhanko.sign.validation import validate_pdf_signature
    from pyhanko_certvalidator import ValidationContext
    vc = ValidationContext(allow_fetching=True)
    for p in sorted(LETTERS.glob(PATTERN)):
        with p.open("rb") as f:
            sigs = PdfFileReader(f, strict=False).embedded_signatures
            print(f"{p.name}: {len(sigs)} signature(s)")
            for s in sigs:
                st = validate_pdf_signature(s, vc)
                ok = st.intact and st.valid and st.trusted
                print(f"   {'OK ' if ok else 'BAD'} {s.field_name:38s} {s.signer_cert.subject.native['common_name']:30s} "
                      f"{s.self_reported_timestamp.astimezone(IST):%d %b %Y %I:%M %p} IST  {st.summary()}")


def main() -> None:
    if "--preview" in sys.argv:
        preview()
        return
    if "--check" in sys.argv:
        check()
        return
    import pkcs11
    from pyhanko.config.pkcs11 import TokenCriteria
    from pyhanko.sign.pkcs11 import open_pkcs11_session
    todo = [p for p in sorted(LETTERS.glob(PATTERN)) if not is_signed(p)]
    if not todo:
        print("Nothing to sign — every letter already carries a signature.")
        return
    print("Letters to sign:", *[p.name for p in todo], sep="\n  ")
    for field, label in SIGNERS:
        pin = getpass.getpass(f"PIN for '{label}': ")
        with open_pkcs11_session(PKCS11_LIB, token_criteria=TokenCriteria(label=label), user_pin=pin) as session:
            signer = token_signer(session)
            for p in todo:
                sign_field(p, field, signer)
                print(f"  signed {p.name}  [{field}]")
    print("Done. Check with: E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/offer-letters/sign_offer_letters.py --check")


if __name__ == "__main__":
    main()
