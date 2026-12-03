"""Teaching diagrams for the MLOps portal course → assets/lessons/mlops/diagrams/*.svg

    python tools/diagrams/mlops_course.py

Same palette and helpers as the other course diagram scripts.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import lines, pill  # noqa: E402
from cv_course import rect  # noqa: E402
from genai_course import RED_BG, flow  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "mlops" / "diagrams"


def card(x, y, w, h, title, body, fill=NAVY_BG, stroke=NAVY, size=11.5, tsize=13.5, gap=None):
    """A box with a bold title and a few lines of body text."""
    return (box(x, y, w, h, fill, stroke, 10) + t(x + w / 2, y + 26, title, tsize, NAVY, 800)
            + lines(x + w / 2, y + 50, body, size, NAVY, 500, gap or size * 1.45))


# ── Week 1 ──
def ml_lifecycle():
    W, H = 760, 350
    b = heading(W, "The ML lifecycle is a loop, not a line", "monitoring feeds retraining — the model is never 'done'")
    cx, cy, r = 380, 214, 104
    steps = ["Problem\nframing", "Data\nengineering", "Model\ndevelopment", "Deployment", "Monitoring", "Retraining"]
    pts = []
    for i, s in enumerate(steps):
        a = -math.pi / 2 + i * 2 * math.pi / 6
        x, y = cx + r * 1.9 * math.cos(a), cy + r * math.sin(a)
        pts.append((x, y))
        gold = i in (4, 5)
        b += box(x - 70, y - 26, 140, 52, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 10)
        b += lines(x, y - 3 if "\n" in s else y + 5, s, 12.5, NAVY, 800, 15)
    for i in range(6):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 6]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        ux, uy = dx / d, dy / d
        b += line(x1 + ux * 78, y1 + uy * 32, x2 - ux * 78, y2 - uy * 32, TEAL if i >= 3 else NAVY)
    b += t(cx, cy - 4, "data, code and", 12, MUTED, 600) + t(cx, cy + 14, "model all change", 12, MUTED, 600)
    return svg(W, H, b, "The ML lifecycle: problem framing, data engineering, model development, deployment, monitoring and retraining in a loop")


def hidden_debt():
    W, H = 760, 300
    b = heading(W, "The model is a small box in a big system", "after Sculley et al., 'Hidden Technical Debt in Machine Learning Systems' (2015)")
    parts = [("Configuration", 30, 80, 220, 54), ("Data collection", 260, 80, 240, 54), ("Feature extraction", 510, 80, 220, 54),
             ("Data verification", 30, 144, 170, 60), ("Process management", 560, 144, 170, 60),
             ("Analysis tools", 30, 214, 220, 54), ("Serving infrastructure", 260, 214, 240, 54), ("Monitoring", 510, 214, 220, 54)]
    for n, x, y, w, h in parts:
        b += box(x, y, w, h, NAVY_BG, NAVY, 8) + t(x + w / 2, y + h / 2 + 4.5, n, 12.5, NAVY, 700)
    b += box(330, 152, 100, 44, GOLD_BG, GOLD, 8) + t(380, 179, "ML code", 13, NAVY, 800)
    b += t(380, 292, "most of the effort — and most of the failures — live in the boxes around the model", 11.5, MUTED)
    return svg(W, H, b, "A small ML code box surrounded by configuration, data collection, feature extraction, verification, serving and monitoring")


def mlflow_tracking():
    W, H = 760, 300
    b = heading(W, "MLflow: runs in, versions out", "every run logs params, metrics and the model; the registry names the one you serve")
    b += card(30, 84, 200, 150, "Runs", "params: max_depth=10\nmetrics: roc_auc=0.97\nartefact: model/\nsignature + env")
    b += line(232, 158, 272, 158)
    b += card(274, 84, 200, 150, "Compare", "search_runs(\n order_by=roc_auc DESC)\nthe UI's chart view\npick the best run", TEAL_BG, TEAL)
    b += line(476, 158, 516, 158)
    b += card(518, 84, 212, 150, "Model Registry", "fraud-detector\n v1  v2  v3\n@champion → v2\n@challenger → v3", GOLD_BG, GOLD)
    b += t(380, 270, "serving code loads models:/fraud-detector@champion — moving the alias is the deployment", 12, NAVY, 700)
    return svg(W, H, b, "MLflow tracks runs, compares them, and registers model versions with champion and challenger aliases")


def dvc_flow():
    W, H = 760, 320
    b = heading(W, "DVC: Git keeps the pointer, a remote keeps the data", "a tiny .dvc file (a hash) is versioned; the large file lives in S3, GCS, Azure or a folder")
    b += card(30, 84, 220, 110, "Your repo", "data/train.csv  (ignored)\ndata/train.csv.dvc\ndvc.yaml · params.yaml")
    b += card(300, 84, 180, 110, "Git", "code + .dvc files\ncommit = a version\nof data AND code", TEAL_BG, TEAL)
    b += card(530, 84, 200, 110, "DVC remote", "files by content hash\ns3://bucket/dvc-store\nor /mnt/dvc-store", GOLD_BG, GOLD)
    b += line(252, 130, 298, 130) + t(275, 122, "git add", 10.5, MUTED, 700)
    b += path("M140,196 L140,214 L630,214 L630,198", NAVY, 1.8, True) + t(385, 232, "dvc push  ⇄  dvc pull  (the data itself)", 11, NAVY, 700)
    b += t(380, 260, "git checkout <commit>  +  dvc checkout  →  the exact data that commit was trained on", 12.5, NAVY, 800)
    b += t(380, 286, "dvc repro re-runs only the pipeline stages whose inputs changed", 11.5, MUTED)
    return svg(W, H, b, "Git stores small .dvc pointer files while a DVC remote stores the data itself; checkout plus dvc checkout restores both")


def repro_checklist():
    W, H = 760, 290
    b = heading(W, "Five things to pin for a reproducible result", "change any one and the 'same' experiment can give a different number")
    items = [("Seeds", "random · numpy\ntorch · split\nrandom_state"), ("Code", "a Git commit,\nnot a notebook\ncell order"),
             ("Data", "a DVC hash or\nsnapshot date —\nraw is read-only"), ("Environment", "lock file\n(uv.lock / poetry)\n+ Docker image"),
             ("Config", "params.yaml,\nnot constants\nin the code")]
    for i, (n, d) in enumerate(items):
        x = 30 + i * 142
        b += card(x, 84, 132, 150, n, d, GOLD_BG if i == 0 else NAVY_BG, GOLD if i == 0 else NAVY, 11)
    b += t(380, 268, "log all five with each run (MLflow does seeds/params/commit; DVC the data hash)", 11.5, MUTED)
    return svg(W, H, b, "Reproducibility checklist: seeds, code version, data version, environment and configuration")


def maturity_levels():
    W, H = 760, 300
    b = heading(W, "MLOps maturity — Google's three levels", "what gets automated at each step")
    lv = [("Level 0 · manual", "notebooks → hand-copied\nmodel file; no monitoring;\nreleases a few times a year", RED_BG, RED),
          ("Level 1 · ML pipeline", "training pipeline runs\nautomatically (schedule or\ntrigger); registry + monitoring", NAVY_BG, NAVY),
          ("Level 2 · CI/CD", "the pipeline itself is tested,\nbuilt and deployed by CI/CD;\ncanary + automatic rollback", GOLD_BG, GOLD)]
    for i, (n, d, f, s) in enumerate(lv):
        x, y = 30 + i * 240, 160 - i * 40
        b += box(x, y, 220, 120, f, s, 10)
        b += t(x + 110, y + 26, n, 13.5, NAVY, 800) + lines(x + 110, y + 52, d, 11, NAVY, 500, 16)
    return svg(W, H, b, "Three maturity levels: manual, automated ML pipeline, and CI/CD of the pipeline itself")


# ── Week 2 ──
def docker_multistage():
    W, H = 760, 300
    b = heading(W, "A multi-stage Docker build", "build tools stay in stage 1; the image you ship holds only the venv, code and model")
    b += card(30, 84, 300, 150, "Stage 1 · builder", "python:3.12-slim\npython -m venv /opt/venv\npip install -r requirements.txt\n(compilers, caches — thrown away)")
    b += line(332, 158, 418, 158) + t(375, 150, "COPY --from", 10.5, MUTED, 700)
    b += card(420, 84, 310, 150, "Stage 2 · runtime", "python:3.12-slim\nCOPY /opt/venv + src/ + model\nUSER app (not root)\nHEALTHCHECK · CMD uvicorn", GOLD_BG, GOLD)
    b += t(380, 268, "smaller image = faster deploys and fewer CVEs to patch; pin the base image by digest", 11.5, MUTED)
    return svg(W, H, b, "Multi-stage Docker build: a builder stage installs dependencies into a virtual environment, the runtime stage copies only what it needs")


def fastapi_request():
    W, H = 760, 300
    b = heading(W, "Inside a FastAPI prediction request", "validation happens before your code runs; the model is loaded once at startup")
    b += flow([("POST /predict", "JSON body"), ("Pydantic", "types, lengths,\nranges → 422"), ("Model", "loaded in\nlifespan()"),
               ("Response", "prediction,\nversion, latency")], 90, 40, 150, 34, 86, hi=(1,))
    b += box(40, 200, 330, 52, TEAL_BG, TEAL, 8) + t(205, 222, "GET /health — load balancer probe", 12, NAVY, 700) + t(205, 240, "returns 200 only when the model is loaded", 10.5, MUTED)
    b += box(390, 200, 330, 52, NAVY_BG, NAVY, 8) + t(555, 222, "GET /metrics — Prometheus scrape", 12, NAVY, 700) + t(555, 240, "counters + latency histogram", 10.5, MUTED)
    return svg(W, H, b, "FastAPI request flow: JSON body, Pydantic validation, model loaded at startup, response; plus health and metrics endpoints")


def batch_vs_online():
    W, H = 760, 310
    b = heading(W, "Batch vs online inference", "same model, two very different serving shapes")
    b += t(40, 96, "Batch", 14, NAVY, 800, "start")
    b += flow([("Scheduler", "nightly 02:00"), ("Read table", "millions of rows\nin chunks"), ("Score", "vectorised\npredict()"), ("Write", "predictions\ntable / Redis")], 106, 40, 150, 30, 70)
    b += t(40, 210, "Online", 14, TEAL, 800, "start")
    b += flow([("Request", "one user,\none event"), ("API", "load-balanced\nreplicas"), ("Score", "one row,\n< 100 ms"), ("Respond", "decision now")], 220, 40, 150, 30, 70, hi=(2,))
    return svg(W, H, b, "Batch inference reads and scores many rows on a schedule; online inference scores one request at a time with low latency")


def api_contract():
    W, H = 760, 300
    b = heading(W, "An ML API contract callers can rely on", "versioned path, request id in, model version out, honest status codes")
    codes = [("200", "prediction + probability\n+ model_version + request_id", TEAL_BG, TEAL), ("422", "body failed validation\n(wrong type, length, range)", GOLD_BG, GOLD),
             ("429", "rate limit hit —\nRetry-After header", GOLD_BG, GOLD), ("500", "our bug — log it,\nnever leak a stack trace", RED_BG, RED)]
    for i, (c, d, f, s) in enumerate(codes):
        x = 30 + i * 180
        b += box(x, 90, 164, 130, f, s, 10) + t(x + 82, 126, c, 26, NAVY, 800) + lines(x + 82, 156, d, 11, NAVY, 500, 15)
    b += t(380, 258, "POST /v1/predict — breaking changes go to /v2; old clients keep working", 12.5, NAVY, 700)
    return svg(W, H, b, "HTTP status codes for an ML prediction API: 200 success, 422 validation error, 429 rate limited, 500 server error")


# ── Week 3 ──
def cicd_pipeline():
    W, H = 760, 300
    b = heading(W, "CI/CD for an ML repo", "cheap checks first; expensive training only after they pass")
    b += flow([("Lint", "ruff · mypy"), ("Test", "pytest\ndata + model"), ("Train", "dvc repro"), ("Gate", "beats\nchampion?"), ("Build", "Docker image\n:git-sha"), ("Deploy", "staging →\napproval → prod")],
              96, 22, 108, 13, 90, hi=(3,))
    b += t(380, 228, "pull request: lint + test only (minutes)   ·   merge to main: the whole chain", 12, NAVY, 700)
    b += t(380, 252, "a failed step stops everything after it — no image is built from a model that failed the gate", 11.5, MUTED)
    return svg(W, H, b, "CI/CD pipeline stages: lint, test, train, model gate, build image, deploy with approval")


def test_pyramid():
    W, H = 760, 320
    b = heading(W, "What to test in an ML system", "many fast tests at the bottom, a few slow end-to-end ones at the top")
    tiers = [("Integration · API end-to-end", 250, TEAL_BG, TEAL), ("Model behaviour · invariance, direction, minimum AUC", 410, GOLD_BG, GOLD),
             ("Data · schema, ranges, nulls, distributions", 560, NAVY_BG, NAVY), ("Unit · feature functions, preprocessing", 700, NAVY_BG, NAVY)]
    for i, (n, w, f, s) in enumerate(tiers):
        y = 84 + i * 52
        b += box(380 - w / 2, y, w, 44, f, s, 8) + t(380, y + 27, n, 12.5, NAVY, 800)
    b += t(380, 306, "fast and many  ↓   ·   slow and few  ↑", 11.5, MUTED)
    return svg(W, H, b, "ML test pyramid: unit tests, data tests, model behaviour tests and integration tests")


def validation_gates():
    W, H = 760, 300
    b = heading(W, "Validation gates before a model reaches users", "every gate is code, so it runs the same way every time")
    b += card(20, 100, 110, 100, "Candidate", "new run\nfrom training", NAVY_BG, NAVY, 10.5, 12.5)
    gates = ["Performance\n≥ champion\n− 0.005", "Latency\np99 below\nthe SLA", "Slices\nno group\nbelow floor", "Calibration\nBrier ≤\nchampion"]
    for i, g in enumerate(gates):
        x = 156 + i * 128
        b += box(x, 100, 110, 100, GOLD_BG, GOLD, 8) + lines(x + 55, 130, g, 11, NAVY, 700, 17)
        b += line(x - 24, 150, x - 2, 150)
    b += line(668, 150, 682, 150)
    b += box(684, 100, 62, 100, TEAL_BG, TEAL, 8) + lines(715, 144, "@chal-\nlenger", 10.5, NAVY, 800, 14)
    b += t(380, 244, "any gate fails → stop, alert, keep the current champion", 12.5, RED, 700)
    return svg(W, H, b, "A candidate model passes performance, latency, slice and calibration gates before being registered as challenger")


def precommit_flow():
    W, H = 760, 280
    b = heading(W, "pre-commit: checks run before the commit exists", "fast local feedback; CI runs the same hooks as a safety net")
    b += flow([("git commit", "staged files"), ("ruff", "lint + format"), ("mypy", "types"), ("bandit", "security"), ("size check", "no >500 KB\nfiles"), ("nbstripout", "strip outputs")],
              90, 22, 108, 13, 80)
    b += box(150, 196, 200, 40, TEAL_BG, TEAL, 8) + t(250, 221, "all pass → commit created", 12, NAVY, 700)
    b += box(410, 196, 220, 40, RED_BG, RED, 8) + t(520, 221, "any fail → fix files, try again", 12, NAVY, 700)
    return svg(W, H, b, "pre-commit runs ruff, mypy, bandit, a file size check and nbstripout before a commit is created")


def continuous_training():
    W, H = 760, 310
    b = heading(W, "Continuous training", "something triggers the flow; the flow decides whether anything ships")
    trig = [("Schedule", "cron 0 2 * * 0"), ("New labels", "≥ 10,000 rows"), ("Drift alert", "PSI > 0.2"), ("Manual", "product change")]
    for i, (n, d) in enumerate(trig):
        b += box(30, 76 + i * 52, 150, 44, NAVY_BG, NAVY, 8) + t(105, 94 + i * 52, n, 12, NAVY, 800) + t(105, 110 + i * 52, d, 10, MUTED)
        b += line(182, 98 + i * 52, 228, 176)
    b += flow([("Fetch data", "since last run"), ("Train", "logged in\nMLflow"), ("Gates", "vs champion"), ("Register", "@challenger")], 136, 232, 112, 16, 80, hi=(2,))
    b += t(480, 260, "fails a gate → alert, champion unchanged", 11.5, RED, 700)
    return svg(W, H, b, "Schedules, new labels, drift alerts or manual requests trigger a flow that fetches data, trains, gates and registers a challenger")


# ── Week 4 ──
def drift_types():
    W, H = 760, 300
    b = heading(W, "Three kinds of drift", "which part of P(X, y) moved — and how you can tell")
    cols = [("Data drift", "P(X) changes", "inputs look different\n(new customer mix)", "detect now: KS, χ², PSI\non the features", NAVY_BG, NAVY),
            ("Label drift", "P(y) changes", "the base rate moves\n(fraud 1% → 3%)", "detect when labels arrive\n(or via prediction mix)", TEAL_BG, TEAL),
            ("Concept drift", "P(y | X) changes", "same inputs, new answer\n(fraudsters adapt)", "only visible with labels:\naccuracy on fresh data", GOLD_BG, GOLD)]
    for i, (n, f, ex, how, fl, s) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 80, 220, 190, fl, s, 10) + t(x + 110, 108, n, 15, NAVY, 800) + t(x + 110, 132, f, 13, TEAL if i != 1 else NAVY, 700, mono=True)
        b += lines(x + 110, 166, ex, 11.5, NAVY, 500, 16) + lines(x + 110, 224, how, 11, MUTED, 600, 15)
    return svg(W, H, b, "Data drift changes the inputs, label drift changes the base rate, concept drift changes the relationship between inputs and label")


def prom_grafana():
    W, H = 760, 300
    b = heading(W, "Prometheus + Grafana for a model API", "the app exposes numbers; Prometheus pulls them; Grafana and Alertmanager use them")
    b += card(30, 90, 170, 110, "Model API", "/metrics\npredictions_total\nlatency histogram")
    b += card(270, 90, 200, 110, "Prometheus", "scrapes every 15 s\nstores time series\nevaluates alert rules", TEAL_BG, TEAL)
    b += card(540, 70, 190, 72, "Grafana", "dashboards (PromQL)", GOLD_BG, GOLD, 11)
    b += card(540, 158, 190, 72, "Alertmanager", "→ Slack · PagerDuty", RED_BG, RED, 11)
    b += line(268, 145, 202, 145) + t(235, 137, "pull", 10.5, MUTED, 700)
    b += line(472, 125, 538, 106) + line(472, 165, 538, 194)
    b += t(380, 258, "pull model: a dead API shows up as a failed scrape ('up == 0') — alert on that too", 11.5, MUTED)
    return svg(W, H, b, "Prometheus scrapes the model API's metrics endpoint; Grafana draws dashboards and Alertmanager routes alerts")


def rollout_strategies():
    W, H = 760, 320
    b = heading(W, "Three ways to let a new model meet real traffic", "from zero risk to a real experiment")
    cols = [("Shadow", "100% of requests go to both;\nusers only see the old model.\nCompare offline.", "risk: none\nlearns: agreement, latency", NAVY_BG, NAVY),
            ("Canary", "5–10% of users get the new\nmodel; watch errors, latency,\nbusiness metrics; ramp up.", "risk: small, bounded\nlearns: real impact", GOLD_BG, GOLD),
            ("A/B test", "a fixed split (e.g. 50/50) by\nhashed user id for a set time;\na statistical test decides.", "risk: half the users\nlearns: causal effect", TEAL_BG, TEAL)]
    for i, (n, d, r, f, s) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 80, 220, 200, f, s, 10) + t(x + 110, 108, n, 15, NAVY, 800) + lines(x + 110, 140, d, 11, NAVY, 500, 16) + lines(x + 110, 228, r, 11, MUTED, 700, 16)
    b += t(380, 306, "route by hashlib(user_id), never random per request — each user keeps one model", 11.5, NAVY, 700)
    return svg(W, H, b, "Shadow deployment, canary release and A/B test compared by how traffic is split, risk and what you learn")


def feedback_loop():
    W, H = 760, 320
    b = heading(W, "Closing the loop — and the bias it can add", "the labels you get back depend on what the model decided")
    b += flow([("Predict", "score each\ntransaction"), ("Act", "block if\nscore > 0.9"), ("Outcome", "chargebacks,\nclicks, defaults"), ("Labels", "days to months\nlater"), ("Retrain", "on the new\nlabels")], 92, 30, 128, 20, 84, hi=(1,))
    b += path("M680,180 C680,250 94,250 94,180", TEAL, 1.6, True)
    b += box(150, 262, 460, 44, RED_BG, RED, 8) + t(380, 280, "blocked transactions never get a true label → the model stops seeing fraud", 11.5, NAVY, 700)
    b += t(380, 296, "fix: let a small random 'exploration' slice through, or label a sample by hand", 10.5, MUTED)
    return svg(W, H, b, "Feedback loop from prediction to action, outcome, labels and retraining, with the censoring bias when actions hide labels")


# ── Week 5 ──
def feature_store():
    W, H = 760, 320
    b = heading(W, "A feature store: define once, serve twice", "the offline store answers 'what was true then?'; the online store 'what is true now?'")
    b += card(30, 96, 170, 110, "Definitions", "entity: customer_id\nfeature views\n(Python, in Git)")
    b += card(270, 76, 210, 86, "Offline store", "full history (Parquet,\nBigQuery, Snowflake)", NAVY_BG, NAVY, 11)
    b += card(270, 180, 210, 86, "Online store", "latest value per key\n(Redis, DynamoDB, SQLite)", TEAL_BG, TEAL, 11)
    b += line(202, 140, 268, 120) + line(202, 160, 268, 222)
    b += line(375, 164, 375, 178) + t(430, 174, "materialize", 10, MUTED, 700)
    b += card(550, 76, 180, 86, "Training", "point-in-time join\n→ no leakage", GOLD_BG, GOLD, 11)
    b += card(550, 180, 180, 86, "Serving", "get_online_features\n→ milliseconds", GOLD_BG, GOLD, 11)
    b += line(482, 119, 548, 119) + line(482, 223, 548, 223)
    return svg(W, H, b, "Feature definitions feed an offline store for point-in-time training data and an online store for low-latency serving")


def point_in_time():
    W, H = 760, 280
    b = heading(W, "Point-in-time correct join", "each label row gets the feature value known at its own timestamp — never a later one")
    b += line(60, 160, 720, 160, MUTED, 1.4, False)
    for i, (d, v) in enumerate([("Jan 01", "3"), ("Jan 10", "7"), ("Jan 20", "12")]):
        x = 110 + i * 230
        b += f'<circle cx="{x}" cy="160" r="6" fill="{NAVY}"/>' + t(x, 206, d, 11.5, MUTED, 600) + t(x, 186, f"txns_30d = {v}", 12, NAVY, 700)
    b += path("M455,108 L455,152", GOLD, 2, True) + t(410, 96, "label on Jan 15 → uses 7 ✓", 12, NAVY, 800)
    b += path("M570,108 L570,152", RED, 2, True) + t(584, 122, "naive 'latest' join uses 12 ✗", 12, RED, 800, "start")
    b += t(380, 236, "the ✗ version leaks the future: offline AUC looks great, production AUC collapses", 11.5, MUTED)
    return svg(W, H, b, "Point-in-time join picks the latest feature value before each label's timestamp instead of the latest value overall")


def airflow_dag():
    W, H = 760, 280
    b = heading(W, "An Airflow DAG for training", "tasks and dependencies in Python; the scheduler runs them, retries them and records every run")
    b += flow([("wait_for_data", "S3 sensor\n(deferrable)"), ("validate", "Great\nExpectations"), ("train", "MLflow run\n→ run_id"), ("promote", "gate +\n@challenger")], 90, 40, 150, 34, 84, hi=(2,))
    b += t(380, 214, "return values pass between @task functions (XCom) — keep them small: ids and paths, not DataFrames", 11.5, NAVY, 700)
    b += t(380, 238, "schedule='0 2 * * *'  ·  catchup=False  ·  retries=2", 11.5, MUTED, 600)
    return svg(W, H, b, "Airflow DAG: wait for data, validate, train and promote tasks in sequence")


def gx_objects():
    W, H = 760, 300
    b = heading(W, "Great Expectations 1.x — the moving parts", "data on the left, rules on the right, a checkpoint runs them together")
    b += flow([("Data source", "pandas, SQL,\nSpark"), ("Batch definition", "which rows\n(whole df, a day)"), ("Validation\ndefinition", "batch + suite")], 86, 30, 150, 30, 90)
    b += box(560, 86, 170, 90, GOLD_BG, GOLD, 10) + t(645, 112, "Expectation suite", 12.5, NAVY, 800) + lines(645, 136, "ExpectColumn…\nrules, in Git", 11, MUTED, 400, 14)
    b += line(558, 131, 518, 131)
    b += box(250, 206, 260, 56, TEAL_BG, TEAL, 10) + t(380, 230, "Checkpoint.run()", 13, NAVY, 800) + t(380, 249, "→ success: True/False + Data Docs + actions", 10.5, MUTED)
    b += line(440, 178, 400, 204)
    return svg(W, H, b, "Great Expectations: a data source and batch definition plus an expectation suite form a validation definition that a checkpoint runs")


def kafka_topics():
    W, H = 760, 320
    b = heading(W, "Kafka in one picture", "producers append to partitions; each consumer in a group owns some partitions")
    b += card(30, 100, 140, 150, "Producers", "payments API\nmobile app\n(key = customer_id)")
    for i in range(3):
        y = 92 + i * 56
        b += box(250, y, 250, 44, NAVY_BG, NAVY, 6)
        for j in range(6):
            b += rect(262 + j * 38, y + 9, 30, 26, NAVY, GOLD_BG if j == 5 else "white", 1, rx=3) + t(277 + j * 38, y + 27, str(j), 10, NAVY, 700)
        b += t(375, y - 4 if i == 0 else y - 4, "", 10)
        b += t(510, y + 27, f"P{i}", 11, MUTED, 700, "start")
        b += line(172, 175, 248, y + 22)
    b += t(375, 84, "topic 'transactions' — 3 partitions, offsets 0…5", 11, MUTED, 700)
    b += card(570, 100, 160, 150, "Consumer group", "feature-builder\n2 consumers:\nC1 ← P0, P1\nC2 ← P2", TEAL_BG, TEAL)
    b += line(538, 175, 568, 175)
    b += t(380, 300, "same key → same partition → per-customer order is kept; commit the offset after processing", 11.5, NAVY, 700)
    return svg(W, H, b, "Kafka producers write keyed events to partitions of a topic; consumers in a group split the partitions")


def lambda_arch():
    W, H = 760, 300
    b = heading(W, "Lambda-style feature serving", "a slow, exact batch path plus a fast, recent streaming path, merged at request time")
    b += card(30, 96, 150, 120, "Events", "transactions,\nclicks, logins")
    b += box(250, 80, 230, 64, NAVY_BG, NAVY, 10) + t(365, 106, "Batch layer (nightly)", 12.5, NAVY, 800) + t(365, 126, "30-day aggregates → SQL table", 10.5, MUTED)
    b += box(250, 168, 230, 64, TEAL_BG, TEAL, 10) + t(365, 194, "Speed layer (streaming)", 12.5, NAVY, 800) + t(365, 214, "last-hour counts → Redis (TTL)", 10.5, MUTED)
    b += line(182, 140, 248, 112) + line(182, 172, 248, 200)
    b += card(550, 96, 180, 120, "Serving", "merge both;\nfall back to\nbatch if stream\nis down", GOLD_BG, GOLD, 11)
    b += line(482, 112, 548, 140) + line(482, 200, 548, 172)
    b += t(380, 268, "Kappa alternative: one streaming path, replay the log to recompute history", 11.5, MUTED)
    return svg(W, H, b, "Lambda architecture: a batch layer and a streaming speed layer feed a serving layer that merges them")


# ── Week 6 ──
def sagemaker_lifecycle():
    W, H = 760, 290
    b = heading(W, "SageMaker AI — train, approve, serve, watch", "each box is a managed service you pay for while it runs")
    b += flow([("Training job", "ModelTrainer\n(managed spot)"), ("Model\nRegistry", "package group\nPending → Approved"), ("Endpoint", "real-time,\nserverless, async"), ("Model Monitor", "data capture\n→ drift reports")],
              92, 40, 150, 34, 96, hi=(1,))
    b += t(380, 236, "Pipelines chain the steps; an approval event (EventBridge) can trigger the deploy", 12, NAVY, 700)
    return svg(W, H, b, "SageMaker AI lifecycle: training job, model registry approval, endpoint deployment and model monitoring")


def cloud_map():
    W, H = 760, 300
    b = heading(W, "Same jobs, three clouds", "pick the platform your data already lives on")
    rows_ = [("Train", "Training jobs", "Custom training", "Command jobs"), ("Register", "Model Registry", "Model Registry", "Model registry"),
             ("Serve", "Endpoints", "Endpoints", "Online endpoints"), ("Features", "Feature Store", "Feature Store (BQ)", "Managed feature store"),
             ("Foundation models", "Bedrock", "Model Garden", "Foundry models")]
    for j, hd in enumerate(["", "AWS SageMaker AI", "Google Vertex AI", "Azure ML"]):
        b += t(120 + j * 170, 86, hd, 12.5, NAVY, 800)
    for i, r in enumerate(rows_):
        y = 98 + i * 38
        for j, c in enumerate(r):
            x = 40 + j * 170
            b += box(x, y, 160, 32, GOLD_BG if j == 0 else NAVY_BG, GOLD if j == 0 else NAVY, 6) + t(x + 80, y + 21, c, 11, NAVY, 700 if j == 0 else 500)
    return svg(W, H, b, "AWS SageMaker AI, Google Vertex AI and Azure ML services for training, registry, serving, feature store and foundation models")


def kserve_diagram():
    W, H = 760, 300
    b = heading(W, "KServe InferenceService", "one YAML object → a scalable, versioned HTTP model server on Kubernetes")
    b += card(30, 96, 170, 120, "Request", "POST /v2/models/\nfraud/infer\n(Open Inference\nProtocol)", NAVY_BG, NAVY, 10.5)
    b += card(260, 96, 180, 120, "Transformer", "optional: fetch\nfeatures, encode", TEAL_BG, TEAL, 11)
    b += box(500, 80, 230, 70, GOLD_BG, GOLD, 10) + t(615, 106, "Predictor · v2 (90%)", 12.5, NAVY, 800) + t(615, 126, "modelFormat: sklearn", 10.5, MUTED)
    b += box(500, 162, 230, 70, NAVY_BG, NAVY, 10) + t(615, 188, "Predictor · v3 canary (10%)", 12.5, NAVY, 800) + t(615, 208, "canaryTrafficPercent: 10", 10.5, MUTED)
    b += line(202, 156, 258, 156) + line(442, 140, 498, 116) + line(442, 172, 498, 196)
    b += t(380, 270, "autoscaling on concurrency (Knative, can scale to zero) or HPA in standard mode", 11.5, MUTED)
    return svg(W, H, b, "KServe InferenceService routes requests through an optional transformer to a stable predictor and a canary predictor")


def terraform_flow():
    W, H = 760, 290
    b = heading(W, "Infrastructure as code with Terraform", "a pull request shows the plan; merging applies exactly that plan")
    b += flow([("Edit .tf", "endpoint, bucket,\nscaling"), ("PR: plan", "terraform plan\n-out=tfplan"), ("Review", "humans read\nthe diff"), ("Merge: apply", "terraform apply\ntfplan"), ("State", "remote + locked\n(S3, HCP)")],
              92, 30, 124, 20, 86, hi=(2,))
    b += t(380, 232, "never apply from a laptop to production; the same code with different variables builds dev, staging and prod", 11.5, MUTED)
    return svg(W, H, b, "Terraform workflow: edit configuration, plan in a pull request, review, apply on merge, with remote locked state")


# ── Week 7 ──
def continuous_batching():
    W, H = 760, 320
    b = heading(W, "Static vs continuous batching", "decode steps → ; each row is one request in the GPU batch")
    lens_ = [9, 3, 6, 4]
    for k, (title, cont) in enumerate([("Static: wait for the longest", False), ("Continuous (vLLM): refill free slots", True)]):
        x0, y0 = 40 + k * 360, 90
        b += t(x0 + 160, y0 - 6, title, 12.5, NAVY, 800)
        queue = [5, 4, 3]
        for r, L in enumerate(lens_):
            y = y0 + 6 + r * 34
            for s in range(10):
                busy = s < L
                fill = NAVY if busy else "white"
                if cont and not busy and queue:
                    pass
                b += rect(x0 + s * 30, y, 26, 26, NAVY, fill, 1, rx=3)
            if cont and L < 10:
                nxt = queue[r % 3]
                for s in range(L, min(10, L + nxt)):
                    b += rect(x0 + s * 30, y, 26, 26, GOLD, GOLD, 1, rx=3)
        b += t(x0 + 150, y0 + 160, "idle slots wasted" if not cont else "gold = a new request started mid-batch", 11, MUTED if not cont else GOLD, 700)
    b += t(380, 290, "plus PagedAttention: KV-cache in fixed-size pages, so memory isn't reserved for tokens never generated", 11.5, NAVY, 700)
    return svg(W, H, b, "Static batching leaves slots idle until the longest request finishes; continuous batching starts new requests in freed slots")


def speculative():
    W, H = 760, 280
    b = heading(W, "Speculative decoding", "a small draft model guesses k tokens; the big model checks them all in one pass")
    b += flow([("Draft (8B)", "proposes\n'the cat sat on'"), ("Target (70B)", "one forward pass\nscores all 4"), ("Accept", "keeps the longest\nmatching prefix")], 92, 60, 190, 50, 86, hi=(2,))
    b += t(380, 214, "output is identical to the target model alone — only faster when the draft is usually right", 12, NAVY, 700)
    b += t(380, 238, "measure the acceptance rate on your own traffic before turning it on", 11.5, MUTED)
    return svg(W, H, b, "Speculative decoding: a draft model proposes tokens, the target model verifies them in one pass, and accepted tokens are kept")


def caching_layers():
    W, H = 760, 300
    b = heading(W, "Three caches in front of an LLM", "cheapest check first")
    b += flow([("Exact cache", "same text →\nsame answer"), ("Semantic cache", "similar question\n(cosine ≥ τ)"), ("Prompt cache", "provider reuses the\nshared prefix's KV"), ("LLM", "full price,\nfull latency")],
              92, 30, 160, 26, 90, hi=(2,))
    b += t(380, 226, "exact + semantic: skip the call entirely   ·   prompt cache: the call still runs, the shared prefix is ~10× cheaper", 11, NAVY, 700)
    b += t(380, 250, "semantic caches can return a WRONG answer — tune τ on labelled pairs of your own queries", 11, RED, 700)
    return svg(W, H, b, "Exact cache, semantic cache and provider prompt cache placed in front of an LLM call")


def llm_trace():
    W, H = 760, 300
    b = heading(W, "One request, one trace", "spans show where the time and money went")
    spans = [("request /query", 0, 640, NAVY_BG, NAVY), ("embed query", 0, 30, TEAL_BG, TEAL), ("vector search", 30, 50, TEAL_BG, TEAL),
             ("rerank", 80, 60, TEAL_BG, TEAL), ("LLM call · 1,850 in / 210 out tokens", 140, 470, GOLD_BG, GOLD), ("log + metrics", 610, 30, NAVY_BG, NAVY)]
    for i, (n, s, w, f, st) in enumerate(spans):
        y = 84 + i * 32
        b += box(60 + s, y, w, 26, f, st, 5) + (t(66 + s, y + 18, n, 11, NAVY, 700, "start") if w >= 150 else t(68 + s + w, y + 18, n, 11, NAVY, 700, "start") if s < 500 else t(54 + s, y + 18, n, 11, NAVY, 700, "end"))
    b += t(380, 292, "attach: model, prompt version, tokens, cost, latency, TTFT, user feedback, judge score", 11.5, MUTED)
    return svg(W, H, b, "A trace of one RAG request with spans for embedding, search, reranking, the LLM call and logging")


def rag_service():
    W, H = 760, 300
    b = heading(W, "A RAG microservice", "retrieve cheaply, rerank carefully, generate once, log everything")
    b += flow([("POST /query", "question"), ("Embed", "MiniLM\n(local)"), ("Retrieve", "Chroma\ntop-k = 5"), ("Rerank", "cross-encoder\n→ top 3"), ("Generate", "Claude with\ncontext only"), ("Respond", "answer +\nsources")],
              92, 22, 108, 13, 86, hi=(4,))
    b += t(380, 226, "log the retrieved chunk ids with every answer — most bad answers are retrieval misses", 11.5, NAVY, 700)
    return svg(W, H, b, "RAG service: query, embed, retrieve, rerank, generate and respond with sources")


# ── Week 8 ──
def design_patterns():
    W, H = 760, 300
    b = heading(W, "Three deployment patterns", "each limits how much a new model can hurt users")
    cols = [("Shadow", "old model answers;\nnew model runs on a copy\nof the request; compare logs"),
            ("Strangler fig", "move traffic from the legacy\nsystem in steps (5% → 25%\n→ 100%), stable by user"),
            ("Sidecar", "logging, metrics, auth in a\nsecond container next to\nthe model server")]
    for i, (n, d) in enumerate(cols):
        x = 30 + i * 240
        b += card(x, 84, 220, 150, n, d, [NAVY_BG, GOLD_BG, TEAL_BG][i], [NAVY, GOLD, TEAL][i], 11, 15, 16)
    b += t(380, 268, "design every dependency to fail soft: no feature store → default features, not a 500", 11.5, MUTED)
    return svg(W, H, b, "Shadow deployment, strangler fig migration and sidecar containers")


def alias_rollback():
    W, H = 760, 290
    b = heading(W, "Promote and roll back by moving aliases", "versions are immutable; aliases are pointers")
    for i in range(4):
        x = 90 + i * 160
        b += box(x, 150, 110, 50, NAVY_BG, NAVY, 8) + t(x + 55, 181, f"v{i + 1}", 15, NAVY, 800)
    b += pill(560, 86, 130, 32, "@champion", GOLD_BG, GOLD, 12) + line(625, 120, 625, 148, GOLD, 1.8)
    b += pill(400, 86, 130, 32, "@previous", TEAL_BG, TEAL, 12) + line(465, 120, 465, 148, TEAL, 1.8)
    b += t(380, 236, "after promoting v4: @champion → v4, @previous → v3   ·   rollback: swap them (seconds, no redeploy)", 11.5, NAVY, 700)
    b += t(380, 260, "serving code always loads models:/fraud-detection@champion", 11.5, MUTED)
    return svg(W, H, b, "Model versions v1 to v4 with champion and previous aliases that are moved to promote or roll back")


def model_card():
    W, H = 760, 300
    b = heading(W, "What goes in a model card", "Mitchell et al., 2019 — write it before you ship")
    secs = [("Intended use", "who, for what,\nout-of-scope uses"), ("Data", "source, dates,\nknown gaps"), ("Performance", "metrics overall\nand per slice"),
            ("Fairness", "group metrics,\ndisparate impact"), ("Risks", "failure modes,\nmitigations"), ("Operations", "latency, monitoring,\nretraining, owner")]
    for i, (n, d) in enumerate(secs):
        x, y = 30 + (i % 3) * 240, 80 + (i // 3) * 100
        b += card(x, y, 220, 88, n, d, GOLD_BG if n == "Fairness" else NAVY_BG, GOLD if n == "Fairness" else NAVY, 11)
    b += t(380, 292, "EU AI Act: high-risk systems need technical documentation (Annex III systems from 2 Dec 2027)", 11, MUTED)
    return svg(W, H, b, "Model card sections: intended use, data, performance, fairness, risks and operations")


def ml_attacks():
    W, H = 760, 310
    b = heading(W, "Where ML systems get attacked", "the attack depends on which stage the attacker can touch")
    st = [("Training data", "poisoning, backdoors", "provenance, data checks,\nlabel audits", RED_BG, RED),
          ("Model file", "malicious pickle,\nstolen weights", "safetensors/ONNX/skops,\nsigned artefacts", GOLD_BG, GOLD),
          ("Inference API", "adversarial inputs,\nmodel extraction", "validation, rate limits,\nabstention", NAVY_BG, NAVY),
          ("Outputs & logs", "membership inference,\nPII leakage, injection", "scrub PII, access control,\nleast privilege", TEAL_BG, TEAL)]
    for i, (n, a, d, f, s) in enumerate(st):
        x = 30 + i * 180
        b += box(x, 82, 164, 190, f, s, 10) + t(x + 82, 108, n, 13, NAVY, 800) + lines(x + 82, 140, a, 11, RED, 700, 15) + t(x + 82, 192, "defend:", 10.5, MUTED, 700) + lines(x + 82, 214, d, 10.5, NAVY, 500, 15)
    return svg(W, H, b, "Attacks and defences at the training data, model file, inference API and output stages")


def capstone_arch():
    W, H = 760, 360
    b = heading(W, "Capstone architecture", "every arrow is automated; every box is something you built in this course")
    top = [("Raw data", "S3 / GCS"), ("DVC", "versioned"), ("Great Exp.", "quality gate"), ("Features", "Feast")]
    for i, (n, d) in enumerate(top):
        x = 30 + i * 185
        b += box(x, 76, 160, 52, NAVY_BG, NAVY, 8) + t(x + 80, 98, n, 12.5, NAVY, 800) + t(x + 80, 116, d, 10.5, MUTED)
        if i < 3:
            b += line(x + 162, 102, x + 183, 102)
    mid = [("Prefect flow", "train · gate"), ("MLflow", "runs + registry"), ("CI/CD", "test · build"), ("Docker", "image :sha")]
    for i, (n, d) in enumerate(mid):
        x = 30 + i * 185
        b += box(x, 166, 160, 52, GOLD_BG if i == 0 else NAVY_BG, GOLD if i == 0 else NAVY, 8) + t(x + 80, 188, n, 12.5, NAVY, 800) + t(x + 80, 206, d, 10.5, MUTED)
        if i < 3:
            b += line(x + 162, 192, x + 183, 192)
    b += line(670, 130, 670, 164)
    bot = [("FastAPI / KServe", "@champion"), ("Prometheus", "metrics"), ("Drift monitor", "PSI · KS"), ("Retrain trigger", "→ Prefect")]
    for i, (n, d) in enumerate(bot):
        x = 30 + (3 - i) * 185
        b += box(x, 256, 160, 52, TEAL_BG, TEAL, 8) + t(x + 80, 278, n, 12.5, NAVY, 800) + t(x + 80, 296, d, 10.5, MUTED)
        if i < 3:
            b += line(x - 2, 282, x - 23, 282)
    b += line(670, 220, 670, 254)
    b += path("M30,282 C4,282 4,192 28,192", TEAL, 1.6, True)
    b += t(380, 340, "data → validated features → tracked, gated model → image → served → monitored → retrained", 11.5, MUTED)
    return svg(W, H, b, "Capstone architecture: data, DVC, Great Expectations and features feed a Prefect training flow, MLflow registry, CI/CD and Docker, served by FastAPI or KServe, monitored by Prometheus and a drift monitor that triggers retraining")


DIAGRAMS = {
    "ml-lifecycle": ml_lifecycle, "hidden-debt": hidden_debt, "mlflow-tracking": mlflow_tracking, "dvc-flow": dvc_flow,
    "repro-checklist": repro_checklist, "maturity-levels": maturity_levels, "docker-multistage": docker_multistage,
    "fastapi-request": fastapi_request, "batch-vs-online": batch_vs_online, "api-contract": api_contract, "cicd-pipeline": cicd_pipeline,
    "test-pyramid": test_pyramid, "validation-gates": validation_gates, "precommit-flow": precommit_flow,
    "continuous-training": continuous_training, "drift-types": drift_types, "prom-grafana": prom_grafana,
    "rollout-strategies": rollout_strategies, "feedback-loop": feedback_loop, "feature-store": feature_store,
    "point-in-time": point_in_time, "airflow-dag": airflow_dag, "gx-objects": gx_objects, "kafka-topics": kafka_topics,
    "lambda-arch": lambda_arch, "sagemaker-lifecycle": sagemaker_lifecycle, "cloud-map": cloud_map, "kserve": kserve_diagram,
    "terraform-flow": terraform_flow, "continuous-batching": continuous_batching, "speculative": speculative,
    "caching-layers": caching_layers, "llm-trace": llm_trace, "rag-service": rag_service, "design-patterns": design_patterns,
    "alias-rollback": alias_rollback, "model-card": model_card, "ml-attacks": ml_attacks, "capstone-arch": capstone_arch,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(DIAGRAMS)} diagrams -> {OUT}")
