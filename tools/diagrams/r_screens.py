"""Real screenshots for the R course → assets/lessons/r/charts/{rmd-report,gt-table}.webp

    python tools/diagrams/r_screens.py

Runs the lesson code of r-w6-l1 (render report.Rmd) and r-w6-l2 (gt table) in R, then screenshots the HTML
files from file:// with Playwright. Needs R, the course R library on E: and the portable pandoc (see r_lesson_runner).
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from r_lesson_runner import PANDOC, RSCRIPT, blocks  # noqa: E402

OUT = ROOT / "assets/lessons/r/charts"


def main() -> None:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    text = (ROOT / "content/lessons/r-content.js").read_text(encoding="utf-8")
    src = {(k, n): s for k, n, s, *_ in blocks(text)}
    work = Path(tempfile.mkdtemp(prefix="rscreens_"))
    (work / "go.R").write_text(src[("r-w6-l1", 1)] + "\n" + src[("r-w6-l2", 0)] + "\n", encoding="utf-8")
    env = dict(os.environ, R_LIBS=r"E:/dsa-scratch/rlib", RSTUDIO_PANDOC=PANDOC)
    subprocess.run([RSCRIPT, "go.R"], cwd=work, check=True, env=env, capture_output=True)
    OUT.mkdir(parents=True, exist_ok=True)
    shots = [("report.html", "rmd-report", 900, None), ("batch_table_gt.html", "gt-table", 640, "table")]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for html, name, width, selector in shots:
            page = b.new_page(viewport={"width": width, "height": 800}, device_scale_factor=1.5)
            page.goto((work / html).as_uri())
            page.wait_for_timeout(800)
            png = page.locator(selector).first.screenshot() if selector else page.screenshot(full_page=True)
            Image.open(io.BytesIO(png)).convert("RGB").save(OUT / f"{name}.webp", "WEBP", quality=86, method=6)
            print("wrote", name)
        b.close()


if __name__ == "__main__":
    main()
