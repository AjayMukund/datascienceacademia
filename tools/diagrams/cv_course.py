"""Teaching diagrams for the Computer Vision portal course → assets/lessons/cv/diagrams/*.svg

    python tools/diagrams/cv_course.py

Same palette and helpers as tools/diagrams/python_course.py and dl_course.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import GRID, circle, lines, pill  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "cv" / "diagrams"


def rect(x, y, w, h, stroke=NAVY, fill="none", sw=2, dash=False, rx=0):
    d = ' stroke-dasharray="6 4"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def scene(x, y, s=1.0):
    """A tiny schematic street: ground, a bus and two people."""
    b = rect(x, y, 150 * s, 110 * s, GRID, "#F3F5F7", 1.2, rx=6)
    b += rect(x, y + 80 * s, 150 * s, 30 * s, "none", "#DDE3E8", 0)
    b += rect(x + 60 * s, y + 35 * s, 80 * s, 48 * s, NAVY, "#9DB4CC", 1.4, rx=5)
    for px in (22, 42):
        b += circle(x + px * s, y + 42 * s, 6 * s, "#E8C9A0", NAVY, 1)
        b += rect(x + (px - 6) * s, y + 49 * s, 12 * s, 34 * s, NAVY, "#C97B5A", 1, rx=3)
    return b


# 1. task taxonomy
def cv_tasks():
    W, H = 760, 300
    b = heading(W, "Four questions computer vision answers", "each task asks for more detail than the one before")
    titles = [("Classification", "\"a bus\""), ("Detection", "boxes + labels"), ("Semantic seg.", "a class per pixel"), ("Instance seg.", "a mask per object")]
    for i, (tt, sub) in enumerate(titles):
        x = 30 + i * 182
        b += scene(x + 10, 82)
        if i == 1:
            b += rect(x + 26, 122, 22, 44, GOLD, "none", 2.4) + rect(x + 46, 122, 22, 44, GOLD, "none", 2.4) + rect(x + 68, 115, 84, 54, TEAL, "none", 2.4)
        if i == 2:
            b += rect(x + 26, 122, 44, 44, "none", "rgba(176,141,79,.55)", 0) + rect(x + 70, 117, 80, 48, "none", "rgba(46,122,114,.5)", 0)
        if i == 3:
            b += rect(x + 26, 122, 22, 44, "none", "rgba(176,141,79,.6)", 0) + rect(x + 48, 122, 22, 44, "none", "rgba(179,38,30,.45)", 0)
            b += rect(x + 70, 117, 80, 48, "none", "rgba(46,122,114,.5)", 0)
        if i == 0:
            b += pill(x + 45, 150, 80, 26, "bus 0.97", GOLD_BG, GOLD, 12)
        b += t(x + 85, 222, tt, 14, NAVY, 800) + t(x + 85, 242, sub, 12, MUTED)
    b += t(380, 282, "this course: classical processing (weeks 1–2) → CNNs (3) → detection (4) → segmentation (5) → beyond", 12, MUTED)
    return svg(W, H, b, "Classification, detection, semantic segmentation and instance segmentation of the same scene")


# 2. colour spaces
def colour_spaces():
    W, H = 760, 280
    b = heading(W, "One pixel, four colour spaces", "an orange pixel described four ways (OpenCV's 8-bit ranges)")
    b += f'<rect x="40" y="96" width="90" height="90" rx="10" fill="#E07A2E" stroke="{NAVY}" stroke-width="1.5"/>'
    b += t(85, 210, "the pixel", 12.5, NAVY, 700)
    rows = [("BGR", "B 46 · G 122 · R 224", "how cameras and OpenCV store it", NAVY_BG, NAVY),
            ("Grayscale", "Y = 0.299R + 0.587G + 0.114B = 145", "brightness only", NAVY_BG, NAVY),
            ("HSV", "H 13 · S 203 · V 224", "hue apart from brightness → colour masks", GOLD_BG, GOLD),
            ("LAB", "L 166 · A 160 · B 177", "lightness + two colour axes → contrast work", TEAL_BG, TEAL)]
    for i, (name, vals, use, fill, st) in enumerate(rows):
        y = 76 + i * 46
        b += box(160, y, 120, 36, fill, st, 8) + t(220, y + 23, name, 13.5, NAVY, 800)
        b += t(296, y + 16, vals, 12.5, NAVY, 700, "start", mono=True) + t(296, y + 31, use, 11.5, MUTED, 400, "start")
    return svg(W, H, b, "The same orange pixel in BGR, grayscale, HSV and LAB")


# 3. transform hierarchy
def transform_hierarchy():
    W, H = 760, 290
    b = heading(W, "Geometric transforms, from strict to flexible", "each keeps less of the shape — and needs more point pairs to estimate")
    cols = [("Rigid", "rotate + move", "keeps lengths", "3 DoF", "40,30 100,20 110,80 50,90"),
            ("Similarity", "+ uniform scale", "keeps angles", "4 DoF", "30,40 110,20 125,100 45,120"),
            ("Affine", "+ shear, uneven scale", "keeps parallel lines", "6 DoF", "20,50 110,30 140,110 50,130"),
            ("Projective", "+ perspective", "keeps straight lines", "8 DoF · 4 points", "40,40 100,30 150,120 10,120")]
    for i, (n, how, keeps, dof, pts) in enumerate(cols):
        x0 = 30 + i * 182
        b += rect(x0 + 12, 82, 150, 130, GRID, "#F7F8FA", 1, rx=8)
        b += rect(x0 + 47, 117, 60, 60, GRID, "none", 1.2, dash=True)
        shifted = " ".join(f"{x0 + 12 + float(p.split(',')[0]):.0f},{82 + float(p.split(',')[1]):.0f}" for p in pts.split())
        b += f'<polygon points="{shifted}" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="2"/>'
        b += t(x0 + 87, 230, n, 14, NAVY, 800) + t(x0 + 87, 246, how, 11, MUTED) + t(x0 + 87, 260, keeps, 11, MUTED) + t(x0 + 87, 276, dof, 11.5, TEAL, 700)
    return svg(W, H, b, "Rigid, similarity, affine and projective transforms of a square")


# 4. Canny
def canny_pipeline():
    W, H = 760, 240
    b = heading(W, "Canny edge detection in four steps", "thin, connected edges from a noisy image")
    steps = [("1 · Gaussian blur", "remove noise first"), ("2 · Sobel gradients", "magnitude + direction"),
             ("3 · Non-max supp.", "keep only the ridge"), ("4 · Hysteresis", "strong + connected\nweak edges")]
    w, gap = 162, 22
    for i, (n, d) in enumerate(steps):
        x = 30 + i * (w + gap)
        b += box(x, 92, w, 74, GOLD_BG if i == 3 else NAVY_BG, GOLD if i == 3 else NAVY, 10)
        b += t(x + w / 2, 120, n, 13, NAVY, 800) + lines(x + w / 2, 142, d, 11.5, MUTED, 400, 14)
        if i < 3:
            b += line(x + w + 2, 129, x + w + gap - 2, 129)
    b += t(380, 206, "cv2.Canny(blurred, 50, 150): above 150 = edge · 50–150 = edge only if touching one · below 50 = dropped", 12, NAVY, 700, mono=False)
    return svg(W, H, b, "Canny edge detection: blur, gradients, non-maximum suppression, hysteresis")


# 5. Harris
def harris_regions():
    W, H = 760, 270
    b = heading(W, "Flat, edge or corner? Shift a small window and watch", "Harris uses the two eigenvalues λ₁, λ₂ of the local gradient (structure) tensor")
    cases = [("flat", "λ₁ ≈ λ₂ ≈ 0", "no change in any direction"), ("edge", "λ₁ ≫ λ₂ ≈ 0", "changes across the edge only"),
             ("corner", "λ₁, λ₂ both large", "changes in every direction")]
    for i, (n, lam, d) in enumerate(cases):
        x = 60 + i * 230
        b += rect(x, 80, 110, 110, NAVY, "#F3F5F7", 1.5, rx=6)
        if i == 1:
            b += rect(x, 80, 55, 110, "none", NAVY, 0)
        if i == 2:
            b += rect(x, 80, 55, 55, "none", NAVY, 0)
        b += rect(x + 35, 115, 40, 40, GOLD, "none", 2.4, dash=True)
        b += t(x + 55, 214, n, 14, NAVY, 800) + t(x + 55, 232, lam, 12, GOLD, 700, mono=True) + t(x + 55, 250, d, 11.5, MUTED)
    return svg(W, H, b, "Harris corner detection: flat region, edge and corner with their eigenvalues")


# 6. matching pipeline
def matching_pipeline():
    W, H = 760, 250
    b = heading(W, "From two photos to one homography", "the same five steps power panoramas, AR and visual SLAM")
    steps = [("Detect", "SIFT / ORB\nkeypoints"), ("Describe", "128-D floats or\n256-bit strings"), ("Match", "kNN, k = 2"),
             ("Ratio test", "best < 0.75 ×\nsecond best"), ("RANSAC", "H from the\nlargest consensus")]
    w, gap = 122, 22
    for i, (n, d) in enumerate(steps):
        x = 30 + i * (w + gap)
        b += box(x, 88, w, 88, GOLD_BG if i == 4 else NAVY_BG, GOLD if i == 4 else NAVY, 10)
        b += t(x + w / 2, 114, n, 13.5, NAVY, 800) + lines(x + w / 2, 140, d, 11.5, MUTED, 400, 15)
        if i < 4:
            b += line(x + w + 2, 132, x + w + gap - 2, 132)
    b += t(380, 214, "needs at least 4 good matches; RANSAC ignores the wrong ones instead of averaging them in", 12, NAVY, 700)
    return svg(W, H, b, "Feature matching pipeline: detect, describe, match, ratio test, RANSAC homography")


# 7. IoU + NMS
def iou_nms():
    W, H = 760, 290
    b = heading(W, "IoU measures overlap · NMS keeps one box per object", "")
    b += rect(60, 80, 140, 120, NAVY, "rgba(16,38,61,.06)", 2) + rect(120, 120, 140, 120, GOLD, "rgba(176,141,79,.08)", 2)
    b += rect(120, 120, 80, 80, "none", "rgba(46,122,114,.45)", 0)
    b += t(170, 268, "IoU = intersection ÷ union", 13, NAVY, 800) + t(170, 284, "here 6,400 ÷ 27,200 = 0.24", 11.5, MUTED)
    for i, (dx, dy, sc, keep) in enumerate([(0, 0, 0.92, True), (10, 8, 0.81, False), (-8, 6, 0.64, False)]):
        x, y = 380 + dx, 100 + dy
        b += rect(x, y, 140, 140, GOLD if keep else MUTED, "none", 2.6 if keep else 1.4, dash=not keep)
        b += t(560, 104 + i * 20, f"box {i + 1}: {sc:.2f} — {'kept' if keep else 'suppressed'}", 11.5, GOLD if keep else MUTED, 700, "start")
    b += t(560, 268, "sort by score → keep the best → drop boxes with IoU > threshold", 12, NAVY, 700)
    return svg(W, H, b, "Intersection over union of two boxes, and non-maximum suppression keeping the best of three")


# 8. two-stage detector
def two_stage():
    W, H = 760, 270
    b = heading(W, "Faster R-CNN: propose, then classify", "two stages share one backbone")
    b += box(30, 110, 100, 60, TEAL_BG, TEAL, 10) + t(80, 145, "image", 13, NAVY, 700)
    b += line(132, 140, 160, 140)
    b += box(162, 100, 130, 80, NAVY_BG, NAVY, 10) + lines(227, 130, "backbone + FPN\nfeature maps", 12.5)
    b += line(294, 125, 330, 100) + line(294, 155, 330, 180)
    b += box(332, 72, 150, 56, GOLD_BG, GOLD, 10) + lines(407, 94, "Region Proposal Net\n~300 candidate boxes", 11.5)
    b += box(332, 152, 150, 56, NAVY_BG, NAVY, 10) + lines(407, 174, "RoI pooling / Align\nfixed-size features", 11.5)
    b += line(407, 130, 407, 150, gold=True)
    b += line(484, 180, 520, 180)
    b += box(522, 150, 210, 60, NAVY_BG, NAVY, 10) + lines(627, 174, "heads: class scores\n+ box refinements", 12)
    b += t(380, 248, "stage 1: where might objects be?  ·  stage 2: what is each one, exactly where?", 12, MUTED)
    return svg(W, H, b, "Faster R-CNN with a backbone, region proposal network, RoI pooling and detection heads")


# 9. YOLO grid
def yolo_grid():
    W, H = 760, 290
    b = heading(W, "YOLO: every grid cell predicts at once", "one forward pass → all boxes, scores and classes")
    x0, y0, c = 60, 80, 34
    b += scene(x0, y0, 1.38)
    for i in range(1, 6):
        b += f'<line x1="{x0 + i * c * 1.2}" y1="{y0}" x2="{x0 + i * c * 1.2}" y2="{y0 + 152}" stroke="{GRID}" stroke-width="1"/>'
        b += f'<line x1="{x0}" y1="{y0 + i * c * 0.9}" x2="{x0 + 207}" y2="{y0 + i * c * 0.9}" stroke="{GRID}" stroke-width="1"/>'
    b += rect(x0 + 2.4 * c * 1.2, y0 + 2 * c * 0.9, c * 1.2, c * 0.9, GOLD, "rgba(176,141,79,.25)", 2.4)
    b += line(x0 + 3.4 * c * 1.2, y0 + 2.5 * c * 0.9, 340, 150, GOLD, gold=True)
    b += box(342, 96, 380, 118, "#fff", NAVY, 10)
    b += t(360, 124, "this cell predicts:", 13, NAVY, 800, "start")
    b += t(360, 150, "box  (x, y, w, h)", 12.5, NAVY, 700, "start", mono=True)
    b += t(360, 172, "confidence that a box holds an object", 12.5, NAVY, 400, "start")
    b += t(360, 194, "class scores (80 for COCO)", 12.5, NAVY, 400, "start")
    b += t(380, 262, "v1 used one coarse grid; modern YOLOs predict on three scales and (YOLO26) skip NMS", 12, MUTED)
    return svg(W, H, b, "YOLO divides the image into a grid where each cell predicts boxes, confidence and classes")


# 10. FPN
def fpn():
    W, H = 760, 300
    b = heading(W, "Feature Pyramid Network", "bottom-up for meaning, top-down for detail, lateral links join them")
    sizes = [(140, 90), (110, 70), (80, 50)]
    for i, (w, h) in enumerate(sizes):
        y = 230 - i * 70 - h / 2
        b += box(80 + (140 - w) / 2, y, w, h * 0.6, NAVY_BG, NAVY, 6) + t(80 + 70, y + h * 0.35, f"C{i + 3}", 12, NAVY, 700)
        b += box(420 + (140 - w) / 2, y, w, h * 0.6, GOLD_BG, GOLD, 6) + t(420 + 70, y + h * 0.35, f"P{i + 3}", 12, NAVY, 700)
        b += line(80 + 70 + w / 2 + 4, y + h * 0.3, 420 + 70 - w / 2 - 4, y + h * 0.3, TEAL, 1.6)
        b += t(600, y + h * 0.35, ["small objects", "medium objects", "large objects"][i], 12, MUTED, 400, "start")
        if i < 2:
            b += line(150, y - 4, 150, y - 18) + line(490, y - 18 + 4 + 0, 490, y - 4 + 0, gold=True)
    b += t(150, 286, "backbone (bottom-up)", 12, NAVY, 700) + t(490, 286, "pyramid (top-down)", 12, GOLD, 700)
    b += t(315, 160, "lateral 1×1", 11.5, TEAL, 700)
    return svg(W, H, b, "Feature pyramid network with bottom-up backbone, top-down pathway and lateral connections")


# 11. PR curve
def pr_curve():
    W, H = 760, 290
    b = heading(W, "Average precision = area under the precision–recall curve", "sort detections by confidence, walk down the list, track precision and recall")
    x0, y0, w, h = 380, 80, 330, 160
    b += line(x0, y0 + h, x0 + w, y0 + h, NAVY, 1.4, arrow=False) + line(x0, y0, x0, y0 + h, NAVY, 1.4, arrow=False)
    pts = [(0, 1), (0.25, 1), (0.5, 1), (0.5, 0.67), (0.75, 0.75), (0.75, 0.6), (1.0, 0.67), (1.0, 0.57)]
    poly = " ".join(f"{x0 + px * w:.0f},{y0 + h - py * h:.0f}" for px, py in pts)
    area = f"{x0},{y0 + h} " + poly + f" {x0 + w},{y0 + h}"
    b += f'<polygon points="{area}" fill="rgba(46,122,114,.18)" stroke="none"/>'
    b += f'<polyline points="{poly}" fill="none" stroke="{TEAL}" stroke-width="2.4"/>'
    b += t(x0 + w / 2, y0 + h + 24, "recall", 12, MUTED) + t(x0 - 12, y0 + h / 2, "precision", 12, MUTED, 400, "end")
    rows = [("0.95", "✓"), ("0.87", "✓"), ("0.78", "✗"), ("0.65", "✓"), ("0.60", "✗"), ("0.50", "✓"), ("0.40", "✗")]
    b += t(60, 86, "score", 12, MUTED, 700, "start") + t(140, 86, "TP?", 12, MUTED, 700, "start")
    for i, (s, ok) in enumerate(rows):
        b += t(60, 108 + i * 22, s, 12.5, NAVY, 400, "start", mono=True) + t(146, 108 + i * 22, ok, 13, TEAL if ok == "✓" else RED, 800, "start")
    b += t(200, 270, "4 objects in the ground truth", 11.5, MUTED)
    return svg(W, H, b, "Detections sorted by score and the precision-recall curve whose area is average precision")


# 12. Mask R-CNN
def mask_rcnn():
    W, H = 760, 260
    b = heading(W, "Mask R-CNN = Faster R-CNN + a mask head", "RoI Align keeps features aligned to the pixel, which masks need")
    b += box(30, 100, 140, 60, NAVY_BG, NAVY, 10) + lines(100, 125, "backbone + FPN\n+ RPN", 12.5)
    b += line(172, 130, 210, 130)
    b += box(212, 100, 130, 60, GOLD_BG, GOLD, 10) + lines(277, 125, "RoI Align\n14×14 features", 12)
    for i, (n, d) in enumerate([("class head", "what is it?"), ("box head", "refined box"), ("mask head", "28×28 mask")]):
        y = 72 + i * 50
        b += line(344, 130, 398, y + 18)
        b += box(400, y, 150, 36, TEAL_BG if i == 2 else NAVY_BG, TEAL if i == 2 else NAVY, 8) + t(475, y + 23, n, 12.5, NAVY, 800)
        b += t(570, y + 23, d, 12, MUTED, 400, "start")
    b += t(380, 240, "the mask head predicts a mask for every class; the class head picks which one to use", 12, MUTED)
    return svg(W, H, b, "Mask R-CNN architecture with class, box and mask heads after RoI Align")


# 13. stereo
def stereo_depth():
    W, H = 760, 300
    b = heading(W, "Depth from two cameras", "Z = f · B / d — the bigger the disparity d, the closer the point")
    lc, rc, y = 230, 470, 240
    b += rect(lc - 40, y, 80, 22, NAVY, NAVY_BG, 1.6, rx=4) + rect(rc - 40, y, 80, 22, NAVY, NAVY_BG, 1.6, rx=4)
    b += t(lc, y + 40, "left camera", 12, NAVY, 700) + t(rc, y + 40, "right camera", 12, NAVY, 700)
    b += line(lc, y + 30, rc, y + 30, GOLD, 1.5, arrow=False) + t(350, y + 26, "baseline B", 11.5, GOLD, 700)
    for (px, py, lab) in [(350, 90, "far point: small d"), (350, 170, "near point: large d")]:
        b += circle(px, py, 6, GOLD_BG, GOLD)
        b += line(px, py, lc, y, MUTED, 1, arrow=False) + line(px, py, rc, y, MUTED, 1, arrow=False)
        b += t(px + 14, py + 4, lab, 12, NAVY, 700, "start")
    b += t(640, 120, "after rectification", 12, MUTED) + t(640, 138, "matches lie on the", 12, MUTED) + t(640, 156, "same image row", 12, MUTED)
    return svg(W, H, b, "Stereo geometry: two cameras a baseline apart, near points have larger disparity")


# 14. tracking by detection
def tracking():
    W, H = 760, 260
    b = heading(W, "Tracking by detection, frame after frame", "SORT · DeepSORT · ByteTrack share this loop; they differ in step 3")
    steps = [("1 · Detect", "YOLO boxes in\nthe new frame"), ("2 · Predict", "Kalman filter moves\nevery track forward"),
             ("3 · Match", "IoU (+ appearance)\nHungarian algorithm"), ("4 · Update", "matched → update\nnew → start a track"),
             ("5 · Retire", "tracks unseen for\nN frames are dropped")]
    w, gap = 122, 22
    for i, (n, d) in enumerate(steps):
        x = 30 + i * (w + gap)
        b += box(x, 86, w, 92, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 10)
        b += t(x + w / 2, 112, n, 13, NAVY, 800) + lines(x + w / 2, 138, d, 11.5, MUTED, 400, 15)
        if i < 4:
            b += line(x + w + 2, 132, x + w + gap - 2, 132)
    b += path(f"M{30 + 4 * (w + gap) + w / 2} 180 C 700 236, 94 236, 94 180", GOLD, 1.6, gold=True)
    b += t(380, 236, "next frame", 12, GOLD, 700)
    return svg(W, H, b, "Tracking-by-detection loop: detect, predict, match, update, retire")


# 15. CV service
def cv_service():
    W, H = 760, 270
    b = heading(W, "A small production vision service", "the model is loaded once and shared by every request")
    b += box(30, 90, 130, 60, TEAL_BG, TEAL, 10) + lines(95, 114, "clients\napps · cameras", 12)
    b += line(162, 110, 228, 110) + t(195, 100, "POST image", 11, MUTED)
    b += line(228, 132, 162, 132, gold=True) + t(195, 150, "JSON boxes", 11, GOLD)
    b += box(230, 78, 230, 104, NAVY_BG, NAVY, 12)
    b += t(345, 102, "FastAPI app", 14, NAVY, 800)
    b += t(345, 126, "/detect · /stream · /health", 12, NAVY, 400, mono=True)
    b += box(258, 140, 174, 30, GOLD_BG, GOLD, 8) + t(345, 160, "model (loaded once)", 12, NAVY, 700)
    b += line(462, 130, 520, 130)
    b += box(522, 78, 210, 104, "#fff", NAVY, 12)
    b += lines(627, 104, "runs on\nONNX Runtime / TensorRT\nin a Docker container", 12, NAVY, 400, 18)
    b += t(380, 226, "monitor latency (p95) and confidence; log inputs to catch drift", 12.5, MUTED)
    return svg(W, H, b, "A FastAPI service with a model loaded once, serving detection and streaming endpoints")


def autoencoder():
    W, H = 760, 270
    b = heading(W, "An autoencoder squeezes the image through a bottleneck", "it can only rebuild what the small code remembers — so it learns what matters")
    widths = [(40, 120), (140, 90), (230, 56)]
    for x, hgt in widths:
        b += f'<rect x="{x}" y="{150 - hgt / 2}" width="70" height="{hgt}" rx="6" fill="{NAVY_BG}" stroke="{NAVY}" stroke-width="1.5"/>'
    b += f'<rect x="330" y="128" width="100" height="44" rx="8" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="1.8"/>' + t(380, 155, "latent code z", 12.5, NAVY, 800)
    for x, hgt in [(450, 56), (540, 90), (630, 120)]:
        b += f'<rect x="{x}" y="{150 - hgt / 2}" width="70" height="{hgt}" rx="6" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.5"/>'
    b += t(75, 228, "input x", 12.5, NAVY, 700) + t(665, 228, "reconstruction x̂", 12.5, NAVY, 700)
    b += t(185, 250, "encoder", 12.5, NAVY, 800) + t(585, 250, "decoder", 12.5, TEAL, 800)
    b += t(380, 200, "loss = ‖x − x̂‖² (+ KL for a VAE)", 12, MUTED, 400, mono=True)
    return svg(W, H, b, "Autoencoder: encoder layers shrink the image to a latent code, decoder layers rebuild it")


def cgan():
    W, H = 760, 300
    b = heading(W, "Pix2Pix vs CycleGAN", "paired examples vs two unpaired collections")
    b += t(190, 90, "Pix2Pix — paired", 15, NAVY, 800)
    b += pill(40, 112, 90, 40, "sketch x", TEAL_BG, TEAL, 12) + line(132, 132, 160, 132)
    b += box(162, 104, 110, 56, GOLD_BG, GOLD, 10) + lines(217, 126, "U-Net\ngenerator", 12)
    b += line(274, 132, 300, 132) + pill(302, 112, 70, 40, "G(x)", NAVY_BG, NAVY, 12)
    b += t(190, 196, "loss = GAN (PatchGAN) + λ·L1(G(x), y)", 11.5, NAVY, 700, mono=True)
    b += t(190, 220, "needs the true photo y for every sketch x", 11.5, MUTED)
    b += line(380, 80, 380, 280, GRID, 1.2, arrow=False)
    b += t(575, 90, "CycleGAN — unpaired", 15, NAVY, 800)
    b += pill(410, 120, 70, 40, "horse", TEAL_BG, TEAL, 12) + pill(670, 120, 70, 40, "zebra", GOLD_BG, GOLD, 12)
    b += path("M482 130 C 540 100, 610 100, 668 130") + t(575, 102, "G: A → B", 12, NAVY, 700)
    b += path("M668 152 C 610 182, 540 182, 482 152", GOLD, 1.8, gold=True) + t(575, 192, "F: B → A", 12, GOLD, 700)
    b += t(575, 226, "cycle loss: F(G(x)) ≈ x and G(F(y)) ≈ y", 11.5, NAVY, 700, mono=True)
    b += t(575, 250, "two generators, two discriminators", 11.5, MUTED)
    return svg(W, H, b, "Pix2Pix uses paired images and an L1 loss; CycleGAN uses two generators and a cycle-consistency loss")


def cv_mlops():
    W, H = 760, 280
    b = heading(W, "The MLOps loop for a vision model", "every arrow is versioned: data (DVC), runs (MLflow / W&B), models (registry)")
    steps = [("Collect", "images from\ncameras / users"), ("Label", "CVAT · Label Studio\n· Roboflow"), ("Version", "dvc add data/\ngit commit"),
             ("Train + track", "MLflow / W&B\nparams · metrics"), ("Register", "model registry\nstaging → prod"), ("Monitor", "confidence ·\ninput drift")]
    w, gap = 104, 16
    for i, (n, d) in enumerate(steps):
        x = 30 + i * (w + gap)
        b += box(x, 92, w, 86, GOLD_BG if i == 5 else NAVY_BG, GOLD if i == 5 else NAVY, 10)
        b += t(x + w / 2, 116, n, 12.5, NAVY, 800) + lines(x + w / 2, 140, d, 11, MUTED, 400, 14)
        if i < 5:
            b += line(x + w + 2, 135, x + w + gap - 2, 135)
    b += path(f"M{30 + 5 * (w + gap) + w / 2} 180 C 690 250, 84 250, 84 180", GOLD, 1.6, gold=True)
    b += t(380, 254, "drift found → collect and label the new cases → retrain", 12, GOLD, 700)
    return svg(W, H, b, "MLOps loop for computer vision: collect, label, version, train and track, register, monitor")


def capstone():
    W, H = 760, 300
    b = heading(W, "The capstone pipeline", "from labelled images to a monitored real-time service")
    rows = [("Data", "Roboflow export (YOLO format) · DVC", TEAL_BG, TEAL), ("Train", "YOLO26s fine-tune · augmentation · W&B / MLflow", NAVY_BG, NAVY),
            ("Optimise", "ONNX (CPU) · TensorRT FP16/INT8 (GPU)", NAVY_BG, NAVY), ("Serve", "FastAPI: /detect · /analytics · MJPEG /stream", GOLD_BG, GOLD),
            ("Monitor", "latency p95 · class counts · confidence drift", GOLD_BG, GOLD)]
    for i, (n, d, fill, st) in enumerate(rows):
        y = 74 + i * 42
        b += box(80, y, 120, 32, fill, st, 8) + t(140, y + 21, n, 13, NAVY, 800)
        b += t(220, y + 21, d, 12.5, NAVY, 400, "start")
        if i < 4:
            b += line(140, y + 33, 140, y + 41)
    b += t(380, 292, "pipeline.py (DetectionTracker) + main.py (FastAPI) in one Docker image", 12, MUTED)
    return svg(W, H, b, "Capstone pipeline: data, training, optimisation, serving and monitoring")


DIAGRAMS = {"autoencoder": autoencoder, "cgan": cgan, "cv-mlops-loop": cv_mlops, "capstone-arch": capstone,
            "cv-tasks": cv_tasks, "colour-spaces": colour_spaces, "transform-hierarchy": transform_hierarchy,
            "canny-pipeline": canny_pipeline, "harris-regions": harris_regions, "matching-pipeline": matching_pipeline,
            "iou-nms": iou_nms, "two-stage-detector": two_stage, "yolo-grid": yolo_grid, "fpn": fpn, "pr-curve": pr_curve,
            "mask-rcnn": mask_rcnn, "stereo-depth": stereo_depth, "tracking-by-detection": tracking, "cv-service": cv_service}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
