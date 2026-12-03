# Student-portal course curation — status and how to resume

_Last updated: 4 Dec 2026. **All 18 courses done** (Reinforcement Learning finished 4 Dec). Next: the owner runs one combined quiz SQL file (see below)._
_This file is in `docs/`, which the website deploy does not publish (see `.github/workflows/deploy-pages.yml`)._

## 1. Where things stand

| # | Course | Prefix | Status | Commit(s) | Quiz SQL (owner to run) | Practice material |
|---|--------|--------|--------|-----------|--------------------------|-------------------|
| 1 | Python Programming | `python` | ✅ done | 37de0cd | `python-course.sql` | Colab notebooks |
| 2 | Feature Engineering | `fe` | ✅ done | 184de4c | `fe-course.sql` | Colab notebooks |
| 3 | Machine Learning | `ml` | ✅ done | 817f825 | `ml-course.sql` | Colab notebooks |
| 4 | SQL | `sql` | ✅ done | efdb0f3 | `sql-course.sql` | Colab notebooks (Postgres) + setup script |
| 5 | NLP | `nlp` | ✅ done | 9ed8a5d, 7e9ef2d | `nlp-course.sql` | Colab notebooks |
| 6 | Power BI | `powerbi` | ✅ done | 79003a8, 0d573ba, 01a3b38 | `powerbi-course.sql` | practice files (zip) |
| 7 | Tableau | `tableau` | ✅ done | 577c1e7, 0d573ba, 01a3b38 | `tableau-course.sql` | targets.csv + official Superstore |
| 8 | AWS for Data Science | `aws` | ✅ done | af2aa94, 0d573ba, 01a3b38 | `aws-course.sql` | sales.csv, words.txt |
| 9 | Excel | `excel` | ✅ done | cc75d6b | `excel-course.sql` | practice workbook (zip) |
| 10 | Data Visualization | `dataviz` | ✅ done | 5e0e246 | `dataviz-course.sql` | Colab notebooks |
| 11 | Azure for Data Science | `azure` | ✅ done | 1d5740d | `azure-course.sql` | — (needs an Azure account) |
| 12 | Deep Learning | `dl` | ✅ done | 3 Dec (see git log) | `dl-course.sql` | Colab notebooks |
| 13 | Computer Vision | `cv` | ✅ done | 3 Dec (see git log) | `cv-course.sql` | Colab notebooks + sample-files script |
| 14 | Generative AI | `genai` | ✅ done | 3 Dec (see git log) | `genai-course.sql` | Colab notebooks (T4 GPU for SD cells) |
| 15 | Large Language Models | `llm` | ✅ done | 3 Dec (see git log) | `llm-course.sql` | Colab notebooks (CPU; T4 GPU for `_colab.py` cells) |
| 16 | MLOps | `mlops` | ✅ done | 3 Dec (see git log) | `mlops-course.sql` | Colab notebooks (CPU; cloud/GPU pieces saved as files) |
| 17 | R Programming | `r` | ✅ done | 3 Dec (see git log) | `r-course.sql` | Colab notebooks (R runtime) |
| 18 | Reinforcement Learning | `rl` | ✅ done | 4 Dec (see git log) | `rl-course.sql` | Colab notebooks (CPU; seeded training cells) |

All 18 courses are **live** on the site. The quiz SQL files live in `docs/private/sql/` (git-ignored).
**Owner decision (29 Nov):** nothing is run in Supabase until all 18 are done; then produce **one combined SQL file**
(concatenate the 18 files in table order — each is a self-contained, re-runnable transaction) and the owner pastes it once.
**Done 4 Dec:** `docs/private/sql/all-courses-combined.sql` (18 transactions, 1,240 questions; every referenced lesson checked
against the live database). Not run yet — the owner pastes it into Supabase → SQL Editor once. Re-seeding a course from its
`admin/seed-*` page would restore the old quizzes, so run the combined file again after any re-seed.

"Done" means every course got: content/title fixes; every code example and exercise solution run with real output;
real charts + brand SVG diagrams (coverage like the first four courses); "Common mistakes" boxes; "Go deeper" links
(every URL checked); a Colab notebook per week (Python courses) or practice files; 10 quiz questions per week with
explanations and balanced answer positions; the seed page (`admin/seed-<prefix>-course.html`) updated with titles and a
note that the quizzes now come from SQL.

## 2. The remaining 7 — what an audit (30 Nov) found

| Course | Lessons / weeks | Notes for the review |
|--------|-----------------|----------------------|
| **dl** | 40 / 8 | All 74 code blocks and 40 solutions are **single-quoted JS strings** — the runner skips them; convert to template literals first (see ML's Week 8 fix). Keras code may use Keras-2-only APIs (Colab has Keras 3). Exercises exist for every lesson. |
| **cv** | 40 / 8 | **No quiz entries in the content file** (`cv-w*-quiz` missing; the seed page has 8). Only 14 exercises for 40 lessons. 9 bash blocks. |
| **genai** | 40 / 8 | Only **4 exercises**; 18 `<pre>` code blocks inside text (use `tools/course_enhancements/pre_to_code.py`). Compact file format `L['genai-w1-l1'] = { duration_mins: …, sections: [` and an object-style seed page — check `course_audit.py`/`lessonkit.py` regexes handle it. |
| **llm** | 40 / 8 | Only **5 exercises**; 14 `<pre>` blocks; the audit flagged 1 possible personal detail — check it. Same compact format as genai. |
| **mlops** | 40 / 8 | Only **5 exercises**; YAML/TOML/bash blocks (not runnable); same compact format. |
| **r** | 30 / 6 | R code (65 blocks, 30 solutions). **R 4.6.2 is installed** at `C:\Program Files\R` — the runner needs an R mode (like `tools/sql_lesson_runner.py` for SQL). |
| **rl** | 40 / 8 | Only **2 exercises**; 31 `<pre>` blocks; Gymnasium 1.x API. |

This PC has no GPU — cap training in examples (smoke preludes) and never publish outputs from capped runs.
Model-heavy courses (dl, cv, genai, llm) are slow on CPU; budget the time.

## 3. Per-course workflow (what "Go ahead" triggers)

1. **Audit**: `python tools/curation/course_audit.py <prefix>` — titles vs seed page, section types, code languages.
2. **Read every lesson** (prose + code) and list factual/API errors; check facts against official docs
   (`tools/curation/doccheck.py <claims_file.py>`, example `claims_azure.py`).
3. **Make code runnable**: `pre_to_code.py` for `<pre>` code; fix single-quoted strings; then
   `python tools/lesson_runner.py <file>.js --fix --add-out --charts-dir assets/lessons/<prefix>/charts [--prelude …]`
   (runs twice with different hash seeds; only stable outputs are written; captures matplotlib figures as .webp).
4. **Run every exercise solution**: `tools/curation/run_solutions.py <file>.js` (subprocess each) or
   `run_solutions_prelude.py <file>.js <prelude>`; fix failures and deprecation warnings.
5. **Fix content** with a one-off script of exact `rep(old, new)` replacements (assert each matches once).
6. **Figures**: `tools/diagrams/<prefix>_course.py` (brand SVGs, helpers from `python_course.py`/`powerbi_course.py`/`aws_course.py`)
   + real charts; check with `tools/curation/diag_sheet.py <out_dir> <prefix>`.
7. **Course script** `tools/course_enhancements/<prefix>_course.py` (copy `dataviz_course.py` for Python courses,
   `azure_course.py`/`aws_course.py` for cloud courses): FIGURES, MISTAKES, RESOURCES, QUIZZES (10/week),
   QUIZ_INTROS, LESSON_TITLES, notebooks, `build_sql()` → `docs/private/sql/<prefix>-course.sql`.
8. **Check**: `tools/curation/urlcheck.py` on the course script; `tools/curation/jscheck.py content/lessons/<file>.js`
   (**every content file must parse** — a bad string breaks the whole course page); `scan_outs.py`.
9. **Preview**: `tools/curation/lesson_preview.py <file>.js <out_dir> --desktop-only <key>` then
   `tools/curation/shot.py <out_dir> <keys…>` (renders from file://; delete `student/_preview-lesson.html` afterwards).
10. **Ship**: `python tools/build.py` (stamps `?v=` on lesson scripts — required), commit specific paths, push `main`,
    wait for the Pages run, check a new asset URL returns 200. Commit messages end with the Co-Authored-By line.

## 4. Tools and environments

| What | Where |
|------|-------|
| Lesson runner (Python) / SQL runner (real PostgreSQL 16 via pgserver) | `tools/lesson_runner.py`, `tools/sql_lesson_runner.py` |
| Section insertion, notebooks, quiz shuffling, SQL quoting | `tools/course_enhancements/lessonkit.py` |
| One script per finished course (re-runnable) | `tools/course_enhancements/<prefix>_course.py` |
| Diagram and chart generators | `tools/diagrams/` |
| Review helpers (audit, show code/solutions, URL/JS/syntax checks, previews, Dash screenshots, doc checks, Azure SDK/price checks) | `tools/curation/` (see its README) |
| Runner preludes (Plotly→PNG + Dash test client; capped training; Excel; tiny) | `tools/curation/preludes/` |
| Python 3.10 (system) | Playwright + Chromium, pandas, scikit-learn, matplotlib |
| `E:\dsa-scratch\nlpvenv` | torch 2.5.1 CPU, transformers 4.46, sentence-transformers, datasets (HF_HOME etc. on E:) |
| `E:\dsa-scratch\dvvenv` | plotly 7.2, dash 4.5, dbc 2.0, kaleido 1.x (`BROWSER_PATH` = Playwright Chromium) |
| `E:\dsa-scratch\dlvenv` | torch 2.14.1 CPU (newest for Python 3.10), transformers 5.x, ultralytics, peft, captum, optuna, onnxscript, PyG, gymnasium, gradio. PyTorch 2.9+ needs a newer VC++ runtime than this PC has (14.13): the venv-local `msvc-runtime` DLLs were copied into `torch\lib`. Prelude: `tools/curation/preludes/dl_prelude.py` |
| `E:\dsa-scratch\mlops313` | Python 3.13 (uv-managed interpreter, venv on E:): mlflow 3.18, prefect 3.9, great_expectations 1.25, evidently 0.7, feast 0.68, dvc 3.67, fastapi, skl2onnx/onnxruntime, sagemaker 3.31 (API checks only), torch 2.15 CPU, sentence-transformers, chromadb, fakeredis, ruff. Prefect 3.9+ needs Python 3.11+ (3.8.8 breaks with current FastAPI). Prelude: `tools/curation/preludes/mlops_prelude.py` |
| `E:\dsa-scratch\azvenv` | Azure SDKs (azure-ai-ml, mldesigner, search, datafactory, cosmos, openai, purview-datamap), fairlearn |
| Data | `E:\dsa-scratch\superstore_dl` (official Sample – Superstore), `gensim-data`, `hf`, `imdb-distilbert`, `sklearn` |
| Microsoft Excel 2019 | drive with pywin32 on a copy of the workbook (charts via Chart.Export; formatted ranges via PDF + pymupdf) |
| R 4.6.2 | `C:\Program Files\R\R-4.6.2`; extra packages in `E:\dsa-scratch
lib` (set `R_LIBS`, not `R_LIBS_USER`, so the user library with the tidyverse stays visible); portable pandoc 3.14 in `E:\dsa-scratch\pandoc` (`RSTUDIO_PANDOC`). Runner: `tools/r_lesson_runner.py` (one Rscript per lesson, console-style output, ggplot/base charts → WebP, removes placeholder outputs); solutions: `tools/curation/r_run_solutions.py`; rendered-HTML screenshots: `tools/diagrams/r_screens.py` |

C: has little free space — keep environments and downloads on E:. Don't install system-wide software without asking.

## 5. Lessons learned (avoid repeating)

- Shell heredocs and `sed` mangle backslashes and `\n` — write scripts with the editor, not heredocs.
- Chart titles with line breaks broke single-quoted `alt:'…'` strings (runner fixed: titles are now joined).
- Put a comment after a `\` line continuation and the shell command silently ends there.
- Verify every claim in the tool itself (Excel numbers in Excel, SQL on Postgres, SDK calls against the installed SDK,
  prices from the Azure Retail Prices API) — several "obvious" figures were wrong.
- Background web servers are blocked by the permission settings; previews render from file:// instead.
- Run with current library versions (DL moved from nlpvenv's torch 2.5 to dlvenv): transformers 5 renamed `warmup_ratio` → `warmup_steps` (float), `torch_dtype` → `dtype`, and CLIP `get_*_features` now return an output object.
- Wikimedia rate-limits scripted downloads (HTTP 429) — use PyTorch Hub, COCO or Ultralytics sample images.
- `var(--fog)` is a TEXT colour in the portal theme — never a background (formula boxes use `var(--ink3)`).
- CV sample files: `tools/curation/preludes/cv_samples.py` builds every image/video from scikit-image's bundled public-domain/CC0 images (nothing redistributed); the same code is Lesson 1's first cell and every notebook's setup cell. `cv_prelude.py` runs it for the runner.
- Windows torch 2.14 has only the onednn quantised engine: torchvision's INT8 models (fbgemm) cannot run here — they run on Colab/Linux. OpenCV 5's main package has no AKAZE.
- GenAI: hosted image/video APIs change fast — gpt-image-1 was shut down 23 Oct 2026, DALL-E 12 May 2026, Sora Sep 2026; check the installed openai SDK's docstrings for current model names. invisible-watermark's `dwtDct` fails to decode on many photos — use `dwtDctSvd`. Cloning NVIDIA's StyleGAN repo + unpickling its model is blocked by the permission classifier (runs downloaded code) — keep such cells Colab-only (`# name.py` first line).
- LLM (Dec 2026): OpenAI's gpt-4o / gpt-4.1 shut down 14 Jan 2027 and gpt-5 / gpt-5-mini on 11 Dec 2026 — lessons keep the model name in ONE constant (`MODEL = "gpt-6-luna"`) and use `max_completion_tokens`. Speech-API voices (tts-1, gpt-4o-mini-tts) end 6 Jan 2027; whisper-1 / gpt-4o-transcribe end Feb 2027 (→ gpt-transcribe). Runnable stand-ins without keys: Qwen2.5-0.5B-Instruct, all-MiniLM-L6-v2, ms-marco cross-encoder, chromadb's default embedding, MMS-TTS. LangChain 1.x moved chains/memory to `langchain_classic`; agents use `create_agent`. TRL 1.x: `processing_class=`, `SFTConfig(max_length, assistant_only_loss)`. ragas 0.4: `EvaluationDataset` + metric classes. In transformers 5, `tokenizer.apply_chat_template(...)` returns a dict (input_ids + attention_mask) — use `model.generate(**enc)` or `return_dict=False`.
- MLOps (Dec 2026): MLflow 3.18 saves scikit-learn models with skops — tree models need `skops_trusted_types=["sklearn.tree._tree.Tree"]`; MLflow caches its store per tracking-URI string, so give each lesson its own `sqlite:///<name>.db`. Removed APIs: Prefect 2 `Deployment.build_from_flow` (→ `flow.serve`), Great Expectations 0.x fluent API (→ `context.data_sources` / `batch.validate`), Evidently `evidently.report` (→ `from evidently import Report`), Airflow 2 `schedule_interval` (→ `@dag(schedule=...)`), SageMaker SDK v2 estimators (→ `ModelTrainer`/`ModelBuilder`). TGI is in maintenance mode and AutoAWQ is archived (→ vLLM/SGLang, llm-compressor). Cloud/GPU-only Python blocks start with `# name.py` so notebooks `%%writefile` them and the runner only compiles them (the runner now also saves those files, gives each lesson a clean folder, and never overwrites their explanatory output).
- RL (Dec 2026): Gymnasium 1.4 (CliffWalking-v1, no `env.reward_range`, `terminated`/`truncated`), Stable-Baselines3 2.9 in `E:\dsa-scratch\mlops313`. Every training cell is seeded (env, action space, torch, numpy) and evaluation envs are seeded with `reset(seed=…)` before `evaluate_policy`, or the runner sees different outputs on its two runs. Use textbook experiments whose answers are known (Blackjack, random walk, CliffWalking, maximisation bias, Dyna maze). Definition-only blocks must not have an `out` — the runner replaces it with an empty one; put explanations in code comments.
- Never commit `docs/private/` content or anything personal; the brand showcase PDF now lives in `docs/private/brand/`.

## 6. Other items waiting on the owner (not part of the curation)

- Run the combined quiz SQL once all 18 courses are finished.
- Logo rollout (branch `logo-rollout`, local only), Search Console follow-ups, third Google review.
