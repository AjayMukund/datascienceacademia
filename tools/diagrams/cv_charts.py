"""Real-data charts for the Computer Vision course → assets/lessons/cv/charts/*.webp

    cd <a folder with the sample files>   (python tools/curation/preludes/cv_samples.py creates them)
    E:\\dsa-scratch\\dlvenv\\Scripts\\python e:/Projects/Data_Science_Academia/tools/diagrams/cv_charts.py

Each chart reruns the lesson's own method on the course sample files.
"""
from __future__ import annotations

import io
import time
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "cv" / "charts"
NAVY, TEAL, GOLD, MUTED, RED = "#10263D", "#2E7A72", "#B08D4F", "#5B6670", "#B3261E"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#C9CED4", "axes.labelcolor": NAVY,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titleweight": "bold", "axes.titlecolor": NAVY,
                     "axes.spines.top": False, "axes.spines.right": False})
rgb = lambda p: cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)


def save(fig, name):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    Image.open(b).save(OUT / f"{name}.webp", "WEBP", quality=86, method=6)
    print("wrote", name)


def keypoints():
    img = cv2.imread("photo.jpg"); gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))
    for ax, (name, det, col) in zip(axes, [("SIFT", cv2.SIFT_create(300), (201, 169, 112)), ("ORB", cv2.ORB_create(300), (46, 122, 114))]):
        kp = det.detect(gray, None)
        vis = cv2.drawKeypoints(img, kp, None, color=col[::-1], flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
        ax.imshow(cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)); ax.axis("off")
        ax.set_title(f"{name}: {len(kp)} keypoints (circle = scale, line = orientation)", fontsize=10.5)
    save(fig, "sift-orb-keypoints")


def thresholds():
    gray = cv2.imread("document.jpg", cv2.IMREAD_GRAYSCALE)
    _, fixed = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    t, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10)
    fig, axes = plt.subplots(1, 4, figsize=(14, 4.2))
    for ax, im, title in zip(axes, [gray, fixed, otsu, adaptive], ["Scanned page (uneven light)", "Fixed T = 127", f"Otsu (T = {t:.0f})", "Adaptive Gaussian"]):
        ax.imshow(im, cmap="gray"); ax.set_title(title, fontsize=10.5); ax.axis("off")
    save(fig, "threshold-methods")


def architecture_history():
    from torchvision import models
    rows = [("AlexNet (2012)", models.alexnet, models.AlexNet_Weights.IMAGENET1K_V1),
            ("VGG-16 (2014)", models.vgg16, models.VGG16_Weights.IMAGENET1K_V1),
            ("GoogLeNet (2014)", models.googlenet, models.GoogLeNet_Weights.IMAGENET1K_V1),
            ("ResNet-50 (2015)", models.resnet50, models.ResNet50_Weights.IMAGENET1K_V2),
            ("EfficientNet-B0 (2019)", models.efficientnet_b0, models.EfficientNet_B0_Weights.IMAGENET1K_V1),
            ("ConvNeXt-T (2022)", models.convnext_tiny, models.ConvNeXt_Tiny_Weights.IMAGENET1K_V1)]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for name, fn, w in rows:
        params = w.meta["num_params"] / 1e6
        acc = w.meta["_metrics"]["ImageNet-1K"]["acc@1"]
        ax.scatter(params, acc, s=90, color=GOLD if "ResNet" in name else NAVY, zorder=3)
        ax.annotate(name, (params, acc), xytext=(7, -4), textcoords="offset points", fontsize=9.5, color=NAVY)
    ax.set_xscale("log"); ax.set_xlabel("parameters (millions, log scale)"); ax.set_ylabel("ImageNet top-1 (%)")
    ax.set_title("Better accuracy with fewer parameters over a decade (torchvision weights)")
    save(fig, "architecture-history")


def augment_grid():
    import albumentations as A
    aug = A.Compose([A.RandomResizedCrop(size=(224, 224), scale=(0.5, 1.0)), A.HorizontalFlip(p=0.5),
                     A.ColorJitter(0.3, 0.3, 0.3, 0.05, p=0.8),
                     A.CoarseDropout(num_holes_range=(1, 4), hole_height_range=(16, 32), hole_width_range=(16, 32), p=0.5)], seed=42)
    img = rgb("photo.jpg")
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.4))
    for ax in axes.flat:
        ax.imshow(aug(image=img)["image"]); ax.axis("off")
    fig.suptitle("Eight random training views of one photo (albumentations 2.x)", color=NAVY, fontweight="bold")
    save(fig, "augmentation-views")


def dice_hd95():
    from scipy.ndimage import binary_erosion
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[:128, :128]
    gt = (yy - 64) ** 2 + (xx - 64) ** 2 < 20 ** 2
    pred = (yy - 64) ** 2 + (xx - 68) ** 2 < 18 ** 2
    dice = 2 * (gt & pred).sum() / (gt.sum() + pred.sum())
    edge = lambda m: np.argwhere(m & ~binary_erosion(m))
    p, g = edge(pred), edge(gt)
    d = np.concatenate([cKDTree(g).query(p)[0], cKDTree(p).query(g)[0]])
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ov = np.zeros((128, 128, 3)) + 1
    ov[gt & ~pred] = [0.85, 0.75, 0.55]; ov[pred & ~gt] = [0.75, 0.85, 0.85]; ov[gt & pred] = [0.18, 0.48, 0.45]
    ax.imshow(ov); ax.contour(gt, [0.5], colors=[GOLD], linewidths=2); ax.contour(pred, [0.5], colors=[NAVY], linewidths=2)
    ax.set_title(f"Dice {dice:.3f} · HD95 {np.percentile(d, 95):.1f} px\n(gold = truth, navy = prediction)", fontsize=10.5); ax.axis("off")
    save(fig, "dice-hd95")


def flicker():
    from ultralytics import YOLO
    model = YOLO("yolo26n-seg.pt")
    counts = [int((r.boxes.cls == 0).sum()) for r in model("street.mp4", stream=True, conf=0.4, verbose=False)]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.step(range(1, len(counts) + 1), counts, where="mid", color=NAVY, lw=2)
    ax.set_xlabel("frame"); ax.set_ylabel("people segmented"); ax.set_yticks(range(0, max(counts) + 2))
    ax.set_title("Per-frame segmentation of a smooth pan: the count still jumps (flicker)")
    save(fig, "segmentation-flicker")


def pointcloud():
    import open3d as o3d
    pcd = o3d.io.read_point_cloud(o3d.data.PCDPointCloud().path)
    pts = np.asarray(pcd.points); down = np.asarray(pcd.voxel_down_sample(0.05).points)
    fig = plt.figure(figsize=(11, 4.8))
    for i, (p, title) in enumerate([(pts, f"Raw scan: {len(pts):,} points"), (down, f"Voxel 0.05: {len(down):,} points")]):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        sel = p[:: max(1, len(p) // 20000)]
        ax.scatter(sel[:, 0], sel[:, 1], sel[:, 2], s=0.6 if i == 0 else 3, c=sel[:, 2], cmap="viridis")
        ax.set_title(title, color=NAVY, fontweight="bold", fontsize=10.5); ax.set_axis_off(); ax.view_init(30, -60)
    save(fig, "point-cloud-voxel")


def onnx_latency():
    import torch
    import onnxruntime as ort
    from torchvision.models import resnet18, ResNet18_Weights
    model = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1).eval()
    x = torch.randn(1, 3, 224, 224)
    torch.onnx.export(model, (x,), "resnet18.onnx", input_names=["image"], output_names=["logits"])
    sess = ort.InferenceSession("resnet18.onnx", providers=["CPUExecutionProvider"])

    def timed(fn, n=30):
        for _ in range(5): fn()
        ts = []
        for _ in range(n):
            t0 = time.perf_counter(); fn(); ts.append((time.perf_counter() - t0) * 1000)
        return np.median(ts)
    with torch.no_grad():
        pt = timed(lambda: model(x))
    on = timed(lambda: sess.run(None, {"image": x.numpy()}))
    fig, ax = plt.subplots(figsize=(7, 3.2))
    bars = ax.barh(["PyTorch (eager)", "ONNX Runtime"], [pt, on], color=[MUTED, TEAL])
    ax.bar_label(bars, fmt="%.1f ms", padding=4, color=NAVY)
    ax.set_xlabel("median latency per image (ms), 4-core desktop CPU"); ax.set_xlim(0, max(pt, on) * 1.25)
    ax.set_title("ResNet-18, one 224×224 image on a CPU")
    save(fig, "onnx-latency")


def mc_dropout():
    import torch, torch.nn as nn
    torch.manual_seed(0)
    model = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3),
                          nn.Conv2d(16, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3), nn.Conv2d(16, 1, 1))
    x = torch.randn(1, 1, 64, 64); model.train()
    with torch.no_grad():
        preds = torch.stack([torch.sigmoid(model(x)) for _ in range(30)])
    fig, axes = plt.subplots(1, 2, figsize=(8, 4))
    for ax, im, title, cmap in [(axes[0], preds.mean(0)[0, 0], "Mean of 30 passes", "viridis"), (axes[1], preds.std(0)[0, 0], "Std (uncertainty)", "magma")]:
        h = ax.imshow(im, cmap=cmap); ax.set_title(title, fontsize=10.5); ax.axis("off"); fig.colorbar(h, ax=ax, fraction=0.046)
    fig.suptitle("Monte Carlo Dropout on the lesson's toy model", color=NAVY, fontweight="bold")
    save(fig, "mc-dropout")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in [keypoints, thresholds, architecture_history, augment_grid, dice_hd95, flicker, pointcloud, onnx_latency, mc_dropout]:
        fn()
