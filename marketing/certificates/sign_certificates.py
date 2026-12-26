"""Digitally sign the certificates with the two eMudhra tokens (same stamp and steps as the offer letters).

    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/certificates/sign_certificates.py dec-2026-ml            sign
    E:\\dsa-scratch\\pdfvenv\\Scripts\\python marketing/certificates/sign_certificates.py dec-2026-ml --check    validate

The owners type their own PINs in this terminal. Drafts (<batch>-drafts/) are never signed.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "marketing/offer-letters"))
import sign_offer_letters as s  # noqa: E402

batch = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
if not batch or batch.endswith("-drafts") or "--preview" in sys.argv:
    raise SystemExit(__doc__)
s.LETTERS = ROOT / "docs/private/certificates" / batch
s.PATTERN = "DSA-*.pdf"
s.REASON = "Issued: Certificate"
if not s.LETTERS.is_dir():
    raise SystemExit(f"No finished certificates in {s.LETTERS}")
s.main()
