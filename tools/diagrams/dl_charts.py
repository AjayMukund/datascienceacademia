"""Real-data charts for the Deep Learning course → assets/lessons/dl/charts/*.webp

    E:\\dsa-scratch\\dlvenv\\Scripts\\python tools/diagrams/dl_charts.py

Each chart reruns (a seeded copy of) the code in its lesson, so the numbers match what students get.
"""
from __future__ import annotations

import copy
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "dl" / "charts"
NAVY, TEAL, GOLD, MUTED, RED = "#10263D", "#2E7A72", "#B08D4F", "#5B6670", "#B3261E"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#C9CED4", "axes.labelcolor": NAVY,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titleweight": "bold", "axes.titlecolor": NAVY,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    Image.open(b).save(OUT / f"{name}.webp", "WEBP", quality=86, method=6)
    print("wrote", name)


def early_stopping():
    """Same task and model as the dl-w2-l3 exercise."""
    torch.manual_seed(0)
    x = torch.rand(225, 1) * 6 - 3; y = torch.sin(x) + 0.5 * torch.randn_like(x)
    Xtr, ytr, Xva, yva = x[:25], y[:25], x[25:], y[25:]
    model = nn.Sequential(nn.Linear(1, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 1))
    opt = torch.optim.Adam(model.parameters(), lr=1e-2); loss_fn = nn.MSELoss()
    tr, va, E, PAT = [], [], 600, 20
    for _ in range(E):
        model.train(); opt.zero_grad(); loss_fn(model(Xtr), ytr).backward(); opt.step()
        model.eval()
        with torch.no_grad():
            tr.append(loss_fn(model(Xtr), ytr).item()); va.append(loss_fn(model(Xva), yva).item())
    best, stop, wait = 0, E - 1, 0           # replay the EarlyStopping rule from the lesson
    for i in range(1, E):
        if va[i] < va[best]:
            best, wait = i, 0
        else:
            wait += 1
            if wait >= PAT:
                stop = i
                break
    ep = np.arange(1, E + 1)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ep, tr, color=TEAL, lw=2, label="training loss")
    ax.plot(ep, va, color=NAVY, lw=2, label="validation loss")
    ax.axvline(best + 1, color=GOLD, ls="--"); ax.axvline(stop + 1, color=RED, ls=":")
    ax.annotate(f"best epoch {best + 1}: weights restored", (best + 1, va[best]), xytext=(110, 1.25),
                color=GOLD, fontsize=9.5, arrowprops=dict(arrowstyle="->", color=GOLD))
    ax.annotate(f"no improvement for {PAT} epochs → stop at {stop + 1}", (stop + 1, va[stop]), xytext=(110, 0.85),
                color=RED, fontsize=9.5, arrowprops=dict(arrowstyle="->", color=RED))
    ax.set_yscale("log"); ax.set_xlabel("epoch"); ax.set_ylabel("MSE (log scale)")
    ax.set_title("Early stopping: training loss keeps falling, validation loss turns up"); ax.legend(frameon=False, loc="lower left")
    save(fig, "early-stopping")


def imbalance():
    """Same data and models as the dl-w6-l1 exercise."""
    from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler
    torch.manual_seed(42)
    y = torch.cat([torch.zeros(900), torch.ones(100)]).long()
    X = torch.randn(1000, 10); X[y == 1] += 0.8
    ds = TensorDataset(X, y)
    res = {}
    for label, make in [("plain loader", lambda: DataLoader(ds, batch_size=64, shuffle=True)),
                        ("weighted sampler", lambda: DataLoader(ds, batch_size=64, sampler=WeightedRandomSampler(torch.where(y == 1, 1 / 100, 1 / 900), 1000)))]:
        torch.manual_seed(0)
        m = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 2)); opt = torch.optim.Adam(m.parameters())
        for _ in range(10):
            for xb, yb in make():
                opt.zero_grad(); nn.functional.cross_entropy(m(xb), yb).backward(); opt.step()
        with torch.no_grad():
            p = m(X).argmax(1)
        res[label] = ((p[y == 1] == 1).float().mean().item(), (y[p == 1] == 1).float().mean().item() if (p == 1).any() else 0.0,
                      (p == y).float().mean().item())
    fig, ax = plt.subplots(figsize=(8, 4))
    names = ["recall (class 1)", "precision (class 1)", "accuracy"]
    xs = np.arange(3)
    for i, (label, vals) in enumerate(res.items()):
        bars = ax.bar(xs + (i - 0.5) * 0.36, vals, 0.34, color=[MUTED, TEAL][i], label=label)
        ax.bar_label(bars, fmt="%.2f", fontsize=9, color=NAVY)
    ax.set_xticks(xs, names); ax.set_ylim(0, 1.1); ax.legend(frameon=False, loc="upper center", ncol=2)
    ax.set_title("90 / 10 data: the sampler trades precision for far higher recall")
    save(fig, "imbalance-sampler")
    return res


def optuna_trials():
    """Same search as the dl-w6-l4 code (30 trials, TPE seed 42, median pruner)."""
    import optuna
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    X, y = load_digits(return_X_y=True)
    Xtr, Xva, ytr, yva = train_test_split(X / 16.0, y, test_size=0.25, random_state=0, stratify=y)
    Xtr, Xva = torch.tensor(Xtr, dtype=torch.float32), torch.tensor(Xva, dtype=torch.float32)
    ytr, yva = torch.tensor(ytr), torch.tensor(yva)
    curves = {}

    def objective(trial):
        lr = trial.suggest_float("lr", 1e-4, 1e-1, log=True); wd = trial.suggest_float("weight_decay", 1e-6, 1e-2, log=True)
        dropout = trial.suggest_float("dropout", 0.0, 0.5); hidden = trial.suggest_categorical("hidden_dim", [32, 64, 128])
        n_layers = trial.suggest_int("n_layers", 1, 3)
        torch.manual_seed(trial.number)
        layers, d = [], 64
        for _ in range(n_layers):
            layers += [nn.Linear(d, hidden), nn.ReLU(), nn.Dropout(dropout)]; d = hidden
        model = nn.Sequential(*layers, nn.Linear(d, 10)); opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
        curves[trial.number] = []
        for epoch in range(40):
            model.train(); opt.zero_grad(); nn.functional.cross_entropy(model(Xtr), ytr).backward(); opt.step()
            model.eval()
            with torch.no_grad():
                v = nn.functional.cross_entropy(model(Xva), yva).item()
            curves[trial.number].append(v); trial.report(v, epoch)
            if trial.should_prune():
                raise optuna.TrialPruned()
        return v

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=42),
                                pruner=optuna.pruners.MedianPruner(n_warmup_steps=10))
    study.optimize(objective, n_trials=30)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for t in study.trials:
        c = curves[t.number]
        pruned = t.state == optuna.trial.TrialState.PRUNED
        best = t.number == study.best_trial.number
        ax.plot(range(1, len(c) + 1), c, color=GOLD if best else (MUTED if pruned else TEAL),
                lw=2.6 if best else 1, alpha=1 if best else 0.55, zorder=3 if best else 1)
    ax.plot([], [], color=TEAL, label="completed trial"); ax.plot([], [], color=MUTED, label="pruned early")
    ax.plot([], [], color=GOLD, lw=2.6, label=f"best (val loss {study.best_value:.3f})")
    ax.set_yscale("log"); ax.set_xlabel("epoch"); ax.set_ylabel("validation loss (log)")
    n_pruned = sum(t.state == optuna.trial.TrialState.PRUNED for t in study.trials)
    ax.set_title(f"30 Optuna trials: {n_pruned} stopped early by the median pruner"); ax.legend(frameon=False)
    save(fig, "optuna-trials")
    return study.best_value, n_pruned


def fairness():
    """Same synthetic data as the fairness_audit demo in dl-w7-l4."""
    rng = np.random.default_rng(0)
    n = 2000
    group = rng.choice(["A", "B"], n, p=[0.7, 0.3])
    y_true = rng.binomial(1, np.where(group == "A", 0.3, 0.2))
    y_prob = np.clip(0.3 + 0.4 * y_true + rng.normal(0, np.where(group == "A", 0.15, 0.25)), 0, 1)
    y_pred = (y_prob >= 0.5).astype(int)
    rows = {}
    for g in ["A", "B"]:
        m = group == g
        t, p = y_true[m], y_pred[m]
        rows[g] = ((p[t == 1] == 1).mean(), (p[t == 0] == 1).mean())
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = np.arange(2)
    for i, g in enumerate(rows):
        bars = ax.bar(xs + (i - 0.5) * 0.36, rows[g], 0.34, color=[NAVY, GOLD][i], label=f"group {g}")
        ax.bar_label(bars, fmt="%.3f", fontsize=9, color=NAVY)
    ax.set_xticks(xs, ["true-positive rate (recall)", "false-positive rate"]); ax.set_ylim(0, 1)
    ax.set_title("Same threshold, different error rates: equalised odds fails"); ax.legend(frameon=False)
    save(fig, "fairness-rates")
    return rows


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    early_stopping()
    print(imbalance())
    print(optuna_trials())
    print(fairness())
