"""Real-output charts for the Generative AI course → assets/lessons/genai/charts/*.webp

    E:\\dsa-scratch\\dlvenv\\Scripts\\python tools/diagrams/genai_charts.py     (HF_HOME on E:; CPU is fine, ~10 min)

sd-cfg-sweep: Stable Diffusion 1.5, one prompt and seed, guidance scale 1 / 3 / 7.5 / 15.
"""
from __future__ import annotations

import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "genai" / "charts"
NAVY = "#10263D"


def save(fig, name):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    Image.open(b).save(OUT / f"{name}.webp", "WEBP", quality=86, method=6)
    print("wrote", name)


def cfg_sweep():
    from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
    pipe = StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float32)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    prompt = "a red vintage bicycle leaning against a blue door, photograph"
    scales = [1.0, 3.0, 7.5, 15.0]
    imgs = [pipe(prompt, num_inference_steps=25, guidance_scale=g, generator=torch.Generator("cpu").manual_seed(3)).images[0]
            for g in scales]
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.9))
    for ax, img, g in zip(axes, imgs, scales):
        ax.imshow(img); ax.axis("off"); ax.set_title(f"guidance scale {g:g}", fontsize=11, color=NAVY, fontweight="bold")
    fig.suptitle(f"Stable Diffusion 1.5, same seed: \"{prompt}\"", color=NAVY, fontsize=11)
    save(fig, "sd-cfg-sweep")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cfg_sweep()
