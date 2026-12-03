"""MLOps — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/mlops_course.py            content + notebooks + SQL
    python tools/course_enhancements/mlops_course.py --sql-only

Idempotent. Writes:
  content/lessons/mlops-content.js     new exercises, diagrams, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/mlops/week-N.ipynb  one practice notebook per week
  admin/seed-mlops-course.html         a note that the quizzes now come from SQL
  docs/private/sql/mlops-course.sql    80 quiz questions with explanations (owner pastes into Supabase)
Order: code fixes → tools/diagrams/mlops_course.py → this script →
       tools/lesson_runner.py mlops-content.js --fix --add-out --charts-dir assets/lessons/mlops/charts
       --prelude tools/curation/preludes/mlops_prelude.py   (E:\\dsa-scratch\\mlops313 python, 3.13)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import LessonFile  # noqa: E402
import genai_course as G  # noqa: E402  (shares the seed, notebook and SQL helpers)

FILE = "mlops-content.js"
COURSE = "MLOps"
PREFIX = "mlops"
D = "assets/lessons/mlops/diagrams/"
LESSON_TITLES: dict[str, str] = {}          # the seed titles already match the lessons

HINT = "Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's."
X = lambda title, body, solution, hint=HINT: {"type": "exercise", "title": title, "body": body, "hint": hint, "solution": solution.strip("\n")}

EXERCISES = {
    # ── Week 1 ──
    "mlops-w1-l1": X("Watch a Model Decay", "Train a classifier on month 0 of a synthetic stream in which the relationship between features and label rotates a little every month. Score it on months 0–6 and print the AUC per month. At which month does it fall below 0.80?", r'''
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(0)

def month_data(m, n=4_000):
    X = rng.normal(size=(n, 2))
    angle = 0.25 * m                                    # the true decision boundary rotates over time
    w = np.array([np.cos(angle), np.sin(angle)])
    y = (X @ w + rng.normal(scale=0.4, size=n) > 0).astype(int)
    return X, y

model = LogisticRegression().fit(*month_data(0))
for m in range(7):
    X, y = month_data(m)
    auc = roc_auc_score(y, model.predict_proba(X)[:, 1])
    print(f"month {m}: AUC {auc:.3f}" + ("   ← retrain!" if auc < 0.80 else ""))
'''),
    "mlops-w1-l2": X("Track a Hyperparameter Sweep", "Log a sweep of <code>LogisticRegression(C=...)</code> for C in 0.01, 0.1, 1 and 10 to MLflow — one run per value, all as children of one parent run. Then use <code>mlflow.search_runs</code> to print the runs sorted by F1.", r'''
import mlflow
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("c-sweep")
X, y = make_classification(n_samples=3_000, n_features=20, n_informative=5, weights=[0.85], random_state=1)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=1)

with mlflow.start_run(run_name="sweep") as parent:
    for C in (0.01, 0.1, 1, 10):
        with mlflow.start_run(run_name=f"C={C}", nested=True):
            model = LogisticRegression(C=C, max_iter=2_000).fit(X_tr, y_tr)
            mlflow.log_param("C", C)
            mlflow.log_metric("f1", f1_score(y_te, model.predict(X_te)))

runs = mlflow.search_runs(experiment_names=["c-sweep"],
                          filter_string=f"tags.mlflow.parentRunId = '{parent.info.run_id}'",
                          order_by=["metrics.f1 DESC"])
print(runs[["params.C", "metrics.f1"]].round(4).to_string(index=False))
'''),
    "mlops-w1-l3": X("A Two-Stage DVC Pipeline", "Create a repo with <code>params.yaml</code> (a <code>train: {n_estimators: 50}</code> section), a <code>prepare</code> stage and a <code>train</code> stage in <code>dvc.yaml</code>. Run <code>dvc repro</code> three times: once from scratch, once with nothing changed, and once after changing <code>n_estimators</code>. Which stages run each time?", r'''
import pathlib, subprocess, sys, textwrap

repo = pathlib.Path("dvc-pipeline"); repo.mkdir(exist_ok=True)
def run(*cmd):
    return subprocess.run(cmd, cwd=repo, check=True, capture_output=True, text=True).stdout
def dvc(*args):
    return run(sys.executable, "-m", "dvc", *args)

run("git", "init", "-q"); dvc("init", "-q")
(repo / "prepare.py").write_text("import pandas as pd, numpy as np\n"
    "rng = np.random.default_rng(0); X = rng.normal(size=(500, 4))\n"
    "pd.DataFrame(X).assign(y=(X[:, 0] > 0).astype(int)).to_csv('data.csv', index=False)\n")
(repo / "train.py").write_text("import json, yaml, pandas as pd\n"
    "from sklearn.ensemble import RandomForestClassifier\n"
    "p = yaml.safe_load(open('params.yaml'))['train']\n"
    "df = pd.read_csv('data.csv'); m = RandomForestClassifier(**p, random_state=0).fit(df.drop(columns='y'), df.y)\n"
    "json.dump({'train_acc': m.score(df.drop(columns='y'), df.y)}, open('metrics.json', 'w'))\n")
(repo / "params.yaml").write_text("train:\n  n_estimators: 50\n")
(repo / "dvc.yaml").write_text(textwrap.dedent(f"""\
    stages:
      prepare:
        cmd: {sys.executable} prepare.py
        deps: [prepare.py]
        outs: [data.csv]
      train:
        cmd: {sys.executable} train.py
        deps: [train.py, data.csv]
        params: [train]
        metrics: [{{metrics.json: {{cache: false}}}}]
    """))

def stages_run(label):
    out = dvc("repro")
    ran = [s for s in ("prepare", "train") if f"Running stage '{s}'" in out]
    print(f"{label:<28} ran: {ran or 'nothing (all up to date)'}")

stages_run("1. first run")
stages_run("2. nothing changed")
(repo / "params.yaml").write_text("train:\n  n_estimators: 80\n")
stages_run("3. n_estimators 50 → 80")
'''),
    "mlops-w1-l4": X("Fingerprint a Training Run", "Write <code>fingerprint_run(data_path, seed)</code> that returns a dict with the Python version, the versions of numpy, pandas and scikit-learn, the current Git commit (or <code>None</code> outside a repo), the seed, and the SHA-256 of the training file. Save it as <code>run_fingerprint.json</code> and show that changing one byte of the data changes the hash.", r'''
import hashlib, json, platform, subprocess
from importlib.metadata import version
from pathlib import Path

def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()

def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None

def fingerprint_run(data_path, seed):
    return {"python": platform.python_version(),
            "packages": {p: version(p) for p in ("numpy", "pandas", "scikit-learn")},
            "git_commit": git_commit(), "seed": seed, "data_sha256": sha256(data_path)}

Path("train.csv").write_text("amount,label\n10,0\n250,1\n")
fp = fingerprint_run("train.csv", seed=42)
Path("run_fingerprint.json").write_text(json.dumps(fp, indent=2))
print(json.dumps(fp, indent=2))
Path("train.csv").write_text("amount,label\n10,0\n251,1\n")          # one digit changed
print("hash changed:", sha256("train.csv") != fp["data_sha256"])
'''),
    "mlops-w1-l5": X("Score Your MLOps Maturity", "Represent a team's practices as a dict of capability → level (0, 1 or 2). Write a function that reports the overall level (the <em>weakest</em> capability, not the average), lists the capabilities holding the team back, and suggests the next step for each.", r'''
NEXT_STEP = {
    "experiment tracking": "log every run to MLflow",
    "model registry": "register models and serve by alias",
    "deployment": "deploy from CI with an approval step",
    "monitoring": "dashboards + drift alerts",
    "retraining": "a scheduled training pipeline",
}

def assess(practices: dict[str, int]) -> str:
    overall = min(practices.values())
    gaps = [c for c, lvl in practices.items() if lvl == overall]
    lines = [f"overall level: L{overall} (a team is as mature as its weakest practice)"]
    lines += [f"  next: {c} → {NEXT_STEP[c]}" for c in gaps]
    return "\n".join(lines)

print(assess({"experiment tracking": 2, "model registry": 1, "deployment": 1,
              "monitoring": 0, "retraining": 0}))
'''),
    # ── Week 2 ──
    "mlops-w2-l1": X("Why Pickle Is Dangerous — and the Safer Option", "Create a class whose <code>__reduce__</code> makes <code>pickle.load</code> run a (harmless) function, and show it runs the moment the file is loaded. Then save a random-forest pipeline with <code>skops</code>, list the types skops wants you to review, and load it trusting only those.", r'''
import pickle
import numpy as np
import skops.io as sio
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

class Innocent:
    def __reduce__(self):                       # pickle stores "call print(...)" — and runs it on load
        return (print, ("!!! code ran while the file was being LOADED !!!",))

with open("model.pkl", "wb") as f:
    pickle.dump(Innocent(), f)
with open("model.pkl", "rb") as f:
    pickle.load(f)                              # an attacker would call os.system here

X = np.random.default_rng(0).normal(size=(200, 4)); y = (X[:, 0] > 0).astype(int)
pipe = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=20, random_state=0)).fit(X, y)
sio.dump(pipe, "model.skops")
unknown = sio.get_untrusted_types(file="model.skops")
print("types needing review:", unknown)
try:
    sio.load("model.skops")                                   # refuses: nothing trusted yet
except Exception as e:
    print("load without review →", type(e).__name__)
loaded = sio.load("model.skops", trusted=unknown)             # only after YOU reviewed that list
print("same predictions:", (loaded.predict(X) == pipe.predict(X)).all())
'''),
    "mlops-w2-l2": X("Lint a Dockerfile", "Write <code>lint_dockerfile(text)</code> that flags: an unpinned or <code>:latest</code> base image, no <code>USER</code> instruction (runs as root), <code>pip install</code> without <code>--no-cache-dir</code>, and <code>COPY . .</code> before dependencies are installed (which breaks layer caching). Run it on a bad and a good Dockerfile.", r'''
import re

def lint_dockerfile(text: str) -> list[str]:
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    problems = []
    for l in lines:
        if l.upper().startswith("FROM") and (":" not in l.split()[1] or l.split()[1].endswith(":latest")):
            problems.append(f"unpinned base image: {l}")
        if "pip install" in l and "--no-cache-dir" not in l:
            problems.append(f"pip cache kept in the image: {l}")
    if not any(l.upper().startswith("USER") for l in lines):
        problems.append("no USER instruction — the container runs as root")
    copy_all = next((i for i, l in enumerate(lines) if re.match(r"COPY \.\s+\.", l, re.I)), None)
    install = next((i for i, l in enumerate(lines) if "pip install" in l), None)
    if copy_all is not None and install is not None and copy_all < install:
        problems.append("COPY . . before pip install — every code change reinstalls all dependencies")
    return problems

bad = """FROM python:latest
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["uvicorn", "api:app"]"""
good = """FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
USER 10001
CMD ["uvicorn", "api:app"]"""
for name, text in [("bad", bad), ("good", good)]:
    print(name, "→", lint_dockerfile(text) or "no problems")
'''),
    "mlops-w2-l3": X("A Batch Endpoint", "Add <code>POST /predict_batch</code> to a FastAPI app: it accepts <code>{\"rows\": [[10 floats], ...]}</code> with 1–100 rows, scores them in one vectorised call and returns one probability per row. More than 100 rows must get a 422. Test it with <code>TestClient</code>.", r'''
import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=1_000, n_features=10, random_state=0)
model = LogisticRegression(max_iter=1000).fit(X, y)

Row = list[float]
class BatchRequest(BaseModel):
    rows: list[Row] = Field(..., min_length=1, max_length=100)

app = FastAPI()

@app.post("/predict_batch")
def predict_batch(req: BatchRequest):
    if any(len(r) != 10 for r in req.rows):
        from fastapi import HTTPException
        raise HTTPException(422, "every row needs 10 features")
    probs = model.predict_proba(np.asarray(req.rows))[:, 1]          # one call for the whole batch
    return {"probabilities": [round(float(p), 4) for p in probs]}

client = TestClient(app)
print(client.post("/predict_batch", json={"rows": X[:3].tolist()}).json())
print(client.post("/predict_batch", json={"rows": X[:101].tolist()}).status_code)
'''),
    "mlops-w2-l4": X("An Idempotent, Atomic Batch Job", "Make the batch job safe to re-run: write each day's predictions to <code>predictions/date=YYYY-MM-DD/part.csv</code> through a temporary file that is renamed only when complete. Run the job twice for the same date and show the output has the same number of rows (no duplicates).", r'''
import os, tempfile
from pathlib import Path
import numpy as np
import pandas as pd

def score(df):                                    # stand-in for model.predict_proba
    return 1 / (1 + np.exp(-df.sum(axis=1) / 3))

def run_batch(run_date: str, inputs: pd.DataFrame) -> Path:
    out_dir = Path("predictions") / f"date={run_date}"
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / "part.csv"
    fd, tmp = tempfile.mkstemp(dir=out_dir, suffix=".tmp")
    os.close(fd)
    inputs.assign(probability=score(inputs).round(4)).to_csv(tmp, index=False)
    os.replace(tmp, final)                       # atomic: readers see the old file or the new one, never half
    return final

inputs = pd.DataFrame(np.random.default_rng(0).normal(size=(1_000, 5)))
for attempt in (1, 2):                           # e.g. the scheduler retries after a timeout
    path = run_batch("2026-12-03", inputs)
    print(f"run {attempt}: {path} has {len(pd.read_csv(path)):,} rows")
'''),
    "mlops-w2-l5": X("Idempotent Request IDs", "Callers retry when a network call times out. Make <code>/v1/predict</code> idempotent: if a request arrives with a <code>request_id</code> already seen, return the stored response and do not count a second prediction. Prove it by sending the same id three times.", r'''
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()
RESPONSES: dict[str, dict] = {}            # use Redis with a TTL in production
counter = {"predictions": 0}

class PredictIn(BaseModel):
    request_id: str
    features: list[float]

@app.post("/v1/predict")
def predict(body: PredictIn):
    if body.request_id in RESPONSES:
        return RESPONSES[body.request_id] | {"replayed": True}
    counter["predictions"] += 1
    response = {"request_id": body.request_id, "probability": round(sum(body.features) / 100, 3), "replayed": False}
    RESPONSES[body.request_id] = response
    return response

client = TestClient(app)
for _ in range(3):
    print(client.post("/v1/predict", json={"request_id": "abc-123", "features": [10, 20, 5]}).json())
print("predictions actually computed:", counter["predictions"])
'''),
    # ── Week 3 ──
    "mlops-w3-l1": X("Check a Workflow File", "Parse a GitHub Actions workflow with PyYAML and report: jobs without <code>runs-on</code>, <code>uses:</code> steps not pinned to a version or commit SHA, and deploy jobs that have no <code>environment</code> (so no approval can be required).", r'''
import re
import yaml

WORKFLOW = """
name: ML
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@main
      - run: pytest
  deploy:
    needs: test
    steps:
      - uses: some-org/deploy-action
"""

def check(text: str) -> list[str]:
    wf, issues = yaml.safe_load(text), []
    for name, job in wf["jobs"].items():
        if "runs-on" not in job:
            issues.append(f"{name}: no runs-on")
        if "deploy" in name and "environment" not in job:
            issues.append(f"{name}: no environment — production approval can't be enforced")
        for step in job.get("steps", []):
            uses = step.get("uses")
            if uses and not re.search(r"@(v\d+(\.\d+)*|[0-9a-f]{40})$", uses):
                issues.append(f"{name}: '{uses}' is not pinned to a version or SHA")
    return issues

print("\n".join(check(WORKFLOW)))
'''),
    "mlops-w3-l2": X("Test a Data-Cleaning Function", "Write <code>clean_transactions(df)</code> that drops duplicate <code>txn_id</code>s, removes non-positive amounts and upper-cases currency codes — and a pytest file with one test per rule plus a test that the input DataFrame is not modified. Run it with pytest.", r'''
import re, subprocess, sys, textwrap
from pathlib import Path

Path("cleaning.py").write_text(textwrap.dedent("""
    import pandas as pd
    def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
        out = df.drop_duplicates("txn_id").copy()
        out = out[out["amount"] > 0]
        out["currency"] = out["currency"].str.upper()
        return out.reset_index(drop=True)
"""))
Path("test_cleaning.py").write_text(textwrap.dedent("""
    import pandas as pd
    import pytest
    from cleaning import clean_transactions

    @pytest.fixture
    def raw():
        return pd.DataFrame({"txn_id": [1, 1, 2, 3], "amount": [10.0, 10.0, -5.0, 7.5], "currency": ["inr", "inr", "usd", "Usd"]})

    def test_duplicates_removed(raw):
        assert clean_transactions(raw)["txn_id"].is_unique

    def test_non_positive_amounts_removed(raw):
        assert (clean_transactions(raw)["amount"] > 0).all()

    def test_currency_upper_case(raw):
        assert clean_transactions(raw)["currency"].tolist() == ["INR", "USD"]

    def test_input_not_modified(raw):
        before = raw.copy()
        clean_transactions(raw)
        pd.testing.assert_frame_equal(raw, before)
"""))
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_cleaning.py"], capture_output=True, text=True)
print(re.sub(r" in [\d.]+s", "", r.stdout.strip()))
'''),
    "mlops-w3-l3": X("A Fairness Gate", "Add a gate that computes recall separately for each group and fails when the gap between the best and worst group exceeds 0.10. Run it on a model whose data under-represents one group.", r'''
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score

rng = np.random.default_rng(0)
n = 6_000
group = rng.choice(["A", "B"], n, p=[0.9, 0.1])                     # group B is rare
X = rng.normal(size=(n, 3))
signal = np.where(group == "A", X[:, 0], X[:, 1])                    # B's label depends on another feature
y = (signal + rng.normal(scale=0.5, size=n) > 1).astype(int)
model = LogisticRegression().fit(X[:4_000], y[:4_000])
pred, yt, gt = model.predict(X[4_000:]), y[4_000:], group[4_000:]

def fairness_gate(y_true, y_pred, groups, max_gap=0.10):
    recalls = {str(g): recall_score(y_true[groups == g], y_pred[groups == g]) for g in np.unique(groups)}
    gap = max(recalls.values()) - min(recalls.values())
    status = "PASS" if gap <= max_gap else "FAIL"
    return status, {g: round(r, 3) for g, r in recalls.items()}, round(gap, 3)

print(fairness_gate(yt, pred, gt))
'''),
    "mlops-w3-l4": X("Write Your Own Commit Hook", "Write <code>check_files(paths)</code> — the core of a pre-commit hook — that fails (returns exit code 1) if any file is larger than 500 KB or contains something that looks like an AWS access key (<code>AKIA</code> followed by 16 capitals or digits). Test it on three temporary files.", r'''
import re
from pathlib import Path

AWS_KEY = re.compile(rb"AKIA[0-9A-Z]{16}")
MAX_BYTES = 500 * 1024

def check_files(paths) -> int:
    problems = []
    for p in map(Path, paths):
        if p.stat().st_size > MAX_BYTES:
            problems.append(f"{p}: {p.stat().st_size / 1024:.0f} KB — put large files in DVC")
        if AWS_KEY.search(p.read_bytes()):
            problems.append(f"{p}: looks like an AWS access key — never commit secrets")
    print("\n".join(problems) or "all files OK")
    return 1 if problems else 0                       # a non-zero exit code blocks the commit

Path("ok.py").write_text("print('hello')\n")
Path("config.py").write_text('KEY = "AKIA' + "ABCDEFGHIJKLMNOP" + '"\n')
Path("data.csv").write_bytes(b"x,y\n" * 200_000)
print("exit code:", check_files(["ok.py", "config.py", "data.csv"]))
'''),
    "mlops-w3-l5": X("Skip Training on Stale Data", "Add a <code>check_freshness</code> task to a Prefect flow: if the newest row in the data is more than 2 days old, the flow should return <code>\"skipped: data is N days old\"</code> instead of training. Run the flow on fresh and on stale data.", r'''
from datetime import datetime, timedelta, timezone
import pandas as pd
from prefect import flow, task

@task
def load(newest: datetime) -> pd.DataFrame:
    return pd.DataFrame({"ts": pd.date_range(end=newest, periods=1_000, freq="h"), "x": range(1_000)})

@task
def check_freshness(df: pd.DataFrame, now: datetime, max_age=timedelta(days=2)) -> float:
    age = now - df["ts"].max().to_pydatetime()
    return age.total_seconds() / 86_400 if age > max_age else 0.0

@task
def train(df: pd.DataFrame) -> str:
    return f"trained on {len(df):,} rows"

@flow
def retrain(newest: datetime, now: datetime) -> str:
    df = load(newest)
    stale_days = check_freshness(df, now)
    return f"skipped: data is {stale_days:.1f} days old" if stale_days else train(df)

now = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
print(retrain(newest=now - timedelta(hours=3), now=now))
print(retrain(newest=now - timedelta(days=5), now=now))
'''),
    # ── Week 4 ──
    "mlops-w4-l1": X("p-values vs Effect Size", "Shift a feature's mean by a tiny 0.02 standard deviations and test it with the KS test and PSI at sample sizes of 1,000, 10,000, 100,000 and 1,000,000. What happens to the p-value, and what happens to PSI? Which one should trigger a retrain?", r'''
import numpy as np
from scipy.stats import ks_2samp

def psi(ref, cur, bins=10):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1)); edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), 1e-6, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), 1e-6, None)
    return float(np.sum((c - r) * np.log(c / r)))

rng = np.random.default_rng(0)
for n in (1_000, 10_000, 100_000, 1_000_000):
    ref, cur = rng.normal(0, 1, n), rng.normal(0.02, 1, n)          # a practically meaningless shift
    print(f"n={n:>9,}  KS p-value={ks_2samp(ref, cur).pvalue:.2e}  PSI={psi(ref, cur):.4f}")
print("→ the p-value only says 'different'; PSI stays tiny, so no retrain is needed")
'''),
    "mlops-w4-l2": X("Watch the Uncertain Middle", "Healthy classifiers are confident. Add a check that alerts when the share of predictions with probability between 0.4 and 0.6 doubles compared with a baseline window. Simulate a model that becomes uncertain halfway through.", r'''
import numpy as np

def uncertain_share(probs):
    probs = np.asarray(probs)
    return float(np.mean((probs > 0.4) & (probs < 0.6)))

rng = np.random.default_rng(1)
baseline = np.concatenate([rng.beta(1, 12, 900), rng.beta(12, 1, 100)])     # confident: near 0 or 1
base_share = uncertain_share(baseline)
print(f"baseline uncertain share: {base_share:.1%}")

stream = np.concatenate([rng.beta(1, 12, 3_000), rng.beta(3, 3, 3_000)])    # second half: unsure
for start in range(0, len(stream), 1_000):
    share = uncertain_share(stream[start:start + 1_000])
    flag = "  ALERT" if share > 2 * max(base_share, 0.01) else ""
    print(f"window {start:>5}–{start + 999}: {share:.1%}{flag}")
'''),
    "mlops-w4-l3": X("p99 From Histogram Buckets", "Prometheus doesn't store every latency, only bucket counts. Generate 10,000 latencies, count them into the buckets <code>[0.01, 0.025, 0.05, 0.1, 0.2, 0.5, +Inf]</code>, then estimate p99 the way <code>histogram_quantile</code> does (linear interpolation inside the bucket). Compare with the exact p99.", r'''
import numpy as np

rng = np.random.default_rng(0)
lat = rng.lognormal(-3.4, 0.6, 10_000)
bounds = [0.01, 0.025, 0.05, 0.1, 0.2, 0.5, np.inf]
cumulative = [int((lat <= b).sum()) for b in bounds]          # Prometheus buckets are cumulative ("le")

def histogram_quantile(q, bounds, cumulative):
    rank = q * cumulative[-1]
    for i, c in enumerate(cumulative):
        if c >= rank:
            lo, lo_count = (0.0, 0) if i == 0 else (bounds[i - 1], cumulative[i - 1])
            hi = bounds[i] if np.isfinite(bounds[i]) else lo          # +Inf bucket: return its lower bound
            return lo + (hi - lo) * (rank - lo_count) / max(c - lo_count, 1)

est = histogram_quantile(0.99, bounds, cumulative)
print(f"estimated p99 {est * 1000:.1f} ms · exact p99 {np.percentile(lat, 99) * 1000:.1f} ms")
print("→ the estimate is only as good as your bucket boundaries: put buckets near your SLA")
'''),
    "mlops-w4-l4": X("Is the Canary Really Better?", "After a week, production converted 1,840 of 20,000 users and the canary 236 of 2,200. Run a two-proportion z-test. Is the difference significant at 5%? How many canary users would you need to detect a 0.5-point lift with 80% power?", r'''
import numpy as np
from scipy.stats import norm

def two_proportion_z(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    z = (p2 - p1) / np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return p1, p2, z, 2 * (1 - norm.cdf(abs(z)))

p1, p2, z, pval = two_proportion_z(1_840, 20_000, 236, 2_200)
print(f"production {p1:.2%} · canary {p2:.2%} · z={z:.2f} · p={pval:.3f} → "
      f"{'significant' if pval < 0.05 else 'not significant yet'}")

def n_per_arm(p, lift, alpha=0.05, power=0.80):
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    p2 = p + lift
    return int(np.ceil((za + zb) ** 2 * (p * (1 - p) + p2 * (1 - p2)) / lift ** 2))

print(f"users per arm to detect +0.5 points: {n_per_arm(0.092, 0.005):,}")
'''),
    "mlops-w4-l5": X("Simulate the Censoring Trap", "A fraud model blocks the 5% highest-scored transactions. Blocked transactions never produce a chargeback, so a naive pipeline labels them 'not fraud'. Retrain on those labels for five rounds and track recall against the truth. Then fix it: let a random 10% of would-be-blocked transactions through so they get real labels, and train only on rows whose outcome you actually observed.", r"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score

def data(rng, n=20_000):
    X = rng.normal(size=(n, 4))
    y = (X[:, 0] + X[:, 1] + rng.normal(scale=0.6, size=n) > 2.4).astype(int)
    return X, y

def simulate(fixed: bool, rounds=5, seed=0):
    rng = np.random.default_rng(seed)
    model = LogisticRegression().fit(*data(rng))
    recalls = []
    for _ in range(rounds):
        X, y = data(rng)
        scores = model.predict_proba(X)[:, 1]
        recalls.append(round(recall_score(y, scores >= 0.5), 3))
        blocked = scores >= np.quantile(scores, 0.95)
        if not fixed:                                                # no chargeback ever arrives → "not fraud"
            model = LogisticRegression().fit(X, np.where(blocked, 0, y))
        else:                                                        # explore 10%, drop the unobserved rest
            explored = blocked & (rng.random(len(y)) < 0.10)
            keep = ~blocked | explored
            model = LogisticRegression().fit(X[keep], y[keep])
    return recalls

print("blocked = 'not fraud':        ", simulate(fixed=False))
print("explore 10% + drop unobserved:", simulate(fixed=True))
""", "Train on the labels the system would really see: a blocked row gets 0 because no chargeback arrives. For the fix, keep unblocked rows plus the explored slice, and drop blocked rows whose outcome is unknown."),
    # ── Week 5 ──
    "mlops-w5-l2": X("A DAG Runner in 25 Lines", "Airflow's core idea fits in a few lines. Write <code>run_dag(tasks, deps, retries=2)</code> using <code>graphlib.TopologicalSorter</code>: run each task after its dependencies, pass return values along (like XCom) and retry failures. Make one task fail once to see the retry.", r'''
from graphlib import TopologicalSorter

calls = {"train": 0}
def extract(_):      return "s3://bucket/data/2026-12-03/"
def validate(r):     return r["extract"]
def train(r):
    calls["train"] += 1
    if calls["train"] == 1:
        raise ConnectionError("GPU node lost")          # fails once
    return f"run-42 trained on {r['validate']}"
def promote(r):      return f"{r['train']} → @challenger"

def run_dag(tasks, deps, retries=2):
    results = {}
    for name in TopologicalSorter(deps).static_order():
        for attempt in range(1, retries + 2):
            try:
                results[name] = tasks[name](results)
                print(f"{name:<9} ok (attempt {attempt}) → {results[name]}")
                break
            except Exception as e:
                print(f"{name:<9} failed (attempt {attempt}): {e}")
        else:
            raise RuntimeError(f"{name} failed after {retries + 1} attempts")
    return results

run_dag({"extract": extract, "validate": validate, "train": train, "promote": promote},
        {"validate": {"extract"}, "train": {"validate"}, "promote": {"train"}})
'''),
    "mlops-w5-l4": X("Tumbling vs Sliding Windows", "From a list of timestamped events for one customer, compute (a) counts per 10-minute <em>tumbling</em> window (fixed, non-overlapping) and (b) the <em>sliding</em> 10-minute count at each event. Why can a burst of 6 events show up as 3 + 3 in tumbling windows but 6 in a sliding one?", r'''
from collections import Counter, deque
from datetime import datetime, timedelta

t0 = datetime(2026, 12, 3, 10, 0)
minutes = [1, 4, 8, 17, 18, 19, 20, 21, 22, 41]          # a burst around 10:17–10:22
events = [t0 + timedelta(minutes=m) for m in minutes]

tumbling = Counter(e.replace(minute=e.minute // 10 * 10, second=0) for e in events)
print("tumbling:", {f"{k:%H:%M}": v for k, v in sorted(tumbling.items())})

window, q = timedelta(minutes=10), deque()
for e in events:
    q.append(e)
    while q[0] <= e - window:
        q.popleft()
    print(f"sliding at {e:%H:%M}: {len(q)} events in the last 10 minutes")
'''),
    "mlops-w5-l5": X("On-Demand Features With Safe Defaults", "Write <code>build_features(request, batch_row)</code> that combines request-time values with nightly batch features: compute <code>amount_vs_avg</code> = request amount ÷ 30-day average. When the batch row is missing (a new customer), use population defaults and add a flag the model can learn from.", r'''
POPULATION_DEFAULTS = {"avg_30d_amount": 40.0, "tenure_days": 0}

def build_features(request: dict, batch_row: dict | None) -> dict:
    batch = batch_row or POPULATION_DEFAULTS
    avg = batch["avg_30d_amount"] or POPULATION_DEFAULTS["avg_30d_amount"]
    return {
        "amount": request["amount"],
        "hour": request["hour"],                              # known only at request time
        "amount_vs_avg": round(request["amount"] / avg, 2),
        "tenure_days": batch["tenure_days"],
        "is_new_customer": batch_row is None,                 # let the model know it's guessing
    }

print(build_features({"amount": 480.0, "hour": 3}, {"avg_30d_amount": 52.0, "tenure_days": 900}))
print(build_features({"amount": 480.0, "hour": 3}, None))
'''),
    # ── Week 6 ──
    "mlops-w6-l1": X("Drift From Endpoint Data Capture", "SageMaker data capture writes one JSON line per request. Generate a day of capture records (with the <code>amount</code> feature drifting upwards in the afternoon), parse them, and compute PSI per hour against the training baseline. Which hours would you alert on?", r'''
import json
import numpy as np

rng = np.random.default_rng(0)
lines = []
for hour in range(24):
    for _ in range(300):
        amount = rng.lognormal(3.5 + (0.5 if hour >= 14 else 0), 0.6)
        lines.append(json.dumps({"captureData": {"endpointInput": {"data": f"{amount:.2f},1,0", "encoding": "CSV"}},
                                 "eventMetadata": {"inferenceTime": f"2026-12-03T{hour:02d}:{rng.integers(60):02d}:00Z"}}))

def psi(ref, cur, bins=10):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1)); edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), 1e-6, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), 1e-6, None)
    return float(np.sum((c - r) * np.log(c / r)))

baseline = rng.lognormal(3.5, 0.6, 20_000)
by_hour: dict[int, list[float]] = {}
for line in lines:
    rec = json.loads(line)
    hour = int(rec["eventMetadata"]["inferenceTime"][11:13])
    by_hour.setdefault(hour, []).append(float(rec["captureData"]["endpointInput"]["data"].split(",")[0]))
alerts = [h for h, v in by_hour.items() if psi(baseline, np.array(v)) > 0.2]
print("hours with PSI > 0.2:", alerts)
'''),
    "mlops-w6-l2": X("Make Your API Vertex-Compatible", "Vertex AI sends custom containers <code>{\"instances\": [...]}</code> and expects <code>{\"predictions\": [...]}</code> back. Adapt a FastAPI model server to that contract, keep a <code>/health</code> route, and test both with <code>TestClient</code>.", r'''
import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=500, n_features=10, random_state=0)
model = LogisticRegression(max_iter=1000).fit(X, y)
app = FastAPI()

class VertexRequest(BaseModel):
    instances: list[list[float]]
    parameters: dict | None = None            # Vertex passes optional parameters too

@app.post("/predict")
def predict(req: VertexRequest):
    probs = model.predict_proba(np.asarray(req.instances))[:, 1]
    return {"predictions": [round(float(p), 4) for p in probs]}

@app.get("/health")
def health():
    return {"status": "ok"}

client = TestClient(app)
print(client.get("/health").json())
print(client.post("/predict", json={"instances": X[:3].tolist()}).json())
'''),
    "mlops-w6-l3": X("An Open Inference Protocol Client and Mock Server", "Write <code>to_v2_request(array, name)</code> that turns a NumPy array into an Open Inference Protocol request (shape, datatype, flattened data), and a tiny FastAPI mock of <code>/v2/models/{name}/infer</code> that runs a scikit-learn model. Check the round trip with <code>TestClient</code>.", r'''
import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=500, n_features=10, random_state=0)
model = LogisticRegression(max_iter=1000).fit(X, y)

def to_v2_request(arr: np.ndarray, name: str = "input-0") -> dict:
    arr = np.asarray(arr, dtype=np.float32)
    return {"inputs": [{"name": name, "shape": list(arr.shape), "datatype": "FP32", "data": arr.ravel().tolist()}]}

app = FastAPI()

@app.post("/v2/models/{model_name}/infer")
def infer(model_name: str, body: dict):
    inp = body["inputs"][0]
    batch = np.asarray(inp["data"], dtype=np.float32).reshape(inp["shape"])
    preds = model.predict(batch)
    return {"model_name": model_name, "outputs": [{"name": "output-0", "shape": [len(preds)], "datatype": "INT64", "data": preds.tolist()}]}

r = TestClient(app).post("/v2/models/fraud/infer", json=to_v2_request(X[:4]))
print(r.json()["outputs"][0], "· matches local predict:", r.json()["outputs"][0]["data"] == model.predict(X[:4]).tolist())
'''),
    "mlops-w6-l4": X("Right-Size an Endpoint", "You measured these throughputs per instance: <code>c5.large</code> 180 req/s ($0.119/h), <code>c5.xlarge</code> 390 req/s ($0.238/h), <code>c5.2xlarge</code> 760 req/s ($0.476/h). Peak traffic is 1,500 req/s and you need one spare instance (N+1). Find the cheapest configuration and its monthly cost.", r'''
import math

TYPES = {"ml.c5.large": (180, 0.119), "ml.c5.xlarge": (390, 0.238), "ml.c5.2xlarge": (760, 0.476)}   # req/s, $/h
PEAK, HOURS = 1_500, 730

options = []
for name, (rps, price) in TYPES.items():
    n = math.ceil(PEAK / (rps * 0.8)) + 1            # run at ≤80% of measured capacity, plus one spare
    options.append((n * price * HOURS, name, n))
for cost, name, n in sorted(options):
    print(f"{n:>2} × {name:<14} ${cost:>8,.0f}/month")
'''),
    # ── Week 7 ──
    "mlops-w7-l1": X("How Many Users Fit on One GPU?", "Write <code>max_concurrent(gpu_gb, params_b, kv_kib_per_token, context, utilisation=0.9)</code> that returns how many sequences of a given context length fit after the BF16 weights. Tabulate Llama 3.1 8B (128 KiB/token) at 4K and 32K context on 24, 48 and 80 GB GPUs.", r'''
def max_concurrent(gpu_gb, params_b, kv_kib_per_token, context, utilisation=0.9):
    usable = gpu_gb * 1e9 * utilisation
    weights = params_b * 1e9 * 2                          # BF16 = 2 bytes per parameter
    kv_per_seq = kv_kib_per_token * 1024 * context
    return max(int((usable - weights) // kv_per_seq), 0)

print(f"{'GPU':>6} {'4K ctx':>8} {'32K ctx':>8}")
for gpu in (24, 48, 80):
    print(f"{gpu:>4}GB {max_concurrent(gpu, 8.03, 128, 4_096):>8} {max_concurrent(gpu, 8.03, 128, 32_768):>8}")
'''),
    "mlops-w7-l2": X("Group-Wise 4-Bit Quantisation in NumPy", "Quantise a 1,024 × 1,024 weight matrix (with a few large outlier weights) to 4-bit integers using absmax scaling per group of 32, per group of 128 and per whole row. Compare the mean relative error. Why do smaller groups help?", r'''
import numpy as np

rng = np.random.default_rng(0)
W = rng.normal(0, 0.02, (1024, 1024)).astype(np.float32)
W[rng.random(W.shape) < 0.001] *= 25                         # rare outliers, like real LLM weights

def quantise(w, group):
    g = w.reshape(-1, group)
    scale = np.abs(g).max(axis=1, keepdims=True) / 7         # signed 4-bit: -8..7
    q = np.clip(np.round(g / scale), -8, 7)
    return (q * scale).reshape(w.shape)

for group in (32, 128, 1024):
    err = np.abs(quantise(W, group) - W).mean() / np.abs(W).mean()
    extra_bits = 16 / group                                   # one FP16 scale per group
    print(f"group {group:>4}: mean relative error {err:.1%} · storage ≈ {4 + extra_bits:.2f} bits/weight")
'''),
    "mlops-w7-l3": X("An Exact-Match Cache That Survives Typos in Spacing", "Build an exact-match cache in (fake) Redis whose key is a SHA-256 of the <em>normalised</em> question (lower-case, collapsed whitespace, trailing punctuation removed) and the model name, with a one-hour TTL. Report the hit rate on a list of incoming questions.", r'''
import hashlib, re
import fakeredis

r = fakeredis.FakeRedis()

def key(question: str, model: str) -> str:
    norm = re.sub(r"\s+", " ", question.strip().lower()).rstrip("?!. ")
    return "exact:" + hashlib.sha256(f"{model}|{norm}".encode()).hexdigest()

def ask(question: str, model="claude-haiku-5-5") -> tuple[str, bool]:
    k = key(question, model)
    if (hit := r.get(k)) is not None:
        return hit.decode(), True
    answer = f"(LLM answer to: {question.strip()})"           # the expensive call
    r.setex(k, 3600, answer)
    return answer, False

incoming = ["What is MLOps?", "what is mlops", "  What   is MLOps ?", "What is DVC?", "What is MLOps?", "what is dvc"]
hits = [ask(q)[1] for q in incoming]
print(hits, f"hit rate {sum(hits) / len(hits):.0%}")
'''),
    "mlops-w7-l4": X("A Per-User Budget Guard", "LLM bills can explode when one user (or a bug) loops. Write a <code>BudgetGuard</code> that records each request's cost per user per day and refuses requests once a user has spent $1.00 that day, reporting the remaining budget otherwise.", r'''
from collections import defaultdict
from datetime import date

PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}   # $/M input, output

class BudgetGuard:
    def __init__(self, daily_limit_usd=1.00):
        self.limit, self.spent = daily_limit_usd, defaultdict(float)

    def allow(self, user: str, day: date) -> bool:
        return self.spent[(user, day)] < self.limit

    def record(self, user, day, model, input_tokens, output_tokens) -> float:
        pin, pout = PRICES[model]
        self.spent[(user, day)] += (input_tokens * pin + output_tokens * pout) / 1e6
        return round(self.limit - self.spent[(user, day)], 4)

guard, today = BudgetGuard(), date(2026, 12, 3)
for i in range(1, 80):
    if not guard.allow("alice", today):
        print(f"request {i}: BLOCKED — daily budget used up")
        break
    left = guard.record("alice", today, "claude-sonnet-5-5", 20_000, 800)
    if i % 10 == 0:
        print(f"request {i}: ${left:.3f} left today")
'''),
    # ── Week 8 ──
    "mlops-w8-l1": X("A Circuit Breaker for the Feature Store", "When a dependency is down, calling it on every request makes things worse. Write a <code>CircuitBreaker</code> that opens after 3 consecutive failures, returns default features while open, and tries the dependency again after 30 seconds. Simulate an outage.", r'''
import time

class CircuitBreaker:
    def __init__(self, failures_to_open=3, reset_after=30.0, clock=time.monotonic):
        self.limit, self.reset_after, self.clock = failures_to_open, reset_after, clock
        self.failures, self.opened_at = 0, None

    def call(self, fn, fallback):
        if self.opened_at is not None:
            if self.clock() - self.opened_at < self.reset_after:
                return fallback, "open (skipped call)"
            self.opened_at = None                                  # half-open: try once
        try:
            result = fn(); self.failures = 0
            return result, "closed"
        except Exception:
            self.failures += 1
            if self.failures >= self.limit:
                self.opened_at = self.clock()
            return fallback, f"failed ({self.failures})"

now = [0.0]
breaker = CircuitBreaker(clock=lambda: now[0])
store_up = [False]
def fetch_features():
    if not store_up[0]:
        raise TimeoutError("feature store timeout")
    return {"txn_count_1h": 4}

DEFAULTS = {"txn_count_1h": 0}
for t in [0, 1, 2, 3, 4, 10, 35]:
    now[0] = t
    store_up[0] = t >= 30
    print(f"t={t:>2}s", breaker.call(fetch_features, DEFAULTS))
'''),
    "mlops-w8-l2": X("An Automatic Rollback Rule", "Write <code>should_roll_back(before, after)</code>: roll back if the error rate more than doubles (and is above 1%), p99 latency rises by more than 25%, or the business metric drops by more than 10%. Return the reasons. Test it on three deployments.", r'''
def should_roll_back(before: dict, after: dict) -> list[str]:
    reasons = []
    if after["error_rate"] > max(2 * before["error_rate"], 0.01):
        reasons.append(f"error rate {before['error_rate']:.1%} → {after['error_rate']:.1%}")
    if after["p99_ms"] > 1.25 * before["p99_ms"]:
        reasons.append(f"p99 {before['p99_ms']} → {after['p99_ms']} ms")
    if after["approval_rate"] < 0.9 * before["approval_rate"]:
        reasons.append(f"approval rate {before['approval_rate']:.0%} → {after['approval_rate']:.0%}")
    return reasons

before = {"error_rate": 0.002, "p99_ms": 80, "approval_rate": 0.91}
for name, after in [("v3 (fine)", {"error_rate": 0.003, "p99_ms": 88, "approval_rate": 0.90}),
                    ("v4 (slow)", {"error_rate": 0.002, "p99_ms": 140, "approval_rate": 0.91}),
                    ("v5 (broken)", {"error_rate": 0.040, "p99_ms": 85, "approval_rate": 0.70})]:
    reasons = should_roll_back(before, after)
    print(f"{name:<12} {'ROLL BACK: ' + '; '.join(reasons) if reasons else 'keep'}")
'''),
    "mlops-w8-l3": X("Per-Group Metrics for the Model Card", "From a DataFrame of predictions with an <code>age_group</code> column, compute recall and precision per group, render them as a Markdown table, and flag any group whose recall is below 90% of the overall recall.", r'''
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score

rng = np.random.default_rng(0)
df = pd.DataFrame({"age_group": rng.choice(["18–30", "31–60", "61+"], 5_000, p=[.35, .5, .15]),
                   "y": rng.random(5_000) < 0.1})
miss = np.where(df.age_group == "61+", 0.45, 0.25)                    # the model misses more for 61+
df["pred"] = np.where(df.y, rng.random(5_000) > miss, rng.random(5_000) < 0.03)

overall = recall_score(df.y, df.pred)
rows = ["| group | recall | precision | flag |", "|---|---|---|---|"]
for g, part in df.groupby("age_group"):
    rec, prec = recall_score(part.y, part.pred), precision_score(part.y, part.pred)
    rows.append(f"| {g} | {rec:.2f} | {prec:.2f} | {'⚠ below 90% of overall' if rec < 0.9 * overall else ''} |")
print(f"overall recall {overall:.2f}\n" + "\n".join(rows))
'''),
    "mlops-w8-l4": X("An Adversarial Example That Passes Validation", "For a logistic-regression fraud model, take a transaction it flags and move every feature a small step <em>against</em> the sign of the model's weights (an FGSM-style attack). Find the smallest step that flips the decision, and check whether the perturbed input still passes a ±5 range check.", r'''
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=4_000, n_features=10, n_informative=6, random_state=0)
model = LogisticRegression(max_iter=1000).fit(X, y)
x = X[model.predict(X) == 1][0]                       # a transaction the model flags
direction = -np.sign(model.coef_[0])                   # the gradient sign of the score, reversed

for eps in np.arange(0.05, 2.0, 0.05):
    x_adv = x + eps * direction
    if model.predict([x_adv])[0] == 0:
        break
print(f"decision flipped with a step of {eps:.2f} per feature "
      f"(P(fraud) {model.predict_proba([x])[0, 1]:.2f} → {model.predict_proba([x_adv])[0, 1]:.2f})")
print("passes the ±5 range check:", bool(np.all(np.abs(x_adv) <= 5)))
print("→ validation stops garbage, not careful attackers: add rate limits, monitoring and robust features")
'''),
}

FIGURES = [
    ("mlops-w1-l1", D + "ml-lifecycle.svg", "The ML lifecycle as a loop: problem framing, data engineering, model development, deployment, monitoring and retraining",
     "Monitoring feeds retraining — the work never stops at deployment.", 1),
    ("mlops-w1-l1", D + "hidden-debt.svg", "A small ML code box surrounded by configuration, data collection, verification, serving and monitoring",
     "After Sculley et al. (2015): most of a real ML system isn't the model.", "ex"),
    ("mlops-w1-l2", D + "mlflow-tracking.svg", "MLflow runs are compared and the best is registered with a champion alias",
     "Runs in, versions out — the alias is what serving code loads.", 0),
    ("mlops-w1-l3", D + "dvc-flow.svg", "Git stores the small .dvc pointer; a DVC remote stores the data itself",
     "Check out a commit, run dvc checkout, and you have that commit's data.", 0),
    ("mlops-w1-l4", D + "repro-checklist.svg", "Five things to pin: seeds, code version, data version, environment and configuration",
     "Change any one and the 'same' experiment can give a different number.", 0),
    ("mlops-w1-l5", D + "maturity-levels.svg", "Google's MLOps maturity levels 0, 1 and 2", "What gets automated at each level.", 0),
    ("mlops-w2-l1", D + "ml-attacks.svg", "Attacks and defences at the training data, model file, inference API and output stages",
     "Model files are code you execute — see Week 8 for the full picture.", 2),
    ("mlops-w2-l2", D + "docker-multistage.svg", "A multi-stage Docker build: builder stage creates a venv, runtime stage copies only what it needs",
     "Small runtime images deploy faster and carry fewer vulnerabilities.", 0),
    ("mlops-w2-l3", D + "fastapi-request.svg", "A FastAPI prediction request: validation, model loaded at startup, response, plus health and metrics endpoints",
     "Validation happens before your code runs.", 0),
    ("mlops-w2-l4", D + "batch-vs-online.svg", "Batch inference on a schedule versus online inference per request", "Same model, two serving shapes.", 0),
    ("mlops-w2-l5", D + "api-contract.svg", "Status codes of an ML API: 200, 422, 429 and 500", "A contract callers can rely on.", 0),
    ("mlops-w3-l1", D + "cicd-pipeline.svg", "CI/CD stages: lint, test, train, gate, build, deploy", "Cheap checks first; expensive training only after they pass.", 0),
    ("mlops-w3-l2", D + "test-pyramid.svg", "The ML test pyramid: unit, data, model behaviour and integration tests", "Many fast tests, a few slow ones.", 0),
    ("mlops-w3-l3", D + "validation-gates.svg", "A candidate model passes performance, latency, slice and calibration gates", "Every gate is code.", 0),
    ("mlops-w3-l4", D + "precommit-flow.svg", "pre-commit runs ruff, mypy, bandit, a size check and nbstripout before a commit is created",
     "Problems are caught before they ever reach CI.", 0),
    ("mlops-w3-l5", D + "continuous-training.svg", "Triggers start a flow that fetches data, trains, gates and registers a challenger",
     "The flow decides whether anything ships.", 0),
    ("mlops-w4-l1", D + "drift-types.svg", "Data drift, label drift and concept drift compared", "Which part of P(X, y) moved — and how you can tell.", 0),
    ("mlops-w4-l3", D + "prom-grafana.svg", "Prometheus scrapes the API; Grafana draws dashboards; Alertmanager routes alerts", "The standard open-source monitoring loop.", 0),
    ("mlops-w4-l4", D + "rollout-strategies.svg", "Shadow, canary and A/B test compared by traffic split, risk and what you learn", "From zero risk to a real experiment.", 0),
    ("mlops-w4-l5", D + "feedback-loop.svg", "The feedback loop from prediction to retraining, with the censoring bias", "Your model's actions decide which labels you get back.", 0),
    ("mlops-w5-l1", D + "feature-store.svg", "Feature definitions feed an offline store for training and an online store for serving", "Define once, serve twice.", 0),
    ("mlops-w5-l1", D + "point-in-time.svg", "A point-in-time join uses the feature value known at each label's timestamp", "The naive join leaks the future.", 1),
    ("mlops-w5-l2", D + "airflow-dag.svg", "An Airflow DAG: wait for data, validate, train, promote", "Return values travel between tasks via XCom.", 0),
    ("mlops-w5-l3", D + "gx-objects.svg", "Great Expectations 1.x objects: data source, batch definition, suite, validation definition, checkpoint",
     "Data on the left, rules on the right.", 0),
    ("mlops-w5-l4", D + "kafka-topics.svg", "Kafka producers, partitions and a consumer group", "Same key, same partition, same order.", 0),
    ("mlops-w5-l5", D + "lambda-arch.svg", "A batch layer and a streaming layer merged at serving time", "Exact but slow plus fresh but partial.", 0),
    ("mlops-w6-l1", D + "sagemaker-lifecycle.svg", "SageMaker AI: training job, registry approval, endpoint, model monitor", "Each box is a managed service you pay for while it runs.", 0),
    ("mlops-w6-l2", D + "cloud-map.svg", "AWS, Google Cloud and Azure services for training, registry, serving, features and foundation models", "Same jobs, three clouds.", 0),
    ("mlops-w6-l3", D + "kserve.svg", "A KServe InferenceService with a transformer, a stable predictor and a canary", "One YAML object, a scalable model server.", 0),
    ("mlops-w6-l5", D + "terraform-flow.svg", "Terraform: plan in a pull request, review, apply the saved plan on merge", "Reviewers see exactly what will change.", 0),
    ("mlops-w7-l1", D + "continuous-batching.svg", "Static batching leaves slots idle; continuous batching refills them", "Why vLLM serves so many more users per GPU.", 0),
    ("mlops-w7-l2", D + "speculative.svg", "A draft model proposes tokens and the target model verifies them in one pass", "Faster only when the draft is usually right.", 2),
    ("mlops-w7-l3", D + "caching-layers.svg", "Exact cache, semantic cache and prompt cache in front of an LLM", "Cheapest check first.", 0),
    ("mlops-w7-l4", D + "llm-trace.svg", "One RAG request as a trace with embedding, search, rerank, LLM and logging spans", "Where the time and money went.", 0),
    ("mlops-w7-l5", D + "rag-service.svg", "A RAG microservice: query, embed, retrieve, rerank, generate, respond", "Retrieve cheaply, rerank carefully, generate once.", 0),
    ("mlops-w8-l1", D + "design-patterns.svg", "Shadow deployment, strangler fig migration and sidecar containers", "Each limits how much a new model can hurt users.", 0),
    ("mlops-w8-l2", D + "alias-rollback.svg", "Champion and previous aliases moving between model versions", "Promote and roll back in seconds.", 0),
    ("mlops-w8-l3", D + "model-card.svg", "Model card sections: intended use, data, performance, fairness, risks, operations", "Write it before you ship.", 0),
    ("mlops-w8-l4", D + "ml-attacks.svg", "Attacks and defences across the ML lifecycle", "The attack depends on what the attacker can touch.", 0),
    ("mlops-w8-l5", D + "capstone-arch.svg", "The capstone architecture from raw data to monitoring and retraining", "Every arrow is automated.", 0),
]

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "mlops-w1-l1": [M("Treating deployment as the finish line", "ship the model, move on", "monitor it and plan retraining", "Data changes; an unmonitored model decays silently."),
                    M("Versioning only the code", "git add *.py", "version code, data and model", "The same code on different data is a different model.")],
    "mlops-w1-l2": [M("Logging to a local folder on a team", "mlflow.set_tracking_uri('mlruns')", "mlflow.set_tracking_uri('http://mlflow:5000')", "A shared server (or database) lets everyone compare runs."),
                    M("Using deprecated stages", "transition_model_version_stage(..., 'Production')", "set_registered_model_alias(name, 'champion', v)", "Stages were deprecated in MLflow 2.9; aliases replace them.")],
    "mlops-w1-l3": [M("Committing the data to Git", "git add data/train.csv", "dvc add data/train.csv", "Git history bloats forever; DVC stores a pointer."),
                    M("Forgetting to push the data", "git push", "git push && dvc push", "Teammates get the pointer but not the data.")],
    "mlops-w1-l4": [M("Setting PYTHONHASHSEED inside the script", "os.environ['PYTHONHASHSEED'] = '0'", "ENV PYTHONHASHSEED=0  (before Python starts)", "Hash randomisation is fixed at interpreter start-up."),
                    M("Unpinned dependencies", "scikit-learn", "scikit-learn==1.9.1 (or a lock file)", "A new release can change results without any code change.")],
    "mlops-w1-l5": [M("Jumping straight to Level 2", "build CI/CD for a pipeline that doesn't exist", "automate training first (Level 1)", "CI/CD needs an automated pipeline to test and deploy."),
                    M("Averaging maturity scores", "mean(levels)", "min(levels)", "One manual step (e.g. deployment) still blocks everything.")],
    "mlops-w2-l1": [M("Loading untrusted pickles", "joblib.load(downloaded_file)", "skops.io.load(f, trusted=[...]) or ONNX", "Unpickling runs arbitrary code."),
                    M("Skipping a parity check after conversion", "convert to ONNX and deploy", "compare predictions before and after", "Converters can change behaviour (e.g. float32 casts).")],
    "mlops-w2-l2": [M("Installing as root into /root/.local, then switching user", "pip install --user …; USER app", "python -m venv /opt/venv; pip install …", "The non-root user can't read /root, so imports fail."),
                    M("Using :latest", "FROM python:latest", "FROM python:3.12-slim@sha256:…", "Builds change under you and can't be reproduced.")],
    "mlops-w2-l3": [M("Loading the model per request", "def predict(): model = joblib.load(…)", "load once in lifespan()", "Adds hundreds of milliseconds to every call."),
                    M("Pydantic v1 validators", "@validator('features')", "@field_validator('features') + @classmethod", "Pydantic 2 renamed the API; v1 style is deprecated.")],
    "mlops-w2-l4": [M("Scoring row by row", "for row in df: model.predict([row])", "model.predict(chunk)", "Vectorised calls are orders of magnitude faster."),
                    M("Appending on retry", "to_csv(path, mode='a')", "write to a temp file, then os.replace()", "A retried job would duplicate predictions.")],
    "mlops-w2-l5": [M("Rate limiting without the Request", "def predict(body: PredictIn)", "def predict(request: Request, body: PredictIn)", "slowapi needs the raw Request to find the client key."),
                    M("Using hash() for log fingerprints", "hash(tuple(features))", "hashlib.sha256(json.dumps(features).encode())", "Python's hash of strings changes between processes.")],
    "mlops-w3-l1": [M("Training on every pull request", "train on: pull_request", "lint + test on PRs, train on main", "Expensive and slow feedback for every push."),
                    M("Unpinned actions", "uses: some/action@main", "uses: some/action@v7 (or a commit SHA)", "A change upstream can break or compromise your pipeline.")],
    "mlops-w3-l2": [M("Only testing accuracy", "assert model.score(X, y) > 0.9", "add invariance, directional and data tests", "A model can score well and still behave badly."),
                    M("Untestable imports in tests", "from src.model import train (with side effects)", "pure functions + fixtures", "Tests that load real data are slow and flaky.")],
    "mlops-w3-l3": [M("Comparing against a fixed number only", "assert auc > 0.85", "compare with the current champion too", "A model can pass the floor and still be worse than production."),
                    M("Measuring latency in bulk", "time for 1,000 rows / 1,000", "time single-row calls, report p99", "Batch timing hides per-request latency.")],
    "mlops-w3-l4": [M("Old ruff config keys", "[tool.ruff] select = [...]", "[tool.ruff.lint] select = [...]", "Lint settings moved under tool.ruff.lint."),
                    M("Trusting hooks alone", "pre-commit only on laptops", "also run pre-commit in CI", "Anyone can skip local hooks with --no-verify.")],
    "mlops-w3-l5": [M("Prefect 2 deployment code", "Deployment.build_from_flow(...)", "flow.serve(...) or flow.deploy(...)", "The Prefect 2 API was removed in Prefect 3."),
                    M("SQL built with f-strings", "f\"... WHERE date >= '{since}'\"", "parameterised queries", "Injection risk, and quoting bugs.")],
    "mlops-w4-l1": [M("Trusting p-values on big data", "drift if p < 0.05", "require an effect size too (PSI > 0.1)", "With many rows, every tiny shift is 'significant'."),
                    M("Legacy Evidently imports", "from evidently.report import Report", "from evidently import Report", "Evidently 0.7 moved the legacy API to evidently.legacy.")],
    "mlops-w4-l2": [M("A fixed alert threshold", "alert if rate differs by 0.06", "use the binomial standard error for the window", "Small windows are noisy; big ones are precise."),
                    M("Waiting for labels", "monitor accuracy only", "also monitor inputs and predictions", "Labels may arrive weeks later.")],
    "mlops-w4-l3": [M("Quantiles without sum by (le)", "histogram_quantile(0.99, rate(x_bucket[5m]))", "histogram_quantile(0.99, sum by (le) (rate(x_bucket[5m])))", "Per-replica quantiles can't be combined afterwards."),
                    M("No 'absent' alert", "rate(predictions_total[10m]) == 0", "... or absent(predictions_total)", "If the metric disappears, the rule never fires.")],
    "mlops-w4-l4": [M("Random routing per request", "random.random() < 0.1", "hash(user id) with hashlib", "Users bounce between models; results are confounded."),
                    M("Stopping the test early", "check every hour, stop when p < 0.05", "fix the sample size in advance", "Peeking inflates false positives.")],
    "mlops-w4-l5": [M("Retraining with no cooldown", "retrain on every alert", "cooldown + a minimum of new labels", "Alert storms cause a retraining storm."),
                    M("Ignoring censoring", "train only on approved transactions", "keep a small exploration slice", "Blocked cases never get labels.")],
    "mlops-w5-l1": [M("Joining the latest feature values", "df.merge(features_latest, on='customer_id')", "store.get_historical_features(entity_df=...)", "Latest values leak the future into training."),
                    M("Naive datetimes", "datetime.utcnow()", "datetime.now(timezone.utc)", "utcnow() is deprecated and timezone-naive.")],
    "mlops-w5-l2": [M("Airflow 2 syntax in Airflow 3", "DAG(schedule_interval='@daily')", "@dag(schedule='@daily')", "schedule_interval was removed in Airflow 3."),
                    M("Passing DataFrames through XCom", "return df", "return the S3 path", "XCom is for small metadata, not datasets.")],
    "mlops-w5-l3": [M("Great Expectations 0.x tutorials", "context.sources.add_pandas(...); get_validator(...)", "context.data_sources.add_pandas(...); batch.validate(suite)", "GX 1.0 replaced the old fluent API."),
                    M("Failing production on every warning", "raise on any failed expectation in serving", "block in CI, alert in production", "You still need to serve predictions.")],
    "mlops-w5-l4": [M("Committing before processing", "enable.auto.commit=True", "commit after the result is stored", "A crash would lose events."),
                    M("Non-idempotent updates", "count += 1 on every delivery", "dedupe by transaction id", "At-least-once delivery means duplicates happen.")],
    "mlops-w5-l5": [M("Failing when the stream is down", "raise if Redis has no key", "fall back to batch values + a flag", "Graceful degradation keeps the model serving."),
                    M("Starting with streaming", "Kafka + Flink on day one", "batch first, stream when needed", "Streaming is far harder to operate.")],
    "mlops-w6-l1": [M("SDK v2 code on SDK v3", "from sagemaker.sklearn import SKLearn", "from sagemaker.train import ModelTrainer", "v3 replaced the estimator classes."),
                    M("Spot for real-time endpoints", "use_spot_instances on an endpoint", "spot for training; serverless or Savings Plans for serving", "SageMaker offers managed spot only for training.")],
    "mlops-w6-l2": [M("Assuming Explainable AI is always on", "endpoint.explain(...) without configuration", "configure explanation metadata and method", "Attributions must be set up per model."),
                    M("Ignoring the request shape", "expect {'features': [...]}", "accept {'instances': [...]}", "Vertex sends instances to custom containers.")],
    "mlops-w6-l3": [M("The old predictor syntax", "predictor: sklearn: storageUri: …", "predictor: model: modelFormat: {name: sklearn}", "modelFormat lets KServe pick a runtime."),
                    M("No resource requests", "no resources block", "set CPU/memory requests and limits", "The scheduler can't place or scale pods sensibly.")],
    "mlops-w6-l4": [M("Deprecated AMP imports", "from torch.cuda.amp import autocast", "torch.autocast('cuda', dtype=torch.bfloat16)", "torch.cuda.amp is deprecated."),
                    M("Checkpoints that can be half-written", "torch.save(state, 'ckpt.pt')", "save to a temp file, then replace()", "An interruption mid-save corrupts the only checkpoint.")],
    "mlops-w6-l5": [M("Applying without a saved plan", "terraform apply -auto-approve", "terraform plan -out=tfplan; terraform apply tfplan", "The infrastructure might have changed since review."),
                    M("Local state files", "terraform.tfstate on a laptop", "remote, locked state (S3, HCP)", "Two people applying at once corrupt the state.")],
    "mlops-w7-l1": [M("Raw prompts to an instruct model", "llm.generate(['Summarise...'])", "llm.chat(conversations, params)", "Instruct models expect their chat template."),
                    M("Starting new projects on TGI", "text-generation-inference", "vLLM or SGLang", "TGI is in maintenance mode.")],
    "mlops-w7-l2": [M("Using the archived AutoAWQ", "from awq import AutoAWQForCausalLM", "llmcompressor oneshot + AWQModifier", "AutoAWQ was archived in 2025."),
                    M("Trusting benchmark numbers", "MMLU barely changed, ship it", "run your own evaluation set", "Quantisation hurts some tasks far more than others.")],
    "mlops-w7-l3": [M("Changing text before the cache breakpoint", "f'Today is {now}. ' + SYSTEM_PROMPT", "put dynamic text after the cached prefix", "Any change in the prefix misses the cache."),
                    M("A semantic cache for numbers and dates", "cache 'revenue in Q3?' at threshold 0.85", "exact-match keys for numbers, dates, names", "Q3 and Q4 questions look almost identical to embeddings.")],
    "mlops-w7-l4": [M("Parsing free-text judge output", "json.loads(response.content[0].text)", "messages.parse(..., output_format=Scores)", "Structured outputs always match the schema."),
                    M("Average latency only", "mean(latency)", "p50, p95, p99 and time to first token", "The slowest requests are what users notice.")],
    "mlops-w7-l5": [M("Blocking calls in async endpoints", "async def query(...): claude.messages.create(...)", "def query(...) (runs in a thread pool)", "A blocking call inside async def stalls every request."),
                    M("Not logging retrieved chunks", "log the answer only", "log chunk ids with every answer", "Most bad answers are retrieval misses.")],
    "mlops-w8-l1": [M("Fire-and-forget without a reference", "asyncio.create_task(shadow(...))", "keep tasks in a set until done", "Unreferenced tasks can be garbage-collected mid-flight."),
                    M("hash() for user routing", "hash(user_id) % 100", "int(hashlib.sha256(...).hexdigest(), 16) % 100", "hash() of a string changes on every restart.")],
    "mlops-w8-l2": [M("Deleting old versions", "delete v1–v5 to save space", "archive, keep for rollback", "Bugs are often found several versions later."),
                    M("Rolling back by redeploying an image", "rebuild and redeploy the old commit", "move the @champion alias back", "Seconds instead of a full CI run.")],
    "mlops-w8-l3": [M("Default fields before required ones", "oversight: bool = True\nrisks: list[str]", "required fields first, defaults last", "A dataclass raises TypeError otherwise."),
                    M("Overall metrics only", "AUC 0.93 overall", "metrics per group and slice", "Averages hide groups the model fails.")],
    "mlops-w8-l4": [M("Regexes as the injection defence", "if not looks_like_injection(text): run tools", "least-privilege tools + output checks + human approval", "Attackers rephrase; filters are only a first layer."),
                    M("Logging raw prompts forever", "log every prompt and answer to S3", "scrub PII, restrict access, set retention", "Prompts often contain personal data.")],
    "mlops-w8-l5": [M("Promoting straight to production", "@champion right after training", "@challenger → canary → @champion", "Gates catch only what you thought to test."),
                    M("One giant script", "train_and_deploy.py does everything", "small tasks in a flow (Prefect/Airflow)", "Each step can retry, log and be rerun alone.")],
}

R_ = lambda title, url, kind: {"title": title, "url": url, "kind": kind}
RESOURCES = {
    "mlops-w1-l1": [R_("Hidden Technical Debt in Machine Learning Systems (Sculley et al.)", "https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems", "Paper"),
                    R_("Rules of Machine Learning (Google)", "https://developers.google.com/machine-learning/guides/rules-of-ml", "Guide")],
    "mlops-w1-l2": [R_("MLflow tracking", "https://mlflow.org/docs/latest/ml/tracking/", "Docs"),
                    R_("MLflow Model Registry", "https://mlflow.org/docs/latest/ml/model-registry/", "Docs")],
    "mlops-w1-l3": [R_("DVC: get started", "https://doc.dvc.org/start", "Docs"),
                    R_("DVC pipelines (dvc.yaml)", "https://doc.dvc.org/user-guide/pipelines/defining-pipelines", "Docs")],
    "mlops-w1-l4": [R_("Cookiecutter Data Science", "https://cookiecutter-data-science.drivendata.org/", "Docs"),
                    R_("PyTorch: reproducibility", "https://docs.pytorch.org/docs/stable/notes/randomness.html", "Docs")],
    "mlops-w1-l5": [R_("MLOps: continuous delivery and automation pipelines in ML (Google Cloud)", "https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning", "Article"),
                    R_("Machine Learning Operations (MLOps): Overview, Definition, and Architecture", "https://arxiv.org/abs/2205.02302", "Paper")],
    "mlops-w2-l1": [R_("skops: secure persistence", "https://skops.readthedocs.io/en/stable/persistence.html", "Docs"),
                    R_("sklearn-onnx", "https://onnx.ai/sklearn-onnx/", "Docs")],
    "mlops-w2-l2": [R_("Docker: multi-stage builds", "https://docs.docker.com/build/building/multi-stage/", "Docs"),
                    R_("Docker: building best practices", "https://docs.docker.com/build/building/best-practices/", "Docs")],
    "mlops-w2-l3": [R_("FastAPI: lifespan events", "https://fastapi.tiangolo.com/advanced/events/", "Docs"),
                    R_("FastAPI: testing", "https://fastapi.tiangolo.com/tutorial/testing/", "Docs")],
    "mlops-w2-l4": [R_("pandas: chunked reading", "https://pandas.pydata.org/docs/user_guide/io.html#iterating-through-files-chunk-by-chunk", "Docs"),
                    R_("SageMaker AI batch transform", "https://docs.aws.amazon.com/sagemaker/latest/dg/batch-transform.html", "Docs")],
    "mlops-w2-l5": [R_("slowapi", "https://slowapi.readthedocs.io/en/latest/", "Docs"),
                    R_("MDN: HTTP 429 Too Many Requests", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429", "Docs")],
    "mlops-w3-l1": [R_("GitHub Actions: workflow syntax", "https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax", "Docs"),
                    R_("GitHub Actions: deployment environments", "https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments", "Docs")],
    "mlops-w3-l2": [R_("The ML Test Score (Breck et al.)", "https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/", "Paper"),
                    R_("pytest: fixtures", "https://docs.pytest.org/en/stable/how-to/fixtures.html", "Docs")],
    "mlops-w3-l3": [R_("scikit-learn: probability calibration", "https://scikit-learn.org/stable/modules/calibration.html", "Docs"),
                    R_("Fairlearn: assessment", "https://fairlearn.org/main/user_guide/assessment/index.html", "Docs")],
    "mlops-w3-l4": [R_("pre-commit", "https://pre-commit.com/", "Docs"),
                    R_("Ruff: configuration", "https://docs.astral.sh/ruff/configuration/", "Docs")],
    "mlops-w3-l5": [R_("Prefect: write and run flows", "https://docs.prefect.io/v3/how-to-guides/workflows/write-and-run", "Docs"),
                    R_("Prefect: create deployments", "https://docs.prefect.io/v3/how-to-guides/deployments/create-deployments", "Docs")],
    "mlops-w4-l1": [R_("Evidently: data drift", "https://docs.evidentlyai.com/metrics/preset_data_drift", "Docs"),
                    R_("Learning under Concept Drift: A Review (Lu et al.)", "https://arxiv.org/abs/2004.05785", "Paper")],
    "mlops-w4-l2": [R_("Monitoring ML models in production (Evidently guide)", "https://www.evidentlyai.com/ml-in-production/model-monitoring", "Guide"),
                    R_("Google SRE book: monitoring distributed systems", "https://sre.google/sre-book/monitoring-distributed-systems/", "Book")],
    "mlops-w4-l3": [R_("Prometheus: histograms and summaries", "https://prometheus.io/docs/practices/histograms/", "Docs"),
                    R_("Prometheus: alerting rules", "https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/", "Docs")],
    "mlops-w4-l4": [R_("Trustworthy Online Controlled Experiments (Kohavi et al.)", "https://experimentguide.com/", "Book"),
                    R_("Canary release (Martin Fowler)", "https://martinfowler.com/bliki/CanaryRelease.html", "Article")],
    "mlops-w4-l5": [R_("Degenerate Feedback Loops in Recommender Systems", "https://arxiv.org/abs/1902.10730", "Paper"),
                    R_("Designing Machine Learning Systems — continual learning (Chip Huyen)", "https://huyenchip.com/2022/01/02/real-time-machine-learning-challenges-and-solutions.html", "Article")],
    "mlops-w5-l1": [R_("Feast: quickstart", "https://docs.feast.dev/getting-started/quickstart", "Docs"),
                    R_("Feast: point-in-time joins", "https://docs.feast.dev/getting-started/concepts/point-in-time-joins", "Docs")],
    "mlops-w5-l2": [R_("Airflow: TaskFlow tutorial", "https://airflow.apache.org/docs/apache-airflow/stable/tutorial/taskflow.html", "Docs"),
                    R_("Airflow 3 upgrade guide", "https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html", "Docs")],
    "mlops-w5-l3": [R_("Great Expectations: core concepts", "https://docs.greatexpectations.io/docs/core/introduction/gx_overview", "Docs"),
                    R_("Expectation gallery", "https://greatexpectations.io/expectations/", "Reference")],
    "mlops-w5-l4": [R_("Kafka: introduction", "https://kafka.apache.org/intro", "Docs"),
                    R_("confluent-kafka Python client", "https://docs.confluent.io/kafka-clients/python/current/overview.html", "Docs")],
    "mlops-w5-l5": [R_("Questioning the Lambda Architecture (Jay Kreps)", "https://www.oreilly.com/radar/questioning-the-lambda-architecture/", "Article"),
                    R_("Feast: on-demand feature views", "https://docs.feast.dev/reference/beta-on-demand-feature-view", "Docs")],
    "mlops-w6-l1": [R_("SageMaker Python SDK v3", "https://sagemaker.readthedocs.io/en/stable/", "Docs"),
                    R_("SageMaker AI managed spot training", "https://docs.aws.amazon.com/sagemaker/latest/dg/model-managed-spot-training.html", "Docs")],
    "mlops-w6-l2": [R_("Vertex AI: custom containers for inference", "https://docs.cloud.google.com/vertex-ai/docs/predictions/use-custom-container", "Docs"),
                    R_("Azure ML: managed feature store", "https://learn.microsoft.com/en-us/azure/machine-learning/concept-what-is-managed-feature-store", "Docs")],
    "mlops-w6-l3": [R_("KServe documentation", "https://kserve.github.io/website/", "Docs"),
                    R_("Open Inference Protocol", "https://github.com/kserve/open-inference-protocol", "Spec")],
    "mlops-w6-l4": [R_("Amazon SageMaker AI pricing", "https://aws.amazon.com/sagemaker/ai/pricing/", "Pricing"),
                    R_("PyTorch: automatic mixed precision", "https://docs.pytorch.org/docs/stable/amp.html", "Docs")],
    "mlops-w6-l5": [R_("Terraform: get started (AWS)", "https://developer.hashicorp.com/terraform/tutorials/aws-get-started", "Tutorial"),
                    R_("Terraform AWS provider: SageMaker endpoint configuration", "https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/sagemaker_endpoint_configuration", "Reference")],
    "mlops-w7-l1": [R_("Efficient Memory Management for LLM Serving with PagedAttention", "https://arxiv.org/abs/2309.06180", "Paper"),
                    R_("vLLM documentation", "https://docs.vllm.ai/en/latest/", "Docs")],
    "mlops-w7-l2": [R_("AWQ: Activation-aware Weight Quantization", "https://arxiv.org/abs/2306.00978", "Paper"),
                    R_("llm-compressor", "https://github.com/vllm-project/llm-compressor", "Code")],
    "mlops-w7-l3": [R_("Claude: prompt caching", "https://platform.claude.com/docs/en/build-with-claude/prompt-caching", "Docs"),
                    R_("OpenAI: prompt caching", "https://developers.openai.com/api/docs/guides/prompt-caching", "Docs")],
    "mlops-w7-l4": [R_("Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", "https://arxiv.org/abs/2306.05685", "Paper"),
                    R_("OpenTelemetry: semantic conventions for generative AI", "https://opentelemetry.io/docs/specs/semconv/gen-ai/", "Spec")],
    "mlops-w7-l5": [R_("Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", "https://arxiv.org/abs/2005.11401", "Paper"),
                    R_("Chroma documentation", "https://docs.trychroma.com/docs/overview/introduction", "Docs")],
    "mlops-w8-l1": [R_("Strangler fig application (Martin Fowler)", "https://martinfowler.com/bliki/StranglerFigApplication.html", "Article"),
                    R_("Designing Machine Learning Systems — book notes and resources (Chip Huyen)", "https://github.com/chiphuyen/dmls-book", "Book")],
    "mlops-w8-l2": [R_("MLflow: model registry aliases", "https://mlflow.org/docs/latest/ml/model-registry/workflow/", "Docs"),
                    R_("Semantic Versioning", "https://semver.org/", "Spec")],
    "mlops-w8-l3": [R_("Model Cards for Model Reporting (Mitchell et al.)", "https://arxiv.org/abs/1810.03993", "Paper"),
                    R_("Hugging Face: model cards", "https://huggingface.co/docs/hub/model-cards", "Docs")],
    "mlops-w8-l4": [R_("OWASP Top 10 for LLM Applications", "https://genai.owasp.org/llm-top-10/", "Guide"),
                    R_("MITRE ATLAS", "https://atlas.mitre.org/", "Reference")],
    "mlops-w8-l5": [R_("Made With ML — MLOps course (Goku Mohandas)", "https://madewithml.com/", "Course"),
                    R_("Full Stack Deep Learning", "https://fullstackdeeplearning.com/", "Course")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("Which three artefacts does MLOps treat as first-class and versioned?", "Code, data and models", ["Code only", "Models and dashboards", "Notebooks and slides"], "Change any one of the three and you have a different system."),
        Q("Why do ML systems fail in more ways than ordinary software?", "Behaviour depends on data, which changes", ["Python is slower", "Models can't be tested", "GPUs are unreliable"], "Code bugs, data issues and model decay are all failure sources."),
        Q("In MLflow, what replaced the Staging/Production stages?", "Model version aliases such as @champion", ["Tags only", "Separate experiments", "Git branches"], "Stages were deprecated in MLflow 2.9."),
        Q("Which MLflow call serves the version currently marked champion?", "mlflow.pyfunc.load_model('models:/fraud-detector@champion')", ["mlflow.load('champion')", "mlflow.get_model('latest')", "mlflow.search_runs()"], "Moving the alias changes what this loads."),
        Q("Why does MLflow 3 ask for skops_trusted_types when logging a random forest?", "It saves scikit-learn models with skops, which refuses unreviewed types", ["Random forests are not supported", "To speed up training", "It is required for GPUs"], "A tampered tree file could crash the loading process."),
        Q("What does DVC store in Git for a tracked dataset?", "A small .dvc file with the data's hash", ["The whole dataset", "A zip of the data", "Nothing"], "The data itself goes to a remote such as S3."),
        Q("What does 'dvc repro' do when nothing changed?", "Skips every stage", ["Re-runs everything", "Deletes outputs", "Pushes data"], "Stages re-run only when their deps or params change."),
        Q("Why is setting PYTHONHASHSEED inside a running script useless?", "Hash randomisation is fixed when the interpreter starts", ["It is ignored on Linux", "It only affects NumPy", "It needs admin rights"], "Set it in the environment (e.g. the Dockerfile) instead."),
        Q("In Google's maturity model, what defines Level 2?", "CI/CD automates testing and deploying the pipeline itself", ["Notebooks are used", "One model is in production", "Training runs on GPUs"], "Level 1 automates training; Level 2 automates the pipeline's delivery."),
        Q("A team tracks experiments (L2) but deploys by hand (L0). What is its overall maturity?", "Level 0 — the weakest practice limits it", ["Level 1 — the average", "Level 2 — the best", "It can't be measured"], "One manual step blocks the whole loop."),
        ],
    2: [Q("Why must you never unpickle a file from an untrusted source?", "Loading a pickle can run arbitrary code", ["Pickles are slow", "Pickles are large", "Pickles lose precision"], "pickle calls whatever __reduce__ asks for."),
        Q("What is ONNX's main advantage for serving?", "Run the same model from many languages and runtimes", ["Better accuracy", "Smaller training time", "Automatic retraining"], "ONNX Runtime has C++, C#, Java and JS APIs."),
        Q("Why does 'pip install --user' as root followed by 'USER app' break a container?", "The app user can't read packages under /root", ["--user is slower", "USER resets PATH", "pip refuses to run"], "Install into a venv like /opt/venv instead."),
        Q("Why use a multi-stage Docker build?", "Build tools stay out of the final, smaller image", ["It trains faster", "It is required by Kubernetes", "It encrypts the image"], "Smaller images deploy faster and have fewer CVEs."),
        Q("Where should a FastAPI service load its model?", "Once, in the lifespan handler at startup", ["Inside every request", "In the Dockerfile", "In /health"], "Per-request loading adds big latency."),
        Q("What status code does FastAPI return when a body fails Pydantic validation?", "422", ["400", "404", "500"], "422 Unprocessable Content, with details of each error."),
        Q("Why define a CPU-bound endpoint with plain 'def' instead of 'async def'?", "FastAPI runs it in a thread pool, so it doesn't block the event loop", ["async is not allowed", "def is always faster", "Pydantic requires it"], "Blocking work inside async def stalls every request."),
        Q("When is batch inference a better fit than online inference?", "Predictions can be computed ahead on a schedule", ["A user is waiting for the answer", "Features arrive in real time", "Latency must be under 100 ms"], "Batch is cheaper and faster per row."),
        Q("What does slowapi need in the endpoint's signature?", "The raw Request, as a parameter named request", ["A Redis URL", "The user's API key", "An async generator"], "It reads the client key from the Request."),
        Q("Why include model_version in every response?", "To know which model produced a disputed prediction", ["To cache responses", "To speed up JSON", "To satisfy HTTP"], "Debugging weeks later needs the exact version."),
        ],
    3: [Q("Why run lint and tests before training in CI?", "Cheap checks fail fast and save expensive compute", ["Training needs lint output", "GitHub requires it", "Tests need the model"], "Jobs with 'needs:' stop when an earlier job fails."),
        Q("How do you require a human approval before a production deploy job?", "Use an environment with required reviewers", ["Add a sleep step", "Use workflow_dispatch only", "Set permissions: write-all"], "The job pauses until a reviewer approves."),
        Q("What does an invariance test check?", "Tiny input changes don't flip predictions", ["The model trains quickly", "Accuracy is above 90%", "The API returns 200"], "It catches brittle models."),
        Q("A directional test for a churn model might assert…", "Raising 'support tickets' doesn't lower predicted churn", ["AUC > 0.9", "The model file exists", "Predictions are integers"], "Domain knowledge becomes a test."),
        Q("Why compare a candidate with the champion, not only a fixed floor?", "A model can pass the floor and still be worse than production", ["Floors are illegal", "Champions train faster", "It reduces latency"], "Regression gates protect what already works."),
        Q("Why measure single-row p99 latency in a latency gate?", "One API request scores one row; bulk timing hides tail latency", ["It is easier", "Batches can't be timed", "p99 equals the mean"], "Users feel the slow requests."),
        Q("Which pre-commit hook catches a leftover breakpoint()?", "debug-statements", ["check-yaml", "end-of-file-fixer", "nbstripout"], "It does not catch print() calls."),
        Q("Where do ruff's lint rules go in pyproject.toml today?", "[tool.ruff.lint]", ["[tool.ruff] select = ...", "[ruff]", "setup.cfg only"], "Lint settings moved under tool.ruff.lint."),
        Q("How do you schedule a Prefect 3 flow from Python?", "flow.serve(name=..., cron=...) or flow.deploy(...)", ["Deployment.build_from_flow(...)", "prefect.schedule(flow)", "cron.add(flow)"], "The Prefect 2 Deployment class was removed."),
        Q("Why does continuous training need a labelling pipeline?", "Without fresh labels you can't tell if the new model is better", ["Labels speed up training", "Prefect requires labels", "Models can't train without them"], "Validation gates need recent labelled data."),
        ],
    4: [Q("Which change is concept drift?", "P(y | X) changes — the same inputs now mean a different label", ["P(X) changes", "P(y) changes", "The model file changes"], "It's only visible once labels arrive."),
        Q("A PSI of 0.25 on a feature usually means…", "A significant shift — investigate or retrain", ["Stable", "Minor drift", "A bug in PSI"], "Rule of thumb: <0.1 stable, 0.1–0.2 watch, >0.2 act."),
        Q("Why can a KS test flag drift that doesn't matter?", "With huge samples, tiny differences become 'significant'", ["KS is wrong for numbers", "KS needs labels", "KS ignores the mean"], "Pair p-values with an effect size."),
        Q("Which import is correct for Evidently 0.7?", "from evidently import Report", ["from evidently.report import Report", "import evidently.dashboard", "from evidently.legacy.report import Report only"], "The old API lives in evidently.legacy."),
        Q("Without labels, which signal can reveal a broken pipeline fast?", "A sudden change in the share of positive predictions", ["Training loss", "Model file size", "Git commits"], "Prediction distributions move immediately."),
        Q("Why use 'sum by (le)' inside histogram_quantile?", "To combine all replicas' buckets before computing the quantile", ["To sort labels", "To reduce cardinality", "It is optional style"], "Quantiles of replicas can't be averaged."),
        Q("Why add 'or absent(predictions_total)' to a no-traffic alert?", "If the metric disappears, rate() returns nothing and the rule never fires", ["To speed up queries", "To silence alerts", "Prometheus requires it"], "absent() fires when the series is missing."),
        Q("Why route canary traffic with hashlib instead of random()?", "Each user consistently sees one model", ["hashlib is faster", "random() is insecure", "Kubernetes requires it"], "Consistent assignment keeps experiences and analysis clean."),
        Q("What does a shadow deployment risk for users?", "Nothing — users only see the production model", ["Half the users see the new model", "Latency doubles for everyone", "Data is deleted"], "Shadow predictions are logged, not served."),
        Q("Why can a fraud model's labels become biased over time?", "Blocked transactions never get a true label", ["Fraud is random", "Labels are always wrong", "Models forget"], "Keep a small exploration slice to measure what you block."),
        ],
    5: [Q("What does a point-in-time correct join prevent?", "Leaking future feature values into training rows", ["Duplicate rows", "Slow queries", "Missing labels"], "Each row gets the value known at its own timestamp."),
        Q("Which Feast store answers low-latency serving lookups?", "The online store", ["The offline store", "The registry", "The entity"], "Materialize copies the latest values into it."),
        Q("What replaced schedule_interval in Airflow 3?", "schedule", ["cron", "interval", "trigger"], "schedule_interval was removed."),
        Q("How do TaskFlow tasks pass values to each other?", "Return values, carried by XCom", ["Global variables", "Environment variables", "Shared files only"], "Keep them small: paths and ids."),
        Q("What does deferrable=True do for a sensor?", "Frees the worker slot while it waits", ["Makes it run faster", "Skips the sensor", "Retries forever"], "The triggerer handles the wait."),
        Q("In Great Expectations 1.x, what runs a validation definition and its actions?", "A Checkpoint", ["get_validator()", "run_checkpoint()", "A DataContext alone"], "The 0.x calls no longer exist."),
        Q("Why block training on a failed expectation but only alert in production serving?", "Serving must continue; training on bad data must not", ["GX can't run in production", "Alerts are cheaper", "It is a GX licence rule"], "Strict in CI, warn in production."),
        Q("Why does Kafka keep per-customer order when you key by customer_id?", "The same key always goes to the same partition", ["Kafka sorts topics", "Consumers sort messages", "Keys are timestamps"], "Order is guaranteed within a partition."),
        Q("Why commit the Kafka offset after writing the feature?", "A crash before the commit re-reads the event instead of losing it", ["It is faster", "Kafka requires it", "To delete the event"], "That gives at-least-once delivery."),
        Q("What should a feature service do when the streaming store is down?", "Fall back to batch features and flag it", ["Return HTTP 500", "Block all requests", "Retrain the model"], "Degrade gracefully."),
        ],
    6: [Q("In SageMaker Python SDK v3, which class trains models?", "ModelTrainer", ["Estimator", "SKLearn", "TrainingJobBuilder"], "v3 replaced the framework estimators."),
        Q("Where can SageMaker AI use managed spot capacity?", "Training jobs", ["Real-time endpoints", "Serverless endpoints", "Studio notebooks only"], "Checkpoint so interrupted jobs resume."),
        Q("What does approval_status='PendingManualApproval' do in the Model Registry?", "Holds the version until a person approves it", ["Deploys it immediately", "Deletes old versions", "Starts training"], "An approval event can then trigger deployment."),
        Q("Which explanation methods does Vertex Explainable AI offer?", "Sampled Shapley, integrated gradients and XRAI", ["LIME only", "Grad-CAM only", "None"], "Explanations are configured per model."),
        Q("What request shape does Vertex AI send to a custom prediction container?", "{\"instances\": [...]}", ["{\"features\": [...]}", "CSV only", "{\"inputs\": [...]} (v2 protocol)"], "Return {\"predictions\": [...]}."),
        Q("In a KServe InferenceService, what does canaryTrafficPercent: 10 do?", "Sends 10% of traffic to the newest revision", ["Scales to 10 pods", "Limits CPU to 10%", "Logs 10% of requests"], "Remove it to promote; set 0 to roll back."),
        Q("What protocol does KServe's /v2/models/{name}/infer implement?", "The Open Inference Protocol", ["gRPC only", "OpenAI chat completions", "GraphQL"], "Same shape for sklearn, XGBoost, PyTorch and more."),
        Q("What does torch.autocast with bfloat16 mainly save?", "Activation memory and compute time", ["Disk space", "Network bandwidth", "Training data"], "BF16 rarely needs loss scaling."),
        Q("Why write checkpoints to a temporary file first?", "So an interruption can't leave a corrupt 'latest' checkpoint", ["Temp files are faster", "PyTorch requires it", "To save disk"], "Replace the final file atomically."),
        Q("Why apply a saved Terraform plan file?", "It applies exactly what reviewers saw", ["It is faster", "It skips state locking", "It deletes old resources"], "Infrastructure may change between plan and apply."),
        ],
    7: [Q("What does vLLM's PagedAttention manage?", "KV-cache memory, in fixed-size pages", ["Model weights on disk", "Tokenisation", "Network packets"], "Little memory is wasted, so more requests fit."),
        Q("What is continuous batching?", "New requests join the running batch as soon as a slot frees", ["Batching all requests per minute", "Training on streams", "Splitting a model across GPUs"], "No waiting for the longest request."),
        Q("What is TGI's status in late 2026?", "In maintenance mode; Hugging Face recommends vLLM or SGLang", ["The fastest engine", "Replaced by Ollama", "Merged into PyTorch"], "Existing deployments keep working."),
        Q("Roughly how much KV-cache does Llama 3.1 8B need per token in BF16?", "128 KiB", ["1 KiB", "16 MiB", "1 GiB"], "2 × 32 layers × 8 KV heads × 128 dims × 2 bytes."),
        Q("Which library produces AWQ/GPTQ models now that AutoAWQ is archived?", "llm-compressor", ["bitsandbytes only", "ONNX", "Ollama"], "vLLM reads its output directly."),
        Q("When does speculative decoding speed things up?", "When the draft's tokens are usually accepted", ["Always", "Only on CPUs", "When the draft is larger"], "Low acceptance wastes compute."),
        Q("Where must the cache_control breakpoint go for Claude prompt caching?", "At the end of the part that stays the same", ["At the very end of every prompt", "At the start", "Anywhere"], "Changing text must come after it."),
        Q("Why are semantic caches risky for numbers and dates?", "'Q3' and 'Q4' questions embed almost identically", ["Embeddings can't handle digits", "Redis can't store them", "They are too slow"], "Use exact-match keys for these."),
        Q("Why use structured outputs for an LLM judge?", "The scores always match the schema, so parsing never fails", ["It is cheaper", "It improves accuracy", "It removes the need for prompts"], "No brittle json.loads on free text."),
        Q("Why should a RAG service log which chunks it retrieved?", "Most bad answers are retrieval misses", ["To save tokens", "Chroma requires it", "For billing"], "You can debug retrieval without touching the LLM."),
        ],
    8: [Q("In a shadow deployment, what do users see?", "Only the production model's output", ["Both outputs", "Only the new model's", "Nothing"], "The shadow's predictions are logged."),
        Q("Why keep a reference to fire-and-forget asyncio tasks?", "Unreferenced tasks can be garbage-collected before they finish", ["To speed them up", "asyncio requires it for typing", "To cancel them all"], "Store them in a set until done."),
        Q("What does the strangler fig pattern do?", "Moves traffic from a legacy system to a new one in steps", ["Deletes the old system first", "Runs both forever", "Encrypts traffic"], "Each step is small and reversible."),
        Q("How do you roll back with MLflow aliases?", "Point @champion back at the previous version", ["Delete the new version", "Retrain the old model", "Rebuild the Docker image"], "Seconds, no redeploy."),
        Q("Why keep old model versions?", "Bugs are sometimes found several versions later", ["Storage is free", "MLflow requires it", "To train faster"], "Rollbacks may need to go back far."),
        Q("Why did the original ModelCard dataclass raise a TypeError?", "A field with a default came before fields without one", ["Dataclasses can't hold lists", "date is not allowed", "Too many fields"], "Defaults must come last."),
        Q("From when must Annex III high-risk AI systems meet the EU AI Act's documentation duties?", "2 December 2027", ["1 January 2025", "2 August 2026", "Never"], "The 2026 Digital Omnibus moved the date."),
        Q("What is data poisoning?", "Injecting malicious training examples to change model behaviour", ["Deleting data", "Slow data pipelines", "Encrypting data"], "Check provenance and distributions before training."),
        Q("Why is a regex filter a weak prompt-injection defence?", "Attackers simply rephrase", ["Regexes are slow", "LLMs ignore regexes", "It blocks all users"], "Use least-privilege tools and output checks too."),
        Q("In the capstone, why does month 3 stop before training?", "Data validation found nulls from a broken join", ["The model was too good", "Prefect timed out", "MLflow was down"], "Validation protects the champion."),
        ],
}
QUIZ_WEEK_NAMES = {1: "MLOps Foundations", 2: "Model Packaging & Serving", 3: "CI/CD for ML", 4: "Model Monitoring & Observability",
                   5: "Feature Stores & Data Pipelines", 6: "Cloud ML Platforms", 7: "LLM Deployment & Serving", 8: "Production ML Best Practices"}
INSTALLS = {1: "%pip install -q mlflow dvc skl2onnx",
            2: "%pip install -q mlflow skl2onnx onnxruntime skops fastapi httpx slowapi prometheus-client",
            3: "%pip install -q mlflow prefect ruff pytest",
            4: "%pip install -q evidently prometheus-client",
            5: "%pip install -q feast great-expectations fakeredis",
            6: "%pip install -q torch",
            7: "%pip install -q sentence-transformers chromadb fakeredis fastapi httpx prometheus-client anthropic",
            8: "%pip install -q mlflow prefect great-expectations fastapi httpx"}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, ex in EXERCISES.items():
        if not re.search(r"type:\s*'exercise'", lf.body(key)):
            lf.insert_after(key, -1, ex)
            log.append(f"exercise {key}")
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "python", "items": items})
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    lf.path.write_text(re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt), encoding="utf-8", newline="\n")
    return log


def _bind():
    """Reuse genai_course's seed/notebook/SQL helpers with this course's settings."""
    for name in ("FILE", "COURSE", "PREFIX", "LESSON_TITLES", "QUIZZES", "INSTALLS"):
        setattr(G, name, globals()[name])
    G.WEEK_NAMES = QUIZ_WEEK_NAMES
    G.DB_TITLES = None
    G.NB_TIP = ("> Tip: **File → Save a copy in Drive** first. Every cell runs on the free CPU runtime. Cells that start with "
                "`%%writefile` only save a file — they are the pieces that need a cloud account (AWS, Google Cloud), a GPU (vLLM) "
                "or a server (Kafka, Airflow) to run for real. Cells that call Claude need your own key in Colab's *Secrets* panel "
                "(name it `ANTHROPIC_API_KEY`); without it they fall back to offline behaviour or stop with a clear error.")


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 8 and len(EXERCISES) == 35, (len(EXERCISES),)
    assert len(MISTAKES) == 40 and len(RESOURCES) == 40
    _bind()
    if "--sql-only" not in sys.argv:
        for line in apply_content() + G.update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in G.build_notebooks():
                print(" ", line)
    print("  SQL ->", G.build_sql())
