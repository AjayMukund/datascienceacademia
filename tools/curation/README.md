# Course-curation helpers

Small scripts used while reviewing portal courses. Status and workflow: `docs/course-curation.md`.
Run from the repository root with the system Python unless a venv is named.

| Script | Use |
|--------|-----|
| `course_audit.py <prefix>` | titles vs seed page, section types, code languages, odd strings |
| `show_block.py <file.js> <key>#<n>` | print code block n of a lesson with line numbers |
| `show_sol.py <file.js> <key…>` | print the exercise solution of each lesson |
| `scan_outs.py <file.js>` | flag suspicious outputs (numpy reprs, warnings, addresses) |
| `pycheck_pre.py <file.js>` | ast-parse Python in `<pre>` blocks and solutions |
| `jscheck.py <path.js>` | parse a content file in Chromium; names the lesson with a syntax error |
| `urlcheck.py <course_script.py>` | fetch every RESOURCES URL (status, redirects, missing anchors) |
| `run_solutions.py <file.js> [prefix]` | run each exercise solution in its own subprocess |
| `run_solutions_prelude.py <file.js> <prelude.py> [keys]` | run all solutions in one process after a prelude (use a venv python) |
| `lesson_preview.py <file.js> <out_dir> --desktop-only <key>` | build `student/_preview-lesson.html` (delete afterwards) |
| `shot.py <out_dir> <keys…>` | full-height screenshots of lessons from the preview page (file://) |
| `diag_sheet.py <out_dir> <prefix>` | contact sheet of a course's SVG diagrams |
| `dash_shot.py <out.webp> <w> <h> <key#n…>` | serve a Dash app built from lesson code (dvvenv) and screenshot it |
| `doccheck.py <claims.py> [filter…]` | fetch official docs and show text around each claim (`claims_azure.py` example) |
| `az_api_check.py` | offline checks of Azure SDK calls (azvenv) |
| `az_prices.py <out.json>` | dump Azure Retail Prices API rows used by `tools/diagrams/azure_charts.py` |
| `sq_to_tl.py <file.js>` | convert single-quoted `src:`/`solution:` strings to template literals (value-preserving) |
| `preludes/` | runner preludes: `dataviz_prelude.py` (Plotly→PNG, Dash test client, Superstore copy), `smoke_prelude.py` (caps training — never publish its outputs), `excel_prelude.py`, `tiny_prelude.py`, `dl_prelude.py` (keeps datasets and models on E:) |
