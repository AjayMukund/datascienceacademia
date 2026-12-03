"""Teaching diagrams for the Generative AI portal course → assets/lessons/genai/diagrams/*.svg

    python tools/diagrams/genai_course.py

Same palette and helpers as tools/diagrams/python_course.py, dl_course.py and cv_course.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import GRID, circle, lines, pill  # noqa: E402
from cv_course import rect  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "genai" / "diagrams"
RED_BG = "#F6E3E1"


def flow(steps, y, x0=30, w=130, gap=22, h=78, hi=(), arrow_y=None):
    """A row of boxes (title, subtitle) joined by arrows. hi = indices drawn in gold."""
    b = ""
    for i, (n, d) in enumerate(steps):
        x = x0 + i * (w + gap)
        gold = i in hi
        b += box(x, y, w, h, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 10)
        b += t(x + w / 2, y + 26, n, 13, NAVY, 800) + lines(x + w / 2, y + 47, d, 11, MUTED, 400, 14)
        if i < len(steps) - 1:
            ay = arrow_y or y + h / 2
            b += line(x + w + 2, ay, x + w + gap - 2, ay)
    return b


def digit(x, y, s=1.0, col=NAVY):
    """A tiny stylised hand-written 7 inside a square."""
    return rect(x, y, 34 * s, 34 * s, GRID, "#F3F5F7", 1, rx=4) + path(
        f"M{x + 8 * s},{y + 9 * s} L{x + 26 * s},{y + 9 * s} L{x + 14 * s},{y + 28 * s}", col, 2.6 * s, False)


# 1. discriminative vs generative
def gen_vs_disc():
    W, H = 760, 300
    b = heading(W, "Discriminative vs generative", "one learns a boundary between classes, the other learns what the data looks like")
    b += rect(40, 80, 320, 170, GRID, "#F7F8FA", 1, rx=10) + rect(400, 80, 320, 170, GRID, "#F7F8FA", 1, rx=10)
    import random
    rnd = random.Random(3)
    for cx, cy, col in [(130, 150, NAVY), (270, 185, GOLD)]:
        for _ in range(22):
            b += circle(cx + rnd.gauss(0, 26), cy + rnd.gauss(0, 18), 4, col, col, 1)
    b += path("M150,240 C190,190 230,140 290,92", RED, 2.4, False)
    b += t(200, 270, "P(y | x): learn the boundary", 13, NAVY, 800)
    for cx, cy, col in [(490, 150, NAVY), (630, 185, GOLD)]:
        for rx_, ry in [(70, 44), (48, 30), (26, 16)]:
            b += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx_}" ry="{ry}" fill="none" stroke="{col}" stroke-width="1.6" opacity="0.8"/>'
    b += circle(560, 120, 6, TEAL_BG, TEAL, 2) + t(560, 104, "new sample", 11, TEAL, 700)
    b += t(560, 270, "P(x) or P(x, y): learn the density — then sample from it", 13, NAVY, 800)
    return svg(W, H, b, "A discriminative model draws a boundary between two classes; a generative model learns each class's density and can sample new points")


# 2. model families
def model_families():
    W, H = 760, 330
    b = heading(W, "Five ways to make density estimation tractable", "every generator maps simple noise to data — they differ in how they are trained")
    rows = [("VAE", "encode → sample z → decode", "maximise the ELBO", "fast · stable · blurrier"),
            ("GAN", "noise → generator ⇄ discriminator", "adversarial game", "sharp · fast · unstable"),
            ("Normalising flow", "invertible layers z ⇄ x", "exact likelihood", "exact · constrained design"),
            ("Diffusion / flow matching", "noise → denoise, step by step", "predict the noise", "best quality · many steps"),
            ("Autoregressive", "x₁ → x₂ → … one token at a time", "next-token likelihood", "text, audio, code · sequential")]
    for i, (n, how, obj, trade) in enumerate(rows):
        y = 74 + i * 48
        gold = i == 3
        b += box(30, y, 180, 38, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 8) + t(120, y + 24, n, 13, NAVY, 800)
        b += t(222, y + 24, how, 12, NAVY, 700, "start") + t(470, y + 24, obj, 11.5, TEAL, 700, "start") + t(600, y + 24, trade, 10.5, MUTED, 400, "start")
    return svg(W, H, b, "VAEs, GANs, normalising flows, diffusion models and autoregressive models compared by how they generate, their training objective and their trade-offs")


# 3. landscape
def genai_landscape():
    W, H = 760, 320
    b = heading(W, "What generative AI produces today", "the same few model families, applied to every kind of data")
    cols = [("Text & code", "GPT, Claude, Gemini,\nopen Llama, Qwen", "autoregressive\nTransformers"),
            ("Images", "GPT Image, FLUX, SD 3.5,\nMidjourney, Imagen", "diffusion / flow matching"),
            ("Video & 3D", "Veo, Runway, Kling, Wan ·\nTRELLIS, Hunyuan3D", "diffusion Transformers"),
            ("Audio & music", "TTS, voice cloning,\nSuno, MusicGen", "audio tokens + Transformers"),
            ("Science", "AlphaFold 3,\nRFdiffusion", "diffusion over structures")]
    for i, (n, ex, fam) in enumerate(cols):
        x = 24 + i * 146
        b += box(x, 84, 136, 150, GOLD_BG if i == 1 else NAVY_BG, GOLD if i == 1 else NAVY, 10)
        b += t(x + 68, 110, n, 13.5, NAVY, 800) + lines(x + 68, 140, ex, 10.5, NAVY, 600, 15) + lines(x + 68, 196, fam.replace(" / ", " /\n").replace(" + ", " +\n").replace("diffusion T", "diffusion\nT").replace("over s", "over\ns"), 10.5, TEAL, 700, 14)
    b += box(24, 252, 712, 46, RED_BG, RED, 8)
    b += t(380, 280, "Same risks everywhere: deepfakes · copyright · bias · disclosure → provenance (C2PA) and watermarks (week 8)", 12.5, NAVY, 700)
    return svg(W, H, b, "Generative AI applications across text and code, images, video and 3D, audio and science, with the model family behind each")


# 4. VAE with reparameterisation
def vae_reparam():
    W, H = 760, 296
    b = heading(W, "A VAE encodes a distribution, not a point", "the reparameterisation trick moves the randomness into ε so gradients reach μ and σ")
    b += digit(30, 120, 1.4)
    b += line(84, 144, 112, 144) + box(114, 108, 110, 72, NAVY_BG, NAVY, 10) + t(169, 140, "Encoder", 13.5, NAVY, 800) + t(169, 160, "q(z | x)", 12, MUTED, 400, mono=True)
    b += line(226, 128, 270, 110) + line(226, 160, 270, 178)
    b += pill(272, 92, 70, 32, "μ", TEAL_BG, TEAL, 15) + pill(272, 162, 70, 32, "σ", TEAL_BG, TEAL, 15)
    b += pill(272, 222, 70, 32, "ε ~ N(0,I)", GOLD_BG, GOLD, 11)
    b += box(380, 118, 150, 52, GOLD_BG, GOLD, 10) + t(455, 149, "z = μ + σ · ε", 14, NAVY, 800, mono=True)
    b += line(344, 108, 378, 132) + line(344, 178, 378, 156) + line(344, 236, 400, 172, gold=True)
    b += line(532, 144, 560, 144) + box(562, 108, 100, 72, NAVY_BG, NAVY, 10) + t(612, 140, "Decoder", 13.5, NAVY, 800) + t(612, 160, "p(x | z)", 12, MUTED, 400, mono=True)
    b += line(664, 144, 690, 144) + digit(694, 127, 1.0)
    b += t(380, 280, "loss = reconstruction  +  β · KL( q(z|x) ‖ N(0, I) )", 13, NAVY, 700, mono=True)
    return svg(W, H, b, "VAE: the encoder outputs mu and sigma, z is mu plus sigma times epsilon, the decoder reconstructs the image")


# 5. GAN loop
def gan_loop():
    W, H = 760, 290
    b = heading(W, "The GAN game", "the discriminator learns to spot fakes; the generator learns from the discriminator's gradient")
    b += pill(30, 120, 90, 36, "z ~ N(0, I)", GOLD_BG, GOLD, 12)
    b += line(122, 138, 160, 138) + box(162, 100, 130, 76, NAVY_BG, NAVY, 10) + t(227, 133, "Generator G", 13.5, NAVY, 800) + t(227, 154, "noise → image", 11, MUTED)
    b += line(294, 138, 340, 138) + digit(342, 121, 1.0) + t(359, 112, "fake", 11, RED, 700)
    b += digit(342, 205, 1.0, TEAL) + t(359, 255, "real", 11, TEAL, 700)
    b += line(380, 138, 450, 160) + line(380, 222, 450, 186)
    b += box(452, 134, 150, 76, NAVY_BG, NAVY, 10) + t(527, 166, "Discriminator D", 13.5, NAVY, 800) + t(527, 187, "P(real)", 11, MUTED, 400, mono=True)
    b += line(604, 172, 640, 172) + pill(642, 154, 96, 36, "0 … 1", GOLD_BG, GOLD, 13)
    b += path("M527,132 C527,84 227,80 227,96", RED, 1.8, True)
    b += t(377, 270, "gradient: \"make D say real\" (non-saturating loss)", 12, RED, 700)
    return svg(W, H, b, "Generator turns noise into a fake image; the discriminator scores real and fake images; its gradient trains the generator")


# 6. DCGAN generator
def dcgan_generator():
    W, H = 760, 250
    b = heading(W, "DCGAN generator: transposed convolutions grow the image", "each step doubles the size and halves the channels — batch-norm + ReLU between, Tanh at the end")
    sizes = [("z", "100 × 1 × 1", 14), ("4×4", "512 ch", 30), ("8×8", "256 ch", 44), ("16×16", "128 ch", 58), ("32×32", "64 ch", 74), ("64×64", "3 ch (RGB)", 92)]
    x = 30
    for i, (n, ch, s) in enumerate(sizes):
        y = 150 - s / 2
        fill, st = (GOLD_BG, GOLD) if i == 5 else (TEAL_BG, TEAL) if i == 0 else (NAVY_BG, NAVY)
        b += box(x, y, s, s, fill, st, 4)
        b += t(x + s / 2, 210, n, 12.5, NAVY, 800) + t(x + s / 2, 226, ch, 11, MUTED)
        if i < 5:
            b += line(x + s + 6, 150, x + s + 56, 150) + t(x + s + 31, 140, "ConvT", 10, MUTED)
        x += s + 62
    return svg(W, H, b, "DCGAN generator: from a 100-dimensional noise vector through 4x4, 8x8, 16x16 and 32x32 feature maps to a 64x64 RGB image")


# 7. GAN failure modes
def gan_diagnosis():
    W, H = 760, 300
    b = heading(W, "Reading a GAN that is going wrong", "watch D(real), D(fake) and the samples — not just the losses")
    rows = [("D(real) → 1, D(fake) → 0", "discriminator wins, G gets no signal", "lower D's LR · label smoothing · instance noise"),
            ("Samples all look alike", "mode collapse", "minibatch std / discrimination · WGAN-GP · more data"),
            ("Losses spike and oscillate", "unstable game", "spectral norm · TTUR · smaller LR · gradient penalty"),
            ("D ≈ 0.5 from the very first step", "discriminator too weak", "more capacity · higher LR for D")]
    b += t(125, 82, "symptom", 12, MUTED, 700) + t(345, 82, "diagnosis", 12, MUTED, 700) + t(600, 82, "remedy", 12, MUTED, 700)
    for i, (s, d, r) in enumerate(rows):
        y = 92 + i * 50
        b += box(24, y, 202, 40, RED_BG, RED, 8) + t(125, y + 25, s, 11, NAVY, 700)
        b += line(228, y + 20, 246, y + 20) + box(248, y, 194, 40, NAVY_BG, NAVY, 8) + t(345, y + 25, d, 10.5, NAVY, 700)
        b += line(444, y + 20, 462, y + 20) + box(464, y, 272, 40, TEAL_BG, TEAL, 8) + t(600, y + 25, r, 10, NAVY, 600)
    return svg(W, H, b, "GAN failure symptoms, their diagnosis and remedies: discriminator winning, mode collapse, oscillation, weak discriminator")


# 8. conditional GAN
def cgan():
    W, H = 760, 270
    b = heading(W, "Conditional GAN: both players see the label", "D must judge \"is this a realistic 3?\", not just \"is this realistic?\"")
    b += pill(30, 96, 90, 32, "z (noise)", GOLD_BG, GOLD, 12) + pill(30, 150, 90, 32, "y = 3", TEAL_BG, TEAL, 13)
    b += line(122, 112, 168, 128) + line(122, 166, 168, 150)
    b += box(170, 104, 130, 70, NAVY_BG, NAVY, 10) + t(235, 134, "G(z, y)", 14, NAVY, 800, mono=True) + t(235, 156, "embed y, concat", 11, MUTED)
    b += line(302, 139, 350, 139) + digit(352, 122, 1.0)
    b += line(390, 139, 450, 139) + box(452, 104, 150, 70, NAVY_BG, NAVY, 10) + t(527, 134, "D(x, y)", 14, NAVY, 800, mono=True) + t(527, 156, "concat or projection", 11, MUTED)
    b += path("M76,184 C76,240 527,240 527,176", TEAL, 1.8, True)
    b += line(604, 139, 640, 139) + pill(642, 121, 96, 36, "real 3?", GOLD_BG, GOLD, 13)
    return svg(W, H, b, "Conditional GAN: the class label y is fed to both the generator G(z, y) and the discriminator D(x, y)")


# 9. Pix2Pix
def pix2pix():
    W, H = 760, 280
    b = heading(W, "Pix2Pix: a U-Net generator and a PatchGAN judge", "paired data — every input sketch has its true photo")
    b += rect(30, 100, 80, 80, NAVY, "#F3F5F7", 1.4, rx=6) + path("M45,165 L70,120 L95,165 Z", NAVY, 2, False) + t(70, 198, "input (edges)", 11, MUTED)
    b += line(112, 140, 140, 140)
    for i, (x, hgt) in enumerate([(142, 90), (170, 60), (196, 36), (222, 60), (250, 90)]):
        b += box(x, 140 - hgt / 2, 22, hgt, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 4)
    b += path("M153,95 C153,80 261,80 261,95", TEAL, 1.6, True) + path("M181,110 C181,92 233,92 233,110", TEAL, 1.6, True)
    b += t(208, 214, "U-Net generator (skips in teal)", 12, NAVY, 800)
    b += line(274, 140, 302, 140) + rect(304, 100, 80, 80, NAVY, GOLD_BG, 1.4, rx=6) + path("M319,165 L344,120 L369,165 Z", GOLD, 2, False) + t(344, 198, "generated photo", 11, MUTED)
    b += line(386, 140, 440, 140) + box(442, 98, 130, 84, NAVY_BG, NAVY, 10) + t(507, 128, "PatchGAN D", 13.5, NAVY, 800) + lines(507, 150, "sees input + output\n70×70 patches", 11, MUTED, 400, 14)
    b += line(574, 140, 602, 140)
    for r in range(4):
        for c in range(4):
            b += rect(604 + c * 22, 96 + r * 22, 20, 20, NAVY, GOLD_BG if (r + c) % 3 else RED_BG, 1, rx=2)
    b += t(648, 198, "a real/fake score per patch", 11, MUTED)
    b += t(380, 250, "loss = adversarial (sharp local texture)  +  100 × L1 to the true photo (right overall layout)", 12.5, NAVY, 700)
    return svg(W, H, b, "Pix2Pix: input edges go through a U-Net generator; a PatchGAN discriminator scores 70x70 patches; loss is adversarial plus L1")


# 10. CycleGAN
def cyclegan():
    W, H = 760, 290
    b = heading(W, "CycleGAN: there and back again", "no paired photos — the cycle-consistency loss keeps the content")
    b += box(40, 110, 140, 70, NAVY_BG, NAVY, 12) + t(110, 140, "domain A", 14, NAVY, 800) + t(110, 160, "horses", 12, MUTED)
    b += box(580, 110, 140, 70, GOLD_BG, GOLD, 12) + t(650, 140, "domain B", 14, NAVY, 800) + t(650, 160, "zebras", 12, MUTED)
    b += path("M182,128 C300,80 460,80 578,128", NAVY, 2, True) + t(380, 82, "G_AB", 13, NAVY, 800, mono=True)
    b += path("M578,166 C460,214 300,214 182,166", GOLD, 2, True, gold=True) + t(380, 222, "G_BA", 13, GOLD, 800, mono=True)
    b += pill(40, 70, 140, 28, "D_A: real horse?", NAVY_BG, NAVY, 11) + pill(580, 70, 140, 28, "D_B: real zebra?", GOLD_BG, GOLD, 11)
    b += box(150, 238, 460, 38, TEAL_BG, TEAL, 8)
    b += t(380, 262, "‖G_BA(G_AB(a)) − a‖₁ + ‖G_AB(G_BA(b)) − b‖₁  (weight λ = 10)", 12.5, NAVY, 700, mono=True)
    return svg(W, H, b, "CycleGAN: generators G_AB and G_BA translate between horses and zebras, two discriminators, and a cycle-consistency loss")


# 11. StyleGAN
def stylegan():
    W, H = 760, 300
    b = heading(W, "StyleGAN: a mapping network feeds styles to every layer", "coarse layers set pose and shape; fine layers set colour and texture")
    b += pill(30, 132, 70, 34, "z", GOLD_BG, GOLD, 15) + line(102, 149, 128, 149)
    b += box(130, 106, 130, 86, NAVY_BG, NAVY, 10) + t(195, 140, "Mapping", 13.5, NAVY, 800) + t(195, 160, "8-layer MLP", 11, MUTED)
    b += line(262, 149, 288, 149) + pill(290, 132, 70, 34, "w", TEAL_BG, TEAL, 15)
    labels = [("4²–8²", "coarse", "pose, face shape"), ("16²–32²", "middle", "features, hair style"), ("64²–1024²", "fine", "colour, micro-texture")]
    for i, (res, lvl, what) in enumerate(labels):
        x = 400 + i * 118
        b += box(x, 100, 104, 100, GOLD_BG if i == 0 else NAVY_BG, GOLD if i == 0 else NAVY, 10)
        b += t(x + 52, 128, res, 12.5, NAVY, 800) + t(x + 52, 148, lvl, 12, TEAL, 700) + lines(x + 52, 168, what.replace(", ", ",\n"), 10.5, MUTED, 400, 13)
        b += path(f"M325,168 C325,{236 + i * 4} {x + 52},{236 + i * 4} {x + 52},202", TEAL, 1.4, True)
        if i < 2:
            b += line(x + 106, 150, x + 116, 150)
    b += t(560, 270, "AdaIN / modulation: each layer's style = an affine projection of w", 11.5, MUTED)
    b += t(560, 88, "synthesis network", 12, NAVY, 800)
    return svg(W, H, b, "StyleGAN: z goes through an 8-layer mapping network to w, which sets the style of coarse, middle and fine synthesis layers")


# 12. diffusion forward and reverse
def diffusion_process():
    W, H = 760, 290
    b = heading(W, "Diffusion: destroy the data with noise, learn to undo it", "the forward process is fixed; only the reverse step is learned")
    import random
    rnd = random.Random(5)
    for i, (lab, noise) in enumerate([("x₀", 0), ("x₂₅₀", 0.3), ("x₅₀₀", 0.6), ("x₇₅₀", 0.85), ("x₁₀₀₀", 1.0)]):
        x = 40 + i * 145
        b += rect(x, 104, 90, 90, NAVY, "#F3F5F7", 1.4, rx=6)
        if noise < 1:
            b += f'<path d="M{x + 18},{180} L{x + 45},{122} L{x + 72},{180} Z" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="2" opacity="{1 - noise:.2f}"/>'
        for _ in range(int(70 * noise)):
            b += f'<circle cx="{x + 6 + rnd.random() * 78:.1f}" cy="{110 + rnd.random() * 78:.1f}" r="2.2" fill="{NAVY}" opacity="0.45"/>'
        b += t(x + 45, 214, lab, 13, NAVY, 800, mono=True)
        if i < 4:
            b += line(x + 94, 128, x + 141, 128) + line(x + 141, 170, x + 94, 170, gold=True)
    b += t(380, 96, "forward q: add a little Gaussian noise each step (no learning)", 12, NAVY, 700)
    b += t(380, 240, "reverse p_θ: a U-Net / Transformer predicts the noise ε and removes it", 12, GOLD, 700)
    b += t(380, 262, "train on random t with  x_t = √ᾱ_t · x₀ + √(1−ᾱ_t) · ε   and loss  ‖ε − ε_θ(x_t, t)‖²", 12, MUTED, 400, mono=True)
    return svg(W, H, b, "Diffusion: a forward process gradually turns an image into noise; a learned reverse process removes the noise step by step")


# 13. noise-prediction U-Net
def diffusion_unet():
    W, H = 760, 290
    b = heading(W, "The time-conditioned U-Net that predicts the noise", "same shape in and out: noisy image in, predicted noise out")
    b += pill(30, 126, 80, 34, "x_t", NAVY_BG, NAVY, 14)
    xs = [(130, 120), (190, 84), (246, 54), (300, 40), (354, 54), (410, 84), (470, 120)]
    for i, (x, hgt) in enumerate(xs):
        gold = i == 3
        b += box(x, 143 - hgt / 2, 40, hgt, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 5)
    b += line(112, 143, 128, 143) + line(512, 143, 540, 143) + pill(542, 126, 90, 34, "ε̂", GOLD_BG, GOLD, 15)
    for a, c in [(150, 490), (210, 430), (266, 374)]:
        b += path(f"M{a},{143 - 64 + (a - 150) / 4} C{a},70 {c},70 {c},{143 - 64 + (a - 150) / 4}", TEAL, 1.4, True)
    b += t(320, 202, "gold: self-attention at low resolution · teal arcs: skip connections keep fine detail", 11, NAVY, 700)
    b += pill(40, 226, 110, 30, "timestep t", TEAL_BG, TEAL, 12) + line(152, 241, 176, 241) + t(180, 245, "sinusoidal embedding → MLP → added (or scale + shift) in every ResBlock", 11, MUTED, 400, "start")
    b += pill(642, 126, 96, 34, "+ text (SD)", NAVY_BG, NAVY, 11)
    return svg(W, H, b, "Noise-prediction U-Net: encoder, bottleneck with attention, decoder with skip connections, conditioned on the timestep")


# 14. latent diffusion / Stable Diffusion
def stable_diffusion():
    W, H = 760, 300
    b = heading(W, "Stable Diffusion: three networks", "text encoder → denoise a 64×64×4 latent → VAE decoder")
    b += pill(30, 80, 200, 34, "\"a lighthouse at sunset\"", GOLD_BG, GOLD, 12)
    b += line(130, 116, 130, 140) + box(60, 142, 140, 60, NAVY_BG, NAVY, 10) + t(130, 168, "CLIP text encoder", 12.5, NAVY, 800) + t(130, 187, "77 × 768", 11, MUTED, 400, mono=True)
    b += pill(260, 222, 120, 32, "z_T ~ N(0, I)", TEAL_BG, TEAL, 11) + line(320, 220, 320, 196)
    b += box(250, 124, 230, 72, GOLD_BG, GOLD, 10) + t(365, 152, "U-Net × 25–50 steps", 13.5, NAVY, 800) + t(365, 174, "cross-attention reads the text", 11, MUTED)
    b += line(202, 172, 248, 160) + path("M482,150 C520,110 520,210 482,170", NAVY, 1.4, True) + t(540, 140, "+ CFG", 11, NAVY, 700)
    b += line(482, 160, 560, 160) + box(562, 124, 110, 72, NAVY_BG, NAVY, 10) + t(617, 152, "VAE decoder", 12.5, NAVY, 800) + t(617, 172, "64² → 512²", 11, MUTED)
    b += line(674, 160, 700, 160) + rect(702, 136, 48, 48, NAVY, GOLD_BG, 1.4, rx=4)
    b += t(380, 270, "the U-Net never sees pixels — denoising a 48× smaller latent is what made it run on consumer GPUs", 12, MUTED)
    return svg(W, H, b, "Stable Diffusion: the CLIP text encoder conditions a U-Net that denoises a 64x64x4 latent over 25 to 50 steps; the VAE decoder turns it into a 512x512 image")


# 15. DreamBooth prior preservation
def dreambooth():
    W, H = 760, 280
    b = heading(W, "DreamBooth: teach a new subject without forgetting the class", "two losses in every batch")
    b += box(30, 84, 300, 100, GOLD_BG, GOLD, 10) + t(180, 110, "instance images (yours)", 13, NAVY, 800)
    b += t(180, 132, "5–20 photos of your dog", 12, MUTED) + t(180, 156, "\"a photo of sks dog\"", 12, NAVY, 700, mono=True)
    b += box(30, 196, 300, 72, TEAL_BG, TEAL, 10) + t(180, 222, "class images (generated)", 13, NAVY, 800) + t(180, 246, "~200 × \"a photo of dog\"", 12, NAVY, 700, mono=True)
    b += line(332, 134, 420, 160) + line(332, 232, 420, 196)
    b += box(422, 136, 150, 84, NAVY_BG, NAVY, 10) + t(497, 168, "fine-tune U-Net", 13, NAVY, 800) + t(497, 190, "(or a LoRA)", 11, MUTED)
    b += line(574, 178, 600, 178) + box(602, 140, 140, 76, GOLD_BG, GOLD, 10) + lines(672, 168, "\"sks dog on\na beach\" ✓", 12, NAVY, 700, 16)
    b += t(536, 254, "loss = subject loss + λ · prior loss", 12, NAVY, 700, mono=True)
    return svg(W, H, b, "DreamBooth: instance images with a rare token and generated class images train the U-Net together, preserving the class prior")


# 16. ControlNet
def controlnet():
    W, H = 760, 290
    b = heading(W, "ControlNet: a trainable copy steers a frozen model", "zero-initialised convolutions mean training starts from exactly the original model")
    b += box(250, 80, 260, 70, NAVY_BG, NAVY, 10) + t(380, 108, "Stable Diffusion U-Net (frozen)", 13, NAVY, 800) + t(380, 128, "encoder → middle → decoder", 11, MUTED)
    b += box(250, 196, 260, 66, GOLD_BG, GOLD, 10) + t(380, 222, "trainable copy of the encoder", 13, NAVY, 800) + t(380, 242, "reads the condition image", 11, MUTED)
    b += pill(40, 212, 150, 34, "edges / pose / depth", TEAL_BG, TEAL, 11) + line(192, 229, 248, 229)
    b += pill(40, 98, 150, 34, "noisy latent + text", NAVY_BG, NAVY, 11) + line(192, 115, 248, 115) + line(192, 115, 248, 215)
    for x in (300, 380, 460):
        b += line(x, 194, x, 152, gold=True)
        b += f'<rect x="{x - 22}" y="160" width="44" height="22" rx="4" fill="white" stroke="{GOLD}" stroke-width="1.4"/>' + t(x, 175, "zero", 10, GOLD, 700)
    b += line(512, 115, 560, 115) + pill(562, 98, 170, 34, "image that follows it", GOLD_BG, GOLD, 11)
    return svg(W, H, b, "ControlNet: a trainable copy of the U-Net encoder reads a condition image and adds its features to the frozen U-Net through zero convolutions")


# 17. choosing an image API
def image_api_choice():
    W, H = 760, 300
    b = heading(W, "Which text-to-image route?", "start from your constraints, not from the leaderboard")
    rows = [("Best prompt following, editing, simplest API", "OpenAI GPT Image (gpt-image-2)", GOLD_BG, GOLD),
            ("Open weights, style ecosystem, lower cost at scale", "Stability AI API — SD 3.5", NAVY_BG, NAVY),
            ("Open models without your own GPU (FLUX, SD, fine-tunes)", "Replicate · fal · Together", NAVY_BG, NAVY),
            ("Data must stay in-house, full control", "self-host diffusers / ComfyUI on your GPU", TEAL_BG, TEAL)]
    for i, (need, use, fill, st) in enumerate(rows):
        y = 80 + i * 52
        b += box(30, y, 360, 42, "#F7F8FA", GRID, 8) + t(210, y + 26, need, 12, NAVY, 700)
        b += line(392, y + 21, 428, y + 21) + box(430, y, 300, 42, fill, st, 8) + t(580, y + 26, use, 12, NAVY, 800)
    b += t(380, 292, "names and prices change several times a year — keep the provider behind one function", 11.5, MUTED)
    return svg(W, H, b, "Choosing a text-to-image route: GPT Image for prompt following and editing, Stability AI for open weights, hosted open models, or self-hosting")


# 18. ComfyUI graph
def comfy_graph():
    W, H = 760, 300
    b = heading(W, "A ComfyUI text-to-image graph", "each node is one step; the saved graph is a shareable, reproducible JSON file")
    nodes = {"ckpt": (30, 120, "Load Checkpoint", "MODEL · CLIP · VAE"), "pos": (230, 76, "CLIP Text Encode", "positive prompt"),
             "neg": (230, 168, "CLIP Text Encode", "negative prompt"), "lat": (230, 226, "Empty Latent", "512 × 512"),
             "ks": (450, 130, "KSampler", "seed · steps · cfg"), "dec": (610, 100, "VAE Decode", "latent → pixels"), "save": (610, 186, "Save Image", "")}
    for k, (x, y, n, d) in nodes.items():
        gold = k == "ks"
        b += box(x, y, 140 if k != "ckpt" else 160, 48, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 8)
        w = 140 if k != "ckpt" else 160
        b += t(x + w / 2, y + 20, n, 12, NAVY, 800) + t(x + w / 2, y + 37, d, 10.5, MUTED)
    for (x1, y1, x2, y2) in [(190, 136, 228, 100), (190, 144, 228, 192), (370, 100, 448, 146), (370, 192, 448, 158),
                             (370, 250, 448, 170), (190, 152, 448, 154), (590, 150, 608, 124), (680, 148, 680, 184)]:
        b += line(x1, y1, x2, y2)
    b += t(520, 270, "Load Checkpoint's VAE output also feeds VAE Decode", 11, TEAL, 700)
    return svg(W, H, b, "ComfyUI graph: Load Checkpoint feeds CLIP text encoders, an empty latent and the KSampler, then VAE Decode and Save Image")


# 19. VLM architectures
def vlm_arch():
    W, H = 760, 312
    b = heading(W, "Two ways to give an LLM eyes", "both keep a pretrained image encoder and a pretrained language model")
    for row, (name, conn, note, fill, st) in enumerate([("BLIP-2", "Q-Former · 32 learned queries", "only the Q-Former is trained (~188M)", GOLD_BG, GOLD),
                                                         ("LLaVA-style (Qwen-VL, Gemma, SmolVLM)", "MLP projection of every patch", "projection (+ often the LLM) is trained", TEAL_BG, TEAL)]):
        y = 92 + row * 104
        b += t(30, y - 6, name, 12.5, NAVY, 800, "start")
        b += rect(30, y + 6, 70, 70, NAVY, "#F3F5F7", 1.4, rx=6) + t(65, y + 46, "image", 11, MUTED)
        b += line(102, y + 41, 128, y + 41) + box(130, y + 14, 150, 56, NAVY_BG, NAVY, 8) + t(205, y + 38, "vision encoder", 12, NAVY, 800) + t(205, y + 56, "CLIP / SigLIP ViT", 10.5, MUTED)
        b += line(282, y + 41, 308, y + 41) + box(310, y + 14, 190, 56, fill, st, 8) + t(405, y + 38, conn, 11.5, NAVY, 800) + t(405, y + 56, note, 10, MUTED)
        b += line(502, y + 41, 528, y + 41) + box(530, y + 14, 120, 56, NAVY_BG, NAVY, 8) + t(590, y + 46, "LLM", 13, NAVY, 800)
        b += line(652, y + 41, 676, y + 41) + t(706, y + 46, "text", 12, NAVY, 700)
    return svg(W, H, b, "Vision-language models: BLIP-2 connects a frozen image encoder and LLM with a Q-Former; LLaVA-style models use an MLP projection")


# 20. Gradio app flow
def gradio_app():
    W, H = 760, 250
    b = heading(W, "Anatomy of a Gradio GenAI app", "load once, queue requests, return results — the same shape as a production service")
    b += flow([("Load model", "once, at startup\n(not per request)"), ("UI components", "Textbox · Slider\nButton · Image"),
               ("Event", "btn.click(fn,\ninputs, outputs)"), ("Queue", "app.queue():\none job at a time"), ("Generate", "seeded generator\n→ PIL image")],
              90, 24, 128, 18, 86, hi=(4,))
    b += t(380, 214, "deploy: app.py + requirements.txt → Hugging Face Spaces (ZeroGPU or a rented GPU)", 12, MUTED)
    return svg(W, H, b, "Gradio app flow: load the model once, define UI components, wire events, queue requests and generate")


# 21. document pipeline
def doc_pipeline():
    W, H = 760, 260
    b = heading(W, "A multimodal document pipeline", "the model reads each page's text and image — charts and tables included")
    b += flow([("PDF upload", "≤ 32 MB,\n≤ 600 pages"), ("Claude / VLM", "document block +\nyour instructions"), ("Structured output", "JSON schema:\nsummary, figures"),
               ("Store", "Postgres + pgvector\nfor search"), ("Ask & answer", "Gradio / Streamlit\nfront end")], 90, 24, 128, 18, 86, hi=(1,))
    b += t(380, 214, "at scale: a job queue for uploads · Message Batches for big back-files · cache the document for repeated questions", 11.5, MUTED)
    return svg(W, H, b, "Document pipeline: PDF upload, a multimodal model reads it, structured output, storage with vector search, question answering front end")


# 22. provenance
def provenance():
    W, H = 760, 270
    b = heading(W, "Two complementary provenance tools", "a watermark lives in the pixels; a C2PA manifest travels with the file")
    b += box(30, 80, 340, 160, NAVY_BG, NAVY, 10) + t(200, 106, "Invisible watermark", 14, NAVY, 800)
    b += lines(200, 132, "bits hidden in frequency coefficients\n(DWT-DCT, SynthID, Stable Signature)\n+ survives copy-paste and re-uploads\n− can be weakened by heavy edits\n− only says \"made by X\", not the history", 11.5, NAVY, 500, 18)
    b += box(390, 80, 340, 160, GOLD_BG, GOLD, 10) + t(560, 106, "C2PA Content Credentials", 14, NAVY, 800)
    b += lines(560, 132, "signed manifest: who, when, which tool,\ndigitalSourceType = trainedAlgorithmicMedia\n+ full edit history, cryptographically signed\n− stripped if a platform drops metadata\n→ use both, plus a visible label", 11.5, NAVY, 500, 18)
    return svg(W, H, b, "Invisible watermarks versus C2PA content credentials: what each records, strengths and weaknesses")


# 23. serving queue
def serving_queue():
    W, H = 760, 270
    b = heading(W, "Serving image generation without blocking", "the API answers in milliseconds; the GPU works through a queue")
    b += pill(30, 120, 90, 36, "client", NAVY_BG, NAVY, 13)
    b += line(122, 130, 168, 130) + t(145, 120, "POST", 10, MUTED, 700)
    b += box(170, 100, 130, 70, NAVY_BG, NAVY, 10) + t(235, 130, "FastAPI", 13.5, NAVY, 800) + t(235, 150, "returns job_id", 11, MUTED)
    b += line(302, 135, 350, 135) + box(352, 100, 120, 70, TEAL_BG, TEAL, 10) + t(412, 130, "Redis queue", 13, NAVY, 800) + t(412, 150, "jobs waiting", 11, MUTED)
    b += line(474, 135, 520, 135) + box(522, 92, 150, 86, GOLD_BG, GOLD, 10) + t(597, 120, "GPU workers", 13.5, NAVY, 800) + lines(597, 142, "model loaded once\none job each", 11, MUTED, 400, 15)
    b += line(597, 180, 597, 212) + pill(530, 214, 134, 32, "object storage", NAVY_BG, NAVY, 11)
    b += path("M75,158 C75,240 300,240 300,180", NAVY, 1.4, True) + t(160, 236, "GET /status/{job_id} (poll)", 11, NAVY, 700)
    return svg(W, H, b, "Serving architecture: client posts to FastAPI, which queues a job in Redis; GPU workers generate and store the image; the client polls for status")


# 24. capstone
def capstone_arch():
    W, H = 760, 300
    b = heading(W, "Capstone: an illustrated, narrated story app", "two modalities, streaming, error handling, disclosure and cost tracking")
    b += pill(30, 128, 110, 40, "theme + style", NAVY_BG, NAVY, 12)
    b += line(142, 148, 176, 148) + box(178, 118, 120, 60, NAVY_BG, NAVY, 10) + t(238, 144, "Story LLM", 13, NAVY, 800) + t(238, 162, "structured JSON", 10.5, MUTED)
    for i, (n, d) in enumerate([("Image model", "one per paragraph"), ("Text-to-speech", "narration")]):
        y = 84 + i * 96
        b += line(300, 148, 344, y + 28) + box(346, y, 140, 56, GOLD_BG if i == 0 else TEAL_BG, GOLD if i == 0 else TEAL, 10)
        b += t(416, y + 25, n, 13, NAVY, 800) + t(416, y + 43, d, 10.5, MUTED)
        b += line(488, y + 28, 532, 148)
    b += box(534, 112, 200, 72, NAVY_BG, NAVY, 10) + t(634, 140, "Gradio UI (streaming)", 13, NAVY, 800) + t(634, 160, "\"AI-generated\" label", 10.5, MUTED)
    b += box(150, 240, 460, 40, RED_BG, RED, 8) + t(380, 265, "around every call: retries · content-filter handling · usage log for cost", 12, NAVY, 700)
    return svg(W, H, b, "Capstone architecture: a story LLM produces structured paragraphs; an image model and text-to-speech illustrate and narrate each; a streaming Gradio UI shows them")


DIAGRAMS = {
    "gen-vs-disc": gen_vs_disc, "model-families": model_families, "genai-landscape": genai_landscape, "vae-reparam": vae_reparam,
    "gan-loop": gan_loop, "dcgan-generator": dcgan_generator, "gan-diagnosis": gan_diagnosis, "cgan": cgan, "pix2pix": pix2pix,
    "cyclegan": cyclegan, "stylegan": stylegan, "diffusion-process": diffusion_process, "diffusion-unet": diffusion_unet,
    "stable-diffusion": stable_diffusion, "dreambooth": dreambooth, "controlnet": controlnet, "image-api-choice": image_api_choice,
    "comfy-graph": comfy_graph, "vlm-arch": vlm_arch, "gradio-app": gradio_app, "doc-pipeline": doc_pipeline, "provenance": provenance,
    "serving-queue": serving_queue, "capstone-arch": capstone_arch,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(DIAGRAMS)} diagrams → {OUT}")
