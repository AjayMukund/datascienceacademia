"""Generative AI — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/genai_course.py            content + notebooks + SQL
    python tools/course_enhancements/genai_course.py --sql-only

Idempotent. Writes:
  content/lessons/genai-content.js     new exercises, diagrams, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/genai/week-N.ipynb  one practice notebook per week
  admin/seed-genai-course.html         updated lesson titles + a note that the quizzes now come from SQL
  docs/private/sql/genai-course.sql    3 lesson titles + 80 quiz questions with explanations (owner pastes into Supabase)
Order: fix scripts → tools/diagrams/genai_course.py → this script →
       tools/lesson_runner.py genai-content.js --fix --add-out --charts-dir assets/lessons/genai/charts
       --prelude tools/curation/preludes/dl_prelude.py   (E:\\dsa-scratch\\dlvenv python)
This course's content file has no lesson titles — titles live in the seed page and the database.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "genai-content.js"
COURSE = "Generative AI"
PREFIX = "genai"
D = "assets/lessons/genai/diagrams/"
C = "assets/lessons/genai/charts/"
LESSON_TITLES = {
    "genai-w1-l5": "The Generative AI Landscape in 2026",
    "genai-w7-l1": "Text-to-Image APIs — OpenAI GPT Image, Stability AI & FLUX",
    "genai-w7-l4": "Vision-Language Models — BLIP-2, Open VLMs & Frontier APIs",
}

# ── New exercises for the 36 lessons that had none ──────────────────────────────────────────────────────────
HINT = "Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's."
X = lambda title, body, solution: {"type": "exercise", "title": title, "body": body, "hint": HINT, "solution": solution.strip("\n")}
MNIST_10K = """import torch
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, Subset

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(Subset(datasets.MNIST('./data', train=True, download=True, transform=tf), range(10000)), batch_size=128, shuffle=True)
test = torch.stack([datasets.MNIST('./data', train=False, download=True, transform=tf)[i][0] for i in range(1000)])
"""
EXERCISES = {
    "genai-w1-l1": X("A classifier and a generator on the same data",
        "Use scikit-learn's make_moons. LogisticRegression learns P(y|x); GaussianMixture learns P(x) — so it can both sample new points (.sample) and score how likely a point is (.score).",
        r'''
import numpy as np
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.mixture import GaussianMixture

X, y = make_moons(1000, noise=0.08, random_state=0)

# Discriminative: learns P(y | x) — it can label points, but not create them
clf = LogisticRegression().fit(X, y)
print(f"classifier accuracy: {clf.score(X, y):.1%}")

# Generative: learns P(x) — it can create points AND say how typical a point is
gmm = GaussianMixture(n_components=10, random_state=0).fit(X)
new_points, _ = gmm.sample(5)
print("5 brand-new points:\n", new_points.round(2))
outlier = np.array([[0.5, 2.0]])
print(f"log-density of a real point: {gmm.score(X[:1]):.2f}   of an outlier at (0.5, 2.0): {gmm.score(outlier):.2f}")
'''),
    "genai-w1-l2": X("How many latent dimensions do digits need?",
        "Run PCA on scikit-learn's 8×8 digits (64 pixels) and look at the cumulative explained variance. PCA is a linear 'autoencoder' — it shows the manifold idea without any training.",
        r'''
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

X = load_digits().data                       # 1,797 images × 64 pixels (values 0–16)
cum = np.cumsum(PCA().fit(X).explained_variance_ratio_)
for k in (2, 5, 10, 20, 30):
    print(f"{k:>2} latent dimensions keep {cum[k - 1]:.0%} of the variance")
print("dimensions needed for 90%:", int(np.argmax(cum >= 0.9)) + 1, "of 64")

pca10 = PCA(10).fit(X)
recon = pca10.inverse_transform(pca10.transform(X[:5]))
print(f"mean absolute pixel error when rebuilt from 10 numbers: {np.abs(recon - X[:5]).mean():.2f} (on a 0–16 scale)")
'''),
    "genai-w1-l3": X("The smallest autoregressive generator",
        "Count which character follows which in a list of city names (a bigram model), turn the counts into probabilities, then sample one character at a time. Because it multiplies conditional probabilities, it also gives an exact likelihood for any word.",
        r'''
import numpy as np

names = ["chennai", "mumbai", "delhi", "kolkata", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "bhopal",
         "patna", "vadodara", "ludhiana", "agra", "nashik", "madurai", "rajkot", "meerut", "varanasi", "srinagar",
         "amritsar", "ranchi", "coimbatore", "vijayawada", "jodhpur", "raipur", "kota", "guwahati", "mysuru", "salem",
         "tiruppur", "erode", "vellore", "thanjavur", "tirunelveli"]
vocab = ["^"] + sorted(set("".join(names))) + ["$"]          # ^ = start, $ = end
idx = {c: i for i, c in enumerate(vocab)}
counts = np.ones((len(vocab), len(vocab)))                     # add-one smoothing
for n in names:
    seq = "^" + n + "$"
    for a, b in zip(seq, seq[1:]):
        counts[idx[a], idx[b]] += 1
counts[:, idx["^"]] = 0                                        # nothing can lead back to the start token
P = counts / counts.sum(1, keepdims=True)                      # P(next char | current char)

rng = np.random.default_rng(1)
def sample(max_len=14):
    out, c = "", "^"
    while len(out) < max_len:
        c = vocab[rng.choice(len(vocab), p=P[idx[c]])]
        if c == "$":
            break
        out += c
    return out

def log_likelihood(word):
    seq = "^" + word + "$"
    return sum(np.log(P[idx[a], idx[b]]) for a, b in zip(seq, seq[1:]))

print("generated:", [sample() for _ in range(8)])
for w in ["madurai", "nanpur", "ooooo"]:
    print(f"log P({w!r}) = {log_likelihood(w):.1f}")
print("A bigram model only sees one letter of context — that is why its names look odd, and why a short made-up")
print("word like 'nanpur' can score higher than a real city. Longer context (Transformers) fixes this.")
'''),
    "genai-w1-l4": X("See the Inception Score's blind spot",
        "IS = exp(mean KL(p(y|x) ‖ p(y))). Build p(y|x) matrices by hand: sharp predictions spread over all classes, sharp predictions all in ONE class, and flat (unrecognisable) predictions.",
        r'''
import numpy as np

def inception_score(p_yx):
    p_y = p_yx.mean(0, keepdims=True)                            # marginal class distribution
    kl = (p_yx * (np.log(p_yx) - np.log(p_y))).sum(1)
    return float(np.exp(kl.mean()))

rng = np.random.default_rng(0)
K, N = 10, 1000
def sharp(classes):
    p = np.full((N, K), 0.01)
    p[np.arange(N), classes] = 0.91                              # rows sum to 1
    return p

print(f"sharp, all 10 classes:   IS = {inception_score(sharp(rng.integers(0, K, N))):.2f}")
print(f"sharp, all one class:    IS = {inception_score(sharp(np.full(N, 3))):.2f}")
print(f"unrecognisable (flat):   IS = {inception_score(np.full((N, K), 1 / K)):.2f}")
print("Note: the first score is the same whether the images inside each class are all different or all identical —")
print("IS only sees which class an image looks like, never the variety within a class, and never looks at real data.")
'''),
    "genai-w2-l1": X("Choose the bottleneck size",
        "Train the same autoencoder with bottlenecks of 2, 8, 32 and 128 for 3 epochs on 10,000 MNIST digits and compare the test reconstruction error. Where do the returns flatten out?",
        MNIST_10K + r'''
def make_ae(k):
    return nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, k),     # encoder → k numbers
                         nn.Linear(k, 256), nn.ReLU(), nn.Linear(256, 784), nn.Sigmoid())     # decoder

for k in (2, 8, 32, 128):
    torch.manual_seed(0)
    ae = make_ae(k)
    opt = torch.optim.Adam(ae.parameters(), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            loss = ((ae(x) - x.view(-1, 784)) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        mse = ((ae(test) - test.view(-1, 784)) ** 2).mean()
    print(f"bottleneck {k:>3}: test MSE {mse:.4f}")
'''),
    "genai-w2-l2": X("An overcomplete sparse autoencoder",
        "Use a 1,024-unit code (bigger than the 784 pixels) and add λ·mean|h| to the loss. Compare λ = 0, 0.001 and 0.01: reconstruction error and the share of code units that are active (> 0.001) per image.",
        MNIST_10K + r'''
def train(l1):
    torch.manual_seed(0)
    enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 1024), nn.ReLU())       # overcomplete: 1,024 > 784
    dec = nn.Sequential(nn.Linear(1024, 784), nn.Sigmoid())
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            h = enc(x)
            loss = ((dec(h) - x.view(-1, 784)) ** 2).mean() + l1 * h.abs().mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        h = enc(test)
        mse = ((dec(h) - test.view(-1, 784)) ** 2).mean()
    return mse.item(), (h > 1e-3).float().mean().item()

for l1 in (0.0, 1e-3, 1e-2):
    mse, active = train(l1)
    print(f"λ = {l1:<6} test MSE {mse:.4f}   active units per image {active:6.1%}")
'''),
    "genai-w2-l3": X("The β-VAE trade-off",
        "Train the lesson's VAE (latent 10) for 3 epochs on 10,000 digits with β = 0.5, 1 and 4. Report the test reconstruction term and the KL term per image. Which way does each move as β grows?",
        MNIST_10K + r'''
import torch.nn.functional as F

class VAE(nn.Module):
    def __init__(self, k=10):
        super().__init__()
        self.enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 400), nn.ReLU())
        self.mu, self.logvar = nn.Linear(400, k), nn.Linear(400, k)
        self.dec = nn.Sequential(nn.Linear(k, 400), nn.ReLU(), nn.Linear(400, 784), nn.Sigmoid())
    def forward(self, x):
        h = self.enc(x); mu, logvar = self.mu(h), self.logvar(h)
        z = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)
        return self.dec(z), mu, logvar

def terms(model, x):
    recon, mu, logvar = model(x)
    rec = F.binary_cross_entropy(recon, x.view(-1, 784), reduction='sum') / len(x)
    kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp()) / len(x)
    return rec, kl

for beta in (0.5, 1.0, 4.0):
    torch.manual_seed(0)
    vae = VAE()
    opt = torch.optim.Adam(vae.parameters(), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            rec, kl = terms(vae, x)
            loss = rec + beta * kl
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        rec, kl = terms(vae, test)
    print(f"β = {beta}: reconstruction {rec:6.1f}   KL {kl:5.1f}  (per image)")
'''),
    "genai-w2-l4": X("Map the latent space by digit",
        "Train a 2-D VAE for 3 epochs, encode 2,000 test digits to their means μ, and scatter them coloured by label. Which digits overlap — and do those pairs look alike?",
        r'''
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=tf), batch_size=128, shuffle=True)
test = datasets.MNIST('./data', train=False, download=True, transform=tf)

enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 512), nn.ReLU())
mu_l, lv_l = nn.Linear(512, 2), nn.Linear(512, 2)
dec = nn.Sequential(nn.Linear(2, 512), nn.ReLU(), nn.Linear(512, 784), nn.Sigmoid())
params = [p for m in (enc, mu_l, lv_l, dec) for p in m.parameters()]
opt = torch.optim.Adam(params, lr=1e-3)
for epoch in range(3):
    for x, _ in loader:
        h = enc(x); mu, logvar = mu_l(h), lv_l(h)
        recon = dec(mu + torch.exp(0.5 * logvar) * torch.randn_like(mu))
        loss = F.binary_cross_entropy(recon, x.view(-1, 784), reduction='sum') - 0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        opt.zero_grad(); loss.backward(); opt.step()

xs = torch.stack([test[i][0] for i in range(2000)]); ys = torch.tensor([test[i][1] for i in range(2000)])
with torch.no_grad():
    mu = mu_l(enc(xs))
for d in range(10):
    c = mu[ys == d].mean(0)
    print(f"digit {d}: centre ({c[0]:+.2f}, {c[1]:+.2f})")
plt.figure(figsize=(6, 5))
sc = plt.scatter(mu[:, 0], mu[:, 1], c=ys, cmap="tab10", s=4)
plt.colorbar(sc, label="digit"); plt.xlabel("μ₁"); plt.ylabel("μ₂"); plt.title("2,000 test digits in the VAE's latent space")
plt.show()
'''),
    "genai-w2-l5": X("Dead codes in a codebook",
        "Quantise 10,000 encoder vectors with a 512-entry codebook initialised (a) in one far-away corner and (b) from real encoder outputs. Count how many codes are ever used, then run a few k-means updates on (a). Do unused codes ever recover?",
        r'''
import torch

torch.manual_seed(0)
z_e = torch.randn(10000, 16)                          # stand-in encoder outputs

def used(codebook):
    return len(torch.cdist(z_e, codebook).argmin(1).unique())

corner = torch.rand(512, 16) * 0.01 + 3.0             # every code starts far from the data
from_data = z_e[torch.randperm(len(z_e))[:512]].clone()
print(f"codes used — corner init: {used(corner)}/512   data init: {used(from_data)}/512")

cb = corner.clone()
for _ in range(10):                                   # k-means / EMA-style updates move only the chosen codes
    idx = torch.cdist(z_e, cb).argmin(1)
    for k in idx.unique():
        cb[k] = z_e[idx == k].mean(0)
print(f"after 10 k-means updates of the corner init: {used(cb)}/512 — codes that are never chosen never move")
'''),
    "genai-w3-l1": X("The optimal discriminator, numerically",
        "For a fixed generator the best discriminator is D*(x) = p_data(x) / (p_data(x) + p_g(x)). On a grid, compute D* and the value V(D*, G) for p_data = N(0, 1) and p_g = N(shift, 1). Check that V = 2·JS − log 4.",
        r'''
import numpy as np
from scipy.stats import norm

x = np.linspace(-10, 12, 44001)
dx = x[1] - x[0]
p_data = norm.pdf(x, 0, 1)
for shift in (0.0, 1.0, 3.0):
    p_g = norm.pdf(x, shift, 1)
    D = p_data / (p_data + p_g)                       # the best possible discriminator
    V = (p_data * np.log(D) + p_g * np.log(1 - D)).sum() * dx
    m = (p_data + p_g) / 2
    js = 0.5 * (p_data * np.log(p_data / m)).sum() * dx + 0.5 * (p_g * np.log(p_g / m)).sum() * dx
    print(f"generator mean {shift}: D*(0) = {D[np.argmin(abs(x))]:.2f}   V(D*, G) = {V:.3f}   2·JS − log 4 = {2 * js - np.log(4):.3f}")
print("When the generator is perfect (shift 0), D* = 0.5 everywhere and V reaches its minimum −log 4 ≈ −1.386.")
'''),
    "genai-w3-l2": X("Measure the saturation problem",
        "Take discriminator logits from −8 to 2 for fake images. With autograd, compare the gradient of the saturating loss log(1 − D) with the non-saturating loss −log D. Which one is useful when D easily spots fakes?",
        r'''
import torch

logits = torch.tensor([-8.0, -4.0, -2.0, 0.0, 2.0], requires_grad=True)     # D's raw scores for fake images
D = torch.sigmoid(logits)
g_sat, = torch.autograd.grad(torch.log(1 - D).sum(), logits)                  # G minimises log(1 − D(G(z)))
g_ns, = torch.autograd.grad((-torch.log(torch.sigmoid(logits))).sum(), logits)  # G minimises −log D(G(z))
for d, a, b in zip(D.detach(), g_sat, g_ns):
    print(f"D(G(z)) = {d:.4f}:  saturating gradient {a:+.4f}   non-saturating gradient {b:+.4f}")
print("Early in training D(G(z)) ≈ 0: the saturating gradient is almost zero, the non-saturating one is about −1.")
'''),
    "genai-w3-l3": X("Design a DCGAN generator for 32×32",
        "Output size of ConvTranspose2d = (in − 1)·stride − 2·padding + kernel. Work out the sizes first, then build the network for CIFAR-sized 32×32×3 images and check with a forward pass.",
        r'''
import torch
import torch.nn as nn

def convT_out(size, k, s, p):
    return (size - 1) * s - 2 * p + k

size = 1
for k, s, p in [(4, 1, 0), (4, 2, 1), (4, 2, 1), (4, 2, 1)]:
    size = convT_out(size, k, s, p)
    print("→", size)

def up(i, o, k=4, s=2, p=1):
    return [nn.ConvTranspose2d(i, o, k, s, p, bias=False), nn.BatchNorm2d(o), nn.ReLU(True)]

G = nn.Sequential(*up(100, 256, 4, 1, 0), *up(256, 128), *up(128, 64),
                  nn.ConvTranspose2d(64, 3, 4, 2, 1, bias=False), nn.Tanh())
out = G(torch.randn(2, 100, 1, 1))
print("output:", tuple(out.shape), f"— {sum(p.numel() for p in G.parameters()) / 1e6:.2f}M parameters")
'''),
    "genai-w3-l4": X("What weight clipping does to a critic",
        "Train a small 2-D critic with the original WGAN recipe (RMSprop, clip every weight to ±0.01) on real = N((3,3), I) vs fake = N(0, I). Afterwards, what share of the weights sit at the clipping boundary, and how does the critic's W₁ estimate compare with the true value √18 ≈ 4.24?",
        r'''
import torch
import torch.nn as nn

torch.manual_seed(0)
critic = nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 1))
opt = torch.optim.RMSprop(critic.parameters(), lr=5e-4)
c = 0.01
for step in range(2000):
    real, fake = torch.randn(256, 2) + 3, torch.randn(256, 2)
    loss = critic(fake).mean() - critic(real).mean()
    opt.zero_grad(); loss.backward(); opt.step()
    for p in critic.parameters():
        p.data.clamp_(-c, c)                          # the original WGAN's Lipschitz "fix"

weights = torch.cat([p.data.flatten() for p in critic.parameters() if p.dim() > 1])
print(f"share of weights pinned at ±{c}: {(weights.abs() > 0.99 * c).float().mean():.0%}")
print(f"critic's W₁ estimate: {-loss.item():.4f}   (true W₁ = {18 ** 0.5:.2f})")
print("Clipping pushes weights to the boundary and shrinks the critic to a tiny scale — WGAN-GP's penalty avoids both.")
'''),
    "genai-w4-l1": X("Build a projection discriminator",
        "Output = ψ(φ(x)) + ⟨embed(y), φ(x)⟩: the first term asks \"is it realistic?\", the inner product asks \"does it match class y?\". Check that the same images get different scores for different labels.",
        r'''
import torch
import torch.nn as nn

class ProjectionD(nn.Module):
    def __init__(self, n_classes=10, feat=128):
        super().__init__()
        self.phi = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.LeakyReLU(0.2), nn.Linear(256, feat), nn.LeakyReLU(0.2))
        self.psi = nn.Linear(feat, 1)                 # unconditional realism score
        self.embed = nn.Embedding(n_classes, feat)    # one vector per class
    def forward(self, x, y):
        h = self.phi(x)
        return self.psi(h).squeeze(1) + (self.embed(y) * h).sum(1)

torch.manual_seed(0)
D = ProjectionD()
x = torch.randn(4, 1, 28, 28)
print("scores as digit 3:", D(x, torch.full((4,), 3)).detach().numpy().round(3))
print("scores as digit 7:", D(x, torch.full((4,), 7)).detach().numpy().round(3))
print(f"parameters: {sum(p.numel() for p in D.parameters()):,}")
'''),
    "genai-w4-l2": X("Where does \"70×70\" come from?",
        "Receptive field: start at 1; for each layer add (kernel − 1) × jump, then multiply jump by the stride. Compute it for the PatchGAN's five 4×4 convolutions (strides 2, 2, 2, 1, 1), then for a 3-layer version.",
        r'''
def receptive_field(layers):
    rf, jump = 1, 1
    for k, s in layers:
        rf += (k - 1) * jump
        jump *= s
    return rf

patchgan = [(4, 2), (4, 2), (4, 2), (4, 1), (4, 1)]
print("70×70 PatchGAN:", receptive_field(patchgan), "pixels")
print("one fewer stride-2 layer:", receptive_field([(4, 2), (4, 2), (4, 1), (4, 1)]), "pixels")
print("three stride-2 layers only:", receptive_field([(4, 2), (4, 2), (4, 2)]), "pixels")

size = 256                                            # output grid for a 256×256 input
for k, s in patchgan:
    size = (size + 2 * 1 - k) // s + 1                # padding 1 on every layer
print(f"256×256 input → {size}×{size} patch scores")
'''),
    "genai-w4-l3": X("CycleGAN's image history buffer",
        "Write ImagePool(size=50): fill it with the first 50 fakes; after that, return a stored fake (and keep the new one) half the time, otherwise return the new fake. Tag each fake with the step that made it to see what the discriminator trains on.",
        r'''
import random
import torch

class ImagePool:
    def __init__(self, size=50):
        self.size, self.images = size, []
    def query(self, batch):
        out = []
        for img in batch:
            img = img.unsqueeze(0)
            if len(self.images) < self.size:          # still filling up
                self.images.append(img); out.append(img)
            elif random.random() < 0.5:               # swap: return an old fake, store the new one
                i = random.randrange(self.size)
                out.append(self.images[i].clone()); self.images[i] = img
            else:
                out.append(img)
        return torch.cat(out)

random.seed(0)
pool = ImagePool(50)
for step in range(100):
    used = pool.query(torch.full((4, 1), float(step)))   # 4 "fake images" tagged with their step
print("steps that produced the fakes D sees at step 99:", used.flatten().int().tolist())
'''),
    "genai-w4-l4": X("The truncation trick on a toy mapping network",
        "Make an 8-layer MLP 'mapping network', map 10,000 random z to w, compute the average w̄, then truncate w' = w̄ + ψ(w − w̄) for ψ = 1, 0.7, 0.5 and 0. How does the spread change?",
        r'''
import torch
import torch.nn as nn

torch.manual_seed(0)
mapping = nn.Sequential(*[m for _ in range(8) for m in (nn.Linear(64, 64), nn.LeakyReLU(0.2))])
with torch.no_grad():
    w = mapping(torch.randn(10000, 64))
    w_avg = w.mean(0)
    for psi in (1.0, 0.7, 0.5, 0.0):
        w_t = w_avg + psi * (w - w_avg)
        print(f"ψ = {psi}: mean distance from w̄ = {(w_t - w_avg).norm(dim=1).mean():.4f}")
print("ψ scales every w towards the average: less diversity, fewer odd samples. ψ = 0 gives the 'average face'.")
'''),
    "genai-w4-l5": X("Why PSNR prefers blur",
        "Downscale a 256×256 photo to 64×64, upscale it back with nearest, bilinear, bicubic and Lanczos, and score each against the original with PSNR and SSIM (skimage.metrics). Then reflect: why do GAN upscalers often score lower PSNR yet look sharper?",
        r'''
import numpy as np
from PIL import Image
from skimage import data
from skimage.metrics import peak_signal_noise_ratio as psnr, structural_similarity as ssim

hr = Image.fromarray(data.chelsea()).crop((90, 0, 346, 256))
lr = hr.resize((64, 64), Image.BICUBIC)
ref = np.asarray(hr)
for name, method in [("nearest", Image.NEAREST), ("bilinear", Image.BILINEAR), ("bicubic", Image.BICUBIC), ("lanczos", Image.LANCZOS)]:
    up = np.asarray(lr.resize((256, 256), method))
    print(f"{name:<9} PSNR {psnr(ref, up):5.2f} dB   SSIM {ssim(ref, up, channel_axis=2):.3f}")
print("PSNR rewards the pixel-wise average of all plausible details — a blur. A GAN invents ONE plausible texture,")
print("which looks real but rarely matches the exact original pixels, so its PSNR is often lower.")
'''),
    "genai-w5-l1": X("When is half the signal gone?",
        "Compute ᾱ_t for the linear (1e-4 → 0.02) and cosine schedules with T = 1000. Find the first t where ᾱ_t < 0.5 and where ᾱ_t < 0.1, and the final ᾱ_T.",
        r'''
import math
import torch

T = 1000
linear = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
s = 0.008
f = torch.cos((torch.arange(T + 1) / T + s) / (1 + s) * math.pi / 2) ** 2
cosine = (f[1:] / f[0]).clamp(min=1e-5)
for name, ab in [("linear", linear), ("cosine", cosine)]:
    half = int((ab < 0.5).nonzero()[0])
    tenth = int((ab < 0.1).nonzero()[0])
    print(f"{name:<7}: ᾱ < 0.5 from t = {half:>3},  ᾱ < 0.1 from t = {tenth:>3},  ᾱ_T = {ab[-1]:.5f}")
print("The linear schedule spends many steps on almost-pure noise; the cosine schedule spreads the work more evenly.")
'''),
    "genai-w5-l2": X("Why noise prediction is hard at large t",
        "Noise an image to x_t, then rebuild x₀ from x_t and the noise: x̂₀ = (x_t − √(1−ᾱ_t)·ε̂) / √ᾱ_t. With the true ε it is exact; now add a 10% error to ε̂ and see how the x₀ error grows with t.",
        r'''
import torch

T = 1000
alpha_bars = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
torch.manual_seed(0)
x0 = torch.rand(1, 3, 16, 16) * 2 - 1
eps = torch.randn_like(x0)
eps_err = 0.1 * torch.randn_like(eps)                  # a model that is 10% off
for t in (50, 300, 600, 900, 999):
    ab = alpha_bars[t]
    xt = ab.sqrt() * x0 + (1 - ab).sqrt() * eps
    perfect = (xt - (1 - ab).sqrt() * eps) / ab.sqrt()
    noisy = (xt - (1 - ab).sqrt() * (eps + eps_err)) / ab.sqrt()
    print(f"t = {t:>3}: perfect ε → exact x₀: {torch.allclose(perfect, x0, atol=1e-4)}   "
          f"10% ε error → x₀ error {(noisy - x0).abs().mean():.3f}  (amplified ×{((1 - ab) / ab).sqrt():.1f})")
print("That is why samplers take many small steps instead of jumping straight from x_T to x₀.")
'''),
    "genai-w5-l3": X("Check the score of a Gaussian",
        "For N(μ, σ²) the score is −(x − μ)/σ². Verify it with autograd on log_prob, then check the denoising target: for x̃ = x + σ·ε the score of the noise kernel is −ε/σ.",
        r'''
import torch

mu, sigma = 2.0, 0.5
x = torch.linspace(-1, 5, 7, requires_grad=True)
log_p = torch.distributions.Normal(mu, sigma).log_prob(x).sum()
score, = torch.autograd.grad(log_p, x)
print("autograd score:  ", score.numpy().round(2))
print("formula −(x−μ)/σ²:", (-(x.detach() - mu) / sigma ** 2).numpy().round(2))

torch.manual_seed(0)
x0, s = torch.tensor([1.0]), 0.3
e = torch.randn(1)
x_noisy = (x0 + s * e).requires_grad_(True)
kernel_score, = torch.autograd.grad(torch.distributions.Normal(x0, s).log_prob(x_noisy).sum(), x_noisy)
print(f"score of the noise kernel {kernel_score.item():.4f} = −ε/σ {(-e / s).item():.4f}")
'''),
    "genai-w5-l4": X("DDIM with a perfect model",
        "If the whole 'dataset' is one point x*, the ideal noise prediction is known exactly: ε(x_t, t) = (x_t − √ᾱ_t·x*) / √(1−ᾱ_t). Run DDIM with 100, 10 and 2 steps from the same noise. Where does it land, and is it deterministic?",
        r'''
import torch

T = 1000
alpha_bars = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
target = torch.tensor([1.0, -1.0])

def oracle(x, t):                                     # the perfect noise predictor for a one-point dataset
    return (x - alpha_bars[t].sqrt() * target) / (1 - alpha_bars[t]).sqrt()

def ddim(x, steps):
    ts = torch.linspace(T - 1, 0, steps).long()
    for i, t in enumerate(ts):
        eps = oracle(x, t)
        x0 = (x - (1 - alpha_bars[t]).sqrt() * eps) / alpha_bars[t].sqrt()
        if i == len(ts) - 1:
            return x0
        nxt = ts[i + 1]
        x = alpha_bars[nxt].sqrt() * x0 + (1 - alpha_bars[nxt]).sqrt() * eps
    return x

torch.manual_seed(0)
noise = torch.randn(3, 2)
for steps in (100, 10, 2):
    print(f"{steps:>3} steps →", ddim(noise.clone(), steps).numpy().round(4).tolist())
print("same noise twice → identical result:", torch.equal(ddim(noise.clone(), 10), ddim(noise.clone(), 10)))
'''),
    "genai-w6-l1": X("Latent sizes across model generations",
        "For each model compute the latent shape and the compression ratio: SD 1.5 at 512 and 768 px (8× downsampling, 4 channels), SDXL at 1024 px (8×, 4 channels), SD 3.5 / FLUX at 1024 px (8×, 16 channels). Also print the number of spatial positions attention has to cover.",
        r'''
configs = [("SD 1.5", 512, 8, 4), ("SD 1.5 at 768", 768, 8, 4), ("SDXL", 1024, 8, 4), ("SD 3.5 / FLUX", 1024, 8, 16)]
for name, px, f, ch in configs:
    lat = px // f
    ratio = px * px * 3 / (lat * lat * ch)
    print(f"{name:<14} {px}×{px}×3 → {lat}×{lat}×{ch}   {ratio:4.0f}× fewer numbers   {lat * lat:>6,} positions for attention")
print("More latent channels keep more detail (better text and faces) at the cost of a less compressed latent.")
'''),
    "genai-w6-l2": X("What happens after 77 tokens?",
        "Load the CLIP tokenizer Stable Diffusion 1.x uses (openai/clip-vit-large-patch14), tokenise a long prompt, and print which words fall beyond the 77-token limit and are silently ignored.",
        r'''
from transformers import CLIPTokenizer

tok = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")
prompt = ("a highly detailed digital painting of an ancient library carved into a mountain, warm candle light, "
          "towering shelves of leather books, a spiral staircase, floating dust in sunbeams, a sleeping orange cat "
          "on a reading desk, intricate wood carvings, volumetric lighting, cinematic composition, ultra sharp focus, "
          "rich colours, by a master illustrator, trending art style, 8k resolution, wide angle lens, golden hour glow, "
          "with a small red umbrella leaning against the desk")
ids = tok(prompt).input_ids
print("tokens including start and end:", len(ids))
print("the model never sees:", repr(tok.decode(ids[76:-1])))
print("Put the important words first, or split the prompt (diffusers can encode long prompts in chunks with extra tools).")
'''),
    "genai-w6-l3": X("Prepare a DreamBooth training folder",
        "Write prepare(folder): skip exact duplicates (hash the pixels), warn about small images, centre-crop to a square and resize to 512×512. Test it on a few stand-in photos made from scikit-image's cat picture.",
        r'''
import hashlib
from pathlib import Path
from PIL import Image
from skimage import data

folder = Path("my_subject"); folder.mkdir(exist_ok=True)
cat = data.chelsea()                                        # stand-in for your 5–20 photos of ONE subject
for i, arr in enumerate([cat, cat[:, ::-1], cat[20:280, 60:400], cat, cat[100:280, 150:330]]):
    Image.fromarray(arr.copy()).save(folder / f"photo_{i}.png")

def prepare(folder, out="prepared", size=512, min_side=384):
    out = Path(out); out.mkdir(exist_ok=True)
    seen, notes = {}, []
    for p in sorted(Path(folder).glob("*.png")):
        img = Image.open(p).convert("RGB")
        digest = hashlib.md5(img.tobytes()).hexdigest()
        if digest in seen:
            notes.append(f"{p.name}: duplicate of {seen[digest]} — skipped"); continue
        seen[digest] = p.name
        if min(img.size) < min_side:
            notes.append(f"{p.name}: short side only {min(img.size)} px — will look soft")
        s = min(img.size)
        left, top = (img.width - s) // 2, (img.height - s) // 2
        img.crop((left, top, left + s, top + s)).resize((size, size), Image.LANCZOS).save(out / p.name)
    return notes

for note in prepare(folder):
    print(note)
print("ready:", sorted(p.name for p in Path("prepared").glob("*.png")))
'''),
    "genai-w6-l4": X("Merge two LoRAs into one weight",
        "A LoRA update is ΔW = B·A. Merge two adapters (rank 8 at weight 0.8, rank 4 at weight 0.5) into a plain nn.Linear and check it gives exactly the same output as running the adapters separately. What is the rank of the combined update?",
        r'''
import torch
import torch.nn as nn

torch.manual_seed(0)
base = nn.Linear(64, 64)
A1, B1 = torch.randn(8, 64) * 0.1, torch.randn(64, 8) * 0.1     # LoRA 1, rank 8
A2, B2 = torch.randn(4, 64) * 0.1, torch.randn(64, 4) * 0.1     # LoRA 2, rank 4
x = torch.randn(5, 64)

def with_adapters(x, w1, w2):
    return base(x) + w1 * x @ A1.T @ B1.T + w2 * x @ A2.T @ B2.T

merged = nn.Linear(64, 64)
with torch.no_grad():
    delta = 0.8 * B1 @ A1 + 0.5 * B2 @ A2
    merged.weight.copy_(base.weight + delta)
    merged.bias.copy_(base.bias)
    print("merged layer == base + adapters:", torch.allclose(merged(x), with_adapters(x, 0.8, 0.5), atol=1e-6))
print("rank of the combined update:", torch.linalg.matrix_rank(delta).item(), "(at most 8 + 4)")
print("Merging removes the extra matrix multiplies at inference — but you can no longer change the weights per request.")
'''),
    "genai-w6-l5": X("Make your own ControlNet condition maps",
        "From one photo, make Canny maps with low, medium and high thresholds and report the share of edge pixels; then make a looser 'scribble' map (blur, Canny, dilate). Which would give the model the most freedom?",
        r'''
import numpy as np
import cv2
import matplotlib.pyplot as plt
from skimage import data

gray = cv2.cvtColor(data.chelsea(), cv2.COLOR_RGB2GRAY)
maps = {}
for lo, hi in [(50, 100), (100, 200), (200, 300)]:
    maps[f"Canny {lo}/{hi}"] = cv2.Canny(gray, lo, hi)
soft = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 3), 30, 60)
maps["scribble (blur + dilate)"] = cv2.dilate(soft, np.ones((5, 5), np.uint8))
for name, m in maps.items():
    print(f"{name:<26} {(m > 0).mean():6.1%} edge pixels")

fig, axes = plt.subplots(1, 4, figsize=(14, 3.4))
for ax, (name, m) in zip(axes, maps.items()):
    ax.imshow(m, cmap="gray"); ax.set_title(name, fontsize=10); ax.axis("off")
plt.tight_layout(); plt.show()
'''),
    "genai-w7-l1": X("One function for every image provider",
        "Write generate(prompt, provider) that looks up a provider function in a registry and retries rate-limit errors with exponential backoff and jitter. Test it with a fake provider that fails half the time — no API key needed.",
        r'''
import random
import time

class RateLimited(Exception):
    pass

def with_retries(fn, attempts=5, base_delay=0.05):
    for i in range(attempts):
        try:
            return fn()
        except RateLimited:
            if i == attempts - 1:
                raise
            delay = base_delay * 2 ** i * (1 + random.random())     # exponential backoff + jitter
            print(f"  rate-limited, retrying in {delay:.2f}s")
            time.sleep(delay)

PROVIDERS = {}
def provider(name):
    def register(fn):
        PROVIDERS[name] = fn
        return fn
    return register

@provider("fake")
def fake_generate(prompt, size):
    if random.random() < 0.5:
        raise RateLimited()
    return f"<{size} PNG for {prompt!r}>".encode()

@provider("openai")
def openai_generate(prompt, size):
    import base64
    from openai import OpenAI
    r = OpenAI().images.generate(model="gpt-image-2", prompt=prompt, size=size)
    return base64.b64decode(r.data[0].b64_json)

def generate(prompt, provider="fake", size="1024x1024"):
    return with_retries(lambda: PROVIDERS[provider](prompt, size))

random.seed(3)
print(generate("a red panda coding in a library"))
'''),
    "genai-w7-l2": X("Batch-edit a ComfyUI workflow",
        "Given an API-format workflow (inline below), write helpers that find nodes by class_type and follow the KSampler's links to its positive and negative prompt nodes. Produce three variants with different prompts and seeds — never hard-code node ids.",
        r'''
import copy
import json

workflow = json.loads("""{
 "3": {"class_type": "KSampler", "inputs": {"seed": 1, "steps": 20, "cfg": 7, "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
 "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"}},
 "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 512, "batch_size": 1}},
 "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "a cat", "clip": ["4", 1]}},
 "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["4", 1]}}
}""")

def find(wf, class_type):
    return [k for k, node in wf.items() if node["class_type"] == class_type]

def variant(wf, positive, seed, negative="blurry, low quality"):
    wf = copy.deepcopy(wf)
    sampler = wf[find(wf, "KSampler")[0]]["inputs"]
    wf[sampler["positive"][0]]["inputs"]["text"] = positive     # follow the link, don't guess the id
    wf[sampler["negative"][0]]["inputs"]["text"] = negative
    sampler["seed"] = seed
    return wf

for i, (prompt, seed) in enumerate([("a lighthouse at dawn", 11), ("a lighthouse in a storm", 22), ("a lighthouse at night", 33)]):
    wf = variant(workflow, prompt, seed)
    s = wf[find(wf, "KSampler")[0]]["inputs"]
    print(f"variant {i}: seed {s['seed']}, prompt {wf[s['positive'][0]]['inputs']['text']!r}")
print("original untouched:", workflow["6"]["inputs"]["text"])
'''),
    "genai-w7-l3": X("Zero-shot CIFAR-10 and the prompt template",
        "Classify 500 CIFAR-10 test images with CLIP ViT-B/32 and no training at all. Compare the templates \"{}\", \"a photo of a {}.\" and \"a blurry low-resolution photo of a {}.\" — CIFAR images are 32×32.",
        r'''
import torch
import open_clip
from torchvision import datasets

model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai")
tokenizer = open_clip.get_tokenizer("ViT-B-32")
model.eval()
test = datasets.CIFAR10("./data", train=False, download=True)
images = torch.stack([preprocess(test[i][0]) for i in range(500)])
labels = torch.tensor([test[i][1] for i in range(500)])

with torch.no_grad():
    img = model.encode_image(images)
    img /= img.norm(dim=-1, keepdim=True)
    for template in ["{}", "a photo of a {}.", "a blurry low-resolution photo of a {}."]:
        txt = model.encode_text(tokenizer([template.format(c) for c in test.classes]))
        txt /= txt.norm(dim=-1, keepdim=True)
        acc = ((img @ txt.T).argmax(1) == labels).float().mean()
        print(f"{template!r:<42} zero-shot accuracy {acc:.1%}")
'''),
    "genai-w7-l4": X("Check a small VLM against the truth",
        "Draw a bar chart with known values, ask SmolVLM-256M three questions about it, and compare each answer with the true value. Small models are useful, but you must measure them.",
        r'''
import torch
import matplotlib.pyplot as plt
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText

products, sales = ["Tea", "Coffee", "Juice", "Water"], [42, 75, 18, 30]
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(products, sales, color="#2E7A72"); ax.set_title("Units sold this week")
for i, v in enumerate(sales):
    ax.text(i, v + 1, str(v), ha="center")
fig.savefig("bars.png", dpi=100, bbox_inches="tight"); plt.close(fig)
image = Image.open("bars.png").convert("RGB")

model_id = "HuggingFaceTB/SmolVLM-256M-Instruct"
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id).eval()

def ask(question):
    messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": question}]}]
    inputs = processor(text=processor.apply_chat_template(messages, add_generation_prompt=True), images=[image], return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=30, do_sample=False)
    return processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()

checks = [("Which product sold the most?", "Coffee"), ("How many units of Tea were sold?", "42"), ("Which product sold the least?", "Juice")]
for q, truth in checks:
    a = ask(q)
    print(f"Q: {q}\n   model: {a!r}   truth: {truth}   {'✓' if truth.lower() in a.lower() else '✗'}")
'''),
    "genai-w7-l5": X("Analyse an audio clip with NumPy",
        "Synthesise a 2-second C-major chord (C4, E4, G4) at 32 kHz with a fade-out. Report the duration, the loudness in dBFS (20·log10 of the RMS) and the three strongest frequencies from an FFT.",
        r'''
import numpy as np
from scipy.signal import find_peaks

rate = 32000                                           # MusicGen's sampling rate
t = np.arange(int(2.0 * rate)) / rate
chord = sum(np.sin(2 * np.pi * f * t) for f in (261.63, 329.63, 392.00)) / 3   # C4, E4, G4
chord *= np.exp(-1.5 * t)                              # fade out

rms_db = 20 * np.log10(np.sqrt((chord ** 2).mean()))
print(f"duration {len(chord) / rate:.2f} s · peak {np.abs(chord).max():.2f} · loudness {rms_db:.1f} dBFS")
spectrum = np.abs(np.fft.rfft(chord))
freqs = np.fft.rfftfreq(len(chord), 1 / rate)
peaks, _ = find_peaks(spectrum, height=spectrum.max() * 0.3, distance=20)
top = peaks[np.argsort(spectrum[peaks])[-3:]]
print("strongest frequencies (Hz):", sorted(freqs[top].round(1).tolist()))
'''),
    "genai-w8-l1": X("Validate inputs before they reach the GPU",
        "Write validate(prompt, steps, width, height) that raises gr.Error with a friendly message for an empty or over-long prompt, steps outside 1–50, sizes that aren't multiples of 8, or more than 1 megapixel. Test it without launching the app.",
        r'''
import gradio as gr

def validate(prompt, steps, width, height):
    if not prompt or not prompt.strip():
        raise gr.Error("Please enter a prompt.")
    if len(prompt) > 500:
        raise gr.Error("Prompt too long — 500 characters maximum.")
    if not 1 <= steps <= 50:
        raise gr.Error("Steps must be between 1 and 50.")
    if width % 8 or height % 8:
        raise gr.Error("Width and height must be multiples of 8.")
    if width * height > 1024 * 1024:
        raise gr.Error("This server allows at most 1 megapixel.")
    return prompt.strip()

tests = [("a cat in a hat", 25, 512, 512), ("   ", 25, 512, 512), ("a cat", 80, 512, 512),
         ("a cat", 25, 500, 512), ("a cat", 25, 2048, 1024)]
for args in tests:
    try:
        print("ok     ", args, "→", repr(validate(*args)))
    except gr.Error as e:
        print("refused", args, "→", e.message)
'''),
    "genai-w8-l2": X("Split a long PDF into batches",
        "Make a 7-page PDF with Matplotlib's PdfPages, then write page_batches(n_pages, max_pages) and use pdfplumber to read the first line of each page, batch by batch. Real documents over the API's page limit need the same splitting.",
        r'''
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pdfplumber

with PdfPages("report.pdf") as pdf:
    for i in range(1, 8):
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.1, 0.9, f"Quarterly report - page {i}", fontsize=18)
        fig.text(0.1, 0.85, f"Revenue grew {i * 3}% compared with the previous quarter.", fontsize=11)
        pdf.savefig(fig); plt.close(fig)

def page_batches(n_pages, max_pages=3):
    return [(start, min(start + max_pages, n_pages)) for start in range(0, n_pages, max_pages)]

with pdfplumber.open("report.pdf") as pdf:
    n = len(pdf.pages)
    print("pages:", n, "→ batches:", page_batches(n))
    for start, end in page_batches(n):
        firsts = [(pdf.pages[i].extract_text() or "").splitlines()[0] for i in range(start, end)]
        print(f"pages {start + 1}–{end}:", firsts)
'''),
    "genai-w8-l3": X("Stress-test the watermark",
        "Watermark a photo as in the lesson, then measure the share of bits recovered after rotating by 1° and 5°, flipping horizontally, and adding Gaussian noise (σ = 5). Which edits break it?",
        r'''
import numpy as np
import cv2
from skimage import data
from imwatermark import WatermarkEncoder, WatermarkDecoder

MESSAGE = "DSA-GENAI"
image = cv2.cvtColor(data.chelsea(), cv2.COLOR_RGB2BGR)
enc = WatermarkEncoder(); enc.set_watermark("bytes", MESSAGE.encode())
marked = enc.encode(image, "dwtDctSvd")
dec = WatermarkDecoder("bytes", len(MESSAGE) * 8)

def bit_accuracy(bgr):
    got = np.unpackbits(np.frombuffer(dec.decode(bgr, "dwtDctSvd"), dtype=np.uint8))
    return (got == np.unpackbits(np.frombuffer(MESSAGE.encode(), dtype=np.uint8))).mean()

def rotate(img, deg):
    h, w = img.shape[:2]
    return cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0), (w, h), borderMode=cv2.BORDER_REFLECT)

rng = np.random.default_rng(0)
edits = {"no edit": marked, "rotate 1°": rotate(marked, 1), "rotate 5°": rotate(marked, 5), "flip horizontally": marked[:, ::-1].copy(),
         "Gaussian noise σ=5": np.clip(marked + rng.normal(0, 5, marked.shape), 0, 255).astype(np.uint8)}
for name, img in edits.items():
    print(f"{name:<20} {bit_accuracy(img):5.0%} of bits recovered (50% = guessing)")
'''),
    "genai-w8-l4": X("What does one image really cost?",
        "Write cost_per_image(price_per_hour, seconds_per_image, utilisation). Using an illustrative $1.20/hour GPU and 4 s per image, compare 100%, 50% and 10% utilisation, then compare a dedicated GPU with per-second serverless billing for 2,000 images a day.",
        r'''
def cost_per_image(price_per_hour, seconds_per_image, utilisation):
    images_per_hour = 3600 / seconds_per_image * utilisation
    return price_per_hour / images_per_hour

PRICE, SECONDS = 1.20, 4.0                             # illustrative numbers — use your provider's real prices
for u in (1.0, 0.5, 0.1):
    print(f"utilisation {u:>4.0%}: ${cost_per_image(PRICE, SECONDS, u):.4f} per image")

images_per_day = 2000
dedicated = PRICE * 24 * 30                            # the GPU runs (and bills) all month
serverless = images_per_day * 30 * SECONDS / 3600 * PRICE * 2.5   # pay only for busy seconds, at a higher rate
print(f"dedicated GPU: ${dedicated:,.0f}/month   serverless: ${serverless:,.0f}/month (assuming a 2.5× per-second premium)")
print(f"break-even: about {images_per_day * dedicated / serverless:,.0f} images a day")
'''),
}

# ── Figures: brand diagrams (real charts are added by tools/lesson_runner.py) ───────────────────────────────
FIGURES = [
    ("genai-w1-l1", D + "gen-vs-disc.svg", "Two classes of points with a classifier's boundary on the left and density contours with a new sample on the right",
     "A discriminative model learns where one class ends; a generative model learns what each class looks like — so it can sample.", 0),
    ("genai-w1-l3", D + "model-families.svg", "Table of VAE, GAN, normalising flow, diffusion and autoregressive models: how they generate, their objective and their trade-offs",
     "Five families, one goal: turn simple noise into realistic data.", 0),
    ("genai-w1-l5", D + "genai-landscape.svg", "Five columns — text and code, images, video and 3D, audio and music, science — with example products and the model family behind each",
     "The same handful of model families now power every kind of generated media.", 0),
    ("genai-w2-l3", D + "vae-reparam.svg", "An encoder outputs mu and sigma; z equals mu plus sigma times epsilon; a decoder reconstructs the digit",
     "Moving the randomness into ε is what lets gradients reach the encoder.", 2),
    ("genai-w3-l1", D + "gan-loop.svg", "Noise enters the generator, a fake digit and a real digit enter the discriminator, and the discriminator's gradient flows back to the generator",
     "Two networks, one game: D learns to tell real from fake, G learns from D's gradient.", 1),
    ("genai-w3-l3", D + "dcgan-generator.svg", "A 100-dimensional noise vector grows through 4×4, 8×8, 16×16 and 32×32 feature maps to a 64×64 RGB image",
     "Transposed convolutions double the resolution and halve the channels at each step.", 1),
    ("genai-w3-l5", D + "gan-diagnosis.svg", "Four rows of GAN symptoms with their diagnosis and remedies",
     "Read the discriminator's outputs and the samples together — the losses alone can look healthy.", 0),
    ("genai-w4-l1", D + "cgan.svg", "Noise and a class label feed the generator; the generated digit and the same label feed the discriminator",
     "Conditioning both players is what forces the generator to produce the class you asked for.", 1),
    ("genai-w4-l2", D + "pix2pix.svg", "An edge image passes through a U-Net generator; a PatchGAN discriminator scores a grid of patches",
     "U-Net for structure, PatchGAN for texture, L1 for the overall layout.", 2),
    ("genai-w4-l3", D + "cyclegan.svg", "Domain A (horses) and domain B (zebras) linked by two generators, each with a discriminator, plus the cycle-consistency loss",
     "Translate, translate back, and compare — no paired photos needed.", 1),
    ("genai-w4-l4", D + "stylegan.svg", "z passes through an 8-layer mapping network to w, which sets the style of coarse, middle and fine synthesis layers",
     "Separating the mapping from the synthesis is what makes styles controllable and mixable.", 1),
    ("genai-w5-l1", D + "diffusion-process.svg", "A shape gradually covered by noise from x0 to x1000, with forward arrows (adding noise) and reverse arrows (removing noise)",
     "Forward: fixed noise. Reverse: a network learns to remove it one step at a time.", 0),
    ("genai-w5-l2", D + "diffusion-unet.svg", "A U-Net with encoder, attention bottleneck and decoder, skip connections, and the timestep embedding fed into every block",
     "The network sees the noisy image and the timestep, and predicts the noise.", 2),
    ("genai-w6-l2", D + "stable-diffusion.svg", "Prompt into the CLIP text encoder, a U-Net denoising a 64×64×4 latent for 25–50 steps, and the VAE decoder producing a 512×512 image",
     "Three networks: only the U-Net was trained for text-to-image.", 0),
    ("genai-w6-l3", D + "dreambooth.svg", "Your subject photos and generated class images both train the U-Net, which then generates the subject in new scenes",
     "The prior-preservation images stop the model forgetting what an ordinary dog looks like.", 1),
    ("genai-w6-l5", D + "controlnet.svg", "A frozen Stable Diffusion U-Net and a trainable encoder copy that reads the condition image, connected by zero convolutions",
     "Zero convolutions mean training starts from exactly the original model.", 1),
    ("genai-w7-l1", D + "image-api-choice.svg", "Four needs mapped to four routes: GPT Image, the Stability AI API, hosted open models, and self-hosting",
     "Pick by constraints — editing, cost, openness, data location — then hide the choice behind one function.", "ex"),
    ("genai-w7-l2", D + "comfy-graph.svg", "ComfyUI nodes: Load Checkpoint, two CLIP Text Encode nodes, Empty Latent, KSampler, VAE Decode and Save Image",
     "The same graph exported as API-format JSON is what you send to ComfyUI's /prompt endpoint.", 1),
    ("genai-w7-l4", D + "vlm-arch.svg", "Two VLM designs: BLIP-2 with a Q-Former and LLaVA-style models with an MLP projection, both between a vision encoder and an LLM",
     "Most open VLMs today use the simpler projection design.", 0),
    ("genai-w8-l1", D + "gradio-app.svg", "Five steps of a Gradio app: load the model, define components, wire the event, queue requests, generate",
     "Load once, queue requests — the same shape as a production service.", 0),
    ("genai-w8-l2", D + "doc-pipeline.svg", "PDF upload, a multimodal model, structured output, storage with vector search and a question-answering front end",
     "Let the model read the PDF directly, and ask for structured output you can store.", 0),
    ("genai-w8-l3", D + "provenance.svg", "Invisible watermarks compared with C2PA content credentials",
     "Use both: the watermark survives metadata stripping, the manifest records the full history.", "ex"),
    ("genai-w8-l4", D + "serving-queue.svg", "Client, FastAPI, Redis queue, GPU workers and object storage, with the client polling for status",
     "The API answers at once; the expensive work waits in a queue for a warm GPU.", 0),
    ("genai-w8-l5", D + "capstone-arch.svg", "A story LLM feeds an image model and a text-to-speech model, whose results stream into a Gradio UI",
     "Two modalities, streamed results, and a usage log around every call.", 1),
    ("genai-w5-l5", C + "sd-cfg-sweep.webp", "Four Stable Diffusion 1.5 images of the same prompt and seed at guidance scales 1, 3, 7.5 and 15",
     "Real Stable Diffusion 1.5 output, same seed: too little guidance ignores the prompt, too much over-saturates.", "ex"),
]

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "genai-w1-l1": [M("Expecting a classifier to generate", "clf.predict(noise)  # 'draw me a cat'", "gmm.sample(5)  # a model of P(x) can sample",
                      "A discriminative model only learned where classes end; it has no model of what the data looks like."),
                    M("Treating generation as copying", "assume outputs are new because the model 'learned'", "check nearest training neighbours of samples",
                      "Generative models can memorise; check for near-copies before you publish outputs.")],
    "genai-w1-l2": [M("Lerping between Gaussian latents", "z = (1 - t) * z1 + t * z2", "z = slerp(z1, z2, t)",
                      "Midpoints of a straight line have a much smaller norm than real samples, so they decode to washed-out images."),
                    M("Reading meaning into single latent dimensions", "z[17] must be 'smile'", "find directions with labelled examples",
                      "Unless the model was trained for disentanglement, attributes are spread across many dimensions.")],
    "genai-w1-l3": [M("Picking a family by hype", "use diffusion for every task", "match family to data and latency needs",
                      "Real-time or tiny-device generation may still favour GANs; text is autoregressive."),
                    M("Comparing likelihoods across families", "VAE ELBO vs GAN 'loss'", "compare on the same metric (FID, human eval)",
                      "GANs give no likelihood at all, and a VAE's ELBO is only a lower bound.")],
    "genai-w1-l4": [M("Comparing FIDs computed differently", "FID 12 (5k samples) vs FID 9 (50k)", "same sample count, same Inception weights",
                      "FID falls as the sample count grows and also changes with resizing and the feature extractor."),
                    M("Trusting one metric", "ship the model with the lowest FID", "FID + CLIP score + human review",
                      "FID ignores prompt alignment; CLIP score ignores realism; neither catches harmful content.")],
    "genai-w1-l5": [M("Building on a single hosted model", "hard-code one provider everywhere", "wrap providers behind one interface",
                      "Models are renamed or shut down (DALL-E, gpt-image-1 and Sora all were) — plan for switching."),
                    M("Skipping disclosure", "post AI images as photos", "label AI content and keep provenance",
                      "Undisclosed synthetic media erodes trust and may breach platform rules or law.")],
    "genai-w2-l1": [M("Calling an autoencoder a generator", "decode(torch.randn(1, 32))", "use a VAE for sampling",
                      "A plain autoencoder's latent space has gaps; random codes decode to garbage."),
                    M("Wrong output activation for the data range", "Sigmoid output with pixels in [-1, 1]", "Sigmoid for [0, 1], Tanh for [-1, 1]",
                      "If the decoder can't reach the target range, the loss can never get low.")],
    "genai-w2-l2": [M("Corrupting the target as well", "loss = mse(dae(noisy), noisy)", "loss = mse(dae(noisy), clean)",
                      "The model must learn to remove noise; comparing with the noisy input teaches it to copy noise."),
                    M("Corrupting inputs at test time", "model.forward adds noise always", "add noise in the training loop only",
                      "Evaluation should use the clean or genuinely corrupted input, not fresh synthetic noise.")],
    "genai-w2-l3": [M("Sampling z with torch.normal(mu, sigma)", "z = torch.normal(mu, std)", "z = mu + std * torch.randn_like(std)",
                      "torch.normal is not differentiable with respect to mu and std — gradients never reach the encoder."),
                    M("Averaging the reconstruction but summing the KL", "mse(x̂, x) + kl.sum()", "use the same reduction for both terms",
                      "A mean-reduced reconstruction is ~784× smaller, so the KL term dominates and outputs go blurry.")],
    "genai-w2-l4": [M("Interpolating sampled z instead of means", "z1 = vae.reparameterise(*vae.encode(x1))", "mu1, _ = vae.encode(x1)",
                      "Use μ for deterministic encodings; a sampled z adds random jitter to every frame."),
                    M("Decoding far outside the prior", "grid = np.linspace(-10, 10, 15)", "grid = np.linspace(-2.5, 2.5, 15)",
                      "The KL term keeps codes near N(0, I); far-away points were never trained and decode to noise.")],
    "genai-w2-l5": [M("Forgetting the straight-through estimator", "z_q = codebook(idx)  # no gradient to the encoder", "z_q = z_e + (z_q - z_e).detach()",
                      "argmin has no gradient; without the trick the encoder never learns."),
                    M("Ignoring codebook usage", "train and hope", "log unique codes used per batch",
                      "Dead codes waste capacity; re-initialise them from encoder outputs or use EMA updates.")],
    "genai-w3-l1": [M("Not detaching fakes for the D step", "d_loss = bce(D(G(z)), zeros)", "d_loss = bce(D(G(z).detach()), zeros)",
                      "Without detach, the discriminator step also pushes gradients (and updates) into the generator."),
                    M("Mismatched data and generator ranges", "pixels in [0, 1], G ends in Tanh", "Normalize((0.5,), (0.5,)) to [-1, 1]",
                      "D can tell real from fake by the value range alone.")],
    "genai-w3-l2": [M("Using the saturating generator loss", "g_loss = torch.log(1 - D(G(z))).mean()", "g_loss = bce(D(G(z)), ones)",
                      "The saturating loss has almost no gradient exactly when D is winning — early in training."),
                    M("Reading GAN losses like a classifier's", "G loss went up, training is failing", "watch D(real), D(fake) and samples",
                      "In an adversarial game both losses can rise while samples improve.")],
    "genai-w3-l3": [M("Batch-norm on G's output or D's input", "BatchNorm2d after the final ConvTranspose2d", "Tanh output, no batch-norm on those layers",
                      "The DCGAN paper found batch-norm there made samples oscillate and training unstable."),
                    M("Default initialisation", "use PyTorch's default init", "G.apply(weights_init)  # N(0, 0.02)",
                      "DCGAN's recipe assumes small initial weights; defaults can saturate early activations.")],
    "genai-w3-l4": [M("Gradient-penalty norm over the wrong axis", "grads.norm(2, dim=1)  # on [B, C, H, W]", "grads.flatten(1).norm(2, dim=1)",
                      "The penalty needs one norm per sample; dim=1 only covers the channels."),
                    M("Sigmoid or batch-norm in the critic", "critic ends with nn.Sigmoid()", "plain linear output, LayerNorm if needed",
                      "The critic outputs an unbounded score, and batch-norm breaks the per-sample gradient penalty.")],
    "genai-w3-l5": [M("Judging only by the losses", "losses look stable → done", "save sample grids every few epochs",
                      "Mode collapse can have perfectly healthy-looking loss curves."),
                    M("Checking a handful of samples", "look at 16 images", "count classes over 1,000+ samples",
                      "Missing modes only show up statistically.")],
    "genai-w4-l1": [M("Conditioning only the generator", "D(x)  # D ignores the label", "D(x, y)",
                      "If D never sees y, a realistic digit of the wrong class is never punished."),
                    M("Class ids as raw numbers", "torch.cat([z, labels.float()], 1)", "torch.cat([z, embed(labels)], 1)",
                      "A single number implies 7 is 'more than' 3; an embedding or one-hot doesn't.")],
    "genai-w4-l2": [M("Showing D only the output", "D(fake_photo)", "D(input_sketch, fake_photo)",
                      "Pix2Pix's D judges whether the output fits THIS input, not just whether it looks real."),
                    M("Dropping the L1 term", "loss = gan_loss", "loss = gan_loss + 100 * l1_loss",
                      "Without L1 the output can be realistic but unrelated to the target layout.")],
    "genai-w4-l3": [M("Using CycleGAN for paired data", "CycleGAN on aligned before/after photos", "Pix2Pix when pairs exist",
                      "Paired supervision is a much stronger signal; CycleGAN is for when pairs don't exist."),
                    M("Expecting big shape changes", "dog → cat with CycleGAN", "texture and style changes",
                      "Cycle consistency strongly preserves geometry, so large shape changes usually fail.")],
    "genai-w4-l4": [M("Loading untrusted pickles", "legacy.load_network_pkl(random_url)", "only NVIDIA's official or verified checkpoints",
                      "A pickle can run arbitrary code when loaded."),
                    M("Mixing at the wrong layers", "mixed_w[:, 1:] = w2[:, 1:]  # changes almost everything", "mixed_w[:, 4:] = w2[:, 4:]  # keep coarse styles",
                      "Layer index decides which attributes come from which face.")],
    "genai-w4-l5": [M("Installing the old realesrgan package", "pip install realesrgan basicsr", "load RealESRGAN_x4plus.pth with spandrel",
                      "basicsr imports torchvision.transforms.functional_tensor, which no longer exists."),
                    M("Treating SR output as evidence", "enhance CCTV, then identify a person", "SR invents plausible detail",
                      "GAN upscalers hallucinate texture; never use them to recover facts.")],
    "genai-w5-l1": [M("Mixing up ᾱ and α", "x_t = alphas[t].sqrt() * x0 + ...", "x_t = alpha_bars[t].sqrt() * x0 + ...",
                      "The closed-form jump uses the cumulative product ᾱ_t, not the single-step α_t."),
                    M("Images in [0, 1] instead of [-1, 1]", "x0 = to_tensor(img)", "x0 = to_tensor(img) * 2 - 1",
                      "The noise schedule assumes data with roughly unit scale centred on zero.")],
    "genai-w5-l2": [M("Same timestep for the whole batch", "t = torch.randint(0, T, (1,))", "t = torch.randint(0, T, (batch_size,))",
                      "Per-example timesteps give a much less noisy gradient across noise levels."),
                    M("Predicting x₀ while labelling the loss as ε", "loss = mse(model(xt, t), x0)  # sampler expects ε", "keep training target and sampler consistent",
                      "Whether the network predicts ε, x₀ or v, the sampler must use the same parameterisation.")],
    "genai-w5-l3": [M("Sign error in the Langevin step", "x = x - 0.5 * lr * score", "x = x + 0.5 * lr * score",
                      "The score points uphill in log-probability; subtracting it walks away from the data."),
                    M("Langevin at one tiny noise level", "sigma = 0.01 for every step", "anneal from large σ to small σ",
                      "At small σ the score is unreliable far from the data, and the chain mixes between modes very slowly.")],
    "genai-w5-l4": [M("Float timesteps used as indices", "alpha_bars[torch.linspace(999, 0, 50)]", "torch.linspace(999, 0, 50).long()",
                      "Indexing needs integer tensors; .long() also makes the rounding explicit."),
                    M("Expecting DDIM to need retraining", "train a separate DDIM model", "reuse the DDPM model, change the sampler",
                      "DDIM is a different sampler for the same trained noise predictor.")],
    "genai-w5-l5": [M("Never dropping the condition in training", "always train with the text embedding", "replace it with ∅ for ~10–20% of batches",
                      "CFG needs an unconditional prediction; without condition dropout the model has never learned one."),
                    M("Maxing the guidance scale", "guidance_scale=20", "start around 5–8 (SD 1.5) or 3.5–5 (SD 3.5, FLUX)",
                      "High guidance over-saturates colours and collapses variety.")],
    "genai-w6-l1": [M("Forgetting the latent scaling factor", "latents = vae.encode(x).latent_dist.sample()", "... .sample() * vae.config.scaling_factor",
                      "The diffusion model was trained on scaled latents; unscaled ones have the wrong variance."),
                    M("Encoding images in [0, 1]", "vae.encode(to_tensor(img))", "vae.encode(to_tensor(img) * 2 - 1)",
                      "SD's VAE expects inputs in [-1, 1]; [0, 1] inputs give washed-out reconstructions.")],
    "genai-w6-l2": [M("float16 on a CPU", "torch_dtype=torch.float16 on CPU", "float16 on CUDA, float32 on CPU",
                      "Many CPU kernels don't support half precision; you get errors or garbage."),
                    M("Old model repo ids", "\"runwayml/stable-diffusion-v1-5\"", "\"stable-diffusion-v1-5/stable-diffusion-v1-5\"",
                      "The original repository was removed in 2024; the community mirror is the current home.")],
    "genai-w6-l3": [M("Training on photos of people without consent", "scrape someone's social media", "only your own or consenting subjects",
                      "Personalised models of real people enable deepfakes and violate privacy."),
                    M("Skipping prior preservation", "fine-tune on 'sks dog' images only", "--with_prior_preservation --class_prompt=\"a photo of dog\"",
                      "Without class images the model forgets ordinary dogs and every dog becomes yours.")],
    "genai-w6-l4": [M("Stacking LoRAs at full strength", "two LoRAs at weight 1.0 each", "set_adapters(..., adapter_weights=[0.7, 0.5])",
                      "Adapters add up; two full-strength LoRAs often over-cook the image."),
                    M("Forgetting to unload", "load_lora_weights for every request", "unload_lora_weights() before loading another",
                      "Adapters accumulate on the pipeline, so the next request inherits the previous style.")],
    "genai-w6-l5": [M("Wrong ControlNet for the condition", "canny ControlNet with a depth map", "match the ControlNet to the condition type",
                      "Each ControlNet was trained on one kind of condition image."),
                    M("Condition image not matching the output size", "condition 300×451, output 512×512", "resize the condition to the output size",
                      "Mismatched sizes stretch the structure you were trying to control.")],
    "genai-w7-l1": [M("Using retired model names", "model=\"dall-e-3\"", "model=\"gpt-image-2\"  # check the models page",
                      "DALL-E was retired in May 2026 and gpt-image-1 in October 2026; old names now return errors."),
                    M("Expecting a URL back", "response.data[0].url", "base64.b64decode(response.data[0].b64_json)",
                      "GPT Image models always return base64 image data.")],
    "genai-w7-l2": [M("Sending the normal saved workflow", "the workflow.json from 'Save'", "export with 'Export (API)'",
                      "The UI format stores layout and links differently; /prompt expects the API format."),
                    M("Hard-coding node ids", "workflow['6']['inputs']['text'] = prompt", "look nodes up by class_type and links",
                      "Ids change whenever someone edits the graph.")],
    "genai-w7-l3": [M("Softmax over raw cosines", "(img @ txt.T).softmax(-1)", "(model.logit_scale.exp() * img @ txt.T).softmax(-1)",
                      "Cosines are close together; without CLIP's ×100 temperature the probabilities are almost uniform."),
                    M("Forgetting to normalise embeddings", "image_features @ text_features.T", "normalise both to unit length first",
                      "Unnormalised dot products mix length with direction.")],
    "genai-w7-l4": [M("Trusting VLM numbers blindly", "copy the model's figure into a report", "check values against the source data",
                      "VLMs can misread axes and invent numbers, especially small models."),
                    M("Running a 3–4B VLM in float32 on a laptop", "BLIP-2 OPT-2.7B on CPU", "a GPU in float16, or a small model like SmolVLM",
                      "BLIP-2 needs ~15 GB in float32; it will swap or crash on most laptops.")],
    "genai-w7-l5": [M("Cloning a voice without consent", "clone a celebrity from a YouTube clip", "consented voices or built-in voices only",
                      "Voice cloning enables fraud; most providers forbid it and many jurisdictions regulate it."),
                    M("Not telling listeners it's AI", "publish TTS as a human recording", "disclose AI-generated audio",
                      "OpenAI's usage policies require disclosure, and listeners deserve to know.")],
    "genai-w8-l1": [M("Loading the model inside the handler", "def generate(...): pipe = from_pretrained(...)", "load once at module level",
                      "Reloading gigabytes of weights on every click makes each request slow."),
                    M("No queue on a GPU app", "app.launch()", "app.queue(max_size=20); app.launch()",
                      "Without a queue, simultaneous requests compete for GPU memory.")],
    "genai-w8-l2": [M("Rasterising PDFs yourself", "render every page to PNG first", "send the PDF as a document block",
                      "The API already gives the model each page's text and image; extra rendering costs time and tokens."),
                    M("Parsing free-text answers", "json.loads(response.content[0].text)", "messages.parse(..., output_format=Model)",
                      "Structured outputs guarantee valid JSON matching your schema.")],
    "genai-w8-l3": [M("Wrong decoder length", "WatermarkDecoder('bytes', 32)  # 9-byte message", "WatermarkDecoder('bytes', len(msg) * 8)",
                      "The length is in bits and must match what was embedded."),
                    M("Relying on one provenance method", "a watermark alone", "watermark + C2PA + visible label",
                      "Watermarks can be weakened by edits; metadata can be stripped. Layer them.")],
    "genai-w8-l4": [M("Polling an id Celery doesn't know", "task.delay(job_id, params); AsyncResult(job_id)", "task.apply_async(args=[...], task_id=job_id)",
                      "delay() makes its own task id; your job_id never matches it."),
                    M("Loading the model per task", "pipe = from_pretrained(...) inside the task", "load in worker_process_init",
                      "Each task would pay the full model-loading cost.")],
    "genai-w8-l5": [M("No cost log", "call APIs in a loop", "count images, characters and tokens per run",
                      "Generation costs scale with use; you can't price a product you don't measure."),
                    M("Blocking the UI until everything is done", "return all results at the end", "yield partial results from the handler",
                      "Streaming shows progress and keeps users from refreshing and resubmitting.")],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
AX = "https://arxiv.org/abs/"
HFD = "https://huggingface.co/docs/diffusers/"
RESOURCES = {
    "genai-w1-l1": [R("An Introduction to Variational Autoencoders (Kingma & Welling)", AX + "1906.02691", "Paper", "section 1 compares generative and discriminative modelling"),
                    R("Hugging Face Papers — trending generative AI research", "https://huggingface.co/papers", "Site")],
    "genai-w1-l2": [R("Sampling Generative Networks (slerp)", AX + "1609.04468", "Paper", "why spherical interpolation looks better"),
                    R("Unsupervised Representation Learning with DCGANs", AX + "1511.06434", "Paper", "the latent vector arithmetic examples")],
    "genai-w1-l3": [R("Lilian Weng — What are diffusion models?", "https://lilianweng.github.io/posts/2021-07-11-diffusion-models/", "Article"),
                    R("Density estimation using Real NVP", AX + "1605.08803", "Paper", "normalising flows")],
    "genai-w1-l4": [R("GANs Trained by a Two Time-Scale Update Rule (introduces FID)", AX + "1706.08500", "Paper"),
                    R("TorchMetrics — Fréchet Inception Distance", "https://lightning.ai/docs/torchmetrics/stable/image/frechet_inception_distance", "Docs")],
    "genai-w1-l5": [R("C2PA — Coalition for Content Provenance and Authenticity", "https://c2pa.org/", "Site"),
                    R("Accurate structure prediction with AlphaFold 3", "https://www.nature.com/articles/s41586-024-07487-w", "Paper")],
    "genai-w2-l1": [R("PyTorch — Learning PyTorch with examples", "https://docs.pytorch.org/tutorials/beginner/pytorch_with_examples.html", "Tutorial"),
                    R("Deep Learning (Goodfellow, Bengio, Courville) — Autoencoders chapter", "https://www.deeplearningbook.org/contents/autoencoders.html", "Book")],
    "genai-w2-l2": [R("Masked Autoencoders Are Scalable Vision Learners", AX + "2111.06377", "Paper"),
                    R("Anthropic — Scaling Monosemanticity (sparse autoencoders on an LLM)", "https://transformer-circuits.pub/2024/scaling-monosemanticity/", "Article")],
    "genai-w2-l3": [R("Auto-Encoding Variational Bayes", AX + "1312.6114", "Paper"),
                    R("An Introduction to Variational Autoencoders", AX + "1906.02691", "Paper", "a gentle, complete tutorial")],
    "genai-w2-l4": [R("Sampling Generative Networks", AX + "1609.04468", "Paper"),
                    R("PyTorch examples — VAE on MNIST", "https://github.com/pytorch/examples/tree/main/vae", "Code")],
    "genai-w2-l5": [R("Neural Discrete Representation Learning (VQ-VAE)", AX + "1711.00937", "Paper"),
                    R("Generating Diverse High-Fidelity Images with VQ-VAE-2", AX + "1906.00446", "Paper")],
    "genai-w3-l1": [R("Generative Adversarial Networks (Goodfellow et al.)", AX + "1406.2661", "Paper"),
                    R("PyTorch — DCGAN tutorial", "https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html", "Tutorial")],
    "genai-w3-l2": [R("Improved Techniques for Training GANs", AX + "1606.03498", "Paper", "minibatch discrimination, label smoothing, IS"),
                    R("ganhacks — practical tips", "https://github.com/soumith/ganhacks", "Code")],
    "genai-w3-l3": [R("Unsupervised Representation Learning with DCGANs", AX + "1511.06434", "Paper"),
                    R("Deconvolution and Checkerboard Artifacts (Distill)", "https://distill.pub/2016/deconv-checkerboard/", "Article")],
    "genai-w3-l4": [R("Wasserstein GAN", AX + "1701.07875", "Paper"),
                    R("Improved Training of Wasserstein GANs (WGAN-GP)", AX + "1704.00028", "Paper")],
    "genai-w3-l5": [R("Spectral Normalization for GANs", AX + "1802.05957", "Paper"),
                    R("Improved Techniques for Training GANs", AX + "1606.03498", "Paper")],
    "genai-w4-l1": [R("Conditional Generative Adversarial Nets", AX + "1411.1784", "Paper"),
                    R("cGANs with Projection Discriminator", AX + "1802.05637", "Paper")],
    "genai-w4-l2": [R("Image-to-Image Translation with Conditional Adversarial Networks (Pix2Pix)", AX + "1611.07004", "Paper"),
                    R("pytorch-CycleGAN-and-pix2pix (official code)", "https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix", "Code")],
    "genai-w4-l3": [R("Unpaired Image-to-Image Translation (CycleGAN)", AX + "1703.10593", "Paper"),
                    R("pytorch-CycleGAN-and-pix2pix (official code)", "https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix", "Code")],
    "genai-w4-l4": [R("A Style-Based Generator Architecture for GANs (StyleGAN)", AX + "1812.04948", "Paper"),
                    R("NVlabs/stylegan3 (official code, also loads StyleGAN2)", "https://github.com/NVlabs/stylegan3", "Code")],
    "genai-w4-l5": [R("Real-ESRGAN", AX + "2107.10833", "Paper"),
                    R("spandrel — load super-resolution models in PyTorch", "https://github.com/chaiNNer-org/spandrel", "Code")],
    "genai-w5-l1": [R("Denoising Diffusion Probabilistic Models", AX + "2006.11239", "Paper"),
                    R("Improved Denoising Diffusion Probabilistic Models (cosine schedule)", AX + "2102.09672", "Paper")],
    "genai-w5-l2": [R("The Annotated Diffusion Model", "https://huggingface.co/blog/annotated-diffusion", "Article"),
                    R("Hugging Face Diffusion Models course", "https://huggingface.co/learn/diffusion-course/unit0/1", "Course")],
    "genai-w5-l3": [R("Yang Song — Generative modeling by estimating gradients", "https://yang-song.net/blog/2021/score/", "Article"),
                    R("Score-Based Generative Modeling through SDEs", AX + "2011.13456", "Paper")],
    "genai-w5-l4": [R("Denoising Diffusion Implicit Models", AX + "2010.02502", "Paper"),
                    R("Diffusers — schedulers overview", HFD + "api/schedulers/overview", "Docs")],
    "genai-w5-l5": [R("Classifier-Free Diffusion Guidance", AX + "2207.12598", "Paper"),
                    R("Sander Dieleman — Guidance: a cheat code for diffusion models", "https://sander.ai/2022/05/26/guidance.html", "Article")],
    "genai-w6-l1": [R("High-Resolution Image Synthesis with Latent Diffusion Models", AX + "2112.10752", "Paper"),
                    R("Diffusers — AutoencoderKL", HFD + "api/models/autoencoderkl", "Docs")],
    "genai-w6-l2": [R("Stable Diffusion with Diffusers (blog)", "https://huggingface.co/blog/stable_diffusion", "Article"),
                    R("SDXL: Improving Latent Diffusion Models", AX + "2307.01952", "Paper")],
    "genai-w6-l3": [R("DreamBooth paper", AX + "2208.12242", "Paper"),
                    R("Diffusers — DreamBooth training", HFD + "training/dreambooth", "Docs")],
    "genai-w6-l4": [R("LoRA: Low-Rank Adaptation of Large Language Models", AX + "2106.09685", "Paper"),
                    R("Diffusers — LoRA training", HFD + "training/lora", "Docs")],
    "genai-w6-l5": [R("Adding Conditional Control to Text-to-Image Diffusion Models (ControlNet)", AX + "2302.05543", "Paper"),
                    R("Diffusers — ControlNet", HFD + "using-diffusers/controlnet", "Docs")],
    "genai-w7-l1": [R("OpenAI — image generation guide", "https://developers.openai.com/api/docs/guides/image-generation", "Docs"),
                    R("Stability AI — Stable Diffusion 3.5 API", "https://docs.stability.ai/api-reference/generate/stable-diffusion-35", "Docs")],
    "genai-w7-l2": [R("ComfyUI documentation", "https://docs.comfy.org/", "Docs"),
                    R("ComfyUI on GitHub", "https://github.com/Comfy-Org/ComfyUI", "Code")],
    "genai-w7-l3": [R("Learning Transferable Visual Models From Natural Language Supervision (CLIP)", AX + "2103.00020", "Paper"),
                    R("OpenCLIP", "https://github.com/mlfoundations/open_clip", "Code")],
    "genai-w7-l4": [R("BLIP-2 paper", AX + "2301.12597", "Paper"),
                    R("Transformers — image-text-to-text task guide", "https://huggingface.co/docs/transformers/tasks/image_text_to_text", "Docs")],
    "genai-w7-l5": [R("Simple and Controllable Music Generation (MusicGen)", AX + "2306.05284", "Paper"),
                    R("OpenAI — text to speech guide", "https://developers.openai.com/api/docs/guides/text-to-speech", "Docs")],
    "genai-w8-l1": [R("Gradio — quickstart", "https://gradio.app/guides/quickstart", "Docs"),
                    R("Hugging Face Spaces documentation", "https://huggingface.co/docs/hub/spaces", "Docs")],
    "genai-w8-l2": [R("Claude — PDF support", "https://platform.claude.com/docs/en/build-with-claude/pdf-support", "Docs"),
                    R("Claude — structured outputs", "https://platform.claude.com/docs/en/build-with-claude/structured-outputs", "Docs")],
    "genai-w8-l3": [R("invisible-watermark (the library in this lesson)", "https://github.com/ShieldMnt/invisible-watermark", "Code"),
                    R("Content Credentials — verify a file", "https://contentcredentials.org/verify", "Tool")],
    "genai-w8-l4": [R("Celery — first steps", "https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html", "Docs"),
                    R("Diffusers — speed up inference", HFD + "optimization/fp16", "Docs")],
    "genai-w8-l5": [R("Gradio — streaming outputs", "https://gradio.app/guides/streaming-outputs", "Docs"),
                    R("Claude — vision", "https://platform.claude.com/docs/en/build-with-claude/vision", "Docs")],
}

# ── Quizzes: 10 per week, with explanations ────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("What does a generative model learn that a discriminative model does not?", "The data distribution P(x) (or P(x, y))",
          ["Only the decision boundary P(y | x)", "The loss function's gradient", "A fixed lookup table of training images"],
          "Generative models model what the data looks like, so they can sample new data and score how likely a point is."),
        Q("Why is linear interpolation between two Gaussian latent vectors often worse than slerp?", "The straight line passes through the low-density centre, where real samples rarely lie",
          ["Linear interpolation is slower to compute", "It changes the latent dimension", "It only works for 2-D latents"],
          "High-dimensional Gaussian samples sit on a shell of radius ≈ √d; midpoints of a straight line have a much smaller norm."),
        Q("Which family gives an exact likelihood and generates one element at a time?", "Autoregressive models",
          ["GANs", "VAEs", "Classifier-free guidance"],
          "Autoregressive models factor P(x) into a product of conditionals — exact, but sequential."),
        Q("What does FID compare?", "Gaussians fitted to Inception features of real and generated images",
          ["Pixel-by-pixel differences between image pairs", "Discriminator accuracy", "How fast the generator runs"],
          "FID = ‖μr − μg‖² + Tr(Σr + Σg − 2(ΣrΣg)^½), computed on InceptionV3 features."),
        Q("Two teams report FID 12 and FID 9 for the same model. What is the most likely explanation?", "They used different numbers of samples or a different preprocessing",
          ["Lower FID always means a better model", "FID is random and never repeatable", "One team used a GPU"],
          "FID is biased by sample count and sensitive to resizing and feature extractors — compare only like with like."),
        Q("What can the Inception Score NOT detect?", "Lack of variety within a class",
          ["Whether images are recognisable", "Whether many classes are covered", "Whether predictions are confident"],
          "IS only looks at class predictions; one perfect image per class scores nearly as well as genuine variety."),
        Q("What does CLIP score measure for text-to-image models?", "How well the image matches the prompt",
          ["Image sharpness", "Generation speed", "How close the image is to the training set"],
          "It is the cosine similarity between CLIP's image and text embeddings."),
        Q("Which statement about mode collapse is correct?", "The generator covers only part of the data distribution",
          ["The discriminator stops training", "The learning rate becomes zero", "The latent space becomes 1-D"],
          "A collapsed generator produces a narrow set of outputs, e.g. only a few digits."),
        Q("Why should a production app hide the image provider behind one function?", "Hosted models get renamed or shut down",
          ["It makes images higher quality", "Providers require it", "It removes the need for API keys"],
          "DALL-E, gpt-image-1 and Sora were all retired — switching should be a one-line change."),
        Q("What did the 2022-era explosion of generative AI mainly come from?", "Scale, Transformers, diffusion models and instruction tuning together",
          ["The invention of GANs", "Faster CPUs alone", "Smaller datasets"],
          "Several ingredients matured at once; GANs date from 2014 and VAEs from 2013."),
        ],
    2: [Q("What forces an autoencoder to learn useful features?", "The bottleneck — the code is smaller than the input",
          ["A larger learning rate", "Labels", "A sigmoid in the encoder"],
          "Compressing through a narrow code forces the network to keep only the most informative structure."),
        Q("What is the target when training a denoising autoencoder?", "The clean image",
          ["The noisy image", "The noise itself, always", "The latent code"],
          "Input = corrupted image, target = original clean image."),
        Q("What does the L1 penalty in a sparse autoencoder encourage?", "Most code units to be zero for any given input",
          ["Larger weights", "A smaller latent dimension", "Faster training"],
          "Sparse codes activate only a few features per input, which makes them easier to interpret."),
        Q("What does a VAE's encoder output?", "The mean and log-variance of a Gaussian over z",
          ["A single deterministic code", "A class label", "The reconstructed image"],
          "q(z|x) = N(μ, σ²) — a distribution, not a point."),
        Q("Why is the reparameterisation trick needed?", "To make sampling z differentiable with respect to μ and σ",
          ["To make the decoder smaller", "To remove the KL term", "To speed up inference"],
          "z = μ + σ·ε moves the randomness into ε, so gradients flow through μ and σ."),
        Q("What happens to a β-VAE as β increases?", "The KL term dominates: smoother latents, blurrier reconstructions",
          ["Reconstructions always get sharper", "The latent dimension grows", "Nothing changes"],
          "A larger β pushes q(z|x) towards the prior at the cost of reconstruction detail."),
        Q("Which code snippet samples a new image from a trained VAE?", "vae.decode(torch.randn(16, latent_dim))",
          ["vae.encode(torch.randn(16, 784))", "vae(torch.zeros(16, 784))", "vae.decode(vae.encode(x))"],
          "Sampling means drawing z from the prior N(0, I) and decoding it."),
        Q("In a conditional VAE, where does the label go?", "Into both the encoder and the decoder",
          ["Only into the loss", "Only into the encoder", "Nowhere — it is inferred"],
          "q(z|x, c) and p(x|z, c): the decoder needs c at generation time to control the output."),
        Q("What makes VQ-VAE training work despite the non-differentiable argmin?", "The straight-through estimator copies gradients past the quantiser",
          ["A larger codebook", "Removing the decoder", "Using a sigmoid"],
          "z_q = z_e + (z_q − z_e).detach() passes the decoder's gradient straight to the encoder."),
        Q("What is Stable Diffusion's autoencoder?", "A continuous KL-regularised VAE (8× smaller per side)",
          ["A VQ-VAE with 8,192 codes", "A GAN", "A plain autoencoder without regularisation"],
          "SD's VAE maps 512×512×3 to 64×64×4 continuous latents with a small KL penalty."),
        ],
    3: [Q("What is the optimal discriminator for a fixed generator?", "D*(x) = p_data(x) / (p_data(x) + p_g(x))",
          ["D*(x) = 0.5 everywhere", "D*(x) = p_g(x)", "D*(x) = 1 for real data"],
          "Plugging D* into the GAN objective gives 2·JS(p_data ‖ p_g) − log 4."),
        Q("Why do practitioners use the non-saturating generator loss?", "It gives strong gradients when D easily rejects fakes",
          ["It is mathematically different at the optimum", "It removes the need for a discriminator", "It is faster to compute"],
          "log(1 − D(G(z))) is flat near D = 0; −log D(G(z)) is steep there."),
        Q("Why call .detach() on fake images in the discriminator step?", "So the discriminator update doesn't backpropagate into the generator",
          ["To save the images to disk", "To convert them to NumPy", "To normalise them"],
          "The D step should update only D."),
        Q("Which DCGAN guideline is correct?", "Use strided convolutions instead of pooling",
          ["Batch-norm on G's output layer", "Use max-pooling in D", "Sigmoid activations in G's hidden layers"],
          "Learned up/down-sampling replaces pooling; G's output layer has no batch-norm and uses Tanh."),
        Q("What does WGAN-GP penalise?", "Critic gradient norms that differ from 1 on points between real and fake",
          ["Large generator weights", "Discriminator accuracy above 50%", "The KL divergence"],
          "The gradient penalty softly enforces the 1-Lipschitz constraint."),
        Q("A WGAN-GP critic's gradient penalty uses grads.norm(2, dim=1) on a [B, 3, 64, 64] tensor. What is wrong?", "The norm must be per sample over all C×H×W values",
          ["dim=1 is the batch dimension", "The penalty needs the L1 norm", "Nothing is wrong"],
          "Flatten first: grads.flatten(1).norm(2, dim=1).", "gp = ((grads.norm(2, dim=1) - 1) ** 2).mean()"),
        Q("Why is the JS divergence a poor training signal when real and generated distributions don't overlap?", "It is constant (log 2), so its gradient is zero",
          ["It becomes negative", "It is too expensive to compute", "It depends on the batch size"],
          "The Wasserstein distance still changes smoothly with how far apart the distributions are."),
        Q("Why should a WGAN-GP critic avoid batch normalisation?", "Batch-norm makes each output depend on the whole batch, breaking the per-sample penalty",
          ["Batch-norm is too slow", "It causes mode collapse in the generator", "Critics need a sigmoid instead"],
          "The WGAN-GP paper recommends layer normalisation instead."),
        Q("Training shows D(real) → 1 and D(fake) → 0 within a few hundred steps. What is happening?", "The discriminator is winning and the generator gets little signal",
          ["Training has converged perfectly", "Mode collapse has been solved", "The learning rate is too low for D"],
          "Lower D's learning rate, add label smoothing or instance noise."),
        Q("What does TTUR mean?", "Different learning rates for G and D",
          ["Training G twice per D step", "Two discriminators", "Truncated training"],
          "The two time-scale update rule, e.g. 4e-4 for D and 1e-4 for G."),
        ],
    4: [Q("Why must a cGAN's discriminator also see the label?", "Otherwise realistic images of the wrong class are never punished",
          ["It makes the generator faster", "It reduces parameters", "It replaces the noise vector"],
          "D(x, y) judges whether x is a realistic example of class y."),
        Q("What does a projection discriminator add?", "An inner product between a class embedding and the image features",
          ["A second generator", "A cycle loss", "A pixel-wise L1 loss"],
          "Output = ψ(φ(x)) + ⟨embed(y), φ(x)⟩, used in BigGAN."),
        Q("What does Pix2Pix require that CycleGAN does not?", "Paired input–output images",
          ["A GPU", "A discriminator", "A U-Net"],
          "Pix2Pix learns from aligned pairs; CycleGAN works with two unpaired collections."),
        Q("Why does the PatchGAN discriminator score patches instead of the whole image?", "It focuses on local texture and works for any image size",
          ["It needs fewer training images", "It removes the need for L1", "It makes the generator smaller"],
          "Each output cell sees a 70×70 receptive field; the L1 term handles the global layout."),
        Q("What does CycleGAN's cycle-consistency loss check?", "A → B → A returns the original image",
          ["The generator's weights stay small", "Both domains have the same size", "The discriminator outputs 0.5"],
          "‖G_BA(G_AB(a)) − a‖₁ keeps the content while the style changes."),
        Q("For which task does CycleGAN usually fail?", "Changes that need large geometric deformation, like dog → cat",
          ["Horse ↔ zebra", "Summer ↔ winter", "Photo ↔ painting style"],
          "Cycle consistency preserves geometry, so texture/style changes work best."),
        Q("What does StyleGAN's mapping network produce?", "An intermediate latent w that sets the style of each layer",
          ["The final image directly", "The discriminator's score", "A segmentation mask"],
          "z → 8-layer MLP → w, which modulates every synthesis layer."),
        Q("What does the truncation trick trade?", "Diversity for average quality",
          ["Speed for memory", "Resolution for colour", "Training time for accuracy"],
          "w' = w̄ + ψ(w − w̄) with ψ < 1 pulls samples towards the average."),
        Q("Which loss made SRGAN's outputs look sharp rather than blurry?", "Perceptual (VGG feature) loss plus an adversarial loss",
          ["Pixel MSE only", "The KL divergence", "Cross-entropy on pixels"],
          "Pixel MSE averages over plausible details and blurs; feature and adversarial losses reward realistic texture."),
        Q("Why does a GAN upscaler often score a LOWER PSNR than bicubic, yet look better?", "It invents plausible texture that doesn't match the exact original pixels",
          ["PSNR measures colour only", "GAN outputs are smaller", "Bicubic uses a neural network"],
          "PSNR rewards the pixel-wise average — which is blur."),
        ],
    5: [Q("In the forward diffusion process, what is learned?", "Nothing — it is a fixed noising schedule",
          ["The noise schedule only", "The U-Net", "The VAE"],
          "Only the reverse (denoising) network has parameters."),
        Q("What does the closed form x_t = √ᾱ_t·x₀ + √(1−ᾱ_t)·ε allow?", "Jumping to any timestep in one step during training",
          ["Sampling in one step at inference", "Skipping the U-Net", "Training without noise"],
          "Training samples random t directly instead of iterating t steps."),
        Q("What does the DDPM network predict in the simple loss?", "The noise ε that was added",
          ["The class label", "The next timestep", "The variance schedule"],
          "L_simple = ‖ε − ε_θ(x_t, t)‖²."),
        Q("How does the U-Net know which timestep it is denoising?", "A sinusoidal timestep embedding is added (or used as scale + shift) in every block",
          ["It counts its own calls", "Through the batch size", "It doesn't need to"],
          "The same network handles all noise levels, so t must be an input."),
        Q("What is the score function?", "The gradient of log p(x) with respect to x",
          ["The model's accuracy", "The FID value", "The derivative of the loss with respect to the weights"],
          "Following the score with Langevin dynamics climbs towards high-density regions."),
        Q("Why use annealed Langevin dynamics (large σ → small σ)?", "At large noise the score is smooth and reliable everywhere; detail comes at small noise",
          ["It is faster on GPUs", "Small σ alone is always better", "It removes the need for a score network"],
          "Starting with large σ moves samples between modes; small σ refines detail."),
        Q("What does DDIM change compared with DDPM?", "The sampler — a deterministic update that can skip timesteps",
          ["The training objective", "The U-Net architecture", "The dataset"],
          "DDIM reuses the same trained model with fewer, larger steps."),
        Q("In this DDIM loop, what goes wrong?", "Float timesteps can't index alpha_bars",
          ["The loop runs backwards", "eps should be multiplied by 2", "x0_pred must be squared"],
          "Use torch.linspace(T-1, 0, steps).long() to get integer indices.", "timesteps = torch.linspace(T - 1, 0, 50)\nab_t = alpha_bars[timesteps[0]]"),
        Q("How is a classifier-free guided model trained?", "Drop the condition (replace it with ∅) for about 10–20% of training examples",
          ["Train a separate classifier", "Train two models", "Use only unconditional data"],
          "One model learns both ε(x_t, t, c) and ε(x_t, t, ∅)."),
        Q("What does raising the CFG scale γ do?", "Stronger prompt adherence with less diversity — too high over-saturates",
          ["More diversity", "Faster sampling", "Higher resolution"],
          "ε̃ = ε_uncond + γ(ε_cond − ε_uncond) extrapolates towards the condition."),
        ],
    6: [Q("Why does latent diffusion run in a VAE's latent space?", "It is 48× fewer numbers for SD 1.5, so every denoising step is far cheaper",
          ["Latents are easier to label", "Pixels can't be noised", "It removes the need for a text encoder"],
          "512×512×3 → 64×64×4 makes high-resolution diffusion affordable."),
        Q("What is vae.config.scaling_factor (0.18215 for SD 1.x) for?", "Rescaling latents to roughly unit variance for the diffusion model",
          ["Converting to float16", "Resizing images", "Normalising the text embeddings"],
          "Multiply after encoding, divide before decoding."),
        Q("Which parts of Stable Diffusion 1.x are trained during text-to-image training?", "Only the U-Net",
          ["The U-Net and the CLIP text encoder", "Only the VAE", "All three networks from scratch"],
          "The VAE and the CLIP text encoder stay frozen."),
        Q("How does the prompt influence the U-Net?", "Cross-attention: image features (queries) attend to text tokens (keys, values)",
          ["The prompt is added to the noise", "The prompt chooses the scheduler", "The VAE reads the prompt"],
          "Every transformer block in the U-Net has a cross-attention layer."),
        Q("What happens to words beyond CLIP's 77-token limit in SD 1.x?", "They are silently ignored",
          ["They cause an error", "They are moved to the negative prompt", "They become a second image"],
          "Put important words first or use tools that chunk long prompts."),
        Q("What is DreamBooth's prior-preservation loss for?", "Stopping the model from forgetting what the general class looks like",
          ["Making training faster", "Reducing the file size", "Adding a new text encoder"],
          "Generated class images ('a photo of dog') are trained alongside your subject."),
        Q("What does LoRA train?", "Small low-rank matrices A and B added to frozen weights",
          ["Every U-Net weight", "Only the VAE", "A new tokenizer"],
          "ΔW = B·A with rank r ≪ the layer size; B starts at zero so training starts from the original model."),
        Q("Why is LoRA's B matrix initialised to zero?", "So the adapted model starts identical to the original",
          ["To save memory", "To make A random", "To speed up inference"],
          "ΔW = B·A = 0 at step 0."),
        Q("How does ControlNet avoid damaging the pre-trained model at the start of training?", "Zero-initialised convolutions add exactly nothing at first",
          ["It freezes the condition encoder", "It trains on fewer images", "It lowers the learning rate to zero"],
          "The trainable copy's contribution grows from zero as training proceeds."),
        Q("Which condition image does a Canny ControlNet expect?", "An edge map",
          ["A depth map", "A pose skeleton", "A segmentation mask"],
          "Each ControlNet is trained for one condition type."),
        ],
    7: [Q("What happened to OpenAI's DALL-E models in the API?", "They were retired in May 2026; GPT Image models replaced them",
          ["They became free", "They were renamed gpt-image-1", "They now return only URLs"],
          "gpt-image-1 itself was shut down in October 2026 — use gpt-image-2 or newer."),
        Q("How do GPT Image models return images?", "As base64 data in b64_json",
          ["As a temporary URL", "As a file path on OpenAI's server", "As a NumPy array"],
          "Decode with base64.b64decode(response.data[0].b64_json)."),
        Q("Which workflow file does ComfyUI's /prompt API expect?", "The 'Export (API)' format",
          ["The normal saved .json", "A PNG with metadata", "A Python script"],
          "The UI save format stores layout; the API format maps node ids to class_type and inputs."),
        Q("How was CLIP trained?", "Contrastively, pulling matching image–caption pairs together and pushing others apart",
          ["As an ImageNet classifier", "As a GAN", "By next-token prediction only"],
          "For a batch of N pairs, N matches and N² − N non-matches."),
        Q("Why does this CLIP code give almost uniform probabilities?", "It skips CLIP's learned temperature (×100) before the softmax",
          ["The embeddings were normalised", "The model is in eval mode", "There are only four labels"],
          "Multiply by model.logit_scale.exp() first.", "probs = (image_features @ text_features.T).softmax(dim=-1)"),
        Q("What does BLIP-2's Q-Former do?", "Summarises the frozen image encoder's output into a few learned query tokens for the LLM",
          ["Generates images from text", "Replaces the LLM", "Quantises the image"],
          "32 queries bridge a frozen vision encoder and a frozen LLM."),
        Q("How do most open VLMs (Qwen-VL, Gemma, SmolVLM) connect vision to language?", "A vision encoder plus a projection that turns patches into LLM tokens",
          ["A Q-Former only", "A GAN discriminator", "OCR followed by text"],
          "The LLaVA-style design is simpler than BLIP-2's Q-Former."),
        Q("What is a responsible first step before shipping a VLM that reads charts?", "Measure its answers against ground truth on your own images",
          ["Assume it is accurate", "Use the largest model only", "Turn off the safety filter"],
          "VLMs can misread axes and invent numbers."),
        Q("How does MusicGen represent audio?", "As discrete EnCodec tokens predicted by a Transformer",
          ["As raw waveform samples predicted one by one", "As images of spectrograms", "As MIDI files"],
          "About 50 tokens per second of 32 kHz audio."),
        Q("What should accompany AI-generated speech you publish?", "Clear disclosure that the voice is AI-generated",
          ["Nothing", "A hidden watermark only", "A higher sample rate"],
          "Disclosure is required by OpenAI's policies and expected by listeners."),
        ],
    8: [Q("Where should a Gradio app load its diffusion model?", "Once at startup, outside the request handler",
          ["Inside the click handler", "On every slider change", "In the browser"],
          "Loading gigabytes per request makes every click slow."),
        Q("What does app.queue() do in a Gradio GPU app?", "Makes requests wait their turn instead of competing for the GPU",
          ["Caches results forever", "Adds a public link", "Switches to the CPU"],
          "Concurrent generations on one GPU can run out of memory."),
        Q("What's the simplest way to have Claude analyse a PDF with charts?", "Send it as a base64 document content block",
          ["Rasterise every page yourself first", "Extract text only", "Upload it to a URL shortener"],
          "The API gives the model each page's text and image."),
        Q("Why use structured outputs (messages.parse with a Pydantic model)?", "The response is guaranteed to match your schema",
          ["It's cheaper", "It removes the need for prompts", "It makes responses longer"],
          "No fragile json.loads on free text."),
        Q("How long is the decoder length in WatermarkDecoder('bytes', n)?", "The number of BITS embedded (bytes × 8)",
          ["The number of bytes", "Always 32", "The image width"],
          "A 9-byte message needs n = 72."),
        Q("Which edit is a frequency-domain (DWT-DCT) watermark most likely to survive?", "Mild JPEG compression",
          ["Heavy cropping and rotation", "Re-generating the image", "Screenshotting at a different size"],
          "Geometric edits misalign the blocks the bits were hidden in."),
        Q("What does a C2PA manifest for AI content record?", "Who made it, with what tool, when — signed, with digitalSourceType trainedAlgorithmicMedia",
          ["A visible logo", "The full training dataset", "The user's password"],
          "It is tamper-evident but can be stripped by platforms that drop metadata."),
        Q("In serve.py, why use apply_async(..., task_id=job_id) instead of delay()?", "So the id the client polls is the Celery task's id",
          ["delay() is deprecated", "apply_async is faster", "It loads the model"],
          "delay() creates its own random task id."),
        Q("A GPU costs the same per hour busy or idle. What mostly decides cost per image?", "Utilisation — how busy the GPU is",
          ["The prompt length", "The image format", "The time zone"],
          "Low utilisation multiplies the cost of every image."),
        Q("What makes a capstone GenAI app 'responsible'?", "Disclosure labels or provenance, content filtering, and logging",
          ["Using the biggest model", "Hiding that AI was used", "Removing error handling"],
          "Plus cost tracking and graceful handling of refusals and rate limits."),
        ],
}
WEEK_NAMES = {1: "Generative AI Foundations", 2: "Autoencoders & VAEs", 3: "Generative Adversarial Networks",
              4: "Conditional GANs & Image Translation", 5: "Diffusion Models", 6: "Stable Diffusion & ControlNet",
              7: "Multimodal AI & Audio Generation", 8: "Building & Deploying GenAI Applications"}
INSTALLS = {1: "%pip install -q scikit-learn", 4: "%pip install -q spandrel", 5: "%pip install -q scikit-learn",
            6: "%pip install -q diffusers transformers accelerate peft", 7: "%pip install -q open_clip_torch openai transformers",
            8: "%pip install -q invisible-watermark gradio anthropic openai celery pdfplumber"}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, ex in EXERCISES.items():       # only for lessons that still have no exercise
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
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    lf.path.write_text(re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt), encoding="utf-8", newline="\n")
    return log


SEED_TITLE = r"(\{title:')((?:[^'\\]|\\.)*)(',order_index:\d+,type:'\w+',content_url:'%s')"


def update_seed() -> list[str]:
    p = ROOT / f"admin/seed-{PREFIX}-course.html"
    s, log = p.read_text(encoding="utf-8"), []
    for key, title in LESSON_TITLES.items():
        s, n = re.subn(SEED_TITLE % key, lambda m: m.group(1) + title.replace("'", "\\'") + m.group(3), s, count=1)
        if n:
            log.append(f"seed title {key}")
    note = f"  // NOTE: quizzes for this course were replaced by docs/private/sql/{PREFIX}-course.sql (80 questions with explanations).\n"
    if "NOTE: quizzes" not in s:
        s2 = s.replace("<script>\nfunction toast", "<script>\n" + note + "  // Re-seeding from this page would restore the old quizzes — run that SQL again afterwards.\nfunction toast", 1)
        if s2 == s:
            raise SystemExit("seed page: could not find the script block to annotate")
        s = s2
        log.append("seed note")
    p.write_text(s, encoding="utf-8", newline="\n")
    return log


DB_TITLES = None
NB_TIP = ("> Tip: **File → Save a copy in Drive** first, and choose a **T4 GPU** runtime "
          "(*Runtime → Change runtime type*) — the diffusion and Stable Diffusion cells need it. "
          "Cells that call OpenAI, Anthropic or Stability AI need your own API key in Colab's *Secrets* panel.")


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = {k: t for t, k in re.findall(r"\{title:'((?:[^'\\]|\\.)*)',order_index:\d+,type:'\w+',content_url:'([\w-]+)'", seed)}
    return DB_TITLES.get(key, key).replace("\\'", "'")


def js_value(s: str) -> str:
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s[1:-1])


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    STR = r"('(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*" + STR + r",\s*(?:body:\s*" + STR + r",\s*)?hint:\s*" + STR, re.S)
    out = []
    for wk in range(1, 9):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom. Datasets and models download automatically on first use.\n\n"
                              + NB_TIP)]
        if wk in INSTALLS:
            cells.append(("code", "# Run once per session\n" + INSTALLS[wk]))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = re.match(r"#\s*([\w-]+\.py)\b", src)
                colab_cell = fm and fm.group(1).endswith("_colab.py")        # GPU-only cells: run them as-is in Colab
                cells.append(("code", f"%%writefile {fm.group(1)}\n{src}" if fm and not colab_cell else src))
            for et, body, hint in ex_re.findall(LessonFile(FILE).body(key)):
                desc = js_value(body) if body else ""
                cells.append(("markdown", f"### ✏️ Exercise: {js_value(et)}\n{desc}\n\n*Hint:* {js_value(hint)}\n\n*A full solution is in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L_ = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
          "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
          "begin;", "",
          "alter table public.quiz_questions add column if not exists explanation text;",
          "alter table public.quiz_questions add column if not exists code text;", "",
          "-- lesson titles that match the lesson content"]
    L_ += [f"update public.lessons set title = {sql_text(t)} where content_url = {sql_text(k)};" for k, t in LESSON_TITLES.items()]
    L_ += ["", "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
           f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        slots = [0, 1, 2, 3] * 3
        random.Random(f"{PREFIX}-w{wk}").shuffle(slots)
        for i, q in enumerate(qs):
            wrong, _ = shuffled_quiz(q["q"], q["wrong"][0], q["wrong"][1:], f"{PREFIX}-w{wk}-{i}")
            ci = slots[i]
            opts = wrong[:ci] + [q["right"]] + wrong[ci:]
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L_.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L_.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                  f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L_ += ["", "commit;", "",
           f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
           "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
           f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L_) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 8 and len(EXERCISES) == 36
    assert len(MISTAKES) == 40 and len(RESOURCES) == 40
    if "--sql-only" not in sys.argv:
        for line in apply_content() + update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in build_notebooks():
                print(" ", line)
    print("  SQL →", build_sql())
