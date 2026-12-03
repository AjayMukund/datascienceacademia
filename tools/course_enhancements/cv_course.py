"""Computer Vision — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/cv_course.py            content + notebooks + SQL
    python tools/course_enhancements/cv_course.py --sql-only

Idempotent. Writes:
  content/lessons/cv-content.js     new exercises, diagrams, common-mistake boxes, "Go deeper" links, Colab links, quiz intros
  assets/notebooks/cv/week-N.ipynb  one practice notebook per week (first cell builds the sample files)
  admin/seed-cv-course.html         note that the quizzes now come from SQL
  docs/private/sql/cv-course.sql    80 quiz questions with explanations, for the owner to paste into Supabase
Order: fix scripts → tools/diagrams/cv_course.py → this script →
       tools/lesson_runner.py cv-content.js --fix --add-out --charts-dir assets/lessons/cv/charts
       --prelude tools/curation/preludes/cv_prelude.py   (E:\\dsa-scratch\\dlvenv python)
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "cv-content.js"
COURSE = "Computer Vision"
PREFIX = "cv"
D = "assets/lessons/cv/diagrams/"
C = "assets/lessons/cv/charts/"
SAMPLES = (ROOT / "tools/curation/preludes/cv_samples.py")
# lesson titles that no longer matched the content (content file, seed page and database)
LESSON_TITLES = {"cv-w4-l3": "YOLO — You Only Look Once (v1 to YOLO26)"}

# ── New exercises for the 26 lessons that had none ──────────────────────────────────────────────────────────
X = lambda title, hint, solution: {"type": "exercise", "title": title, "hint": hint, "solution": solution.strip("\n")}
EXERCISES = {
    "cv-w2-l5": X("Binarise a scanned page", "Load document.jpg in greyscale and threshold it three ways: a fixed T=127, Otsu, and adaptive Gaussian (blockSize 31, C 10). Print the share of black pixels for each and show them side by side — which one survives the uneven lighting?", r'''
import cv2, matplotlib.pyplot as plt
gray = cv2.imread('document.jpg', cv2.IMREAD_GRAYSCALE)
_, fixed = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
t, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10)
for name, b in [('fixed 127', fixed), (f'Otsu ({t:.0f})', otsu), ('adaptive', adaptive)]:
    print(f'{name:12s} black pixels: {(b == 0).mean():.1%}')
fig, axes = plt.subplots(1, 4, figsize=(14, 4))
for ax, im, title in zip(axes, [gray, fixed, otsu, adaptive], ['Original', 'Fixed', 'Otsu', 'Adaptive']):
    ax.imshow(im, cmap='gray'); ax.set_title(title); ax.axis('off')
plt.tight_layout(); plt.show()
'''),
    "cv-w3-l2": X("Count LeNet-5's parameters layer by layer", "Rebuild LeNet-5 for a 1×32×32 input and print every layer that has weights with its parameter count. Which layer holds most of the parameters?", r'''
import torch.nn as nn
lenet = nn.Sequential(nn.Conv2d(1, 6, 5), nn.Tanh(), nn.AvgPool2d(2), nn.Conv2d(6, 16, 5), nn.Tanh(), nn.AvgPool2d(2),
                      nn.Flatten(), nn.Linear(16 * 5 * 5, 120), nn.Tanh(), nn.Linear(120, 84), nn.Tanh(), nn.Linear(84, 10))
total = 0
for name, layer in lenet.named_children():
    n = sum(p.numel() for p in layer.parameters())
    if n:
        total += n
        print(f'{name:>2} {layer.__class__.__name__:7s} {n:7,}')
print(f'total      {total:7,}')
'''),
    "cv-w3-l3": X("Compare backbones by size and accuracy", "For ResNet-18, ResNet-50 and EfficientNet-B0 from torchvision, print the parameter count and the ImageNet top-1 accuracy stored in each weights enum's meta['_metrics'].", r'''
from torchvision import models
for name, fn, w in [('ResNet-18', models.resnet18, models.ResNet18_Weights.IMAGENET1K_V1),
                    ('ResNet-50', models.resnet50, models.ResNet50_Weights.IMAGENET1K_V2),
                    ('EfficientNet-B0', models.efficientnet_b0, models.EfficientNet_B0_Weights.IMAGENET1K_V1)]:
    params = sum(p.numel() for p in fn(weights=None).parameters()) / 1e6
    acc = w.meta['_metrics']['ImageNet-1K']['acc@1']
    print(f'{name:16s} {params:5.1f}M params | ImageNet top-1 {acc:.1f}%')
'''),
    "cv-w4-l1": X("Convert box formats and check IoU", "Convert three boxes from [x1, y1, x2, y2] to YOLO's normalised [cx, cy, w, h] for a 640×480 image, convert back, and check your iou() against torchvision.ops.box_iou.", r'''
import torch
from torchvision.ops import box_convert, box_iou
W, H = 640, 480
xyxy = torch.tensor([[50., 80, 200, 220], [60, 90, 210, 230], [400, 300, 600, 470]])
cxcywh = box_convert(xyxy, 'xyxy', 'cxcywh') / torch.tensor([W, H, W, H])
print('YOLO format (normalised):\n', cxcywh.round(decimals=3))
back = box_convert(cxcywh * torch.tensor([W, H, W, H]), 'cxcywh', 'xyxy')
print('round trip exact:', torch.allclose(back, xyxy))

def iou(a, b):
    inter = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter)
print(f'mine: {iou(xyxy[0].tolist(), xyxy[1].tolist()):.4f} | torchvision: {box_iou(xyxy[:1], xyxy[1:2]).item():.4f}')
'''),
    "cv-w4-l2": X("How the score threshold changes what you see", "Run the COCO Faster R-CNN on street.jpg once, then count detections per class at score thresholds 0.3, 0.5, 0.7 and 0.9.", r'''
import torch
from collections import Counter
from torchvision.io import read_image
from torchvision.models.detection import fasterrcnn_resnet50_fpn, FasterRCNN_ResNet50_FPN_Weights
from torchvision.transforms.v2.functional import to_dtype
weights = FasterRCNN_ResNet50_FPN_Weights.COCO_V1
model = fasterrcnn_resnet50_fpn(weights=weights).eval()
with torch.no_grad():
    pred = model([to_dtype(read_image('street.jpg'), torch.float32, scale=True)])[0]
for t in [0.3, 0.5, 0.7, 0.9]:
    keep = pred['scores'] > t
    print(f'score > {t}:', dict(Counter(weights.meta['categories'][l] for l in pred['labels'][keep].tolist())))
'''),
    "cv-w4-l3": X("YOLO26 at two confidence thresholds", "Detect objects in street.jpg with yolo26n.pt at conf=0.25 and conf=0.6 and print the count per class name for each. What disappears first?", r'''
from collections import Counter
from ultralytics import YOLO
model = YOLO('yolo26n.pt')
for conf in [0.25, 0.6]:
    r = model('street.jpg', conf=conf, verbose=False)[0]
    print(f'conf {conf}:', dict(Counter(r.names[int(c)] for c in r.boxes.cls)))
'''),
    "cv-w4-l4": X("How much does focal loss down-weight easy examples?", "For a correct-class probability p of 0.95 (easy), 0.6 and 0.1 (hard), compute cross-entropy −log p and focal loss −(1−p)^γ·log p for γ = 2, and the ratio focal / CE.", r'''
import math
for p in [0.95, 0.6, 0.1]:
    ce = -math.log(p)
    fl = (1 - p) ** 2 * ce
    print(f'p={p:4.2f}  CE={ce:.4f}  focal={fl:.4f}  focal/CE={fl / ce:.4f}')
'''),
    "cv-w5-l1": X("Per-class IoU and mean IoU by hand", "Make a 3-class 'ground truth' map and a prediction that gets one region slightly wrong (NumPy arrays of class ids). Compute the IoU of every class and the mean IoU.", r'''
import numpy as np
gt = np.zeros((100, 100), int); gt[20:60, 20:60] = 1; gt[70:95, 10:90] = 2
pred = np.zeros_like(gt); pred[25:65, 20:60] = 1; pred[70:95, 10:80] = 2        # box shifted, strip too short
ious = []
for c in range(3):
    inter = ((gt == c) & (pred == c)).sum(); union = ((gt == c) | (pred == c)).sum()
    ious.append(inter / union)
    print(f'class {c}: IoU = {ious[-1]:.3f}')
print(f'mean IoU = {np.mean(ious):.3f} | pixel accuracy = {(gt == pred).mean():.3f}')
'''),
    "cv-w5-l2": X("How much of the photo is people?", "Run Mask R-CNN on street.jpg, keep 'person' instances with score > 0.7, and print each person's mask area in pixels and the share of the image covered by people.", r'''
import torch
from torchvision.io import read_image
from torchvision.models.detection import maskrcnn_resnet50_fpn, MaskRCNN_ResNet50_FPN_Weights
from torchvision.transforms.v2.functional import to_dtype
weights = MaskRCNN_ResNet50_FPN_Weights.COCO_V1
model = maskrcnn_resnet50_fpn(weights=weights).eval()
img = to_dtype(read_image('street.jpg'), torch.float32, scale=True)
with torch.no_grad():
    pred = model([img])[0]
person = weights.meta['categories'].index('person')
keep = (pred['scores'] > 0.7) & (pred['labels'] == person)
masks = pred['masks'][keep, 0] > 0.5
print('person mask areas (px):', masks.sum(dim=(1, 2)).tolist())
print(f'people cover {masks.any(0).float().mean():.1%} of the image')
'''),
    "cv-w5-l3": X("Compute Panoptic Quality by hand", "Given matched segment IoUs [0.9, 0.75, 0.6] (true positives), 1 false positive and 2 false negatives, compute segmentation quality (SQ), recognition quality (RQ) and PQ = SQ × RQ.", r'''
tp_ious, fp, fn = [0.9, 0.75, 0.6], 1, 2
sq = sum(tp_ious) / len(tp_ious)                       # how well matched segments overlap
rq = len(tp_ious) / (len(tp_ious) + 0.5 * fp + 0.5 * fn)  # an F1-style detection score
print(f'SQ = {sq:.3f} | RQ = {rq:.3f} | PQ = {sq * rq:.3f}')
'''),
    "cv-w5-l4": X("Why pixel accuracy lies on small lesions", "Make a 256×256 mask with a small circular lesion (radius 15). Score an empty prediction and a prediction shifted by 8 px with pixel accuracy and Dice.", r'''
import numpy as np
yy, xx = np.mgrid[:256, :256]
gt = (yy - 128) ** 2 + (xx - 128) ** 2 < 15 ** 2
shifted = (yy - 128) ** 2 + (xx - 136) ** 2 < 15 ** 2
dice = lambda p, g: 2 * (p & g).sum() / (p.sum() + g.sum() + 1e-9)
print(f'lesion covers {gt.mean():.2%} of the image')
for name, p in [('empty', np.zeros_like(gt)), ('shifted 8 px', shifted)]:
    print(f'{name:12s} pixel accuracy {(p == gt).mean():.4f} | Dice {dice(p, gt):.3f}')
'''),
    "cv-w5-l5": X("Does the segmentation flicker?", "Run yolo26n-seg.pt on every frame of street.mp4, record the number of 'person' masks per frame, and report the mean, standard deviation and how often the count changes between frames.", r'''
import numpy as np
from ultralytics import YOLO
model = YOLO('yolo26n-seg.pt')
counts = [int((r.boxes.cls == 0).sum()) for r in model('street.mp4', stream=True, conf=0.4, verbose=False)]
changes = sum(a != b for a, b in zip(counts, counts[1:]))
print(f'{len(counts)} frames | people per frame mean {np.mean(counts):.2f}, std {np.std(counts):.2f}')
print(f'count changes between consecutive frames: {changes} times')
'''),
    "cv-w6-l1": X("A denoising autoencoder on MNIST", "Train a small convolutional autoencoder for one epoch to map noisy MNIST digits (Gaussian noise, σ=0.5) back to clean ones. Report the PSNR of the noisy input and of the output on 1,000 test digits.", r'''
import torch, torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
torch.manual_seed(0)
tf = transforms.ToTensor()
train = DataLoader(datasets.MNIST('data', train=True, download=True, transform=tf), batch_size=128, shuffle=True)
test_x = torch.stack([datasets.MNIST('data', train=False, download=True, transform=tf)[i][0] for i in range(1000)])
ae = nn.Sequential(nn.Conv2d(1, 32, 3, 2, 1), nn.ReLU(), nn.Conv2d(32, 64, 3, 2, 1), nn.ReLU(),
                   nn.ConvTranspose2d(64, 32, 4, 2, 1), nn.ReLU(), nn.ConvTranspose2d(32, 1, 4, 2, 1), nn.Sigmoid())
opt = torch.optim.Adam(ae.parameters(), lr=1e-3)
for x, _ in train:
    noisy = (x + 0.5 * torch.randn_like(x)).clamp(0, 1)
    opt.zero_grad(); nn.functional.mse_loss(ae(noisy), x).backward(); opt.step()
psnr = lambda a, b: (10 * torch.log10(1 / nn.functional.mse_loss(a, b))).item()
noisy_test = (test_x + 0.5 * torch.randn_like(test_x)).clamp(0, 1)
with torch.no_grad():
    print(f'PSNR noisy input: {psnr(noisy_test, test_x):.1f} dB | after the autoencoder: {psnr(ae(noisy_test), test_x):.1f} dB')
'''),
    "cv-w6-l2": X("One DCGAN training step", "Build the lesson's DCGAN generator and discriminator, then run a single training step on a batch of 16 random 64×64 'real' images (scaled to [-1, 1]). Print the discriminator and generator losses and D's average score on real and fake images.", r'''
import torch, torch.nn as nn
torch.manual_seed(0)
def block_t(i, o, s=2, p=1): return [nn.ConvTranspose2d(i, o, 4, s, p, bias=False), nn.BatchNorm2d(o), nn.ReLU(True)]
G = nn.Sequential(*block_t(100, 512, 1, 0), *block_t(512, 256), *block_t(256, 128), *block_t(128, 64),
                  nn.ConvTranspose2d(64, 3, 4, 2, 1, bias=False), nn.Tanh())
D = nn.Sequential(nn.Conv2d(3, 64, 4, 2, 1), nn.LeakyReLU(0.2), nn.Conv2d(64, 128, 4, 2, 1), nn.BatchNorm2d(128), nn.LeakyReLU(0.2),
                  nn.Conv2d(128, 256, 4, 2, 1), nn.BatchNorm2d(256), nn.LeakyReLU(0.2), nn.Conv2d(256, 1, 8), nn.Flatten())
bce = nn.BCEWithLogitsLoss()
opt_g = torch.optim.Adam(G.parameters(), 2e-4, betas=(0.5, 0.999)); opt_d = torch.optim.Adam(D.parameters(), 2e-4, betas=(0.5, 0.999))
real = torch.rand(16, 3, 64, 64) * 2 - 1
fake = G(torch.randn(16, 100, 1, 1))
d_loss = bce(D(real), torch.ones(16, 1)) + bce(D(fake.detach()), torch.zeros(16, 1))
opt_d.zero_grad(); d_loss.backward(); opt_d.step()
g_loss = bce(D(fake), torch.ones(16, 1))
opt_g.zero_grad(); g_loss.backward(); opt_g.step()
with torch.no_grad():
    print(f'd_loss {d_loss.item():.3f} | g_loss {g_loss.item():.3f} | '
          f'D(real) {torch.sigmoid(D(real)).mean():.3f} | D(fake) {torch.sigmoid(D(fake)).mean():.3f}')
'''),
    "cv-w6-l3": X("Why is it a 70×70 PatchGAN?", "Work backwards through the discriminator's layers (kernel 4; strides 2, 2, 2, 1, 1) with r = r·stride + (kernel − stride) to find the receptive field of one output score.", r'''
layers = [(4, 2), (4, 2), (4, 2), (4, 1), (4, 1)]    # (kernel, stride) from input to output
r = 1
for k, s in reversed(layers):
    r = r * s + (k - s)
    print(f'after a k={k}, s={s} layer (going back): {r}×{r}')
print(f'each output score sees a {r}×{r} patch of the input')
'''),
    "cv-w6-l4": X("Tokens and attention cost for different ViTs", "For 224px with 16px patches, 384px with 16px, 224px with 14px and 224px with 32px, print the number of patch tokens (+1 for [CLS]) and the size of one attention matrix. Then compare the parameters of timm's vit_small and vit_base.", r'''
import timm
for img, patch in [(224, 16), (384, 16), (224, 14), (224, 32)]:
    n = (img // patch) ** 2 + 1
    print(f'{img}px / {patch}px patches: {n:4d} tokens → attention matrix {n}×{n} = {n * n:,} entries per head')
for name in ['vit_small_patch16_224', 'vit_base_patch16_224']:
    m = timm.create_model(name, pretrained=False)
    print(f'{name}: {sum(p.numel() for p in m.parameters()) / 1e6:.1f}M parameters')
'''),
    "cv-w6-l5": X("Prompt ensembling for zero-shot CLIP", "Classify cat.jpg against ['cat', 'dog', 'tiger', 'fox'] twice: with the single template 'a photo of a {}' and with the average text embedding over five templates. Compare the probability of 'cat'.", r'''
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor
model = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval()
proc = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
emb = lambda o: o.pooler_output if hasattr(o, 'pooler_output') else o
classes = ['cat', 'dog', 'tiger', 'fox']
templates = ['a photo of a {}.', 'a blurry photo of a {}.', 'a close-up photo of a {}.', 'a photo of the {}, a type of pet.', 'an image showing a {}.']
with torch.no_grad():
    img = emb(model.get_image_features(**proc(images=Image.open('cat.jpg'), return_tensors='pt')))
    img = img / img.norm(dim=-1, keepdim=True)
    def text_emb(tpls):
        t = torch.stack([emb(model.get_text_features(**proc(text=[tp.format(c) for tp in tpls], return_tensors='pt', padding=True))).mean(0)
                         for c in classes])
        return t / t.norm(dim=-1, keepdim=True)
    for name, tpls in [('single template', templates[:1]), ('5-template ensemble', templates)]:
        probs = (100 * img @ text_emb(tpls).T).softmax(-1)[0]
        print(f'{name:20s}', {c: round(p.item(), 3) for c, p in zip(classes, probs)})
'''),
    "cv-w7-l1": X("Block size in stereo matching", "Compute SGBM disparity on the stereo pair with blockSize 3, 7 and 15 (set P1 = 8·b², P2 = 32·b²). Print the share of valid pixels and the median disparity for each.", r'''
import cv2, numpy as np
L = cv2.imread('stereo_left.png', cv2.IMREAD_GRAYSCALE); R = cv2.imread('stereo_right.png', cv2.IMREAD_GRAYSCALE)
for b in [3, 7, 15]:
    sgbm = cv2.StereoSGBM_create(0, 128, b, P1=8 * b * b, P2=32 * b * b, uniquenessRatio=10, speckleWindowSize=100, speckleRange=2)
    d = sgbm.compute(L, R).astype(np.float32) / 16
    print(f'blockSize {b:2d}: valid {np.mean(d > 0):.1%} | median disparity {np.median(d[d > 0]):.1f} px')
'''),
    "cv-w7-l2": X("Voxel size vs number of points", "Load Open3D's sample PCD point cloud and downsample it with voxel sizes 0.01, 0.02, 0.05 and 0.1. Print the number of points left and the reduction factor.", r'''
import open3d as o3d
pcd = o3d.io.read_point_cloud(o3d.data.PCDPointCloud().path)
n0 = len(pcd.points)
for v in [0.01, 0.02, 0.05, 0.1]:
    n = len(pcd.voxel_down_sample(v).points)
    print(f'voxel {v:4.2f}: {n:7,} points ({n0 / n:5.1f}× fewer)')
'''),
    "cv-w7-l3": X("ByteTrack vs BoT-SORT", "Track people in street.mp4 with tracker='bytetrack.yaml' and with 'botsort.yaml'. For each, print how many distinct track IDs appear and the longest track in frames — fewer IDs for the same people means fewer identity switches.", r'''
from collections import Counter
from ultralytics import YOLO
for tracker in ['bytetrack.yaml', 'botsort.yaml']:
    model = YOLO('yolo26n.pt')               # a fresh model resets the tracker state
    ids = Counter()
    for r in model.track('street.mp4', stream=True, tracker=tracker, classes=[0], conf=0.3, verbose=False):
        if r.boxes.id is not None:
            ids.update(r.boxes.id.int().tolist())
    print(f'{tracker:15s} distinct IDs: {len(ids)} | longest track: {max(ids.values())} frames')
'''),
    "cv-w7-l4": X("Measure the camera's pan speed", "street.mp4 was made by moving a crop window 4 px to the right each frame. Estimate that speed from Farneback dense flow (median horizontal flow over all frame pairs).", r'''
import cv2, numpy as np
cap = cv2.VideoCapture('street.mp4')
_, prev = cap.read(); prev = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
u = []
while True:
    ok, frame = cap.read()
    if not ok: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    u.append(np.median(flow[..., 0])); prev = gray
cap.release()
print(f'median horizontal flow: {np.median(u):.2f} px/frame → the camera moves {-np.median(u):.1f} px/frame to the right')
'''),
    "cv-w7-l5": X("Elbow angles for everyone in a photo", "Run yolo26n-pose.pt on street.jpg. For each detected person, compute the left elbow angle from COCO keypoints 5 (left shoulder), 7 (left elbow) and 9 (left wrist), skipping people whose keypoint confidence is below 0.5.", r'''
import numpy as np
from ultralytics import YOLO
r = YOLO('yolo26n-pose.pt')('street.jpg', verbose=False)[0]
kp, conf = r.keypoints.xy.numpy(), r.keypoints.conf.numpy()
print(f'{len(kp)} people, {kp.shape[1]} keypoints each')
def angle(a, b, c):
    ba, bc = a - b, c - b
    return np.degrees(np.arccos(np.clip(ba @ bc / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8), -1, 1)))
for i, (p, c) in enumerate(zip(kp, conf)):
    if min(c[5], c[7], c[9]) < 0.5:
        print(f'person {i}: left arm not clearly visible'); continue
    print(f'person {i}: left elbow angle {angle(p[5], p[7], p[9]):.0f}°')
'''),
    "cv-w8-l1": X("ONNX Runtime vs PyTorch on a CPU", "Export ResNet-18 to ONNX, check that ONNX Runtime gives the same logits as PyTorch, and time 20 single-image runs of each.", r'''
import time, numpy as np, torch, onnxruntime as ort
from torchvision.models import resnet18, ResNet18_Weights
model = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1).eval()
x = torch.randn(1, 3, 224, 224)
torch.onnx.export(model, (x,), 'resnet18.onnx', input_names=['image'], output_names=['logits'])
sess = ort.InferenceSession('resnet18.onnx', providers=['CPUExecutionProvider'])
with torch.no_grad():
    same = np.allclose(model(x).numpy(), sess.run(None, {'image': x.numpy()})[0], atol=1e-3)
def timed(fn, n=20):
    fn(); t0 = time.perf_counter()
    for _ in range(n): fn()
    return (time.perf_counter() - t0) / n * 1000
with torch.no_grad():
    t_pt = timed(lambda: model(x))
t_ort = timed(lambda: sess.run(None, {'image': x.numpy()}))
print(f'same outputs: {same} | PyTorch {t_pt:.1f} ms | ONNX Runtime {t_ort:.1f} ms per image')
'''),
    "cv-w8-l2": X("Test the API without starting a server", "Build the /detect endpoint (YOLO26n, loaded once) and call it with FastAPI's TestClient by uploading street.jpg. Print the status code, the number of detections and the first one.", r'''
import io, numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.testclient import TestClient
from PIL import Image
from ultralytics import YOLO

model = YOLO('yolo26n.pt')                       # loaded once, at start-up
app = FastAPI()

@app.post('/detect')
async def detect(file: UploadFile = File(...), conf: float = 0.5):
    img = Image.open(io.BytesIO(await file.read())).convert('RGB')
    r = model(np.array(img), conf=conf, verbose=False)[0]
    dets = [{'label': r.names[int(c)], 'confidence': round(float(s), 3), 'box': [round(v) for v in b.tolist()]}
            for c, s, b in zip(r.boxes.cls, r.boxes.conf, r.boxes.xyxy)]
    return {'count': len(dets), 'detections': dets}

client = TestClient(app)
with open('street.jpg', 'rb') as fh:
    resp = client.post('/detect', files={'file': ('street.jpg', fh, 'image/jpeg')})
print(resp.status_code, '| count:', resp.json()['count'], '| first:', resp.json()['detections'][0])
'''),
    "cv-w8-l3": X("Spot a lighting shift from model confidence", "Production monitoring often watches the model's confidence. Run YOLO26n on street.jpg and on a much darker copy (pixel values × 0.25). Compare the number of detections and their mean confidence.", r'''
import cv2, numpy as np
from ultralytics import YOLO
model = YOLO('yolo26n.pt')
img = cv2.imread('street.jpg')
for name, im in [('normal', img), ('dark (×0.25)', (img * 0.25).astype(np.uint8))]:
    r = model(im, conf=0.25, verbose=False)[0]
    c = r.boxes.conf.numpy()
    print(f'{name:12s} detections {len(c):2d} | mean confidence {c.mean() if len(c) else 0:.3f}')
'''),
    "cv-w8-l4": X("How many samples does MC Dropout need?", "Using the lesson's tiny segmentation model and fake slice, compute the uncertainty map with 5, 30 and 100 samples. Print the mean and max standard deviation and the share of pixels above 0.1 each time.", r'''
import torch, torch.nn as nn
torch.manual_seed(0)
model = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3),
                      nn.Conv2d(16, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3), nn.Conv2d(16, 1, 1))
x = torch.randn(1, 1, 64, 64)
model.train()                                   # keeps dropout on (no BatchNorm in this model)
for n in [5, 30, 100]:
    with torch.no_grad():
        preds = torch.stack([torch.sigmoid(model(x)) for _ in range(n)])
    s = preds.std(0)
    print(f'{n:3d} samples: mean std {s.mean():.3f} | max std {s.max():.3f} | > 0.1: {(s > 0.1).float().mean():.1%}')
'''),
}

# ── Figures ─────────────────────────────────────────────────────────────────────────────────────────────────
FIGURES = [
    ("cv-w1-l1", D + "cv-tasks.svg", "One street photo shown four ways: a class label, boxes, a pixel mask and per-instance masks",
     "Classification → detection → semantic → instance segmentation: each answers a harder question.", 0),
    ("cv-w1-l2", D + "colour-spaces.svg", "The same pixel described in BGR, grayscale, HSV and LAB, with what each channel means",
     "Use HSV or LAB when you care about colour separately from brightness.", 0),
    ("cv-w1-l3", D + "transform-hierarchy.svg", "A square transformed by a rigid, similarity, affine and projective transform, with the degrees of freedom of each",
     "Each transform keeps less: distances, then angles, then parallel lines.", 0),
    ("cv-w1-l5", D + "canny-pipeline.svg", "Canny's four steps: Gaussian blur, Sobel gradients, non-maximum suppression and hysteresis thresholding",
     "Two thresholds: strong edges are kept, weak ones only if they connect to a strong edge.", 0),
    ("cv-w2-l2", D + "harris-regions.svg", "Flat, edge and corner patches with the eigenvalues of their structure tensor",
     "A corner changes in every direction you shift the window.", 0),
    ("cv-w2-l4", D + "matching-pipeline.svg", "Keypoints in two images, matched with a ratio test and filtered by RANSAC to a homography",
     "Detect → describe → match → ratio test → RANSAC: the backbone of panoramas and visual SLAM.", 0),
    ("cv-w3-l1", "assets/lessons/dl/diagrams/convolution.svg", "A 3 by 3 filter over a 6 by 6 input produces one value of a 4 by 4 feature map",
     "One filter, nine weights, reused at every position.", 0),
    ("cv-w3-l3", "assets/lessons/dl/diagrams/residual-block.svg", "A residual block adds its input to the output of two convolutions",
     "If the block has nothing useful to add, it can pass x through unchanged.", 0),
    ("cv-w3-l4", "assets/lessons/dl/diagrams/transfer-learning.svg", "Frozen and trainable blocks for feature extraction, partial and full fine-tuning",
     "Less data → freeze more; the new head always trains.", 0),
    ("cv-w4-l1", D + "iou-nms.svg", "Two overlapping boxes with their intersection and union, and NMS keeping the best of three overlapping boxes",
     "IoU scores overlap; NMS keeps one box per object.", 0),
    ("cv-w4-l2", D + "two-stage-detector.svg", "Faster R-CNN: backbone feature map, region proposal network, RoI pooling, then class and box heads",
     "Stage one proposes, stage two classifies — accurate but slower than YOLO.", 0),
    ("cv-w4-l3", D + "yolo-grid.svg", "An image divided into a grid; each cell predicts boxes, a confidence and class scores in one pass",
     "One forward pass, every cell at once — that is why YOLO is fast.", 0),
    ("cv-w4-l4", D + "fpn.svg", "A feature pyramid: a bottom-up backbone, a top-down pathway and lateral connections giving predictions at three scales",
     "Small objects are found on the fine maps, large ones on the coarse maps.", 2),
    ("cv-w4-l5", D + "pr-curve.svg", "Detections sorted by confidence, building a precision-recall curve whose area is the AP",
     "AP summarises the whole curve; COCO averages it over ten IoU thresholds.", 0),
    ("cv-w5-l1", "assets/lessons/dl/diagrams/unet.svg", "U-Net encoder, bottleneck and decoder joined by skip connections",
     "The skips carry fine detail back to the decoder.", 0),
    ("cv-w5-l2", D + "mask-rcnn.svg", "Mask R-CNN adds a mask head next to the class and box heads, fed by RoI Align",
     "One extra small branch turns a detector into an instance segmenter.", 0),
    ("cv-w6-l4", "assets/lessons/dl/diagrams/vit-patches.svg", "ViT cuts the image into patches, embeds them as tokens and runs a transformer encoder",
     "224×224 with 16×16 patches → 196 tokens + [CLS].", 0),
    ("cv-w6-l5", "assets/lessons/dl/diagrams/clip-matrix.svg", "CLIP's image–caption similarity matrix with matches on the diagonal",
     "Any label you can write becomes a classifier.", 0),
    ("cv-w7-l1", D + "stereo-depth.svg", "Two cameras a baseline B apart see a point at different x positions; depth Z equals f times B over the disparity",
     "Near objects shift a lot between the views, far ones hardly at all.", 0),
    ("cv-w7-l3", D + "tracking-by-detection.svg", "Each frame: detect, predict existing tracks with a Kalman filter, match with the Hungarian algorithm, update or create tracks",
     "SORT, DeepSORT and ByteTrack differ mainly in the matching step.", 0),
    ("cv-w2-l3", C + "sift-orb-keypoints.webp", "SIFT and ORB keypoints on the astronaut photo: SIFT spreads over the image at many scales, ORB clusters on high-contrast areas",
     "Same photo, 300 keypoints each: circle size = scale, line = orientation.", 0),
    ("cv-w2-l5", C + "threshold-methods.webp", "A scanned page thresholded at a fixed 127, with Otsu (157) and adaptively: only the adaptive version keeps the dark left side readable",
     "Uneven lighting defeats any single threshold; adaptive thresholding compares each pixel with its neighbourhood.", 0),
    ("cv-w3-l2", C + "architecture-history.webp", "ImageNet top-1 accuracy against parameters for AlexNet, VGG-16, GoogLeNet, ResNet-50, EfficientNet-B0 and ConvNeXt-T",
     "Values from torchvision's weight metadata. VGG-16's 138M parameters bought less than EfficientNet-B0's 5M.", 0),
    ("cv-w3-l5", C + "augmentation-views.webp", "Eight random augmented crops of the astronaut photo with flips, colour changes and cut-out patches",
     "The pipeline from the exercise — the network never sees the same image twice.", 0),
    ("cv-w5-l4", C + "dice-hd95.webp", "A true lesion and a slightly smaller, shifted prediction: Dice 0.847, HD95 6.0 pixels",
     "The two metrics from the code below on this example: Dice for overlap, HD95 for boundary distance.", 1),
    ("cv-w5-l5", C + "segmentation-flicker.webp", "People segmented per frame of the street video: the count jumps between 1 and 3 although the scene changes smoothly",
     "YOLO26n-seg run frame by frame on street.mp4 — this is the flicker that memory-based video models fix.", 0),
    ("cv-w6-l1", D + "autoencoder.svg", "Encoder layers shrink the input to a small latent code; decoder layers rebuild it",
     "A VAE adds the KL term so the latent space can be sampled.", 0),
    ("cv-w6-l2", "assets/lessons/dl/diagrams/vae-gan.svg", "A VAE compared with a GAN: encoder–decoder with a sampled latent, versus generator and discriminator",
     "GANs give sharper images; the price is unstable training.", 0),
    ("cv-w6-l3", D + "cgan.svg", "Pix2Pix maps a sketch to a photo with paired data; CycleGAN maps horses to zebras and back without pairs",
     "Paired data → Pix2Pix. Only two collections → CycleGAN.", 0),
    ("cv-w7-l2", C + "point-cloud-voxel.webp", "Open3D's sample scan with 113,662 points and the same scan after 0.05 voxel downsampling with 2,756 points",
     "41× fewer points, same shape — downsample before normals, clustering and ICP.", 0),
    ("cv-w8-l1", C + "onnx-latency.webp", "Median CPU latency for ResNet-18: about 98 ms in eager PyTorch and 21 ms in ONNX Runtime",
     "Measured on a 4-core desktop CPU; your numbers will differ, the gap usually does not.", 0),
    ("cv-w8-l3", D + "cv-mlops-loop.svg", "Collect, label, version, train and track, register and monitor, with a loop back when drift is found",
     "Version data, runs and models — or you cannot explain a model later.", 0),
    ("cv-w8-l4", C + "mc-dropout.webp", "Mean prediction and per-pixel standard deviation from 30 dropout passes of the toy segmentation model",
     "Bright pixels in the right map are where the model is least sure — candidates for human review.", 1),
    ("cv-w8-l5", D + "capstone-arch.svg", "Data, training, optimisation, serving and monitoring stages of the capstone pipeline",
     "The two code files below implement the serve and monitor stages.", 0),
    ("cv-w8-l2", D + "cv-service.svg", "Clients send images to a FastAPI app that holds a model loaded once; video frames stream back as MJPEG",
     "Load once, serve many — never load the model inside the request.", 0),
]

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "cv-w1-l1": [M("Showing an OpenCV image with Matplotlib as-is", "plt.imshow(cv2.imread('photo.jpg'))", "plt.imshow(cv2.cvtColor(cv2.imread('photo.jpg'), cv2.COLOR_BGR2RGB))",
                   "OpenCV stores pixels as BGR. Without the conversion, red and blue swap — and there is no error to warn you.")],
    "cv-w1-l2": [M("Overflowing uint8 arithmetic", "brighter = img + 100              # 200 + 100 wraps round to 44", "brighter = cv2.add(img, 100)      # saturates at 255",
                   "NumPy uint8 addition wraps around; OpenCV's arithmetic saturates. Or convert to float first.")],
    "cv-w1-l3": [M("Width and height the wrong way round", "cv2.resize(img, (h, w))", "h, w = img.shape[:2]\ncv2.resize(img, (w, h))   # dsize is (width, height)",
                   "NumPy shapes are (rows, columns) = (height, width); most OpenCV size arguments are (width, height).")],
    "cv-w1-l4": [M("An even kernel size", "cv2.GaussianBlur(img, (4, 4), 0)", "cv2.GaussianBlur(img, (5, 5), 0)",
                   "Gaussian and median filters need an odd size so the kernel has a centre pixel; OpenCV raises an error otherwise.")],
    "cv-w1-l5": [M("Sobel into an 8-bit image", "gx = cv2.Sobel(gray, cv2.CV_8U, 1, 0)", "gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0)\ngx = cv2.convertScaleAbs(gx)",
                   "Gradients are negative on half of every edge; an 8-bit output clips them to 0 and you lose those edges.")],
    "cv-w2-l1": [M("Equalising each BGR channel separately", "eq = cv2.merge([cv2.equalizeHist(c) for c in cv2.split(img)])",
                   "l, a, b = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2LAB))\neq = cv2.cvtColor(cv2.merge([clahe.apply(l), a, b]), cv2.COLOR_LAB2BGR)",
                   "Stretching B, G and R independently shifts the colours. Equalise lightness only.")],
    "cv-w2-l2": [M("Harris on a uint8 image", "cv2.cornerHarris(gray, 2, 3, 0.04)          # gray is uint8",
                   "cv2.cornerHarris(np.float32(gray), 2, 3, 0.04)", "cornerHarris needs a float32 input; uint8 raises an error in current OpenCV.")],
    "cv-w2-l3": [M("Matching ORB descriptors with L2 distance", "cv2.BFMatcher(cv2.NORM_L2).match(des_orb1, des_orb2)",
                   "cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(des_orb1, des_orb2)",
                   "ORB descriptors are bit strings; the right distance counts differing bits (Hamming).")],
    "cv-w2-l4": [M("Trusting raw matches for a homography", "H, _ = cv2.findHomography(src_pts, dst_pts)          # least squares on everything",
                   "H, inliers = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)",
                   "A few wrong matches ruin a least-squares fit. RANSAC finds the model most matches agree with.")],
    "cv-w2-l5": [M("Otsu on a noisy image", "_, th = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU)",
                   "_, th = cv2.threshold(cv2.GaussianBlur(gray, (5, 5), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)",
                   "Noise flattens the histogram's two peaks; blur first so Otsu can find the valley.")],
    "cv-w3-l1": [M("Forgetting padding when stacking convolutions", "nn.Conv2d(64, 64, 3)    # 32×32 → 30×30, and so on", "nn.Conv2d(64, 64, 3, padding=1)   # keeps 32×32",
                   "Each unpadded 3×3 conv trims a pixel from every side; deep stacks shrink the map to nothing.")],
    "cv-w3-l2": [M("Using a classic model without its preprocessing", "model(transforms.ToTensor()(img).unsqueeze(0))",
                   "weights = models.VGG16_Weights.IMAGENET1K_V1\nmodel(weights.transforms()(img).unsqueeze(0))",
                   "Pretrained networks expect the resize, crop and normalisation they were trained with.")],
    "cv-w3-l3": [M("Freezing BatchNorm weights but not its statistics", "for p in backbone.parameters(): p.requires_grad = False\nbackbone.train()",
                   "for p in backbone.parameters(): p.requires_grad = False\nbackbone.eval()   # running mean/var stay fixed",
                   "requires_grad=False does not stop BatchNorm updating its running mean and variance in train mode.")],
    "cv-w3-l4": [M("An optimiser that still holds frozen parameters", "opt = torch.optim.AdamW(model.parameters(), lr=1e-3)",
                   "opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-3)",
                   "Weight decay can still change 'frozen' weights in some optimisers; pass only the trainable parameters.")],
    "cv-w3-l5": [M("Augmenting the image but not its labels", "img = A.HorizontalFlip(p=1)(image=img)['image']        # boxes unchanged",
                   "aug = A.Compose([A.HorizontalFlip(p=1)], bbox_params=A.BboxParams(format='pascal_voc', label_fields=['labels']))\nout = aug(image=img, bboxes=boxes, labels=labels)",
                   "For detection and segmentation, every geometric transform must move the boxes and masks too.")],
    "cv-w4-l1": [M("Mixing box formats", "iou(yolo_box, coco_box)     # [cx, cy, w, h] vs [x1, y1, x2, y2]",
                   "from torchvision.ops import box_convert\nb = box_convert(yolo_box, 'cxcywh', 'xyxy')",
                   "IoU code assumes one format. Convert first — wrong formats give plausible-looking but wrong numbers.")],
    "cv-w4-l2": [M("Using class index 0 for a real object", "labels = torch.tensor([0, 1])          # 'cat', 'dog'",
                   "labels = torch.tensor([1, 2])          # 0 is background in torchvision detectors",
                   "torchvision's Faster/Mask R-CNN reserve label 0 for background; num_classes counts it too.")],
    "cv-w4-l3": [M("Expecting cv2.imshow to work in Colab", "cv2.imshow('YOLO', r.plot()); cv2.waitKey(0)",
                   "plt.imshow(r.plot()[:, :, ::-1]); plt.axis('off'); plt.show()",
                   "Colab has no display window, and opencv-python-headless has no GUI at all. Use Matplotlib (convert BGR → RGB).")],
    "cv-w4-l4": [M("Feeding probabilities into focal loss", "focal_loss(torch.softmax(logits, 1), targets)", "focal_loss(logits, targets)    # raw logits",
                   "The loss applies cross-entropy (with its own softmax) inside.")],
    "cv-w4-l5": [M("Evaluating mAP with a high confidence threshold", "model.val(data='data.yaml', conf=0.5)", "model.val(data='data.yaml', conf=0.001)",
                   "mAP integrates over all confidence levels; cutting low-confidence boxes truncates the PR curve and lowers mAP.")],
    "cv-w5-l1": [M("Resizing a label mask with bilinear interpolation", "mask = cv2.resize(mask, (256, 256))",
                   "mask = cv2.resize(mask, (256, 256), interpolation=cv2.INTER_NEAREST)", "Interpolating class ids invents classes that don't exist (between 1 and 3 you get 2).")],
    "cv-w5-l2": [M("Using mask probabilities as masks", "area = pred['masks'][i].sum()", "area = (pred['masks'][i, 0] > 0.5).sum()",
                   "Mask R-CNN returns per-pixel probabilities; threshold them before measuring or drawing.")],
    "cv-w5-l3": [M("Treating 'stuff' like countable objects", "count = len([s for s in segments if s['label'] == 'road'])", "# 'stuff' classes (road, sky, grass) have one segment per class, not instances",
                   "Panoptic output gives instance ids only to things; stuff regions are merged per class.")],
    "cv-w5-l4": [M("Reporting pixel accuracy for small lesions", "print((pred == gt).mean())        # 0.99 for an empty prediction", "print(dice(pred, gt))             # 0.0 for an empty prediction",
                   "When the lesion is 1% of the image, predicting nothing scores 99% accuracy. Report Dice (and HD95).")],
    "cv-w5-l5": [M("BGR frames into an RGB model", "img_t = torch.from_numpy(frame).permute(2, 0, 1)", "img_t = torch.from_numpy(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)",
                   "cv2.VideoCapture returns BGR frames; torchvision models were trained on RGB.")],
    "cv-w6-l1": [M("Forgetting the KL term", "loss = F.mse_loss(recon, x)", "loss = recon_loss + beta * kl",
                   "Without the KL term a VAE is a plain autoencoder: its latent space has holes and sampling gives garbage.")],
    "cv-w6-l2": [M("Generator outputs in [-1, 1], real images in [0, 1]", "real = imgs          # ToTensor() gives [0, 1]", "real = imgs * 2 - 1  # match the generator's Tanh range",
                   "The discriminator can tell real from fake by range alone, and the generator never learns.")],
    "cv-w6-l3": [M("BatchNorm in a style-transfer generator", "nn.BatchNorm2d(c)", "nn.InstanceNorm2d(c)",
                   "Instance norm normalises each image separately, keeping one image's style from leaking into another.")],
    "cv-w6-l4": [M("Fine-tuning a ViT at a different image size without adjusting positions", "timm.create_model('vit_base_patch16_224', pretrained=True)(x_384)",
                   "timm.create_model('vit_base_patch16_224', pretrained=True, img_size=384)   # interpolates the position embeddings",
                   "A 384px image has 576 patches; the 224px model has 196 position embeddings. timm resizes them when told the new size.")],
    "cv-w6-l5": [M("Bare class names as CLIP prompts", "labels = ['cat', 'dog']", "labels = ['a photo of a cat', 'a photo of a dog']",
                   "CLIP was trained on captions; sentence-like prompts match that distribution and score better.")],
    "cv-w7-l1": [M("Forgetting SGBM's fixed-point output", "depth = f * B / stereo.compute(L, R)", "disp = stereo.compute(L, R).astype(np.float32) / 16\ndepth = f * B / disp[disp > 0]",
                   "SGBM returns disparity × 16 as int16; dividing by the raw values gives depths 16× too small.")],
    "cv-w7-l2": [M("ICP without an initial alignment", "registration_icp(source, target, 0.02)        # identity start, far apart",
                   "registration_icp(source, target, 0.02, init=global_registration_result.transformation)",
                   "ICP only refines. Start it near the answer (manual guess or RANSAC on FPFH features), or it converges to the wrong pose.")],
    "cv-w7-l3": [M("Calling track() without persist", "for frame in frames:\n    model.track(frame)", "for frame in frames:\n    model.track(frame, persist=True)",
                   "Without persist=True the tracker restarts on every call and IDs change every frame.")],
    "cv-w7-l4": [M("Tracking lost points forever", "p0 = p1                         # including points with status 0", "p0 = p1[status == 1].reshape(-1, 1, 2)",
                   "Points that LK failed to track drift randomly; keep only status == 1 and re-detect corners when too few remain.")],
    "cv-w7-l5": [M("Using normalised landmarks as pixels", "cv2.circle(img, (lm.x, lm.y), 5, (0, 255, 0))", "cv2.circle(img, (int(lm.x * w), int(lm.y * h)), 5, (0, 255, 0))",
                   "MediaPipe returns x and y as fractions of the image width and height.")],
    "cv-w8-l1": [M("Benchmarking without warm-up", "t0 = time.time(); model(x); print(time.time() - t0)", "for _ in range(5): model(x)          # warm-up\nt0 = time.perf_counter(); [model(x) for _ in range(50)]",
                   "The first call includes memory allocation and kernel selection; time many runs after a warm-up.")],
    "cv-w8-l2": [M("Loading the model inside the request", "@app.post('/detect')\nasync def detect(...):\n    model = YOLO('yolo26s.pt')",
                   "model = YOLO('yolo26s.pt')   # once, at start-up (or in lifespan)\n@app.post('/detect')\nasync def detect(...): ...",
                   "Loading takes hundreds of milliseconds to seconds — paid on every request.")],
    "cv-w8-l3": [M("No record of which data trained a model", "python train.py      # on whatever is in data/ today", "dvc add data/images && git commit -m 'data v3'\nmlflow.log_param('data_version', 'v3')",
                   "Without versioned data you cannot reproduce or explain a model's behaviour later.")],
    "cv-w8-l4": [M("Reporting accuracy on the same hospital's data", "evaluate(model, test_split_from_same_scanner)", "evaluate(model, external_test_set_from_another_site)",
                   "Medical models often drop sharply on other scanners and populations; regulators expect an external validation.")],
    "cv-w8-l5": [M("No latency budget", "# ship it — it works on my GPU", "assert p95_latency_ms < 100, 'too slow for 10 FPS'",
                   "Real-time systems fail on the slowest frames. Measure p95 latency on the target hardware.")],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
OCV, TV, AX, UL, HF = ("https://docs.opencv.org/4.x/", "https://docs.pytorch.org/vision/stable/", "https://arxiv.org/abs/",
                       "https://docs.ultralytics.com/", "https://huggingface.co/docs/")
RESOURCES = {
    "cv-w1-l1": [R("OpenCV-Python tutorials", OCV + "d6/d00/tutorial_py_root.html", "Docs"),
                 R("Computer Vision: Algorithms and Applications — Richard Szeliski", "https://szeliski.org/Book/", "Book", "free PDF, 2nd edition")],
    "cv-w1-l2": [R("Changing colour spaces — OpenCV", OCV + "df/d9d/tutorial_py_colorspaces.html", "Tutorial"),
                 R("scikit-image data module", "https://scikit-image.org/docs/stable/api/skimage.data.html", "Docs", "the sample images used in this course")],
    "cv-w1-l3": [R("Geometric transformations of images — OpenCV", OCV + "da/d6e/tutorial_py_geometric_transformations.html", "Tutorial")],
    "cv-w1-l4": [R("Smoothing images — OpenCV", OCV + "d4/d13/tutorial_py_filtering.html", "Tutorial"),
                 R("Image filtering — OpenCV reference", OCV + "d4/d86/group__imgproc__filter.html", "Docs")],
    "cv-w1-l5": [R("Canny edge detection — OpenCV", OCV + "da/d22/tutorial_py_canny.html", "Tutorial"),
                 R("Morphological transformations — OpenCV", OCV + "d9/d61/tutorial_py_morphological_ops.html", "Tutorial")],
    "cv-w2-l1": [R("Histogram equalisation and CLAHE — OpenCV", OCV + "d5/daf/tutorial_py_histogram_equalization.html", "Tutorial")],
    "cv-w2-l2": [R("Harris corner detection — OpenCV", OCV + "dc/d0d/tutorial_py_features_harris.html", "Tutorial"),
                 R("Shi-Tomasi corner detector — OpenCV", OCV + "d4/d8c/tutorial_py_shi_tomasi.html", "Tutorial")],
    "cv-w2-l3": [R("Introduction to SIFT — OpenCV", OCV + "da/df5/tutorial_py_sift_intro.html", "Tutorial"),
                 R("ORB (Oriented FAST and Rotated BRIEF) — OpenCV", OCV + "d1/d89/tutorial_py_orb.html", "Tutorial")],
    "cv-w2-l4": [R("Feature matching — OpenCV", OCV + "dc/dc3/tutorial_py_matcher.html", "Tutorial"),
                 R("Feature matching + homography — OpenCV", OCV + "d1/de0/tutorial_py_feature_homography.html", "Tutorial")],
    "cv-w2-l5": [R("Image thresholding — OpenCV", OCV + "d7/d4d/tutorial_py_thresholding.html", "Tutorial"),
                 R("Watershed segmentation — OpenCV", OCV + "d3/db4/tutorial_py_watershed.html", "Tutorial")],
    "cv-w3-l1": [R("CS231n: Convolutional Neural Networks", "https://cs231n.github.io/convolutional-networks/", "Course notes")],
    "cv-w3-l2": [R("ImageNet Classification with Deep CNNs (AlexNet)", "https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html", "Paper"),
                 R("Very Deep Convolutional Networks (VGG)", AX + "1409.1556", "Paper")],
    "cv-w3-l3": [R("Deep Residual Learning for Image Recognition", AX + "1512.03385", "Paper"),
                 R("timm documentation", HF + "timm/index", "Docs", "hundreds of pretrained vision backbones")],
    "cv-w3-l4": [R("Transfer learning for computer vision — PyTorch", "https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html", "Tutorial"),
                 R("Models and pre-trained weights — torchvision", TV + "models.html", "Docs")],
    "cv-w3-l5": [R("Albumentations documentation", "https://albumentations.ai/docs/", "Docs"),
                 R("CutMix", AX + "1905.04899", "Paper")],
    "cv-w4-l1": [R("torchvision.ops (box_iou, nms, box_convert)", TV + "ops.html", "Docs"),
                 R("Soft-NMS", AX + "1704.04503", "Paper")],
    "cv-w4-l2": [R("Faster R-CNN", AX + "1506.01497", "Paper"),
                 R("TorchVision object detection fine-tuning tutorial", "https://docs.pytorch.org/tutorials/intermediate/torchvision_tutorial.html", "Tutorial")],
    "cv-w4-l3": [R("Ultralytics YOLO26", UL + "models/yolo26/", "Docs"),
                 R("You Only Look Once (YOLO v1)", AX + "1506.02640", "Paper")],
    "cv-w4-l4": [R("Focal Loss for Dense Object Detection (RetinaNet)", AX + "1708.02002", "Paper"),
                 R("Feature Pyramid Networks for Object Detection", AX + "1612.03144", "Paper")],
    "cv-w4-l5": [R("COCO detection evaluation", "https://cocodataset.org/#detection-eval", "Docs"),
                 R("Mean Average Precision — TorchMetrics", "https://lightning.ai/docs/torchmetrics/stable/detection/mean_average_precision.html", "Docs")],
    "cv-w5-l1": [R("Fully Convolutional Networks for Semantic Segmentation", AX + "1411.4038", "Paper"),
                 R("U-Net", AX + "1505.04597", "Paper")],
    "cv-w5-l2": [R("Mask R-CNN", AX + "1703.06870", "Paper")],
    "cv-w5-l3": [R("Panoptic Segmentation", AX + "1801.00868", "Paper"),
                 R("Mask2Former — Transformers docs", HF + "transformers/model_doc/mask2former", "Docs")],
    "cv-w5-l4": [R("MONAI — medical imaging with PyTorch", "https://github.com/Project-MONAI/MONAI", "Library"),
                 R("Metrics Reloaded: recommendations for image analysis validation", AX + "2206.01653", "Paper")],
    "cv-w5-l5": [R("SAM 2: Segment Anything in Images and Videos", AX + "2408.00714", "Paper"),
                 R("XMem: Long-Term Video Object Segmentation", AX + "2207.07115", "Paper")],
    "cv-w6-l1": [R("Auto-Encoding Variational Bayes", AX + "1312.6114", "Paper"),
                 R("Masked Autoencoders Are Scalable Vision Learners", AX + "2111.06377", "Paper")],
    "cv-w6-l2": [R("DCGAN tutorial — PyTorch", "https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html", "Tutorial"),
                 R("Improved Training of Wasserstein GANs (WGAN-GP)", AX + "1704.00028", "Paper")],
    "cv-w6-l3": [R("Image-to-Image Translation with Conditional GANs (pix2pix)", AX + "1611.07004", "Paper"),
                 R("Unpaired Image-to-Image Translation (CycleGAN)", AX + "1703.10593", "Paper")],
    "cv-w6-l4": [R("An Image is Worth 16x16 Words (ViT)", AX + "2010.11929", "Paper"),
                 R("Swin Transformer", AX + "2103.14030", "Paper"),
                 R("Quantifying Attention Flow in Transformers (attention rollout)", AX + "2005.00928", "Paper")],
    "cv-w6-l5": [R("CLIP paper", AX + "2103.00020", "Paper"),
                 R("CLIP — Transformers docs", HF + "transformers/model_doc/clip", "Docs")],
    "cv-w7-l1": [R("Depth map from stereo images — OpenCV", OCV + "dd/d53/tutorial_py_depthmap.html", "Tutorial"),
                 R("Depth Anything V2", AX + "2406.09414", "Paper")],
    "cv-w7-l2": [R("Open3D documentation", "https://www.open3d.org/docs/release/", "Docs"),
                 R("PointNet", AX + "1612.00593", "Paper")],
    "cv-w7-l3": [R("ByteTrack", AX + "2110.06864", "Paper"),
                 R("Multi-object tracking — Ultralytics", UL + "modes/track/", "Docs")],
    "cv-w7-l4": [R("Optical flow — OpenCV", OCV + "d4/dee/tutorial_optical_flow.html", "Tutorial"),
                 R("RAFT: Recurrent All-Pairs Field Transforms", AX + "2003.12039", "Paper")],
    "cv-w7-l5": [R("Pose landmark detection guide — MediaPipe", "https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker", "Docs"),
                 R("Pose estimation — Ultralytics", UL + "tasks/pose/", "Docs")],
    "cv-w8-l1": [R("Export — Ultralytics", UL + "modes/export/", "Docs"),
                 R("Quantized models — torchvision", TV + "models.html#quantized-models", "Docs")],
    "cv-w8-l2": [R("FastAPI tutorial", "https://fastapi.tiangolo.com/tutorial/", "Docs"),
                 R("Testing — FastAPI", "https://fastapi.tiangolo.com/tutorial/testing/", "Docs")],
    "cv-w8-l3": [R("DVC documentation", "https://dvc.org/doc", "Docs"),
                 R("MLflow tracking", "https://mlflow.org/docs/latest/ml/tracking/", "Docs")],
    "cv-w8-l4": [R("Dropout as a Bayesian Approximation (MC Dropout)", AX + "1506.02142", "Paper")],
    "cv-w8-l5": [R("Ultralytics guides", UL + "guides/", "Docs", "deployment, region counting and more"),
                 R("Docker for Python developers — FastAPI in containers", "https://fastapi.tiangolo.com/deployment/docker/", "Docs")],
}

# ── Quizzes ─────────────────────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("cv2.imread returns colour images in which channel order?", "BGR", ["RGB", "RGBA", "HSV"], "OpenCV's historical default. Convert with cv2.cvtColor(img, cv2.COLOR_BGR2RGB) before Matplotlib or PyTorch."),
        Q("An OpenCV colour image has shape (480, 640, 3). How wide is it?", "640 pixels", ["480 pixels", "3 pixels", "1,920 pixels"], "NumPy shapes are (height, width, channels)."),
        Q("Why do red hues need two ranges in OpenCV HSV?", "Hue wraps around: red sits near both 0 and 180", ["Red has two saturation levels", "OpenCV stores red twice", "HSV has no red channel"], "OpenCV scales hue to 0–179, so red appears at both ends."),
        Q("Which transform keeps parallel lines parallel but can change angles?", "Affine", ["Rigid", "Projective (homography)", "Similarity"], "Affine adds shear and non-uniform scale; a homography can make parallel lines meet."),
        Q("How many point pairs define a homography?", "4", ["2", "3", "8"], "A homography has 8 degrees of freedom; each point pair gives 2 equations."),
        Q("Which filter is best for salt-and-pepper noise?", "Median filter", ["Box blur", "Sharpening kernel", "Laplacian"], "The median ignores extreme outliers; averaging filters smear them."),
        Q("What does a bilateral filter add to Gaussian blurring?", "A weight on intensity difference, so edges are preserved", ["A larger kernel", "A median step", "Colour conversion"], "Neighbours with very different intensity get little weight."),
        Q("In Canny, what happens to pixels between the two thresholds?", "Kept only if connected to a strong edge", ["Always kept", "Always discarded", "Averaged with their neighbours"], "Hysteresis thresholding links weak edges to strong ones."),
        Q("Morphological opening is…", "erosion followed by dilation — removes small bright specks", ["dilation followed by erosion", "a Gaussian blur", "a threshold"], "Closing (dilate then erode) fills small holes instead."),
        Q("Why compute Sobel gradients in CV_64F instead of CV_8U?", "Gradients can be negative; 8-bit output clips them", ["CV_64F is faster", "Sobel needs colour images", "CV_8U is deprecated"], "Take the absolute value afterwards with cv2.convertScaleAbs."),
    ],
    2: [
        Q("What does histogram equalisation do?", "Spreads pixel intensities to use the full range", ["Removes noise", "Detects edges", "Converts to grayscale"], "It flattens the cumulative histogram, raising global contrast."),
        Q("Why is CLAHE usually better than global equalisation for photos?", "It equalises small tiles with a contrast limit, avoiding blown-out regions and amplified noise", ["It is faster", "It works on video only", "It needs no parameters"], "Clip limit + tiles = local contrast without over-amplification."),
        Q("In the Harris detector, a corner has…", "two large eigenvalues of the structure tensor", ["one large and one small eigenvalue", "two small eigenvalues", "a negative determinant"], "One large eigenvalue means an edge; two small mean a flat region."),
        Q("Why is SIFT scale-invariant?", "It finds keypoints as extrema across a Difference-of-Gaussian scale space", ["It resizes every image to 256×256", "It uses colour", "It ignores small objects"], "Each keypoint gets the scale at which it responds most strongly."),
        Q("Which distance should you use to match ORB descriptors?", "Hamming", ["Euclidean (L2)", "Cosine", "Manhattan on floats"], "ORB descriptors are 256-bit binary strings."),
        Q("Lowe's ratio test keeps a match when…", "the best distance is clearly smaller than the second-best (e.g. < 0.75×)", ["the distance is below 10", "both images have the same size", "the keypoints have the same angle"], "Ambiguous matches have similar first and second candidates."),
        Q("What does RANSAC do when fitting a homography?", "Repeatedly fits to random minimal sets and keeps the model most matches agree with", ["Averages all matches", "Sorts matches by distance", "Removes keypoints near edges"], "Outlier matches cannot pull the result away."),
        Q("Otsu's method chooses a threshold that…", "maximises the variance between the two classes", ["is always 127", "minimises the number of white pixels", "matches the image mean"], "It works best when the histogram has two peaks."),
        Q("Adaptive thresholding helps when…", "lighting varies across the image", ["the image is already binary", "there are only two colours", "the image is very small"], "Each pixel is compared with its own neighbourhood's mean."),
        Q("Watershed segmentation needs good…", "markers (seeds) for foreground and background", ["edge maps only", "colour histograms", "a trained CNN"], "Without good seeds it over-segments; the distance transform gives robust seeds."),
    ],
    3: [
        Q("How many parameters does Conv2d(1, 16, kernel_size=3) have?", "160", ["144", "16", "48"], "16 filters × (1×3×3 weights) + 16 biases = 160."),
        Q("Conv2d(k=3, stride=2, padding=1) on a 64×64 input gives…", "32×32", ["64×64", "31×31", "62×62"], "floor((64 + 2 − 3) / 2) + 1 = 32."),
        Q("Why did VGG stack 3×3 convolutions?", "Two 3×3 layers see a 5×5 region with fewer weights and an extra non-linearity", ["3×3 kernels are required by GPUs", "Larger kernels cannot be trained", "To avoid padding"], "18C² weights instead of 25C², plus another ReLU."),
        Q("What problem did ResNet's skip connections solve?", "Very deep plain networks had higher training error than shallower ones", ["Overfitting on small datasets", "Slow data loading", "Colour artefacts"], "The degradation problem was about optimisation, not overfitting."),
        Q("A ResNet bottleneck block uses 1×1 convolutions to…", "reduce and then restore the channel count around the 3×3 conv", ["upsample the image", "replace pooling", "add colour channels"], "Fewer channels in the 3×3 layer makes deep networks affordable."),
        Q("What does EfficientNet's compound scaling scale together?", "Depth, width and input resolution", ["Learning rate and batch size", "Dropout and weight decay", "Number of classes"], "One coefficient φ grows all three in balance."),
        Q("Feature extraction (frozen backbone) is a good choice when…", "you have little data similar to ImageNet", ["you have millions of medical images", "the backbone has no pretrained weights", "you need to change the input size"], "Train only the new head; unfreeze more as data grows."),
        Q("Why use a lower learning rate for the backbone than for the head?", "Pretrained weights need small adjustments; the new head starts from random", ["The head has fewer parameters", "Backbones cannot use AdamW", "It saves memory"], "Large steps destroy useful pretrained features."),
        Q("CutMix creates a training example by…", "pasting a patch of one image into another and mixing the labels by area", ["blending two whole images", "erasing a random patch", "rotating the image"], "The label weights match the pasted area's share."),
        Q("Which augmentation is wrong for reading road-sign text?", "Horizontal flip", ["Small rotation", "Brightness jitter", "Slight scaling"], "Mirrored text is no longer the same sign — augmentations must keep the label true."),
    ],
    4: [
        Q("YOLO's normalised box format is…", "[cx, cy, w, h], each divided by image width or height", ["[x1, y1, x2, y2] in pixels", "[x, y, angle]", "[top, left, bottom, right]"], "Centre, width and height in 0–1."),
        Q("IoU of two identical boxes is…", "1.0", ["0.5", "0.0", "2.0"], "Intersection = union."),
        Q("What does NMS remove?", "Lower-scoring boxes that overlap a higher-scoring box of the same object", ["Boxes of rare classes", "All boxes below 0.5 confidence", "The background class"], "One box per object survives."),
        Q("What replaced Selective Search in Faster R-CNN?", "A Region Proposal Network sharing the backbone's features", ["A random grid of boxes", "Edge detection", "Manual annotation"], "Proposals became nearly free and trainable end to end."),
        Q("In torchvision's Faster R-CNN, label 0 is…", "background", ["the first object class", "'person'", "unused"], "num_classes counts background too."),
        Q("Why is YOLO fast?", "It predicts all boxes in one forward pass over a grid", ["It skips the backbone", "It only detects people", "It runs on 32×32 images"], "No separate proposal stage."),
        Q("What is new in YOLO26's head?", "End-to-end predictions that can skip NMS", ["Anchor boxes", "A region proposal network", "A recurrent layer"], "YOLOv10 and YOLO26 are trained to output one box per object."),
        Q("Focal loss down-weights…", "easy, well-classified examples", ["hard examples", "small objects", "rare classes only"], "(1 − p)^γ shrinks the loss when p is close to 1."),
        Q("What does a Feature Pyramid Network provide?", "Semantically strong feature maps at several resolutions", ["A single high-resolution map", "Colour normalisation", "Faster data loading"], "Small objects on fine maps, large ones on coarse maps."),
        Q("COCO's main metric mAP@0.5:0.95 averages AP over…", "IoU thresholds 0.5, 0.55, … 0.95", ["10 confidence thresholds", "the 80 classes only", "image sizes"], "It rewards precise boxes, not just roughly placed ones."),
    ],
    5: [
        Q("Semantic segmentation labels…", "every pixel with a class, without separating instances", ["each object with a box", "only the largest object", "pixels as foreground or background only"], "Two touching cars get one 'car' region."),
        Q("What do U-Net's skip connections concatenate?", "Encoder feature maps into the matching decoder stage", ["The input image into the output", "Loss values", "Class labels"], "They restore the spatial detail lost by pooling."),
        Q("Mask R-CNN extends Faster R-CNN with…", "a small mask head per region, fed by RoI Align", ["a second backbone", "a transformer decoder", "a GAN"], "Box, class and mask heads share the same features."),
        Q("Why does RoI Align beat RoI Pooling for masks?", "It samples with bilinear interpolation instead of rounding coordinates", ["It uses more classes", "It is a larger network", "It ignores small objects"], "Rounding misaligns features by up to half a cell."),
        Q("In panoptic segmentation, 'stuff' classes such as sky get…", "a class label but no instance id", ["an instance id per pixel", "no label", "a bounding box"], "Only countable 'things' get instance ids."),
        Q("Panoptic Quality (PQ) is…", "segmentation quality × recognition quality", ["mean IoU", "pixel accuracy", "mAP at 0.5"], "SQ = mean IoU of matches; RQ = an F1-style score."),
        Q("For a 1% lesion, predicting all background gives pixel accuracy of about…", "99%", ["1%", "50%", "0%"], "That is why Dice is the standard metric."),
        Q("HD95 measures…", "the 95th-percentile boundary distance between prediction and ground truth", ["overlap between masks", "the mask area", "the number of false positives"], "It is less sensitive to a single outlier pixel than the maximum Hausdorff distance."),
        Q("Running a segmentation model frame by frame on video often causes…", "flicker: masks and counts change between frames", ["perfect temporal consistency", "lower resolution", "colour shifts"], "Memory-based models such as SAM 2 and XMem propagate masks to keep them stable."),
        Q("What does SAM 2 add to the original Segment Anything model?", "Video: it propagates a prompted mask through frames using memory", ["Text-to-image generation", "3-D reconstruction", "Optical flow"], "Prompt once, track the object's mask through the video."),
    ],
    6: [
        Q("A plain autoencoder's latent space is not good for sampling because…", "nothing forces it to be smooth and continuous", ["it is too small", "it has no decoder", "it uses convolutions"], "The VAE's KL term fixes this."),
        Q("The reparameterisation trick writes the latent sample as…", "z = μ + σ·ε, with ε ~ N(0, I)", ["z = μ · σ", "z = ε only", "z = softmax(μ)"], "Gradients can then flow through μ and σ."),
        Q("At the GAN optimum, the discriminator outputs…", "0.5 for every input", ["1 for every input", "0 for every input", "the class label"], "It can no longer tell real from fake."),
        Q("Mode collapse means…", "the generator produces only a few kinds of output", ["the discriminator stops training", "the loss becomes negative", "images get too sharp"], "WGAN-GP and other tricks reduce it."),
        Q("Pix2Pix needs…", "paired images (input and target)", ["unpaired images", "text captions", "no data at all"], "CycleGAN is the unpaired alternative."),
        Q("CycleGAN's cycle-consistency loss checks that…", "translating A→B→A gives back the original image", ["both generators have the same weights", "images keep their size", "the discriminator is fair"], "It replaces the missing pairs as a training signal."),
        Q("A PatchGAN discriminator outputs…", "a grid of real/fake scores, one per image patch", ["one score per image", "a segmentation mask", "a class label"], "Each output sees a 70×70 patch of the input."),
        Q("A ViT-B/16 on a 224×224 image processes how many tokens?", "197", ["224", "196", "16"], "196 patches + 1 [CLS] token."),
        Q("Why does Swin Transformer scale better to high resolutions than ViT?", "It computes attention inside local windows instead of across the whole image", ["It has no attention", "It uses smaller images", "It skips position embeddings"], "Cost grows linearly with image size instead of quadratically."),
        Q("CLIP's zero-shot classifier compares the image embedding with…", "text embeddings of prompts like 'a photo of a {label}'", ["a fixed list of 1,000 ImageNet weights", "the nearest training image", "a separate classifier head"], "Any label you can write becomes a class."),
    ],
    7: [
        Q("In stereo vision, depth Z equals…", "f × B / d (focal length × baseline / disparity)", ["d / (f × B)", "f × d / B", "B / d"], "Large disparity = near object."),
        Q("Why are stereo images rectified first?", "So matching points lie on the same image row", ["To remove colour", "To make them square", "To increase resolution"], "The search becomes one-dimensional."),
        Q("Monocular depth networks such as Depth Anything usually predict…", "relative depth, unless fine-tuned for metric depth", ["exact metres for any camera", "disparity in pixels", "a 3-D mesh"], "Scale is ambiguous from a single image."),
        Q("Voxel downsampling a point cloud…", "keeps one representative point per grid cell", ["removes outliers", "adds colour", "aligns two scans"], "It cuts the point count while keeping the overall shape."),
        Q("ICP needs…", "a rough initial alignment", ["labelled points", "colour images", "a GPU"], "It refines locally and can converge to the wrong pose from a bad start."),
        Q("SORT associates detections to tracks with…", "a Kalman filter for motion and the Hungarian algorithm on IoU", ["colour histograms only", "a re-ID network", "optical flow"], "DeepSORT adds appearance features; ByteTrack uses low-score boxes too."),
        Q("ByteTrack's key idea is to…", "also match low-confidence detections to existing tracks", ["discard all boxes below 0.5", "use a transformer", "track only cars"], "Occluded objects often have low scores but are still real."),
        Q("Lucas-Kanade optical flow assumes…", "brightness constancy and small motion within a window", ["a static camera", "colour images", "known depth"], "Pyramids extend it to larger motions."),
        Q("Dense optical flow (Farneback, RAFT) gives…", "a motion vector for every pixel", ["motion for a few corners only", "a depth map", "object labels"], "Lucas-Kanade is the sparse alternative."),
        Q("Top-down pose estimation…", "detects people first, then estimates keypoints in each crop", ["detects all keypoints then groups them", "uses no detector", "works only on video"], "Accurate but slower for crowds."),
    ],
    8: [
        Q("INT8 post-training static quantisation needs…", "a small calibration set to estimate activation ranges", ["retraining from scratch", "a GPU", "labelled test data"], "Dynamic quantisation skips calibration but suits Linear/LSTM layers, not CNNs."),
        Q("Which export format targets NVIDIA GPUs for maximum speed?", "TensorRT engine", ["CoreML", "TFLite", "Pickle"], "TensorRT fuses layers and picks the fastest kernels for the GPU."),
        Q("Why benchmark latency after a few warm-up runs?", "The first calls include one-off setup costs", ["Warm-up improves accuracy", "It reduces memory", "It is required by ONNX"], "Then time many runs and report the median and p95."),
        Q("In a FastAPI vision service, the model should be loaded…", "once at start-up (e.g. in lifespan)", ["inside every request", "after the response", "per pixel"], "Loading takes hundreds of milliseconds to seconds."),
        Q("What does FastAPI's TestClient let you do?", "Call your endpoints in Python without starting a server", ["Train the model", "Deploy to the cloud", "Label images"], "Ideal for unit tests and notebooks."),
        Q("Why version datasets with a tool like DVC?", "To know exactly which data produced each model", ["To compress images", "To speed up training", "To replace Git"], "Reproducibility needs data, code and config versions."),
        Q("A sudden drop in a detector's average confidence in production may signal…", "a data shift, such as new lighting or cameras", ["a better model", "fewer users", "a faster GPU"], "Monitor confidence and input statistics, not just uptime."),
        Q("MC Dropout estimates uncertainty by…", "running the model many times with dropout on and measuring the spread", ["removing dropout", "training several models", "using a larger model"], "High spread = flag the case for a human."),
        Q("Medical imaging models should be validated on…", "external data from other sites and scanners", ["the training set", "random noise", "natural photos"], "Performance often drops on unseen hospitals."),
        Q("For a real-time system, which latency number matters most?", "p95 (or p99) on the target hardware", ["the fastest single run", "average training time", "model file size"], "Users notice the slow frames."),
    ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of images as arrays, colour spaces, geometric transforms, filtering and edge detection.",
    2: "Test your knowledge of histograms, corner and feature detection, matching with RANSAC, and classical segmentation.",
    3: "Test your knowledge of convolutions, classic and modern CNN architectures, transfer learning and augmentation.",
    4: "Test your knowledge of boxes and IoU, two-stage and one-stage detectors, focal loss, FPN and detection metrics.",
    5: "Test your knowledge of semantic, instance and panoptic segmentation, medical imaging metrics and video segmentation.",
    6: "Test your knowledge of autoencoders, GANs, image-to-image translation, vision transformers and CLIP.",
    7: "Test your knowledge of stereo and monocular depth, point clouds, tracking, optical flow and pose estimation.",
    8: "Test your knowledge of optimisation and export, serving models, MLOps, safety-critical CV and the capstone.",
}
WEEK_NAMES = {1: "Image Processing Foundations", 2: "Feature Detection & Classical CV", 3: "CNNs & Transfer Learning",
              4: "Object Detection", 5: "Segmentation", 6: "Generative Models & Vision Transformers",
              7: "3D Vision, Tracking & Pose", 8: "Deployment & Capstone"}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, ex in EXERCISES.items():       # only for lessons that still have no exercise (later tuning lives in the content file)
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
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    for key, title in LESSON_TITLES.items():
        txt = re.sub(rf"(L\['{key}'\] = \{{\n(?:  colab: [^\n]*\n)?  title: )'(?:[^'\\]|\\.)*'",
                     lambda m: m.group(1) + "'" + title.replace("'", "\\'") + "'", txt, count=1)
    seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
    for wk, intro in QUIZ_INTROS.items():                # the content file had no quiz entries — add them
        key = f"{PREFIX}-w{wk}-quiz"
        if f"L['{key}']" not in txt:
            title = re.search(rf"\['{key}',\s*'((?:[^'\\]|\\.)*)'", seed).group(1)
            entry = (f"\nL['{key}'] = {{\n  title: '{title}',\n  sections: [\n    {{ type: 'text', body: '<h2>{title}</h2><p>"
                     f"{intro}</p>' }}\n  ]\n}};\n")
            nxt = txt.find(f"\nL['{PREFIX}-w{wk + 1}-l1']")
            pos = nxt if nxt > 0 else txt.rindex("\n})();")
            txt = txt[:pos] + "\n" + entry + txt[pos:]
            log.append(f"quiz entry w{wk}")
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


def update_seed() -> list[str]:
    p = ROOT / f"admin/seed-{PREFIX}-course.html"
    s, log = p.read_text(encoding="utf-8"), []
    for key, title in LESSON_TITLES.items():
        s = re.sub(rf"(\['{key}',\s*')(?:[^'\\]|\\.)*(')", lambda m: m.group(1) + title.replace("'", "\\'") + m.group(2), s, count=1)
    note =f"  // NOTE: quizzes for this course were replaced by docs/private/sql/{PREFIX}-course.sql (80 questions with explanations).\n"
    if "NOTE: quizzes" not in s:
        s2 = s.replace("<script>\nconst MODULES", "<script>\n" + note + "  // Re-seeding from this page would restore the old quizzes — run that SQL again afterwards.\nconst MODULES", 1)
        if s2 == s:
            raise SystemExit("seed page: could not find the MODULES script to annotate")
        s = s2
        log.append("seed note")
    p.write_text(s, encoding="utf-8", newline="\n")
    return log


DB_TITLES = None


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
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
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*" + STR + r",\s*hint:\s*" + STR, re.S)
    samples = SAMPLES.read_text(encoding="utf-8").strip()
    out = []
    for wk in range(1, 9):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom. The first cell creates the sample images and videos "
                              "the lessons use; models and datasets download automatically on first use.\n\n"
                              "> Tip: **File → Save a copy in Drive** first. A **T4 GPU** runtime (*Runtime → Change runtime type*) "
                              "makes the deep-learning cells much faster.")]
        installs = {3: "%pip install -q timm albumentations", 4: "%pip install -q ultralytics torchmetrics pycocotools",
                    5: "%pip install -q ultralytics", 6: "%pip install -q timm", 7: "%pip install -q ultralytics open3d mediapipe",
                    8: "%pip install -q ultralytics onnx onnxruntime onnxscript fastapi python-multipart"}
        if wk in installs:
            cells.append(("code", "# Run once per session\n" + installs[wk]))
        cells.append(("code", samples))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                if src.startswith("# Sample files for this course"):
                    continue
                fm = re.match(r"#\s*([\w-]+\.py)\b", src)
                cells.append(("code", f"%%writefile {fm.group(1)}\n{src}" if fm else src))
            for et, hint in ex_re.findall(LessonFile(FILE).body(key)):
                cells.append(("markdown", f"### ✏️ Exercise: {js_value(et)}\n{js_value(hint)}\n\n*A full solution is in the portal lesson.*"))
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
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 8 and len(EXERCISES) == 26
    if "--sql-only" not in sys.argv:
        if "--exercises-only" in sys.argv:
            lf = LessonFile(FILE)
            for key, ex in EXERCISES.items():
                if not lf.has(key, ex["title"]):
                    lf.insert_after(key, -1, ex)
            lf.save()
            t = lf.path.read_text(encoding="utf-8")
            lf.path.write_text(re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", t), encoding="utf-8", newline="\n")
            print("exercises inserted"); sys.exit()
        for line in apply_content() + update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in build_notebooks():
                print(" ", line)
    print("  SQL →", build_sql())
