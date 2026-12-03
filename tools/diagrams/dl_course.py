"""Teaching diagrams for the Deep Learning portal course → assets/lessons/dl/diagrams/*.svg

    python tools/diagrams/dl_course.py

Same palette and helpers as tools/diagrams/python_course.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "dl" / "diagrams"
RED_BG = "#F8E5E3"
GRID = "#C9CED4"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=13.5, mono=False, weight=700, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


def lines(x, y, text, size=12.5, color=NAVY, weight=700, gap=None, anchor="middle"):
    gap = gap or size * 1.35
    return "".join(t(x, y + i * gap, s, size, color, weight, anchor) for i, s in enumerate(text.split("\n")))


def circle(x, y, r, fill=TEAL_BG, stroke=TEAL, sw=1.8):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


# ── 1. one artificial neuron ───────────────────────────────────────────────────
def neuron():
    W, H = 760, 300
    b = heading(W, "One artificial neuron", "multiply each input by its weight, add them up with a bias, pass the sum through an activation")
    ys = [100, 155, 210]
    for i, y in enumerate(ys):
        b += pill(40, y - 18, 70, 36, f"x{i + 1}", TEAL_BG, TEAL, 15, mono=True)
        b += line(112, y, 318, 160 + (y - 155) * 0.25)
        b += t(200, y - 8 + (y - 155) * 0.1, f"× w{i + 1}", 13, GOLD, 700, mono=True)
    b += circle(355, 160, 40, NAVY_BG, NAVY) + t(355, 168, "Σ + b", 17, NAVY, 700, mono=True)
    b += line(396, 160, 470, 160)
    b += box(472, 128, 120, 64, GOLD_BG, GOLD, 10) + t(532, 156, "activation", 13, NAVY, 700) + t(532, 176, "f(z)", 14, NAVY, 700, mono=True)
    b += line(594, 160, 668, 160)
    b += pill(670, 142, 60, 36, "ŷ", TEAL_BG, TEAL, 16)
    b += t(380, 262, "output = f(w1·x1 + w2·x2 + w3·x3 + b)", 13.5, NAVY, 700, mono=True)
    b += t(380, 284, "training = finding good values for w and b", 12.5, MUTED)
    return svg(W, H, b, "An artificial neuron: weighted inputs are summed with a bias and passed through an activation function")


# ── 2. the training step: forward, loss, backward, update ──────────────────────
def training_step():
    W, H = 760, 330
    b = heading(W, "One training step in PyTorch", "forward pass left to right, gradients flow back right to left (autograd)")
    xs = [40, 190, 340, 490, 640]
    names = ["input x", "Linear\nW1, b1", "ReLU", "Linear\nW2, b2", "loss L"]
    for i, (x, n) in enumerate(zip(xs, names)):
        fill, st = (TEAL_BG, TEAL) if i in (0,) else (GOLD_BG, GOLD) if i == 4 else (NAVY_BG, NAVY)
        b += box(x, 92, 100, 62, fill, st, 10)
        b += lines(x + 50, 118 if "\n" in n else 128, n, 13.5)
        if i < 4:
            b += line(x + 102, 112, xs[i + 1] - 2, 112)
    for i in range(4, 0, -1):
        b += line(xs[i] - 2, 138, xs[i - 1] + 102, 138, gold=True)
    b += t(400, 80, "forward: model(x) → prediction → criterion(pred, y)", 12.5, NAVY, 700)
    b += t(400, 178, "backward: loss.backward() fills .grad = ∂L/∂W for every weight (chain rule)", 12.5, GOLD, 700)
    steps = [("optimiser.zero_grad()", "clear old gradients"), ("criterion(model(x), y)", "forward + loss"),
             ("loss.backward()", "compute gradients"), ("optimiser.step()", "W ← W − lr · ∂L/∂W")]
    for i, (code, what) in enumerate(steps):
        x = 30 + i * 180
        b += box(x, 214, 170, 74, "#fff", NAVY, 10)
        b += t(x + 85, 240, f"{i + 1}", 13, GOLD, 800) + t(x + 85, 260, code, 11, NAVY, 700, mono=True) + t(x + 85, 279, what, 11.5, MUTED)
    b += t(380, 314, "repeat for every mini-batch; one pass over the data = one epoch", 12.5, MUTED)
    return svg(W, H, b, "A training step: forward pass, loss, backward pass with gradients, optimiser update")


# ── 3. convolution ─────────────────────────────────────────────────────────────
def convolution():
    W, H = 760, 350
    b = heading(W, "A 3×3 filter sliding over an image", "each output value = sum of (pixel × weight) under the filter; stride 1, no padding: 6×6 → 4×4")
    c, x0, y0 = 30, 50, 90
    import random
    rnd = random.Random(3)
    for r in range(6):
        for k in range(6):
            hi = 1 <= r <= 3 and 1 <= k <= 3
            b += box(x0 + k * c, y0 + r * c, c, c, GOLD_BG if hi else "#fff", GOLD if hi else GRID, 0, 2 if hi else 1)
            b += t(x0 + k * c + c / 2, y0 + r * c + 20, rnd.randint(0, 9), 12, INK, 400, mono=True)
    b += t(x0 + 3 * c, y0 + 6 * c + 24, "input 6×6", 13, NAVY, 700)
    kern = [[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]]
    kx = 300
    b += t(kx + 1.5 * c, y0 - 10, "×", 1, "#fff")
    for r in range(3):
        for k in range(3):
            b += box(kx + k * c, y0 + 30 + r * c, c, c, TEAL_BG, TEAL, 0)
            b += t(kx + k * c + c / 2, y0 + 30 + r * c + 20, kern[r][k], 12.5, NAVY, 700, mono=True)
    b += t(kx + 1.5 * c, y0 + 30 + 3 * c + 24, "filter (learned)", 13, NAVY, 700)
    b += t(kx - 40, y0 + 80, "⊛", 26, NAVY, 700) + t(kx + 3 * c + 40, y0 + 80, "=", 26, NAVY, 700)
    ox = 500
    for r in range(4):
        for k in range(4):
            hi = r == 1 and k == 1
            b += box(ox + k * c, y0 + 15 + r * c, c, c, GOLD if hi else NAVY_BG, NAVY if not hi else GOLD, 0)
    b += t(ox + 2 * c, y0 + 15 + 4 * c + 24, "feature map 4×4", 13, NAVY, 700)
    b += path(f"M{x0 + 2.5 * c} {y0 + c - 2} C {x0 + 2.5 * c} 70, {ox + 1.5 * c} 70, {ox + 1.5 * c} {y0 + 13 + c}", GOLD, 1.6, gold=True)
    b += t(380, 336, "the same 9 weights are used at every position → few parameters, and a pattern is found wherever it appears", 12.5, MUTED)
    return svg(W, H, b, "A 3 by 3 convolution filter slides over a 6 by 6 input to produce a 4 by 4 feature map")


# ── 4. residual block ──────────────────────────────────────────────────────────
def residual_block():
    W, H = 760, 300
    b = heading(W, "A residual block learns a correction F(x), then adds x back", "if the layers learn nothing useful, F(x) → 0 and the block passes x through unchanged")
    y = 150
    b += pill(30, y - 20, 70, 40, "x", TEAL_BG, TEAL, 16, mono=True)
    xs = [140, 280, 420]
    labs = ["conv 3×3\nBN · ReLU", "conv 3×3\nBN", None]
    b += line(102, y, 138, y)
    for i in range(2):
        b += box(xs[i], y - 32, 120, 64, NAVY_BG, NAVY, 10) + lines(xs[i] + 60, y - 6, labs[i], 13)
        b += line(xs[i] + 122, y, xs[i] + 138, y)
    b += circle(452, y, 22, GOLD_BG, GOLD) + t(452, y + 8, "+", 24, NAVY, 800)
    b += line(476, y, 530, y)
    b += box(532, y - 22, 80, 44, NAVY_BG, NAVY, 10) + t(572, y + 5, "ReLU", 13.5, NAVY, 700)
    b += line(614, y, 660, y)
    b += pill(662, y - 20, 78, 40, "F(x)+x", TEAL_BG, TEAL, 14, mono=True)
    b += path(f"M66 {y - 22} C 66 70, 452 70, 452 {y - 24}", GOLD, 2, gold=True)
    b += t(260, 74, "shortcut: identity (or a 1×1 conv when the shape changes)", 12.5, GOLD, 700)
    b += t(380, 250, "gradients reach early layers through the shortcut → 100+ layer networks train well", 13, NAVY, 700)
    return svg(W, H, b, "Residual block: two convolution layers compute F of x, and a shortcut adds x back before the final ReLU")


# ── 5. transfer learning strategies ────────────────────────────────────────────
def transfer_learning():
    W, H = 760, 330
    b = heading(W, "Three ways to reuse a pretrained network", "how much you unfreeze depends on how much data you have and how far it is from ImageNet")
    cols = [("Feature extraction", "< 1,000 images", [1, 1, 1, 1], "train the head only\nlr head 1e-3"),
            ("Partial fine-tuning", "a few thousand images", [1, 1, 0, 0], "unfreeze the last blocks\nlr 1e-4 / head 1e-3"),
            ("Full fine-tuning", "10,000+ images or a\nvery different domain", [0, 0, 0, 0], "train everything\nlr 1e-5 / head 1e-4")]
    for i, (name, when, frozen, how) in enumerate(cols):
        x = 30 + i * 245
        b += t(x + 110, 92, name, 15, NAVY, 800)
        b += lines(x + 110, 112, when, 12, MUTED, 400, 15)
        for j, fz in enumerate(frozen):
            b += box(x + 30, 140 + j * 30, 160, 24, NAVY_BG if fz else GOLD_BG, NAVY if fz else GOLD, 4)
            b += t(x + 110, 157 + j * 30, f"block {j + 1} · {'frozen' if fz else 'trains'}", 11.5, NAVY if fz else GOLD, 700)
        b += box(x + 30, 262, 160, 26, TEAL_BG, TEAL, 4) + t(x + 110, 280, "new head · trains", 11.5, TEAL, 800)
        b += lines(x + 110, 306, how, 11, MUTED, 400, 13)
    return svg(W, H, b, "Feature extraction, partial fine-tuning and full fine-tuning compared by which blocks are frozen")


# ── 6. U-Net ───────────────────────────────────────────────────────────────────
def unet():
    W, H = 760, 330
    b = heading(W, "U-Net: shrink to understand, grow back to locate", "skip connections copy fine detail from the encoder to the decoder at each scale")
    levels = [(64, 256), (128, 128), (256, 64), (512, 32)]
    for i, (ch, size) in enumerate(levels):
        y = 86 + i * 52
        xl, xr, w = 60 + i * 50, 640 - i * 50, 70
        b += box(xl, y, w, 34, TEAL_BG, TEAL, 6) + t(xl + w / 2, y + 22, f"{ch} ch", 12, NAVY, 700)
        b += box(xr - w, y, w, 34, GOLD_BG, GOLD, 6) + t(xr - w / 2, y + 22, f"{ch} ch", 12, NAVY, 700)
        b += t(xl - 8, y + 22, f"{size}²", 11, MUTED, 400, "end")
        b += line(xl + w + 4, y + 17, xr - w - 6, y + 17, GOLD, 1.4, dash=True, gold=True)
        if i < 3:
            b += line(xl + 30, y + 36, xl + 80, y + 50)
            b += line(xr - 80, y + 50, xr - 30, y + 36)
    b += box(300, 294, 160, 30, NAVY_BG, NAVY, 6) + t(380, 314, "bottleneck 1024 ch, 16²", 12, NAVY, 700)
    b += line(250, 264, 300, 296) + line(460, 296, 510, 264)
    b += t(140, 318, "encoder: conv + max-pool", 12, TEAL, 700) + t(640, 318, "decoder: up-conv + concat", 12, GOLD, 700)
    b += t(380, 74, "copy & concatenate (skip connection)", 12, GOLD, 700)
    return svg(W, H, b, "U-Net architecture with an encoder path, a bottleneck, a decoder path and skip connections between matching levels")


# ── 7. LSTM cell ───────────────────────────────────────────────────────────────
def lstm_cell():
    W, H = 760, 330
    b = heading(W, "Inside an LSTM cell", "the cell state C runs along the top and is only scaled and added to — that is what keeps gradients alive")
    y = 100
    b += t(40, y + 5, "Cₜ₋₁", 15, NAVY, 700, "start") + line(80, y, 236, y)
    b += circle(260, y, 20, GOLD_BG, GOLD) + t(260, y + 6, "×", 20, NAVY, 800)
    b += line(282, y, 416, y)
    b += circle(440, y, 20, GOLD_BG, GOLD) + t(440, y + 6, "+", 22, NAVY, 800)
    b += line(462, y, 690, y) + t(700, y + 5, "Cₜ", 15, NAVY, 700, "start")
    gates = [(260, "forget fₜ\nσ", "what to erase"), (440, "input iₜ · C̃ₜ\nσ · tanh", "what to write"), (600, "output oₜ\nσ", "what to show")]
    for gx, lab, what in gates:
        b += box(gx - 75, 164, 150, 66, NAVY_BG, NAVY, 10) + lines(gx, 184, lab, 12.5)
        b += t(gx, 220, what, 11.5, MUTED)
        if gx != 600:
            b += line(gx, 168, gx, y + 22)
    b += line(600, y + 2, 600, 162, arrow=False, dash=True)
    b += box(560, 262, 80, 36, TEAL_BG, TEAL, 8) + t(600, 285, "hₜ", 14, NAVY, 700)
    b += line(600, 232, 600, 260)
    b += box(40, 262, 200, 36, TEAL_BG, TEAL, 8) + t(140, 285, "inputs: xₜ and hₜ₋₁", 12.5, NAVY, 700)
    b += path("M242 280 C 290 280, 300 260, 300 233", NAVY, 1.4) + path("M242 286 C 400 300, 440 270, 440 233", NAVY, 1.4)
    b += t(250, 320, "Cₜ = fₜ ⊙ Cₜ₋₁ + iₜ ⊙ C̃ₜ", 13.5, NAVY, 700, mono=True) + t(540, 320, "hₜ = oₜ ⊙ tanh(Cₜ)", 13.5, NAVY, 700, mono=True)
    return svg(W, H, b, "LSTM cell with forget, input and output gates acting on the cell state")


# ── 8. scaled dot-product attention ────────────────────────────────────────────
def attention():
    W, H = 760, 320
    b = heading(W, "Scaled dot-product attention", "every token asks a question (Q), every token offers a label (K) and content (V)")
    b += pill(40, 90, 70, 40, "Q", TEAL_BG, TEAL, 17, mono=True) + pill(40, 150, 70, 40, "K", TEAL_BG, TEAL, 17, mono=True)
    b += pill(40, 236, 70, 40, "V", GOLD_BG, GOLD, 17, mono=True)
    steps = [(150, "QKᵀ", "how well each query\nmatches each key"), (310, "÷ √dₖ", "keeps scores in\na sensible range"),
             (470, "softmax", "each row → weights\nthat sum to 1")]
    for x, lab, why in steps:
        b += box(x, 112, 130, 56, NAVY_BG, NAVY, 10) + t(x + 65, 146, lab, 15, NAVY, 700, mono=True)
        b += lines(x + 65, 190, why, 11.5, MUTED, 400, 14)
    b += line(112, 110, 148, 132) + line(112, 170, 148, 150)
    b += line(282, 140, 308, 140) + line(442, 140, 468, 140)
    b += box(630, 180, 100, 56, GOLD_BG, GOLD, 10) + t(680, 214, "× V", 15, NAVY, 700, mono=True)
    b += path("M600 168 C 640 168, 680 150, 680 178")
    b += path("M112 256 C 400 300, 600 270, 628 220")
    b += t(680, 262, "output: a weighted", 11.5, MUTED) + t(680, 276, "mix of the values", 11.5, MUTED)
    b += t(380, 308, "Attention(Q, K, V) = softmax(QKᵀ / √dₖ) · V", 14, NAVY, 700, mono=True)
    return svg(W, H, b, "Scaled dot-product attention: Q times K transpose, divided by root d k, softmax, multiplied by V")


# ── 9. pre-LN transformer block ────────────────────────────────────────────────
def transformer_block():
    W, H = 760, 340
    b = heading(W, "One transformer encoder block (pre-LayerNorm)", "stack 6, 12 or 96 of these; GPT-style decoders add a causal mask")
    y = 160
    b += pill(20, y - 20, 90, 40, "tokens", TEAL_BG, TEAL, 13)
    parts = [(150, "LayerNorm", NAVY_BG, NAVY), (270, "Multi-head\nattention", GOLD_BG, GOLD), (430, "LayerNorm", NAVY_BG, NAVY), (550, "Feed-forward\n(MLP, GELU)", GOLD_BG, GOLD)]
    b += line(112, y, 148, y)
    for x, lab, fill, st in parts:
        b += box(x, y - 32, 100, 64, fill, st, 10) + lines(x + 50, y - 6 if "\n" in lab else y + 5, lab, 12.5)
    b += line(252, y, 268, y)
    b += circle(395, y, 16, "#fff", NAVY) + t(395, y + 6, "+", 18, NAVY, 800) + line(372, y, 377, y)
    b += line(412, y, 428, y) + line(532, y, 548, y)
    b += circle(690, y, 16, "#fff", NAVY) + t(690, y + 6, "+", 18, NAVY, 800) + line(652, y, 672, y)
    b += line(708, y, 740, y)
    b += path(f"M130 {y} C 130 70, 395 70, 395 {y - 18}", TEAL, 1.6)
    b += path(f"M415 {y} C 415 260, 690 260, 690 {y + 18}", TEAL, 1.6)
    b += t(262, 88, "residual", 12, TEAL, 700) + t(552, 250, "residual", 12, TEAL, 700)
    b += t(230, 300, "x = x + Attention(LN(x))", 13.5, NAVY, 700, mono=True) + t(540, 300, "x = x + FFN(LN(x))", 13.5, NAVY, 700, mono=True)
    b += t(380, 324, "positional encodings are added to the tokens first — attention alone ignores word order", 12, MUTED)
    return svg(W, H, b, "Pre-LayerNorm transformer block: layer norm, multi-head attention, residual add, layer norm, feed-forward, residual add")


# ── 10. ViT patches ────────────────────────────────────────────────────────────
def vit_patches():
    W, H = 760, 300
    b = heading(W, "Vision Transformer: an image becomes a sentence of patches", "224×224 image, 16×16 patches → 14×14 = 196 tokens, plus one [CLS] token")
    x0, y0, c = 40, 90, 36
    for r in range(4):
        for k in range(4):
            b += box(x0 + k * c, y0 + r * c, c - 2, c - 2, TEAL_BG if (r + k) % 2 else NAVY_BG, TEAL, 2)
    b += t(x0 + 2 * c, y0 + 4 * c + 22, "image cut into patches", 12, NAVY, 700)
    b += line(x0 + 4 * c + 10, y0 + 2 * c, 230, y0 + 2 * c)
    b += box(232, 140, 110, 52, NAVY_BG, NAVY, 10) + lines(287, 160, "flatten +\nlinear embed", 12)
    b += line(344, 166, 372, 166)
    for i in range(7):
        x = 376 + i * 30
        lab = "C" if i == 0 else ("…" if i == 5 else str(i if i < 5 else 196))
        b += box(x, 150, 26, 32, GOLD_BG if i == 0 else TEAL_BG, GOLD if i == 0 else TEAL, 4) + t(x + 13, 171, lab, 11, NAVY, 700)
    b += t(480, 136, "[CLS] + patch tokens + position embeddings", 11.5, MUTED)
    b += line(586, 166, 606, 166)
    b += box(608, 136, 120, 60, NAVY_BG, NAVY, 10) + lines(668, 160, "transformer\nencoder × 12", 12)
    b += line(668, 198, 668, 228) + pill(618, 230, 100, 34, "class", GOLD_BG, GOLD, 12.5)
    b += t(668, 282, "head reads the [CLS] output", 11.5, MUTED)
    return svg(W, H, b, "ViT splits an image into patches, embeds them as tokens with a class token, and runs a transformer encoder")


# ── 11. VAE vs GAN ─────────────────────────────────────────────────────────────
def vae_gan():
    W, H = 760, 340
    b = heading(W, "Two classic generators", "a VAE learns to compress and rebuild; a GAN learns by fooling a critic")
    b += t(190, 92, "Variational autoencoder", 15, NAVY, 800)
    b += pill(20, 120, 50, 40, "x", TEAL_BG, TEAL, 15, mono=True) + line(72, 140, 92, 140)
    b += box(94, 112, 80, 56, NAVY_BG, NAVY, 10) + t(134, 145, "encoder", 12.5, NAVY, 700)
    b += line(176, 140, 196, 140)
    b += box(198, 112, 70, 56, GOLD_BG, GOLD, 10) + lines(233, 134, "μ, σ\nz = μ+σε", 11.5)
    b += line(270, 140, 290, 140)
    b += box(292, 112, 70, 56, NAVY_BG, NAVY, 10) + t(327, 145, "decoder", 12.5, NAVY, 700)
    b += t(190, 200, "loss = reconstruction + β · KL(q(z|x) ‖ N(0, I))", 11.5, NAVY, 700, mono=True)
    b += lines(190, 226, "smooth latent space · stable training\nsamples tend to be blurry", 12, MUTED, 400, 16)
    b += line(380, 84, 380, 320, GRID, 1.2, arrow=False)
    b += t(575, 92, "Generative adversarial network", 15, NAVY, 800)
    b += pill(400, 120, 60, 40, "noise z", TEAL_BG, TEAL, 11.5) + line(462, 140, 482, 140)
    b += box(484, 112, 90, 56, GOLD_BG, GOLD, 10) + t(529, 145, "generator", 12.5, NAVY, 700)
    b += line(576, 140, 620, 160)
    b += pill(560, 196, 70, 34, "real x", TEAL_BG, TEAL, 11.5) + line(632, 206, 646, 192)
    b += box(648, 136, 96, 56, NAVY_BG, NAVY, 10) + lines(696, 158, "discrim-\ninator", 12)
    b += t(696, 214, "real or fake?", 11.5, MUTED)
    b += lines(575, 256, "sharp samples · unstable training\nmode collapse: a few outputs repeated", 12, MUTED, 400, 16)
    return svg(W, H, b, "A variational autoencoder compared with a generative adversarial network")


# ── 12. diffusion ──────────────────────────────────────────────────────────────
def diffusion():
    W, H = 760, 290
    b = heading(W, "Diffusion: add noise step by step, learn to remove it", "training: predict the noise ε in xₜ · sampling: start from pure noise and denoise T times")
    labels = ["x₀ image", "x₂₅₀", "x₅₀₀", "x₇₅₀", "x_T noise"]
    for i, lab in enumerate(labels):
        x = 40 + i * 145
        shade = ["#10263D", "#3E5570", "#7A8A9C", "#B5BEC8", "#E8ECF1"][i]
        b += f'<rect x="{x}" y="110" width="90" height="70" rx="8" fill="{shade}" stroke="{NAVY}" stroke-width="1.4"/>'
        b += t(x + 45, 200, lab, 12.5, NAVY, 700)
        if i < 4:
            b += line(x + 94, 126, x + 141, 126, TEAL)
            b += line(x + 141, 164, x + 94, 164, gold=True)
    b += t(380, 98, "forward q: add Gaussian noise (fixed, no learning)", 12.5, TEAL, 700)
    b += t(380, 232, "reverse: a U-Net / transformer predicts the noise and removes a little at each step", 12.5, GOLD, 700)
    b += t(380, 262, "Stable Diffusion runs this in a 64×64×4 latent space and steers it with text via cross-attention", 12, MUTED)
    return svg(W, H, b, "Diffusion models: forward process adds noise, learned reverse process removes it")


# ── 13. CLIP contrastive matrix ────────────────────────────────────────────────
def clip_matrix():
    W, H = 760, 340
    b = heading(W, "CLIP: match each image with its own caption", "a batch of N pairs gives an N×N similarity matrix; training pushes the diagonal up and the rest down")
    caps = ["a dog on grass", "two cats", "a red bus", "a bowl of rice"]
    x0, y0, c = 300, 110, 46
    for j, cap in enumerate(caps):
        b += t(x0 + j * c + c / 2, y0 - 10, f"T{j + 1}", 12.5, TEAL, 800)
        b += t(x0 + 4 * c + 18, y0 - 10 + 0, "", 1)
    for i in range(4):
        b += box(x0 - 60, y0 + i * c + 6, 44, 34, NAVY_BG, NAVY, 6) + t(x0 - 38, y0 + i * c + 28, f"I{i + 1}", 12.5, NAVY, 800)
        for j in range(4):
            diag = i == j
            b += box(x0 + j * c, y0 + i * c, c - 4, c - 4, GOLD if diag else "#F3F5F7", GOLD if diag else GRID, 4)
            b += t(x0 + j * c + c / 2 - 2, y0 + i * c + 26, "high" if diag else "low", 10.5, "#fff" if diag else MUTED, 700)
    for j, cap in enumerate(caps):
        b += t(520, 128 + j * 24, f"T{j + 1}: \"{cap}\"", 12.5, NAVY, 400, "start")
    b += t(80, 140, "image", 13, NAVY, 700) + t(80, 158, "encoder", 13, NAVY, 700)
    b += t(80, 210, "text", 13, TEAL, 700) + t(80, 228, "encoder", 13, TEAL, 700)
    b += t(380, 318, "zero-shot: embed \"a photo of a {label}\" for every label and pick the most similar one", 12.5, MUTED)
    return svg(W, H, b, "CLIP contrastive training: images and captions in a batch form a similarity matrix with matches on the diagonal")


# ── 14. LoRA ───────────────────────────────────────────────────────────────────
def lora():
    W, H = 760, 320
    b = heading(W, "LoRA: freeze W, train a thin side path", "for d = 4096 and r = 8: 65,536 trainable numbers instead of 16.8 million")
    b += pill(40, 150, 60, 40, "x", TEAL_BG, TEAL, 16, mono=True)
    b += path("M102 170 C 140 170, 150 110, 200 110") + path("M102 170 C 140 170, 150 240, 200 240")
    b += box(202, 76, 200, 68, NAVY_BG, NAVY, 10) + lines(302, 102, "W  (d × d)\nfrozen pretrained weight", 12.5)
    b += box(202, 206, 70, 68, GOLD_BG, GOLD, 10) + lines(237, 232, "A\nr × d", 12.5)
    b += line(274, 240, 300, 240)
    b += box(302, 206, 70, 68, GOLD_BG, GOLD, 10) + lines(337, 232, "B\nd × r", 12.5)
    b += t(287, 296, "trainable · B starts at zero", 12, GOLD, 700)
    b += circle(500, 170, 20, "#fff", NAVY) + t(500, 177, "+", 20, NAVY, 800)
    b += path("M404 110 C 450 110, 470 140, 484 156") + path("M374 240 C 450 240, 470 200, 484 184")
    b += t(430, 216, "× α/r", 12.5, GOLD, 700, mono=True)
    b += line(522, 170, 560, 170)
    b += pill(562, 150, 170, 40, "Wx + (α/r)·BAx", TEAL_BG, TEAL, 13, mono=True)
    b += t(380, 56 + 250, "", 1)
    return svg(W, H, b, "LoRA adds a low-rank trainable path B times A beside a frozen weight matrix W")


# ── 15. RL loop ────────────────────────────────────────────────────────────────
def rl_loop():
    W, H = 760, 290
    b = heading(W, "The reinforcement-learning loop", "the agent learns a policy π(a | s) that maximises the discounted sum of future rewards")
    b += box(90, 110, 200, 90, NAVY_BG, NAVY, 14) + lines(190, 145, "Agent\npolicy network π", 14)
    b += box(470, 110, 200, 90, TEAL_BG, TEAL, 14) + lines(570, 145, "Environment\ngame · robot · user", 14)
    b += path("M292 130 C 360 100, 400 100, 468 130", GOLD, 2, gold=True) + t(380, 100, "action aₜ", 13, GOLD, 800)
    b += path("M468 180 C 400 210, 360 210, 292 180") + t(380, 222, "next state sₜ₊₁ and reward rₜ", 13, NAVY, 800)
    b += t(380, 266, "DQN learns Q(s, a) from a replay buffer · PPO updates π directly, in small clipped steps", 12.5, MUTED)
    return svg(W, H, b, "Reinforcement learning loop: the agent sends actions, the environment returns states and rewards")


# ── 16. deployment path ────────────────────────────────────────────────────────
def deploy_path():
    W, H = 760, 260
    b = heading(W, "From a trained model to an API", "export once, then serve with a lean runtime — no training code in production")
    steps = [("PyTorch\nmodel.pt", NAVY_BG, NAVY), ("torch.onnx\n.export()", GOLD_BG, GOLD), ("model.onnx\n(check_model)", NAVY_BG, NAVY),
             ("ONNX Runtime\nsession.run()", TEAL_BG, TEAL), ("FastAPI\nPOST /classify", TEAL_BG, TEAL)]
    w, gap = 118, 24
    x0 = (W - (5 * w + 4 * gap)) / 2
    for i, (lab, fill, st) in enumerate(steps):
        x = x0 + i * (w + gap)
        b += box(x, 100, w, 64, fill, st, 10) + lines(x + w / 2, 126, lab, 12.5)
        if i < 4:
            b += line(x + w + 2, 132, x + w + gap - 2, 132)
    b += t(380, 200, "check: the ONNX output matches PyTorch (np.allclose) before you ship", 12.5, NAVY, 700)
    b += t(380, 226, "scale-out options: Docker + a cloud container service · NVIDIA Triton for GPU batching", 12, MUTED)
    return svg(W, H, b, "Deployment path: PyTorch model exported to ONNX, run by ONNX Runtime behind a FastAPI endpoint")


# ── 17. GNN message passing ────────────────────────────────────────────────────
def message_passing():
    W, H = 760, 300
    b = heading(W, "Message passing in a graph neural network", "each layer: every node gathers its neighbours' vectors, aggregates them, updates itself")
    nodes = {"v": (380, 170), "a": (250, 110), "b": (260, 240), "c": (510, 110), "d": (520, 240), "e": (640, 175)}
    edges = [("a", "v"), ("b", "v"), ("c", "v"), ("d", "v"), ("c", "e"), ("d", "e")]
    for u, w in edges:
        (x1, y1), (x2, y2) = nodes[u], nodes[w]
        if w == "v":
            b += line(x1 + (x2 - x1) * 0.18, y1 + (y2 - y1) * 0.18, x1 + (x2 - x1) * 0.78, y1 + (y2 - y1) * 0.78, GOLD, 2, gold=True)
        else:
            b += line(x1, y1, x2, y2, GRID, 1.6, arrow=False)
    for n, (x, y) in nodes.items():
        main = n == "v"
        b += circle(x, y, 30 if main else 22, GOLD_BG if main else TEAL_BG, GOLD if main else TEAL)
        b += t(x, y + 5, n, 15, NAVY, 800, mono=True)
    b += t(130, 160, "h_v ← UPDATE(h_v,", 12.5, NAVY, 700, mono=True) + t(130, 180, "AGG{h_u : u ∈ N(v)})", 12.5, NAVY, 700, mono=True)
    b += t(380, 286, "after K layers a node has seen its K-hop neighbourhood · GCN: normalised sum · GAT: attention weights", 12, MUTED)
    return svg(W, H, b, "Message passing: node v aggregates messages from neighbours a, b, c and d")


DIAGRAMS = {"neuron": neuron, "training-step": training_step, "convolution": convolution, "residual-block": residual_block,
            "transfer-learning": transfer_learning, "unet": unet, "lstm-cell": lstm_cell, "attention": attention,
            "transformer-block": transformer_block, "vit-patches": vit_patches, "vae-gan": vae_gan, "diffusion": diffusion,
            "clip-matrix": clip_matrix, "lora": lora, "rl-loop": rl_loop, "deploy-path": deploy_path, "message-passing": message_passing}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
