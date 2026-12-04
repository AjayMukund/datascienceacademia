(function(){
'use strict';
window.DSA_LESSON_CONTENT = window.DSA_LESSON_CONTENT || {};
const L = window.DSA_LESSON_CONTENT;

/* ─── WEEK 1 — Image Processing Foundations ─────────────────────────────── */

L['cv-w1-l1'] = {
  colab: 'assets/notebooks/cv/week-1.ipynb',
  title: 'Introduction to Computer Vision & OpenCV',
  sections: [
    { type: 'text', body: `<h2>What is Computer Vision?</h2>
<p>Computer Vision (CV) is the field of enabling machines to interpret and understand visual information — images, video, and 3D data. It spans tasks from simple pixel manipulation to real-time object detection, medical diagnosis, and autonomous navigation.</p>
<p>Core task taxonomy:</p>
<ul>
  <li><strong>Classification</strong> — "What is this image of?"</li>
  <li><strong>Detection</strong> — "Where are the objects and what are they?"</li>
  <li><strong>Segmentation</strong> — "Which pixels belong to which object?"</li>
  <li><strong>Generation</strong> — "Synthesise or transform images."</li>
  <li><strong>3D understanding</strong> — Depth, pose, point clouds.</li>
</ul>
<p>The dominant library for classical CV is <strong>OpenCV</strong> (Open Source Computer Vision Library), with Python bindings via the <code>cv2</code> package. Deep learning workflows rely on <strong>PyTorch + torchvision</strong>.</p>
<p><strong>Sample files.</strong> The lessons read files such as <code>photo.jpg</code>, <code>coins.jpg</code> and <code>video.mp4</code>. Run the sample-files cell below once (it is also the first cell of every Colab notebook): it builds them from images that ship with scikit-image (public domain / CC0) and downloads one street photo.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/cv-tasks.svg`, alt:`One street photo shown four ways: a class label, boxes, a pixel mask and per-instance masks`, caption:`Classification → detection → semantic → instance segmentation: each answers a harder question.` },
    { type: 'code', lang: 'bash', src: `pip install opencv-python-headless numpy matplotlib torch torchvision` },
    { type:'code', lang:'python', src:`# Sample files for this course — run once (in Colab: once per session). Creates every file the lessons read.
# The images ship with scikit-image (public domain / CC0); the street photo comes from Ultralytics.
import urllib.request

import cv2
import numpy as np
from skimage import data


def save(name, rgb):
    cv2.imwrite(name, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))


rng = np.random.default_rng(0)
save("photo.jpg", data.astronaut())                    # 512×512 portrait (NASA, public domain)
save("cat.jpg", data.chelsea())                        # an orange tabby cat (CC0)
coffee = data.coffee()                                 # a cup of coffee (CC0)
save("clean.jpg", coffee)
save("noisy.jpg", np.clip(coffee + rng.normal(0, 25, coffee.shape), 0, 255).astype(np.uint8))
save("dark.jpg", (255 * (coffee / 255.0) ** 2.5).astype(np.uint8))
cv2.imwrite("coins.jpg", data.coins())                 # 24 coins on a grey background
cv2.imwrite("document.jpg", data.page())               # a scanned page with uneven lighting
save("rocket.jpg", data.rocket())                      # SpaceX launch (public domain)

# A chessboard with 7×7 inner corners, photographed slightly from the side
board = np.kron(np.indices((8, 8)).sum(0) % 2, np.ones((50, 50))).astype(np.uint8) * 255
board = cv2.copyMakeBorder(board, 50, 50, 50, 50, cv2.BORDER_CONSTANT, value=255)
H = cv2.getPerspectiveTransform(np.float32([[0, 0], [499, 0], [499, 499], [0, 499]]),
                                np.float32([[40, 20], [470, 60], [450, 480], [20, 440]]))
cv2.imwrite("chessboard.jpg", cv2.warpPerspective(board, H, (500, 500), borderValue=255))

# Two views of the same scene (for feature matching): the photo, and a rotated, zoomed, tilted copy
img1 = data.astronaut()
M = cv2.getRotationMatrix2D((256, 256), 20, 0.8)
img2 = cv2.warpAffine(img1, M, (512, 512), borderValue=(255, 255, 255))
save("img1.jpg", img1); save("img2.jpg", img2)

# Overlapping left and right halves of the rocket photo (for the panorama)
rocket = data.rocket()
save("left.jpg", rocket[:, :380]); save("right.jpg", rocket[:, 260:])

# A rectified stereo pair (Middlebury "motorcycle", bundled with scikit-image)
left, right, _ = data.stereo_motorcycle()
save("stereo_left.png", left); save("stereo_right.png", right)

# A street photo with people and a bus
urllib.request.urlretrieve("https://github.com/ultralytics/assets/releases/download/v0.0.0/bus.jpg", "street.jpg")

# Two short videos made by panning a 320×320 "camera" across a photo:
#   video.mp4  — across the astronaut photo (optical flow)
#   street.mp4 — across the street photo (multi-object tracking)
def pan_video(name, frame_src, n=48, step=4):
    h, w = frame_src.shape[:2]
    size = min(h, w, 320)
    out = cv2.VideoWriter(name, cv2.VideoWriter_fourcc(*"mp4v"), 12, (size, size))
    for i in range(n):
        x = min(i * step, w - size)
        out.write(frame_src[(h - size) // 2:(h - size) // 2 + size, x:x + size])
    out.release()


pan_video("video.mp4", cv2.imread("photo.jpg"), step=3)
pan_video("street.mp4", cv2.resize(cv2.imread("street.jpg"), (540, 720)), step=4)
print("Sample files ready:", ", ".join(["photo.jpg", "cat.jpg", "clean.jpg", "noisy.jpg", "dark.jpg", "coins.jpg",
                                        "document.jpg", "rocket.jpg", "chessboard.jpg", "img1.jpg", "img2.jpg",
                                        "left.jpg", "right.jpg", "stereo_left.png", "stereo_right.png",
                                        "street.jpg", "video.mp4", "street.mp4"]))`, out: `Sample files ready: photo.jpg, cat.jpg, clean.jpg, noisy.jpg, dark.jpg, coins.jpg, document.jpg, rocket.jpg, chessboard.jpg, img1.jpg, img2.jpg, left.jpg, right.jpg, stereo_left.png, stereo_right.png, street.jpg, video.mp4, street.mp4` },
    { type: 'code', lang: 'python', src: `import cv2
import numpy as np
import matplotlib.pyplot as plt

# Read an image from disk (returns a NumPy array, dtype=uint8)
img = cv2.imread('photo.jpg')          # shape: (H, W, 3) in BGR order
print(img.shape, img.dtype)            # e.g. (480, 640, 3) uint8

# OpenCV uses BGR; Matplotlib expects RGB — convert before displaying
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
plt.imshow(rgb); plt.axis('off'); plt.title('Original'); plt.show()

# Save a processed image
cv2.imwrite('output.jpg', img)`, out: `(512, 512, 3) uint8` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w1-l1-1.webp', alt:'Chart: Original', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `OpenCV imread returns <strong>BGR</strong>, not RGB. Always convert with <code>cv2.cvtColor(img, cv2.COLOR_BGR2RGB)</code> before passing to Matplotlib, PIL, or PyTorch transforms — or you'll get colour artifacts without any error.` },
    { type: 'text', body: `<h3>OpenCV vs PIL vs scikit-image</h3>
<table>
  <tr><th>Library</th><th>Strengths</th><th>Typical Use</th></tr>
  <tr><td>OpenCV (cv2)</td><td>Speed, classical algorithms, video I/O</td><td>Real-time pipelines, feature detection</td></tr>
  <tr><td>Pillow (PIL)</td><td>Simple API, broad format support</td><td>Quick transforms, web apps</td></tr>
  <tr><td>scikit-image</td><td>Scientific algorithms, clean API</td><td>Research, morphology, registration</td></tr>
</table>
<p>For deep learning data pipelines, <strong>albumentations</strong> wraps these into fast, composable augmentation transforms (covered in Week 3).</p>` },
    { type: 'exercise', title: 'Load, inspect, and split channels', hint: 'Use cv2.split() to separate B, G, R channels', solution: `import cv2, matplotlib.pyplot as plt
img = cv2.imread('photo.jpg')
b, g, r = cv2.split(img)                        # each shape (H, W)
print('channel shapes:', b.shape, g.shape, r.shape)
print(f'mean intensity  B={b.mean():.1f}  G={g.mean():.1f}  R={r.mean():.1f}')
fig, axes = plt.subplots(1, 4, figsize=(14, 4))
for ax, ch, name in zip(axes, [cv2.cvtColor(img, cv2.COLOR_BGR2RGB), b, g, r],
                        ['Original', 'Blue', 'Green', 'Red']):
    ax.imshow(ch, cmap=None if name == 'Original' else 'gray')
    ax.set_title(name); ax.axis('off')
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Showing an OpenCV image with Matplotlib as-is`, wrong:`plt.imshow(cv2.imread('photo.jpg'))`, right:`plt.imshow(cv2.cvtColor(cv2.imread('photo.jpg'), cv2.COLOR_BGR2RGB))`, why:`OpenCV stores pixels as BGR. Without the conversion, red and blue swap — and there is no error to warn you.` }] },
    { type:'resources', items:[{ title:`OpenCV-Python tutorials`, url:`https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html`, kind:`Docs` }, { title:`Computer Vision: Algorithms and Applications — Richard Szeliski`, url:`https://szeliski.org/Book/`, kind:`Book`, note:`free PDF, 2nd edition` }] }
  ]
};

L['cv-w1-l2'] = {
  colab: 'assets/notebooks/cv/week-1.ipynb',
  title: 'Image Representation — Pixels, Channels & Colour Spaces',
  sections: [
    { type: 'text', body: `<h2>Pixel Structure & Data Types</h2>
<p>A digital image is a 3-D NumPy array of shape <code>(H, W, C)</code> where H = height in pixels, W = width, and C = number of channels (3 for colour, 1 for grayscale). Standard dtype is <code>uint8</code> with values 0–255. Floating-point images (float32, range 0–1) are common inside neural networks.</p>
<h3>Key Colour Spaces</h3>
<ul>
  <li><strong>BGR/RGB</strong> — default for natural images; Red, Green, Blue intensities.</li>
  <li><strong>Grayscale</strong> — luminance only; Y ≈ 0.114B + 0.587G + 0.299R.</li>
  <li><strong>HSV</strong> — Hue (0–179), Saturation (0–255), Value (0–255). Hue encodes colour independently of brightness — ideal for colour-based segmentation.</li>
  <li><strong>LAB</strong> — L* (lightness), A* (green–red axis), B* (blue–yellow axis). Perceptually uniform; good for colour correction and skin detection.</li>
  <li><strong>YCrCb</strong> — luma (Y) + chroma (Cr, Cb); common in JPEG compression and skin detection.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/colour-spaces.svg`, alt:`The same pixel described in BGR, grayscale, HSV and LAB, with what each channel means`, caption:`Use HSV or LAB when you care about colour separately from brightness.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

img_bgr = cv2.imread('photo.jpg')

# --- Colour space conversions ---
gray   = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)   # (H, W)
hsv    = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)     # (H, W, 3)
lab    = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
ycrcb  = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)

# --- dtype conversion: uint8 ↔ float32 ---
f32 = img_bgr.astype(np.float32) / 255.0              # normalise to [0, 1]
u8  = (f32 * 255).clip(0, 255).astype(np.uint8)       # back to uint8

# --- Colour-based object mask in HSV (e.g. isolate red) ---
lower_red1 = np.array([0,   120, 70])
upper_red1 = np.array([10,  255, 255])
lower_red2 = np.array([170, 120, 70])
upper_red2 = np.array([180, 255, 255])
mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
red_mask = cv2.bitwise_or(mask1, mask2)               # binary mask of red regions
print(f'gray {gray.shape} | hsv {hsv.shape} | float range {f32.min():.2f}–{f32.max():.2f}')
print(f'red pixels: {red_mask.mean() / 255:.1%} of the image')`, out: `gray (512, 512) | hsv (512, 512, 3) | float range 0.00–1.00
red pixels: 25.1% of the image` },
    { type: 'tip', body: `In HSV, red wraps around 0°/180° — you need <em>two</em> range checks (0–10 and 170–180) to catch all reds. Use <code>cv2.inRange</code> + <code>cv2.bitwise_or</code> to merge both masks.` },
    { type: 'text', body: `<h3>Normalisation and Standardisation</h3>
<p>Neural networks expect input in a specific range. ImageNet-pretrained models use per-channel normalisation:</p>
<pre>mean = [0.485, 0.456, 0.406]   # R, G, B means (ImageNet)
std  = [0.229, 0.224, 0.225]   # R, G, B stds</pre>
<p>Always normalise in the same colour order your model was trained on. torchvision's <code>transforms.Normalize</code> applies this automatically.</p>` },
    { type: 'exercise', title: 'Isolate an orange object using HSV', hint: `Open cat.jpg (an orange tabby), convert to HSV, keep hue 5–25 with saturation and value above 120 (cv2.inRange), then apply the mask with cv2.bitwise_and and show the three images with Matplotlib.`, solution: `import cv2, numpy as np, matplotlib.pyplot as plt
img = cv2.imread('cat.jpg')
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
mask = cv2.inRange(hsv, np.array([5, 120, 120]), np.array([25, 255, 255]))   # orange: hue 5–25, fairly saturated and bright
result = cv2.bitwise_and(img, img, mask=mask)
print(f'{mask.mean() / 255:.1%} of the pixels are orange')
fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for ax, im, title in zip(axes, [cv2.cvtColor(img, cv2.COLOR_BGR2RGB), mask, cv2.cvtColor(result, cv2.COLOR_BGR2RGB)],
                         ['Original', 'Mask', 'Isolated']):
    ax.imshow(im, cmap='gray' if im.ndim == 2 else None); ax.set_title(title); ax.axis('off')
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Overflowing uint8 arithmetic`, wrong:`brighter = img + 100              # 200 + 100 wraps round to 44`, right:`brighter = cv2.add(img, 100)      # saturates at 255`, why:`NumPy uint8 addition wraps around; OpenCV's arithmetic saturates. Or convert to float first.` }] },
    { type:'resources', items:[{ title:`Changing colour spaces — OpenCV`, url:`https://docs.opencv.org/4.x/df/d9d/tutorial_py_colorspaces.html`, kind:`Tutorial` }, { title:`scikit-image data module`, url:`https://scikit-image.org/docs/stable/api/skimage.data.html`, kind:`Docs`, note:`the sample images used in this course` }] }
  ]
};

L['cv-w1-l3'] = {
  colab: 'assets/notebooks/cv/week-1.ipynb',
  title: 'Geometric Transformations — Resize, Crop, Rotate & Affine',
  sections: [
    { type: 'text', body: `<h2>Why Geometric Transformations?</h2>
<p>Geometric transformations change the spatial layout of pixels without (necessarily) altering intensities. They underpin data augmentation, image registration, panorama stitching, and document rectification.</p>
<p>Transformation hierarchy (each is a special case of the next):</p>
<ol>
  <li><strong>Rigid (Euclidean)</strong> — rotation + translation. Preserves distances.</li>
  <li><strong>Similarity</strong> — rigid + uniform scale. Preserves angles and ratios.</li>
  <li><strong>Affine</strong> — similarity + shear + non-uniform scale. Preserves parallelism.</li>
  <li><strong>Projective (Homography)</strong> — affine + perspective. Maps any quad to any quad.</li>
</ol>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/transform-hierarchy.svg`, alt:`A square transformed by a rigid, similarity, affine and projective transform, with the degrees of freedom of each`, caption:`Each transform keeps less: distances, then angles, then parallel lines.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

img = cv2.imread('photo.jpg')
h, w = img.shape[:2]

# --- Resize ---
small = cv2.resize(img, (320, 240))                       # explicit WxH
half  = cv2.resize(img, None, fx=0.5, fy=0.5,
                    interpolation=cv2.INTER_AREA)          # INTER_AREA for shrinking

# --- Crop (NumPy slicing) ---
crop = img[100:300, 150:400]                              # [y1:y2, x1:x2]

# --- Flip ---
flipped_h = cv2.flip(img, 1)   # horizontal (mirror)
flipped_v = cv2.flip(img, 0)   # vertical
flipped_b = cv2.flip(img, -1)  # both

# --- Rotation via getRotationMatrix2D ---
cx, cy = w // 2, h // 2
M = cv2.getRotationMatrix2D((cx, cy), angle=30, scale=1.0)  # 30° CCW
rotated = cv2.warpAffine(img, M, (w, h))

# --- Affine transform (3-point map) ---
src_pts = np.float32([[0,0],[w-1,0],[0,h-1]])
dst_pts = np.float32([[50,50],[w-100,80],[30,h-50]])
A = cv2.getAffineTransform(src_pts, dst_pts)
affine_img = cv2.warpAffine(img, A, (w, h))
print('original', img.shape, '| small', small.shape, '| half', half.shape, '| crop', crop.shape)`, out: `original (512, 512, 3) | small (240, 320, 3) | half (256, 256, 3) | crop (200, 250, 3)` },
    { type: 'tip', body: `For upsampling (enlarging), use <code>cv2.INTER_CUBIC</code> or <code>cv2.INTER_LANCZOS4</code> for better quality. For downsampling, use <code>cv2.INTER_AREA</code> to avoid aliasing. <code>cv2.INTER_LINEAR</code> (bilinear) is the default and a good middle-ground.` },
    { type: 'code', lang: 'python', src: `# --- Perspective (homography) transform — e.g. straightening a tilted document ---
import matplotlib.pyplot as plt
# Four corners of a quadrilateral in the source image (clockwise from top-left)
src = np.float32([[60, 40], [460, 20], [480, 470], [40, 490]])
# Where those corners should land: a 400×400 square
dst = np.float32([[0, 0], [400, 0], [400, 400], [0, 400]])
H = cv2.getPerspectiveTransform(src, dst)
warped = cv2.warpPerspective(img, H, (400, 400))
print('homography:\\n', H.round(3))
fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
axes[0].imshow(cv2.cvtColor(cv2.polylines(img.copy(), [src.astype(np.int32)], True, (0, 255, 255), 3), cv2.COLOR_BGR2RGB))
axes[0].set_title('Source quad'); axes[1].imshow(cv2.cvtColor(warped, cv2.COLOR_BGR2RGB)); axes[1].set_title('Warped to a square')
for ax in axes: ax.axis('off')
plt.tight_layout(); plt.show()`, out: `homography:
 [[ 1.0170e+00  4.5000e-02 -6.2806e+01]
 [ 4.9000e-02  9.9000e-01 -4.2563e+01]
 [ 0.0000e+00  0.0000e+00  1.0000e+00]]` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w1-l3-1.webp', alt:'Chart: Source quad / Warped to a square', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Build a rotation + pad pipeline', hint: 'warpAffine can place the result into a larger canvas to avoid clipping', solution: `import cv2, numpy as np, matplotlib.pyplot as plt
img = cv2.imread('photo.jpg')
h, w = img.shape[:2]
diagonal = int(np.ceil(np.sqrt(h**2 + w**2)))
pad_y, pad_x = (diagonal - h) // 2 + 1, (diagonal - w) // 2 + 1
padded = cv2.copyMakeBorder(img, pad_y, pad_y, pad_x, pad_x, cv2.BORDER_CONSTANT, value=0)
ph, pw = padded.shape[:2]
M = cv2.getRotationMatrix2D((pw / 2, ph / 2), 45, 1.0)
rotated = cv2.warpAffine(padded, M, (pw, ph))
clipped = cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), 45, 1.0), (w, h))
print(f'original {img.shape[:2]} → padded canvas {padded.shape[:2]} (diagonal = {diagonal}px)')
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].imshow(cv2.cvtColor(clipped, cv2.COLOR_BGR2RGB)); axes[0].set_title('Rotated in place: corners cut off')
axes[1].imshow(cv2.cvtColor(rotated, cv2.COLOR_BGR2RGB)); axes[1].set_title('Padded first: nothing lost')
for ax in axes: ax.axis('off')
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Width and height the wrong way round`, wrong:`cv2.resize(img, (h, w))`, right:`h, w = img.shape[:2]
cv2.resize(img, (w, h))   # dsize is (width, height)`, why:`NumPy shapes are (rows, columns) = (height, width); most OpenCV size arguments are (width, height).` }] },
    { type:'resources', items:[{ title:`Geometric transformations of images — OpenCV`, url:`https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w1-l4'] = {
  colab: 'assets/notebooks/cv/week-1.ipynb',
  title: 'Image Filtering — Convolution, Blurring & Sharpening',
  sections: [
    { type: 'text', body: `<h2>Convolution Fundamentals</h2>
<p>A 2-D convolution slides a small <em>kernel</em> (filter) across the image, computing a weighted sum at each position. The output pixel at (x, y) depends only on the neighbourhood defined by the kernel size.</p>
<ul>
  <li><strong>Box blur</strong> — all kernel weights equal 1/N²; fast but poor quality.</li>
  <li><strong>Gaussian blur</strong> — weights follow a 2-D Gaussian; reduces noise smoothly.</li>
  <li><strong>Median filter</strong> — replaces each pixel with the median of its neighbourhood; excellent for salt-and-pepper noise, non-linear.</li>
  <li><strong>Bilateral filter</strong> — Gaussian in space AND intensity; blurs noise while preserving edges.</li>
</ul>` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

img = cv2.imread('noisy.jpg')

# Box blur
box = cv2.blur(img, (5, 5))

# Gaussian blur (kernel size must be odd)
gauss = cv2.GaussianBlur(img, (7, 7), sigmaX=1.5)

# Median filter (ksize must be odd; good for salt-and-pepper noise)
median = cv2.medianBlur(img, 5)

# Bilateral filter — preserves edges (slower)
bilateral = cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)

import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 5, figsize=(16, 3.6))
for ax, im, t in zip(axes, [img, box, gauss, median, bilateral], ['Noisy', 'Box 5×5', 'Gaussian 7×7', 'Median 5', 'Bilateral']):
    ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); ax.set_title(t); ax.axis('off')
plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w1-l4-0.webp', alt:'Chart: Noisy / Box 5×5 / Gaussian 7×7 / Median 5 / Bilateral', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# --- Custom kernels with filter2D ---
# Sharpening kernel
sharpen = np.array([[ 0, -1,  0],
                    [-1,  5, -1],
                    [ 0, -1,  0]], dtype=np.float32)
sharpened = cv2.filter2D(img, -1, sharpen)

# Emboss effect
emboss = np.array([[-2, -1,  0],
                   [-1,  1,  1],
                   [ 0,  1,  2]], dtype=np.float32)
embossed = cv2.filter2D(img, -1, emboss)

# Unsharp masking (high-frequency boost)
blurred = cv2.GaussianBlur(img, (0, 0), 3)
unsharp = cv2.addWeighted(img, 1.5, blurred, -0.5, 0)` },
    { type: 'tip', body: `Always blur <em>before</em> edge detection or gradient computation. A 5×5 Gaussian with σ=1 removes most camera noise without destroying edges. Skipping this step causes spurious gradient responses at every pixel-level intensity fluctuation.` },
    { type: 'text', body: `<h3>Separable Filters</h3>
<p>A 2-D Gaussian kernel G(x,y) = G(x)·G(y) is <em>separable</em> — it can be applied as two 1-D convolutions (horizontal then vertical). OpenCV exploits this internally for <code>GaussianBlur</code>, making it much faster than the general <code>filter2D</code> path for large kernels.</p>` },
    { type: 'exercise', title: 'Remove noise and compare SNR', hint: 'Add noise with np.random.normal, apply different filters, measure PSNR with cv2.PSNR', solution: `import cv2, numpy as np
np.random.seed(0)
img = cv2.imread('clean.jpg')
noise = np.random.normal(0, 25, img.shape).astype(np.float32)
print(f'Noisy:     PSNR = {cv2.PSNR(img, np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)):.2f} dB')
noisy = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
gauss  = cv2.GaussianBlur(noisy, (5,5), 1.5)
median = cv2.medianBlur(noisy, 5)
bilat  = cv2.bilateralFilter(noisy, 9, 75, 75)
for name, filtered in [('Gaussian', gauss), ('Median', median), ('Bilateral', bilat)]:
    psnr = cv2.PSNR(img, filtered)
    print(f'{name}: PSNR = {psnr:.2f} dB')` },
    { type:'mistakes', lang:`python`, items:[{ title:`An even kernel size`, wrong:`cv2.GaussianBlur(img, (4, 4), 0)`, right:`cv2.GaussianBlur(img, (5, 5), 0)`, why:`Gaussian and median filters need an odd size so the kernel has a centre pixel; OpenCV raises an error otherwise.` }] },
    { type:'resources', items:[{ title:`Smoothing images — OpenCV`, url:`https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html`, kind:`Tutorial` }, { title:`Image filtering — OpenCV reference`, url:`https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html`, kind:`Docs` }] }
  ]
};

L['cv-w1-l5'] = {
  colab: 'assets/notebooks/cv/week-1.ipynb',
  title: 'Edge Detection — Sobel, Canny & Morphological Operations',
  sections: [
    { type: 'text', body: `<h2>Image Gradients & Edge Detection</h2>
<p>Edges are locations of rapid intensity change — they correspond to object boundaries, texture boundaries, and depth discontinuities. Edge detection computes the image gradient and thresholds it.</p>
<ul>
  <li><strong>Sobel operator</strong> — approximates the first-order derivative using 3×3 kernels; gives Gx, Gy, and magnitude = √(Gx²+Gy²).</li>
  <li><strong>Laplacian</strong> — second-order derivative; zero-crossings mark edges; noise-sensitive.</li>
  <li><strong>Canny</strong> — the gold standard: Gaussian blur → Sobel gradients → non-maximum suppression → hysteresis double-thresholding. Produces clean, thin edges.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/canny-pipeline.svg`, alt:`Canny's four steps: Gaussian blur, Sobel gradients, non-maximum suppression and hysteresis thresholding`, caption:`Two thresholds: strong edges are kept, weak ones only if they connect to a strong edge.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

img  = cv2.imread('photo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# --- Sobel gradients ---
Gx  = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)   # horizontal gradient
Gy  = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)   # vertical gradient
mag = np.sqrt(Gx**2 + Gy**2)
mag = np.clip(mag, 0, 255).astype(np.uint8)

# --- Laplacian ---
lap = cv2.Laplacian(gray, cv2.CV_64F, ksize=3)
lap_abs = np.uint8(np.absolute(lap))

# --- Canny (recommended) ---
blurred = cv2.GaussianBlur(gray, (5, 5), 1.4)
edges = cv2.Canny(blurred, threshold1=50, threshold2=150)
print(f'Canny marked {(edges > 0).mean():.1%} of the pixels as edges')

import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 4, figsize=(15, 4))
for ax, im, t in zip(axes, [gray, mag, lap_abs, edges], ['Grayscale', 'Sobel magnitude', '|Laplacian|', 'Canny']):
    ax.imshow(im, cmap='gray'); ax.set_title(t); ax.axis('off')
plt.tight_layout(); plt.show()`, out: `Canny marked 6.2% of the pixels as edges` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w1-l5-0.webp', alt:'Chart: Grayscale / Sobel magnitude / |Laplacian| / Canny', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `Canny's two thresholds control hysteresis: pixels above <code>threshold2</code> are definite edges; pixels between the thresholds are kept only if they connect to a definite edge; below <code>threshold1</code> they're discarded. A ratio of ~1:3 (low:high) works well for most natural images.` },
    { type: 'code', lang: 'python', src: `# --- Morphological operations ---
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

# Dilation — expands bright regions (fills holes, connects components)
dilated = cv2.dilate(edges, kernel, iterations=1)

# Erosion — shrinks bright regions (removes small noise blobs)
eroded = cv2.erode(edges, kernel, iterations=1)

# Opening = erode → dilate  (removes small objects)
opened = cv2.morphologyEx(edges, cv2.MORPH_OPEN,  kernel)

# Closing = dilate → erode  (fills small holes)
closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

# Morphological gradient = dilate - erode  (outline)
gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)` },
    { type: 'text', body: `<h3>Contour Detection</h3>
<p>After Canny or thresholding, use <code>cv2.findContours</code> to extract connected boundary curves. Each contour is a NumPy array of (x, y) points. <code>cv2.drawContours</code> renders them on the image.</p>` },
    { type: 'exercise', title: 'Count objects in a binary image', hint: `On coins.jpg: blur → Otsu threshold → morphological opening → findContours → keep contours with area > 500. The coins are brighter than the background, so use THRESH_BINARY (not _INV).`, solution: `import cv2, matplotlib.pyplot as plt
img  = cv2.imread('coins.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 1)
t, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)   # coins are bright
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
objects = [c for c in contours if cv2.contourArea(c) > 500]
print(f'Otsu threshold: {t:.0f} | contours: {len(contours)} | objects with area > 500: {len(objects)}')
cv2.drawContours(img, objects, -1, (0, 255, 0), 2)
plt.figure(figsize=(7, 4)); plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); plt.axis('off')
plt.title(f'{len(objects)} objects found'); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Sobel into an 8-bit image`, wrong:`gx = cv2.Sobel(gray, cv2.CV_8U, 1, 0)`, right:`gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0)
gx = cv2.convertScaleAbs(gx)`, why:`Gradients are negative on half of every edge; an 8-bit output clips them to 0 and you lose those edges.` }] },
    { type:'resources', items:[{ title:`Canny edge detection — OpenCV`, url:`https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html`, kind:`Tutorial` }, { title:`Morphological transformations — OpenCV`, url:`https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html`, kind:`Tutorial` }] }
  ]
};

/* ─── WEEK 2 — Feature Detection & Classical CV ─────────────────────────── */


L['cv-w1-quiz'] = {
  title: 'Week 1 Quiz — Image Processing Foundations',
  sections: [
    { type: 'text', body: '<h2>Week 1 Quiz — Image Processing Foundations</h2><p>Test your knowledge of images as arrays, colour spaces, geometric transforms, filtering and edge detection.</p>' }
  ]
};

L['cv-w2-l1'] = {
  colab: 'assets/notebooks/cv/week-2.ipynb',
  title: 'Histograms & Histogram Equalisation',
  sections: [
    { type: 'text', body: `<h2>Image Histograms</h2>
<p>A histogram counts the frequency of each pixel intensity (0–255) in an image. It is a fundamental tool for understanding image contrast, brightness, and exposure. A narrow histogram indicates low contrast; a wide, flat histogram indicates high contrast.</p>
<p>Applications include:</p>
<ul>
  <li>Exposure analysis and correction.</li>
  <li>Colour-based segmentation (per-channel histograms).</li>
  <li>Image similarity via histogram comparison (Bhattacharyya, correlation).</li>
  <li>Histogram backprojection for object localisation.</li>
</ul>` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np, matplotlib.pyplot as plt

img  = cv2.imread('photo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# --- Compute histogram ---
hist = cv2.calcHist([gray], channels=[0], mask=None,
                    histSize=[256], ranges=[0, 256])
# hist shape: (256, 1)

# --- Plot grayscale histogram ---
plt.figure(figsize=(8, 3))
plt.plot(hist.flatten(), color='gray')
plt.xlabel('Pixel intensity'); plt.ylabel('Count')
plt.title('Grayscale histogram'); plt.show()

# --- Per-channel BGR histogram ---
for i, colour in enumerate(['b', 'g', 'r']):
    h = cv2.calcHist([img], [i], None, [256], [0, 256])
    plt.plot(h.flatten(), color=colour)
plt.title('BGR histograms'); plt.show()` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w2-l1-0.webp', alt:'Chart: BGR histograms', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# --- Histogram Equalisation (global) ---
eq = cv2.equalizeHist(gray)

# --- CLAHE (Contrast Limited Adaptive HE) — better for natural images ---
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
cl_img = clahe.apply(gray)

# Apply CLAHE to colour image via LAB space
lab   = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
l, a, b = cv2.split(lab)
l_clahe = clahe.apply(l)
lab_eq = cv2.merge([l_clahe, a, b])
result  = cv2.cvtColor(lab_eq, cv2.COLOR_LAB2BGR)` },
    { type: 'tip', body: `Apply CLAHE in <strong>LAB colour space</strong> (on the L channel only) rather than directly on BGR. This boosts local contrast while leaving hue and saturation unchanged, preventing colour distortion.` },
    { type: 'exercise', title: 'Compare equalisation methods on a dark image', hint: 'Load a dark image, apply global histogram equalisation and CLAHE, display side-by-side histograms', solution: `import cv2, numpy as np, matplotlib.pyplot as plt
img  = cv2.imread('dark.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
eq   = cv2.equalizeHist(gray)
clahe_obj = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
cl   = clahe_obj.apply(gray)
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
for col, (name, arr) in enumerate(zip(['Original','Global HE','CLAHE'],
                                       [gray, eq, cl])):
    axes[0, col].imshow(arr, cmap='gray'); axes[0, col].set_title(name)
    axes[1, col].hist(arr.ravel(), 256, [0, 256], color='gray')
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Equalising each BGR channel separately`, wrong:`eq = cv2.merge([cv2.equalizeHist(c) for c in cv2.split(img)])`, right:`l, a, b = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2LAB))
eq = cv2.cvtColor(cv2.merge([clahe.apply(l), a, b]), cv2.COLOR_LAB2BGR)`, why:`Stretching B, G and R independently shifts the colours. Equalise lightness only.` }] },
    { type:'resources', items:[{ title:`Histogram equalisation and CLAHE — OpenCV`, url:`https://docs.opencv.org/4.x/d5/daf/tutorial_py_histogram_equalization.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w2-l2'] = {
  colab: 'assets/notebooks/cv/week-2.ipynb',
  title: 'Corner & Keypoint Detection — Harris & Shi-Tomasi',
  sections: [
    { type: 'text', body: `<h2>Why Detect Corners?</h2>
<p>Corners are image points that can be localised precisely in both x and y directions. They are stable across viewpoint changes and form the basis for feature matching, tracking, and 3D reconstruction.</p>
<h3>Harris Corner Detector</h3>
<p>Harris uses the second-moment matrix (structure tensor) <strong>M</strong> computed from local image gradients. Eigenvalues λ₁ and λ₂ of M characterise the local neighbourhood:</p>
<ul>
  <li>Both small → flat region (no edges or corners).</li>
  <li>One large, one small → edge.</li>
  <li>Both large → corner — strong gradient variation in all directions.</li>
</ul>
<p>The Harris response score R = det(M) − k·trace(M)² avoids explicit eigenvalue decomposition. k ≈ 0.04–0.06.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/harris-regions.svg`, alt:`Flat, edge and corner patches with the eigenvalues of their structure tensor`, caption:`A corner changes in every direction you shift the window.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

img  = cv2.imread('chessboard.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)

# --- Harris corner detection ---
harris = cv2.cornerHarris(gray, blockSize=2, ksize=3, k=0.04)
harris = cv2.dilate(harris, None)     # dilate for visibility

# Threshold and mark corners on the original image
thresh = 0.01 * harris.max()
img_copy = img.copy()
img_copy[harris > thresh] = [0, 0, 255]   # mark in red

# --- Shi-Tomasi (better than Harris for tracking) ---
corners = cv2.goodFeaturesToTrack(
    gray.astype(np.uint8), maxCorners=100,
    qualityLevel=0.01, minDistance=10)
if corners is not None:
    for c in np.intp(corners):          # np.int0 was removed in NumPy 2
        x, y = c.ravel()
        cv2.circle(img, (int(x), int(y)), 4, (0, 255, 0), -1)
print(f'Harris pixels above threshold: {(harris > thresh).sum()} | Shi-Tomasi corners: {len(corners)}')`, out: `Harris pixels above threshold: 2106 | Shi-Tomasi corners: 79` },
    { type: 'tip', body: `<code>cv2.goodFeaturesToTrack</code> (Shi-Tomasi) is preferred over Harris for tracking applications like Lucas-Kanade optical flow. It selects up to <em>N</em> of the best corners with a minimum distance constraint, avoiding clusters of detections on the same feature.` },
    { type: 'text', body: `<h3>Sub-pixel Corner Refinement</h3>
<p>For accurate measurements (camera calibration, stereo matching), sub-pixel accuracy matters. <code>cv2.cornerSubPix</code> refines corner positions to sub-pixel precision using a local gradient-based iterative method.</p>` },
    { type: 'code', lang: 'python', src: `# Sub-pixel refinement
corners = cv2.goodFeaturesToTrack(gray.astype(np.uint8), 50, 0.01, 10)
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
refined  = cv2.cornerSubPix(gray.astype(np.uint8), corners, (11,11), (-1,-1), criteria)
print(f'Coarse: {corners[0].ravel()}, Refined: {refined[0].ravel()}')`, out: `Coarse: [117.64417 195.87729], Refined: [117.64417 195.87729]` },
    { type: 'exercise', title: 'Detect and count corners on a chessboard', hint: 'Use cv2.findChessboardCorners for a direct solution, then compare with Shi-Tomasi count', solution: `import cv2, matplotlib.pyplot as plt
img  = cv2.imread('chessboard.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
found, corners = cv2.findChessboardCorners(gray, (7, 7), None)   # inner corners of an 8×8 board
print(f'Found pattern: {found} | inner corners: {len(corners) if found else 0}')
st = cv2.goodFeaturesToTrack(gray, maxCorners=200, qualityLevel=0.01, minDistance=10)
print(f'Shi-Tomasi corners: {len(st)}  (it also finds the outer board corners)')
cv2.drawChessboardCorners(img, (7, 7), corners, found)
plt.figure(figsize=(5, 5)); plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Harris on a uint8 image`, wrong:`cv2.cornerHarris(gray, 2, 3, 0.04)          # gray is uint8`, right:`cv2.cornerHarris(np.float32(gray), 2, 3, 0.04)`, why:`cornerHarris needs a float32 input; uint8 raises an error in current OpenCV.` }] },
    { type:'resources', items:[{ title:`Harris corner detection — OpenCV`, url:`https://docs.opencv.org/4.x/dc/d0d/tutorial_py_features_harris.html`, kind:`Tutorial` }, { title:`Shi-Tomasi corner detector — OpenCV`, url:`https://docs.opencv.org/4.x/d4/d8c/tutorial_py_shi_tomasi.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w2-l3'] = {
  colab: 'assets/notebooks/cv/week-2.ipynb',
  title: 'SIFT, ORB & Feature Descriptors',
  sections: [
    { type: 'text', body: `<h2>Feature Descriptors</h2>
<p>A <em>keypoint</em> is a detected location in the image (with scale and orientation). A <em>descriptor</em> is a compact vector (typically 64 or 128 floats, or 256 bits) that encodes the local appearance around a keypoint, enabling matching across images.</p>
<h3>SIFT — Scale-Invariant Feature Transform</h3>
<p>SIFT (Lowe 2004) achieves scale invariance by detecting keypoints as extrema in a Difference-of-Gaussian (DoG) scale-space pyramid. Each keypoint gets an orientation from local gradient histograms. The 128-D descriptor encodes gradient histograms in a 4×4 grid of cells around the keypoint. SIFT is highly robust but slow. The patent expired in 2020, making it freely usable.</p>
<h3>ORB — Oriented FAST and Rotated BRIEF</h3>
<p>ORB combines the FAST keypoint detector with a rotation-invariant version of the BRIEF binary descriptor. It is ~100× faster than SIFT and open-source, making it the default choice for real-time applications.</p>` },
    { type:'figure', src:`assets/lessons/cv/charts/sift-orb-keypoints.webp`, alt:`SIFT and ORB keypoints on the astronaut photo: SIFT spreads over the image at many scales, ORB clusters on high-contrast areas`, caption:`Same photo, 300 keypoints each: circle size = scale, line = orientation.` },
    { type: 'code', lang: 'python', src: `import cv2

img  = cv2.imread('photo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# --- SIFT ---
sift = cv2.SIFT_create(nfeatures=500)
kp_sift, desc_sift = sift.detectAndCompute(gray, None)
print(f'SIFT: {len(kp_sift)} keypoints, descriptor shape: {desc_sift.shape}')
# descriptor shape: (N, 128) float32

# --- ORB ---
orb = cv2.ORB_create(nfeatures=500)
kp_orb, desc_orb = orb.detectAndCompute(gray, None)
print(f'ORB:  {len(kp_orb)} keypoints, descriptor shape: {desc_orb.shape}')
# descriptor shape: (N, 32) uint8 — 256-bit binary descriptor

# --- Visualise keypoints ---
img_kp = cv2.drawKeypoints(img, kp_sift, None,
                            flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)`, out: `SIFT: 500 keypoints, descriptor shape: (500, 128)
ORB:  500 keypoints, descriptor shape: (500, 32)` },
    { type: 'tip', body: `ORB descriptors are <strong>binary</strong> (uint8, Hamming distance). SIFT descriptors are <strong>float</strong> (L2 distance). Never mix distance metrics — use <code>cv2.NORM_HAMMING</code> for ORB and <code>cv2.NORM_L2</code> for SIFT in your BFMatcher.` },
    { type: 'text', body: `<h3>Other Descriptors at a Glance</h3>
<table>
  <tr><th>Descriptor</th><th>Type</th><th>Dims</th><th>Speed</th><th>Best For</th></tr>
  <tr><td>SIFT</td><td>Float</td><td>128</td><td>Slow</td><td>Accuracy-critical matching</td></tr>
  <tr><td>ORB</td><td>Binary</td><td>32 bytes</td><td>Very fast</td><td>Real-time, embedded</td></tr>
  <tr><td>AKAZE</td><td>Binary</td><td>61 bytes</td><td>Fast</td><td>Good scale+rotation invariance</td></tr>
  <tr><td>BRIEF</td><td>Binary</td><td>32 bytes</td><td>Fastest</td><td>No rotation invariance</td></tr>
</table>` },
    { type: 'exercise', title: 'Compare keypoint counts: SIFT vs ORB vs AKAZE', hint: 'Create each detector, run detectAndCompute, print counts and time each with time.perf_counter. (The main OpenCV 5 package no longer includes AKAZE — skip it if cv2.AKAZE_create is missing.)', solution: `import cv2, time
img  = cv2.imread('photo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
detectors = [('SIFT', cv2.SIFT_create(500)), ('ORB', cv2.ORB_create(500))]
if hasattr(cv2, 'AKAZE_create'):           # OpenCV 4.x has it; the OpenCV 5 main package does not
    detectors.append(('AKAZE', cv2.AKAZE_create()))
for name, det in detectors:
    t0 = time.perf_counter()
    kp, des = det.detectAndCompute(gray, None)
    dt = (time.perf_counter() - t0) * 1000
    print(f'{name:6s}: {len(kp):4d} keypoints, descriptors {des.shape} {des.dtype}, {dt:.1f} ms')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Matching ORB descriptors with L2 distance`, wrong:`cv2.BFMatcher(cv2.NORM_L2).match(des_orb1, des_orb2)`, right:`cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(des_orb1, des_orb2)`, why:`ORB descriptors are bit strings; the right distance counts differing bits (Hamming).` }] },
    { type:'resources', items:[{ title:`Introduction to SIFT — OpenCV`, url:`https://docs.opencv.org/4.x/da/df5/tutorial_py_sift_intro.html`, kind:`Tutorial` }, { title:`ORB (Oriented FAST and Rotated BRIEF) — OpenCV`, url:`https://docs.opencv.org/4.x/d1/d89/tutorial_py_orb.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w2-l4'] = {
  colab: 'assets/notebooks/cv/week-2.ipynb',
  title: 'Feature Matching & Homography',
  sections: [
    { type: 'text', body: `<h2>Matching Descriptors Between Images</h2>
<p>Given descriptors from two images, matching finds the closest descriptor in image B for each descriptor in image A. Two matchers:</p>
<ul>
  <li><strong>BFMatcher (Brute Force)</strong> — compares every pair; exact; slow for large sets. Good for ≤1000 keypoints.</li>
  <li><strong>FLANN (Fast Library for Approximate Nearest Neighbours)</strong> — approximate; much faster for large sets; recommended for SIFT.</li>
</ul>
<p><strong>Lowe's ratio test</strong> filters bad matches: keep a match only if the best match distance is less than 75% of the second-best distance. This eliminates ambiguous matches.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/matching-pipeline.svg`, alt:`Keypoints in two images, matched with a ratio test and filtered by RANSAC to a homography`, caption:`Detect → describe → match → ratio test → RANSAC: the backbone of panoramas and visual SLAM.` },
    { type: 'code', lang: 'python', src: `import cv2

img1 = cv2.imread('img1.jpg', cv2.IMREAD_GRAYSCALE)
img2 = cv2.imread('img2.jpg', cv2.IMREAD_GRAYSCALE)

sift = cv2.SIFT_create()
kp1, d1 = sift.detectAndCompute(img1, None)
kp2, d2 = sift.detectAndCompute(img2, None)

# --- BFMatcher with Lowe's ratio test ---
bf = cv2.BFMatcher(cv2.NORM_L2, crossCheck=False)
raw_matches = bf.knnMatch(d1, d2, k=2)            # top-2 for ratio test

good = []
for m, n in raw_matches:
    if m.distance < 0.75 * n.distance:            # Lowe ratio test
        good.append(m)

print(f'{len(raw_matches)} raw → {len(good)} good matches')

# Draw matches
matched_img = cv2.drawMatchesKnn(
    img1, kp1, img2, kp2,
    [[m] for m in good], None,
    flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)`, out: `1122 raw → 582 good matches` },
    { type: 'code', lang: 'python', src: `import numpy as np

# --- Homography via RANSAC ---
# Need ≥4 good matches to estimate the 3×3 homography matrix
if len(good) >= 4:
    src_pts = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1,1,2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1,1,2)

    H, mask = cv2.findHomography(src_pts, dst_pts,
                                  method=cv2.RANSAC,
                                  ransacReprojThreshold=5.0)
    inliers = mask.ravel().sum()
    print(f'Homography found: {inliers}/{len(good)} inliers')

    # Warp img1 onto img2's plane
    h, w = img2.shape
    warped = cv2.warpPerspective(img1, H, (w, h))
    print('H (img1 → img2):\n', H.round(3))`, out: `Homography found: 576/582 inliers
H (img1 → img2):n [[  0.752   0.274  -6.517]
 [ -0.274   0.752 133.69 ]
 [ -0.      0.      1.   ]]` },
    { type: 'tip', body: `RANSAC randomly samples minimal sets (4 point correspondences for homography) and counts <em>consensus</em> (inliers). The key parameter is <code>ransacReprojThreshold</code> — the pixel reprojection error threshold. Use 3–5 px for calibrated cameras, 5–10 px for approximate scene stitching.` },
    { type: 'exercise', title: 'Build a simple panorama from two images', hint: `Match SIFT features between right.jpg and left.jpg, estimate the homography that maps the right image into the left image's frame, warp it onto a canvas twice as wide, then paste the left image on top.`, solution: `import cv2, numpy as np, matplotlib.pyplot as plt
left, right = cv2.imread('left.jpg'), cv2.imread('right.jpg')
sift = cv2.SIFT_create()
kl, dl = sift.detectAndCompute(cv2.cvtColor(left, cv2.COLOR_BGR2GRAY), None)
kr, dr = sift.detectAndCompute(cv2.cvtColor(right, cv2.COLOR_BGR2GRAY), None)
good = [m for m, n in cv2.BFMatcher(cv2.NORM_L2).knnMatch(dr, dl, k=2) if m.distance < 0.75 * n.distance]
src = np.float32([kr[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)   # points in the right image
dst = np.float32([kl[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)   # the same points in the left image
H, inliers = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
print(f'{len(good)} good matches, {int(inliers.sum())} RANSAC inliers; x-shift ≈ {H[0, 2]:.0f}px')
h, w = left.shape[:2]
pano = cv2.warpPerspective(right, H, (w + right.shape[1], h))
pano[:, :w] = left
plt.figure(figsize=(12, 4)); plt.imshow(cv2.cvtColor(pano, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.title('Panorama'); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Trusting raw matches for a homography`, wrong:`H, _ = cv2.findHomography(src_pts, dst_pts)          # least squares on everything`, right:`H, inliers = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)`, why:`A few wrong matches ruin a least-squares fit. RANSAC finds the model most matches agree with.` }] },
    { type:'resources', items:[{ title:`Feature matching — OpenCV`, url:`https://docs.opencv.org/4.x/dc/dc3/tutorial_py_matcher.html`, kind:`Tutorial` }, { title:`Feature matching + homography — OpenCV`, url:`https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w2-l5'] = {
  colab: 'assets/notebooks/cv/week-2.ipynb',
  title: 'Image Segmentation — Thresholding, K-Means & Watershed',
  sections: [
    { type: 'text', body: `<h2>Image Segmentation Overview</h2>
<p>Segmentation partitions an image into meaningful regions. Classical methods include thresholding (intensity-based), clustering (colour-based), and watershed (topology-based).</p>
<h3>Thresholding</h3>
<ul>
  <li><strong>Global (binary)</strong> — single threshold T; pixels above T → foreground.</li>
  <li><strong>Otsu's method</strong> — automatically finds T by maximising inter-class variance; optimal for bimodal histograms.</li>
  <li><strong>Adaptive</strong> — computes T locally per neighbourhood; handles uneven lighting.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/charts/threshold-methods.webp`, alt:`A scanned page thresholded at a fixed 127, with Otsu (157) and adaptively: only the adaptive version keeps the dark left side readable`, caption:`Uneven lighting defeats any single threshold; adaptive thresholding compares each pixel with its neighbourhood.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

gray = cv2.cvtColor(cv2.imread('document.jpg'), cv2.COLOR_BGR2GRAY)

# Global threshold
_, bin_thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Otsu's automatic threshold
_, otsu = cv2.threshold(gray, 0, 255,
                         cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# Adaptive threshold — handles shadows and uneven lighting
adaptive = cv2.adaptiveThreshold(
    gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY, blockSize=11, C=2)
print(f'Otsu chose T = {_:.0f}')`, out: `Otsu chose T = 157` },
    { type: 'code', lang: 'python', src: `# --- K-Means colour segmentation ---
img = cv2.imread('photo.jpg')
pixels = img.reshape(-1, 3).astype(np.float32)    # (H*W, 3)

K = 4
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
_, labels, centres = cv2.kmeans(pixels, K, None, criteria,
                                 attempts=10, flags=cv2.KMEANS_PP_CENTERS)

# Reconstruct segmented image
centres = np.uint8(centres)
segmented = centres[labels.flatten()].reshape(img.shape)
print('cluster colours (BGR):', centres.tolist())`, out: `cluster colours (BGR): [[6, 5, 11], [186, 190, 201], [79, 108, 196], [44, 50, 106]]` },
    { type: 'code', lang: 'python', src: `# --- Watershed segmentation ---
img   = cv2.imread('coins.jpg')
gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

# Noise removal
kernel  = np.ones((3,3), np.uint8)
opening = cv2.morphologyEx(th, cv2.MORPH_OPEN, kernel, iterations=2)

# Sure background
bg = cv2.dilate(opening, kernel, iterations=3)

# Sure foreground via distance transform
dist  = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
_, fg = cv2.threshold(dist, 0.7 * dist.max(), 255, 0)
fg    = np.uint8(fg)

# Unknown region
unknown = cv2.subtract(bg, fg)

# Markers
_, markers = cv2.connectedComponents(fg)
markers += 1
markers[unknown == 255] = 0

markers = cv2.watershed(img, markers)
img[markers == -1] = [0, 0, 255]    # boundaries in red
print(f'Watershed regions (excluding background): {len(np.unique(markers)) - 2}')`, out: `Watershed regions (excluding background): 6` },
    { type: 'tip', body: `Watershed is powerful but requires good <em>seed markers</em>. The distance-transform approach (threshold the DT peak to get foreground seeds, dilate for background seeds) gives robust markers for coin/cell counting. Avoid over-segmentation by tuning the foreground threshold (typically 0.5–0.7 × dist.max()).` },
    { type:'exercise', title:`Binarise a scanned page`, hint:`Load document.jpg in greyscale and threshold it three ways: a fixed T=127, Otsu, and adaptive Gaussian (blockSize 31, C 10). Print the share of black pixels for each and show them side by side — which one survives the uneven lighting?`, solution:`import cv2, matplotlib.pyplot as plt
gray = cv2.imread('document.jpg', cv2.IMREAD_GRAYSCALE)
_, fixed = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
t, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10)
for name, b in [('fixed 127', fixed), (f'Otsu ({t:.0f})', otsu), ('adaptive', adaptive)]:
    print(f'{name:12s} black pixels: {(b == 0).mean():.1%}')
fig, axes = plt.subplots(1, 4, figsize=(14, 4))
for ax, im, title in zip(axes, [gray, fixed, otsu, adaptive], ['Original', 'Fixed', 'Otsu', 'Adaptive']):
    ax.imshow(im, cmap='gray'); ax.set_title(title); ax.axis('off')
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Otsu on a noisy image`, wrong:`_, th = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU)`, right:`_, th = cv2.threshold(cv2.GaussianBlur(gray, (5, 5), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)`, why:`Noise flattens the histogram's two peaks; blur first so Otsu can find the valley.` }] },
    { type:'resources', items:[{ title:`Image thresholding — OpenCV`, url:`https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html`, kind:`Tutorial` }, { title:`Watershed segmentation — OpenCV`, url:`https://docs.opencv.org/4.x/d3/db4/tutorial_py_watershed.html`, kind:`Tutorial` }] }
  ]
};

/* ─── WEEK 3 — CNNs & Transfer Learning ────────────────────────────────── */


L['cv-w2-quiz'] = {
  title: 'Week 2 Quiz — Feature Detection & Classical CV',
  sections: [
    { type: 'text', body: '<h2>Week 2 Quiz — Feature Detection & Classical CV</h2><p>Test your knowledge of histograms, corner and feature detection, matching with RANSAC, and classical segmentation.</p>' }
  ]
};

L['cv-w3-l1'] = {
  colab: 'assets/notebooks/cv/week-3.ipynb',
  title: 'Convolutional Neural Networks — Theory & Architecture',
  sections: [
    { type: 'text', body: `<h2>Why Convolutions for Images?</h2>
<p>Fully-connected layers applied to images are impractical: a 224×224×3 image has 150,528 inputs; one FC layer with 1024 units needs 154M parameters. Convolutional layers exploit three inductive biases:</p>
<ul>
  <li><strong>Local connectivity</strong> — each output depends only on a small kernel-sized patch of input.</li>
  <li><strong>Weight sharing</strong> — the same filter is applied at every spatial position; a horizontal-edge detector works everywhere in the image.</li>
  <li><strong>Translation equivariance</strong> — shifting the input shifts the output by the same amount.</li>
</ul>
<h3>Key Concepts</h3>
<ul>
  <li><strong>Kernel / filter</strong> — a small (typically 3×3 or 5×5) learnable weight matrix.</li>
  <li><strong>Feature map</strong> — output of applying one filter across the entire input; encodes "where is this feature?".</li>
  <li><strong>Channels</strong> — depth dimension; each filter produces one channel; 64 filters → 64 feature map channels.</li>
  <li><strong>Padding</strong> — zeros appended around input to control output spatial size (<code>same</code> keeps size; <code>valid</code> shrinks it).</li>
  <li><strong>Stride</strong> — step size of the filter sliding; stride 2 halves spatial resolution.</li>
  <li><strong>Receptive field</strong> — the region of input that influences one output unit; grows with depth.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/convolution.svg`, alt:`A 3 by 3 filter over a 6 by 6 input produces one value of a 4 by 4 feature map`, caption:`One filter, nine weights, reused at every position.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

# Single conv layer: 1 input channel → 16 filters of 3×3
conv = nn.Conv2d(in_channels=1, out_channels=16,
                  kernel_size=3, stride=1, padding=1)
print(f'Parameters: {sum(p.numel() for p in conv.parameters())}')
# 1 * 16 * 3 * 3 + 16 bias = 160 params (vs. millions for FC)

# Mini CNN for MNIST-style (1x28x28 input)
class SmallCNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),                            # 14×14
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),                            # 7×7
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64 * 7 * 7, 128), nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )
    def forward(self, x): return self.classifier(self.features(x))

model = SmallCNN()
x = torch.randn(8, 1, 28, 28)          # batch of 8
print(model(x).shape)                   # torch.Size([8, 10])`, out: `Parameters: 160
torch.Size([8, 10])` },
    { type: 'tip', body: `Two stacked 3×3 conv layers cover the same 5×5 receptive field as one 5×5 layer but use 2×(9C²) = 18C² parameters vs. 25C² parameters, and introduce an extra non-linearity. This is why modern architectures almost exclusively use 3×3 kernels.` },
    { type: 'text', body: `<h3>Activation Functions in CNNs</h3>
<p><strong>ReLU</strong> (max(0, x)) is the default — it is computationally cheap, does not saturate for positive inputs, and empirically accelerates convergence. Variants:</p>
<ul>
  <li><strong>LeakyReLU</strong> — small negative slope (0.01) prevents dying ReLU.</li>
  <li><strong>GELU</strong> — smooth, non-monotonic; used in transformers and modern ConvNets.</li>
  <li><strong>SiLU / Swish</strong> — x · σ(x); used in EfficientNet and YOLOv8.</li>
</ul>` },
    { type: 'exercise', title: 'Compute output shape by hand, then verify in PyTorch', hint: 'out_size = floor((in_size + 2*pad - kernel) / stride) + 1', solution: `import torch, torch.nn as nn
# Conv2d(1,32, k=3, s=2, p=1) applied to 1x64x64
x = torch.randn(1, 1, 64, 64)
conv = nn.Conv2d(1, 32, kernel_size=3, stride=2, padding=1)
y = conv(x)
print(y.shape)   # expected: (1, 32, 32, 32)
# formula: out = floor((64 + 2*1 - 3) / 2) + 1 = floor(63/2)+1 = 32` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting padding when stacking convolutions`, wrong:`nn.Conv2d(64, 64, 3)    # 32×32 → 30×30, and so on`, right:`nn.Conv2d(64, 64, 3, padding=1)   # keeps 32×32`, why:`Each unpadded 3×3 conv trims a pixel from every side; deep stacks shrink the map to nothing.` }] },
    { type:'resources', items:[{ title:`CS231n: Convolutional Neural Networks`, url:`https://cs231n.github.io/convolutional-networks/`, kind:`Course notes` }] }
  ]
};

L['cv-w3-l2'] = {
  colab: 'assets/notebooks/cv/week-3.ipynb',
  title: 'Classic Architectures — LeNet, AlexNet & VGGNet',
  sections: [
    { type: 'text', body: `<h2>The Evolution of CNN Architectures</h2>
<p>Understanding classic architectures reveals the design decisions that underpin modern networks.</p>
<h3>LeNet-5 (1998)</h3>
<p>LeCun's LeNet was the first practical CNN for digit recognition. Architecture: Conv(6) → Pool → Conv(16) → Pool → FC(120) → FC(84) → Softmax(10). Used 5×5 kernels and average pooling. ~60K parameters.</p>
<h3>AlexNet (2012)</h3>
<p>Won ImageNet (ILSVRC 2012) with top-5 error 15.3% vs. runner-up 26.2% — a watershed moment. Key innovations: ReLU activations (vs. tanh), dropout (0.5) for regularisation, data augmentation (random crops, flips), and GPU training.</p>
<h3>VGGNet (2014)</h3>
<p>Very Deep Convolutional Networks (Simonyan & Zisserman). VGG-16 and VGG-19 used only 3×3 conv layers stacked deeply (16–19 layers), showing that depth with small kernels outperforms shallower networks with large kernels. 138M parameters — large but easy to understand.</p>` },
    { type:'figure', src:`assets/lessons/cv/charts/architecture-history.webp`, alt:`ImageNet top-1 accuracy against parameters for AlexNet, VGG-16, GoogLeNet, ResNet-50, EfficientNet-B0 and ConvNeXt-T`, caption:`Values from torchvision's weight metadata. VGG-16's 138M parameters bought less than EfficientNet-B0's 5M.` },
    { type: 'code', lang: 'python', src: `import torch
import torchvision.models as models

# --- Pre-built models from torchvision ---
alexnet = models.alexnet(weights='IMAGENET1K_V1')
vgg16   = models.vgg16(weights='IMAGENET1K_V1')

# Count parameters
def count_params(m):
    return sum(p.numel() for p in m.parameters()) / 1e6
print(f'AlexNet: {count_params(alexnet):.1f}M params')
print(f'VGG-16:  {count_params(vgg16):.1f}M params')`, out: `AlexNet: 61.1M params
VGG-16:  138.4M params` },
    { type: 'code', lang: 'python', src: `import torch.nn as nn

# --- LeNet-5 from scratch ---
class LeNet5(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 6, 5), nn.Tanh(), nn.AvgPool2d(2, 2),
            nn.Conv2d(6, 16, 5), nn.Tanh(), nn.AvgPool2d(2, 2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(16*5*5, 120), nn.Tanh(),
            nn.Linear(120, 84),      nn.Tanh(),
            nn.Linear(84, num_classes)
        )
    def forward(self, x): return self.classifier(self.features(x))

lenet = LeNet5()
x = torch.randn(4, 1, 32, 32)
print(lenet(x).shape)   # (4, 10)`, out: `torch.Size([4, 10])` },
    { type: 'tip', body: `VGG's uniform 3×3 design makes it easy to reason about feature map sizes: each conv with padding=1 preserves spatial size; each maxpool(2,2) halves it. The pattern is [conv → conv → pool] × 5 + FC × 3. This regularity made VGG a go-to feature extractor for years.` },
    { type: 'text', body: `<h3>The Vanishing Gradient Problem</h3>
<p>Plain networks like VGG stopped improving beyond about 20 layers. He et al. (2015) showed that a 56-layer plain network has <em>higher training error</em> than a 20-layer one — not overfitting, and not sigmoid saturation (these networks use ReLU and BatchNorm), but an optimisation problem: very deep stacks are hard to fit. This motivated the ResNet residual connection (Week 3, Lesson 3).</p>` },
    { type:'exercise', title:`Count LeNet-5's parameters layer by layer`, hint:`Rebuild LeNet-5 for a 1×32×32 input and print every layer that has weights with its parameter count. Which layer holds most of the parameters?`, solution:`import torch.nn as nn
lenet = nn.Sequential(nn.Conv2d(1, 6, 5), nn.Tanh(), nn.AvgPool2d(2), nn.Conv2d(6, 16, 5), nn.Tanh(), nn.AvgPool2d(2),
                      nn.Flatten(), nn.Linear(16 * 5 * 5, 120), nn.Tanh(), nn.Linear(120, 84), nn.Tanh(), nn.Linear(84, 10))
total = 0
for name, layer in lenet.named_children():
    n = sum(p.numel() for p in layer.parameters())
    if n:
        total += n
        print(f'{name:>2} {layer.__class__.__name__:7s} {n:7,}')
print(f'total      {total:7,}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using a classic model without its preprocessing`, wrong:`model(transforms.ToTensor()(img).unsqueeze(0))`, right:`weights = models.VGG16_Weights.IMAGENET1K_V1
model(weights.transforms()(img).unsqueeze(0))`, why:`Pretrained networks expect the resize, crop and normalisation they were trained with.` }] },
    { type:'resources', items:[{ title:`ImageNet Classification with Deep CNNs (AlexNet)`, url:`https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html`, kind:`Paper` }, { title:`Very Deep Convolutional Networks (VGG)`, url:`https://arxiv.org/abs/1409.1556`, kind:`Paper` }] }
  ]
};

L['cv-w3-l3'] = {
  colab: 'assets/notebooks/cv/week-3.ipynb',
  title: 'Modern Architectures — ResNet, Inception & EfficientNet',
  sections: [
    { type: 'text', body: `<h2>ResNet — Residual Networks (2015)</h2>
<p>He et al. introduced skip connections (shortcut connections) that add the input of a block directly to its output: <code>y = F(x) + x</code>. The network learns the <em>residual</em> F(x) = H(x) − x rather than the full mapping H(x). This allows:</p>
<ul>
  <li>Identity gradients to flow directly to early layers, so very deep stacks keep training.</li>
  <li>Training networks of 50, 101, even 152+ layers.</li>
  <li>If a block is not useful, F(x) → 0 and the block becomes an identity — graceful degradation.</li>
</ul>
<h3>Inception / GoogLeNet (2014)</h3>
<p>Inception modules use parallel branches (1×1, 3×3, 5×5 conv, and pooling) and concatenate their outputs. The key insight: 1×1 convolutions act as dimensionality reduction (<em>bottleneck</em>) before expensive 3×3/5×5 convolutions, drastically reducing parameters.</p>
<h3>EfficientNet (2019)</h3>
<p>Systematically scales width, depth, and resolution together via a <em>compound scaling coefficient</em> φ. EfficientNet-B0 through B7 cover a wide accuracy-efficiency tradeoff; in 2019 they set a new state of the art for accuracy per FLOP.</p>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/residual-block.svg`, alt:`A residual block adds its input to the output of two convolutions`, caption:`If the block has nothing useful to add, it can pass x through unchanged.` },
    { type: 'code', lang: 'python', src: `import torchvision.models as models, torch

# --- ResNet family ---
resnet50  = models.resnet50(weights='IMAGENET1K_V2')   # 25M params, 80.9% top-1
resnet18  = models.resnet18(weights='IMAGENET1K_V1')   # 11M params, 69.8% top-1

# Inspect the layer structure
print(resnet50.layer1)    # BasicBlock / Bottleneck stacks

# --- EfficientNet via timm (Py-Torch Image Models) ---
import timm
model = timm.create_model('efficientnet_b0', pretrained=True, num_classes=1000)
x = torch.randn(2, 3, 224, 224)
print(model(x).shape)    # (2, 1000)

# List all available timm models
all_models = timm.list_models('efficientnet*')
print(all_models[:5])`, out: `Sequential(
  (0): Bottleneck(
    (conv1): Conv2d(64, 64, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn1): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv2): Conv2d(64, 64, kernel_size=(3, 3), stride=(1, 1), padding=(1, 1), bias=False)
    (bn2): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv3): Conv2d(64, 256, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn3): BatchNorm2d(256, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (relu): ReLU(inplace=True)
    (downsample): Sequential(
      (0): Conv2d(64, 256, kernel_size=(1, 1), stride=(1, 1), bias=False)
      (1): BatchNorm2d(256, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    )
  )
  (1): Bottleneck(
    (conv1): Conv2d(256, 64, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn1): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv2): Conv2d(64, 64, kernel_size=(3, 3), stride=(1, 1), padding=(1, 1), bias=False)
    (bn2): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv3): Conv2d(64, 256, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn3): BatchNorm2d(256, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (relu): ReLU(inplace=True)
  )
  (2): Bottleneck(
    (conv1): Conv2d(256, 64, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn1): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv2): Conv2d(64, 64, kernel_size=(3, 3), stride=(1, 1), padding=(1, 1), bias=False)
    (bn2): BatchNorm2d(64, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (conv3): Conv2d(64, 256, kernel_size=(1, 1), stride=(1, 1), bias=False)
    (bn3): BatchNorm2d(256, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (relu): ReLU(inplace=True)
  )
)
torch.Size([2, 1000])
['efficientnet_b0', 'efficientnet_b0_g8_gn', 'efficientnet_b0_g16_evos', 'efficientnet_b0_gn', 'efficientnet_b1']` },
    { type: 'code', lang: 'python', src: `import torch.nn as nn

# --- Minimal ResNet bottleneck block ---
class Bottleneck(nn.Module):
    expansion = 4
    def __init__(self, in_ch, mid_ch):
        super().__init__()
        out_ch = mid_ch * self.expansion
        self.conv1 = nn.Conv2d(in_ch, mid_ch, 1, bias=False)
        self.bn1   = nn.BatchNorm2d(mid_ch)
        self.conv2 = nn.Conv2d(mid_ch, mid_ch, 3, padding=1, bias=False)
        self.bn2   = nn.BatchNorm2d(mid_ch)
        self.conv3 = nn.Conv2d(mid_ch, out_ch, 1, bias=False)
        self.bn3   = nn.BatchNorm2d(out_ch)
        self.relu  = nn.ReLU(inplace=True)
        self.skip  = (nn.Sequential(nn.Conv2d(in_ch, out_ch, 1, bias=False),
                                    nn.BatchNorm2d(out_ch))
                      if in_ch != out_ch else nn.Identity())

    def forward(self, x):
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.relu(self.bn2(self.conv2(out)))
        out = self.bn3(self.conv3(out))
        return self.relu(out + self.skip(x))   # residual addition` },
    { type: 'tip', body: `For practical transfer learning, prefer <strong>ResNet-50</strong> as the default backbone — it balances accuracy (80.9% ImageNet top-1), parameter count (25M), and ecosystem support (torchvision, timm, detectron2, MMDetection all use it). Switch to EfficientNet-B4/B5 if you need better accuracy at similar compute, or ResNet-18 for edge devices.` },
    { type:'exercise', title:`Compare backbones by size and accuracy`, hint:`For ResNet-18, ResNet-50 and EfficientNet-B0 from torchvision, print the parameter count and the ImageNet top-1 accuracy stored in each weights enum's meta['_metrics'].`, solution:`from torchvision import models
for name, fn, w in [('ResNet-18', models.resnet18, models.ResNet18_Weights.IMAGENET1K_V1),
                    ('ResNet-50', models.resnet50, models.ResNet50_Weights.IMAGENET1K_V2),
                    ('EfficientNet-B0', models.efficientnet_b0, models.EfficientNet_B0_Weights.IMAGENET1K_V1)]:
    params = sum(p.numel() for p in fn(weights=None).parameters()) / 1e6
    acc = w.meta['_metrics']['ImageNet-1K']['acc@1']
    print(f'{name:16s} {params:5.1f}M params | ImageNet top-1 {acc:.1f}%')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Freezing BatchNorm weights but not its statistics`, wrong:`for p in backbone.parameters(): p.requires_grad = False
backbone.train()`, right:`for p in backbone.parameters(): p.requires_grad = False
backbone.eval()   # running mean/var stay fixed`, why:`requires_grad=False does not stop BatchNorm updating its running mean and variance in train mode.` }] },
    { type:'resources', items:[{ title:`Deep Residual Learning for Image Recognition`, url:`https://arxiv.org/abs/1512.03385`, kind:`Paper` }, { title:`timm documentation`, url:`https://huggingface.co/docs/timm/index`, kind:`Docs`, note:`hundreds of pretrained vision backbones` }] }
  ]
};

L['cv-w3-l4'] = {
  colab: 'assets/notebooks/cv/week-3.ipynb',
  title: 'Transfer Learning & Fine-Tuning with PyTorch',
  sections: [
    { type: 'text', body: `<h2>Transfer Learning Strategies</h2>
<p>A model pretrained on ImageNet (1.28M images, 1000 classes) has learned rich, general features: edges, textures, object parts. These transfer well to new tasks. The two main strategies:</p>
<ul>
  <li><strong>Feature extraction</strong> — Freeze all backbone weights; replace and train only the classification head. Fast; best when your dataset is small and similar to ImageNet.</li>
  <li><strong>Fine-tuning</strong> — Unfreeze some or all backbone layers and train end-to-end at a low learning rate. Better accuracy; needs more data; risk of catastrophic forgetting if LR is too high.</li>
</ul>
<p>Common heuristic: freeze early layers (generic features), fine-tune later layers (task-specific features).</p>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/transfer-learning.svg`, alt:`Frozen and trainable blocks for feature extraction, partial and full fine-tuning`, caption:`Less data → freeze more; the new head always trains.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torchvision.models as models

NUM_CLASSES = 5

# --- Feature extraction (frozen backbone) ---
model = models.resnet50(weights='IMAGENET1K_V2')
for param in model.parameters():
    param.requires_grad = False                     # freeze all

# Replace final FC layer
model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)
# Only model.fc params have requires_grad=True

trainable = [p for p in model.parameters() if p.requires_grad]
print(f'Trainable params: {sum(p.numel() for p in trainable):,}')  # 2048 × 5 + 5`, out: `Trainable params: 10,245` },
    { type: 'code', lang: 'python', src: `# --- Fine-tuning (unfreeze last block + FC) ---
model = models.resnet50(weights='IMAGENET1K_V2')
model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)

# Freeze all, then unfreeze layer4 + fc
for param in model.parameters():
    param.requires_grad = False
for param in model.layer4.parameters():
    param.requires_grad = True
for param in model.fc.parameters():
    param.requires_grad = True

# Differential learning rates: small LR for backbone, large for head
optimizer = torch.optim.AdamW([
    {'params': model.layer4.parameters(), 'lr': 1e-4},
    {'params': model.fc.parameters(),     'lr': 1e-3},
])
print(f"Trainable now: {sum(p.numel() for p in model.parameters() if p.requires_grad):,} of {sum(p.numel() for p in model.parameters()):,}")`, out: `Trainable now: 14,974,981 of 23,518,277` },
    { type: 'code', lang: 'python', src: `from torch.utils.data import DataLoader
import torchvision.transforms as T

transform_train = T.Compose([
    T.RandomResizedCrop(224), T.RandomHorizontalFlip(),
    T.ColorJitter(0.2, 0.2, 0.2),
    T.ToTensor(),
    T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])
transform_val = T.Compose([
    T.Resize(256), T.CenterCrop(224), T.ToTensor(),
    T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

def train_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss, correct = 0, 0
    for imgs, labels in loader:
        imgs, labels = imgs.to(device), labels.to(device)
        optimizer.zero_grad()
        out  = model(imgs)
        loss = criterion(out, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * imgs.size(0)
        correct    += (out.argmax(1) == labels).sum().item()
    return total_loss / len(loader.dataset), correct / len(loader.dataset)` },
    { type: 'tip', body: `Always train with a <strong>learning rate scheduler</strong>. <code>torch.optim.lr_scheduler.CosineAnnealingLR</code> is a strong default: the LR decreases smoothly from the initial value to near zero over the training budget, avoiding the need to manually tune LR decay steps.` },
    { type: 'exercise', title: 'Fine-tune ResNet-18 on a custom 3-class dataset', hint: `Build an ImageFolder dataset (cifar3/train/<class>/..., cifar3/val/<class>/...) from three CIFAR-10 classes, replace ResNet-18's fc layer with a 3-class head, fine-tune for 3 epochs and report validation accuracy after each epoch.`, solution: `import os, torch, torch.nn as nn
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
torch.manual_seed(0)

# 1. A small ImageFolder dataset: 300 images each of cat, dog and ship from CIFAR-10
cifar = datasets.CIFAR10('data', train=True, download=True)
keep, counts = {3: 'cat', 5: 'dog', 8: 'ship'}, {3: 0, 5: 0, 8: 0}
for i, (img, y) in enumerate(cifar):
    if y in keep and counts[y] < 300:
        split = 'train' if counts[y] < 240 else 'val'
        os.makedirs(f'cifar3/{split}/{keep[y]}', exist_ok=True)
        img.save(f'cifar3/{split}/{keep[y]}/{i}.png'); counts[y] += 1
    if all(c == 300 for c in counts.values()):
        break

# 2. Fine-tune ResNet-18
tf = transforms.Compose([transforms.Resize(112), transforms.ToTensor(),
                         transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
train_ds, val_ds = datasets.ImageFolder('cifar3/train', tf), datasets.ImageFolder('cifar3/val', tf)
print('classes:', train_ds.classes, '| train', len(train_ds), '| val', len(val_ds))
train_dl, val_dl = DataLoader(train_ds, 32, shuffle=True), DataLoader(val_ds, 64)
model = models.resnet18(weights='IMAGENET1K_V1')
model.fc = nn.Linear(512, len(train_ds.classes))
opt, crit = torch.optim.AdamW(model.parameters(), lr=1e-3), nn.CrossEntropyLoss()
for epoch in range(3):
    model.train()
    for x, y in train_dl:
        opt.zero_grad(); crit(model(x), y).backward(); opt.step()
    model.eval()
    with torch.no_grad():
        acc = sum((model(x).argmax(1) == y).sum().item() for x, y in val_dl) / len(val_ds)
    print(f'epoch {epoch + 1}: val accuracy = {acc:.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`An optimiser that still holds frozen parameters`, wrong:`opt = torch.optim.AdamW(model.parameters(), lr=1e-3)`, right:`opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-3)`, why:`Weight decay can still change 'frozen' weights in some optimisers; pass only the trainable parameters.` }] },
    { type:'resources', items:[{ title:`Transfer learning for computer vision — PyTorch`, url:`https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html`, kind:`Tutorial` }, { title:`Models and pre-trained weights — torchvision`, url:`https://docs.pytorch.org/vision/stable/models.html`, kind:`Docs` }] }
  ]
};

L['cv-w3-l5'] = {
  colab: 'assets/notebooks/cv/week-3.ipynb',
  title: 'Data Augmentation Strategies',
  sections: [
    { type: 'text', body: `<h2>Why Augmentation?</h2>
<p>Deep CV models are data-hungry. Overfitting on small datasets is the rule, not the exception. Data augmentation artificially expands the training distribution by applying <em>label-preserving transformations</em> — transformations that change pixel values but do not change the class label (a flipped cat is still a cat).</p>
<p>Augmentation also acts as a regulariser: the model cannot memorise exact training images because it sees a different (randomly transformed) view each epoch.</p>
<h3>Standard Augmentations</h3>
<ul>
  <li><strong>Spatial</strong> — random crop, horizontal/vertical flip, rotation, shear, elastic distortion.</li>
  <li><strong>Colour</strong> — brightness, contrast, saturation, hue jitter; grayscale conversion; channel shuffle.</li>
  <li><strong>Regularisation</strong> — Cutout (random rectangle erased), Dropout on pixels.</li>
  <li><strong>Advanced mixing</strong> — MixUp (linear combination of two images and labels), CutMix (paste a random crop of image B into image A, mix labels proportionally to area).</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/charts/augmentation-views.webp`, alt:`Eight random augmented crops of the astronaut photo with flips, colour changes and cut-out patches`, caption:`The pipeline from the exercise — the network never sees the same image twice.` },
    { type: 'code', lang: 'python', src: `# pip install albumentations   (2.x API)
import albumentations as A
from albumentations.pytorch import ToTensorV2
import cv2, numpy as np

train_transform = A.Compose([
    A.RandomResizedCrop(size=(224, 224), scale=(0.6, 1.0)),
    A.HorizontalFlip(p=0.5),
    A.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.05, p=0.8),
    A.GaussNoise(std_range=(0.02, 0.1), p=0.3),          # 1.x called this var_limit
    A.Blur(blur_limit=3, p=0.2),
    A.CoarseDropout(num_holes_range=(1, 8), hole_height_range=(16, 32),
                    hole_width_range=(16, 32), fill=0, p=0.4),   # Cutout
    A.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)),
    ToTensorV2()
])

# Apply to a single image (H, W, C) numpy uint8
image = cv2.cvtColor(cv2.imread('photo.jpg'), cv2.COLOR_BGR2RGB)
result = train_transform(image=image)
tensor = result['image']   # torch.Tensor (3, 224, 224)
print(image.shape, image.dtype, '→', tuple(tensor.shape), tensor.dtype)`, out: `(512, 512, 3) uint8 → (3, 224, 224) torch.float32` },
    { type: 'code', lang: 'python', src: `# --- CutMix (mix two training examples) ---
import torch

def cutmix(images, labels, num_classes, alpha=1.0):
    lam = np.random.beta(alpha, alpha)
    b, c, h, w = images.shape
    idx = torch.randperm(b)
    cut_h = int(h * np.sqrt(1 - lam))
    cut_w = int(w * np.sqrt(1 - lam))
    cx = np.random.randint(w)
    cy = np.random.randint(h)
    x1, x2 = np.clip([cx - cut_w//2, cx + cut_w//2], 0, w)
    y1, y2 = np.clip([cy - cut_h//2, cy + cut_h//2], 0, h)
    images[:, :, y1:y2, x1:x2] = images[idx, :, y1:y2, x1:x2]
    lam_real = 1 - (x2-x1)*(y2-y1) / (h*w)
    labels_a = torch.nn.functional.one_hot(labels, num_classes).float()
    labels_b = torch.nn.functional.one_hot(labels[idx], num_classes).float()
    mixed_labels = lam_real * labels_a + (1 - lam_real) * labels_b
    return images, mixed_labels

np.random.seed(0); torch.manual_seed(0)
imgs, labs = torch.rand(4, 3, 64, 64), torch.tensor([0, 1, 2, 3])
_, mixed = cutmix(imgs, labs, num_classes=4)
print(mixed.round(decimals=2))      # each row still sums to 1`, out: `tensor([[0.6600, 0.0000, 0.3400, 0.0000],
        [0.0000, 0.6600, 0.0000, 0.3400],
        [0.0000, 0.3400, 0.6600, 0.0000],
        [0.3400, 0.0000, 0.0000, 0.6600]])` },
    { type: 'tip', body: `For object detection, use albumentations' <code>BboxParams</code> to automatically transform bounding boxes alongside the image — flips, crops, and rotations update box coordinates correctly. This is a major advantage over torchvision transforms for detection pipelines.` },
    { type: 'exercise', title: 'Visualise 8 augmented views of one image', hint: 'Run the albumentations pipeline 8 times on the same image, plot with matplotlib', solution: `import albumentations as A, cv2, numpy as np, matplotlib.pyplot as plt
aug = A.Compose([A.RandomResizedCrop(size=(224, 224), scale=(0.5, 1.0)), A.HorizontalFlip(p=0.5),
                 A.ColorJitter(0.3, 0.3, 0.3, 0.05, p=0.8),
                 A.CoarseDropout(num_holes_range=(1, 4), hole_height_range=(16, 32), hole_width_range=(16, 32), p=0.5)],
                seed=42)                                  # reproducible random views
img = cv2.cvtColor(cv2.imread('photo.jpg'), cv2.COLOR_BGR2RGB)
fig, axes = plt.subplots(2, 4, figsize=(14, 7))
for ax in axes.flat:
    ax.imshow(aug(image=img)['image']); ax.axis('off')
plt.suptitle('Eight random views of one image'); plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Augmenting the image but not its labels`, wrong:`img = A.HorizontalFlip(p=1)(image=img)['image']        # boxes unchanged`, right:`aug = A.Compose([A.HorizontalFlip(p=1)], bbox_params=A.BboxParams(format='pascal_voc', label_fields=['labels']))
out = aug(image=img, bboxes=boxes, labels=labels)`, why:`For detection and segmentation, every geometric transform must move the boxes and masks too.` }] },
    { type:'resources', items:[{ title:`Albumentations documentation`, url:`https://albumentations.ai/docs/`, kind:`Docs` }, { title:`CutMix`, url:`https://arxiv.org/abs/1905.04899`, kind:`Paper` }] }
  ]
};

/* ─── WEEK 4 — Object Detection ─────────────────────────────────────────── */


L['cv-w3-quiz'] = {
  title: 'Week 3 Quiz — CNNs & Transfer Learning',
  sections: [
    { type: 'text', body: '<h2>Week 3 Quiz — CNNs & Transfer Learning</h2><p>Test your knowledge of convolutions, classic and modern CNN architectures, transfer learning and augmentation.</p>' }
  ]
};

L['cv-w4-l1'] = {
  colab: 'assets/notebooks/cv/week-4.ipynb',
  title: 'Object Detection Fundamentals — Bounding Boxes, IoU & NMS',
  sections: [
    { type: 'text', body: `<h2>From Classification to Detection</h2>
<p>Object detection simultaneously answers <em>what</em> objects are present and <em>where</em> they are, represented as axis-aligned bounding boxes (x₁, y₁, x₂, y₂) + class label + confidence score. Unlike classification, an image can contain multiple objects at various scales.</p>
<h3>Bounding Box Formats</h3>
<ul>
  <li><code>[x1, y1, x2, y2]</code> — corner format (COCO, torchvision).</li>
  <li><code>[cx, cy, w, h]</code> — centre format (YOLO). cx, cy are box centre; w, h are dimensions.</li>
  <li>Both can be normalised to [0, 1] by dividing by image width/height (YOLO default).</li>
</ul>
<h3>Intersection over Union (IoU)</h3>
<p>IoU measures overlap between a predicted box and a ground-truth box. IoU = Area(Intersection) / Area(Union). Perfect match = 1.0; no overlap = 0.0. PASCAL VOC counts a detection as correct at IoU ≥ 0.5; COCO averages the score over thresholds 0.5, 0.55, … 0.95.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/iou-nms.svg`, alt:`Two overlapping boxes with their intersection and union, and NMS keeping the best of three overlapping boxes`, caption:`IoU scores overlap; NMS keeps one box per object.` },
    { type: 'code', lang: 'python', src: `import numpy as np

def iou(box1, box2):
    """box format: [x1, y1, x2, y2]"""
    xi1 = max(box1[0], box2[0]); yi1 = max(box1[1], box2[1])
    xi2 = min(box1[2], box2[2]); yi2 = min(box1[3], box2[3])
    inter = max(0, xi2 - xi1) * max(0, yi2 - yi1)
    area1 = (box1[2]-box1[0]) * (box1[3]-box1[1])
    area2 = (box2[2]-box2[0]) * (box2[3]-box2[1])
    return inter / (area1 + area2 - inter + 1e-6)

# Example
pred = [50, 80, 200, 220]
gt   = [60, 90, 210, 230]
print(f'IoU = {iou(pred, gt):.3f}')   # ≈ 0.77`, out: `IoU = 0.765` },
    { type: 'code', lang: 'python', src: `def nms(boxes, scores, iou_threshold=0.5):
    """
    Greedy NMS — keep the highest-score box, suppress overlapping ones.
    boxes: (N, 4) numpy array [x1,y1,x2,y2]
    scores: (N,) numpy array of confidence scores
    """
    order = scores.argsort()[::-1]   # sort by descending score
    keep  = []
    while order.size > 0:
        i = order[0]
        keep.append(int(i))
        remaining = order[1:]
        if not remaining.size:
            break
        ious = np.array([iou(boxes[i], boxes[j]) for j in remaining])
        order = remaining[ious < iou_threshold]   # keep non-overlapping
    return keep

# Example: 4 overlapping boxes
boxes  = np.array([[10,10,50,50],[12,12,52,52],[11,11,51,51],[80,80,120,120]])
scores = np.array([0.9, 0.75, 0.6, 0.85])
kept   = nms(boxes, scores, 0.5)
print(f'Kept indices: {kept}')   # [0, 3]`, out: `Kept indices: [0, 3]` },
    { type: 'tip', body: `Soft-NMS (Bodla et al. 2017) is a drop-in improvement over hard NMS: instead of suppressing overlapping boxes entirely, it decays their scores as a Gaussian function of IoU. This helps when two objects are genuinely close together (e.g. two pedestrians side by side) where hard NMS would incorrectly suppress the lower-score but real detection.` },
    { type: 'text', body: `<h3>Anchor Boxes</h3>
<p>Two-stage and single-stage detectors (Faster R-CNN's RPN, SSD, YOLO v2–v5) use pre-defined <em>anchor boxes</em> — a set of reference boxes at each grid position with different aspect ratios and scales. The detector predicts offsets (Δx, Δy, Δw, Δh) from each anchor to the nearest ground-truth box, rather than predicting box coordinates from scratch. YOLOv8 and newer anchor-free detectors (FCOS, CenterNet) predict the box centre and size directly without anchors.</p>` },
    { type:'exercise', title:`Convert box formats and check IoU`, hint:`Convert three boxes from [x1, y1, x2, y2] to YOLO's normalised [cx, cy, w, h] for a 640×480 image, convert back, and check your iou() against torchvision.ops.box_iou.`, solution:`import torch
from torchvision.ops import box_convert, box_iou
W, H = 640, 480
xyxy = torch.tensor([[50., 80, 200, 220], [60, 90, 210, 230], [400, 300, 600, 470]])
cxcywh = box_convert(xyxy, 'xyxy', 'cxcywh') / torch.tensor([W, H, W, H])
print('YOLO format (normalised):\\n', cxcywh.round(decimals=3))
back = box_convert(cxcywh * torch.tensor([W, H, W, H]), 'cxcywh', 'xyxy')
print('round trip exact:', torch.allclose(back, xyxy))

def iou(a, b):
    inter = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter)
print(f'mine: {iou(xyxy[0].tolist(), xyxy[1].tolist()):.4f} | torchvision: {box_iou(xyxy[:1], xyxy[1:2]).item():.4f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Mixing box formats`, wrong:`iou(yolo_box, coco_box)     # [cx, cy, w, h] vs [x1, y1, x2, y2]`, right:`from torchvision.ops import box_convert
b = box_convert(yolo_box, 'cxcywh', 'xyxy')`, why:`IoU code assumes one format. Convert first — wrong formats give plausible-looking but wrong numbers.` }] },
    { type:'resources', items:[{ title:`torchvision.ops (box_iou, nms, box_convert)`, url:`https://docs.pytorch.org/vision/stable/ops.html`, kind:`Docs` }, { title:`Soft-NMS`, url:`https://arxiv.org/abs/1704.04503`, kind:`Paper` }] }
  ]
};

L['cv-w4-l2'] = {
  colab: 'assets/notebooks/cv/week-4.ipynb',
  title: 'Region-Based Detectors — R-CNN, Fast R-CNN & Faster R-CNN',
  sections: [
    { type: 'text', body: `<h2>The R-CNN Family</h2>
<p>Two-stage detectors first propose candidate regions, then classify each region. They traded speed for accuracy, dominating leaderboards from 2014–2017.</p>
<h3>R-CNN (2014)</h3>
<ol>
  <li>Selective Search proposes ~2000 region proposals per image.</li>
  <li>Each proposal is warped to 227×227 and passed through a CNN (AlexNet) independently.</li>
  <li>SVM classifies features; separate regressor refines box coordinates.</li>
</ol>
<p>Problem: 2000 forward passes per image → ~47 seconds per image at test time.</p>
<h3>Fast R-CNN (2015)</h3>
<p>Key insight: run the CNN <em>once</em> on the entire image to get a feature map, then project each proposal onto the feature map. <strong>RoI Pooling</strong> extracts a fixed-size feature vector per region. All components (classifier + regressor) share one CNN. Speed: ~0.3s per image.</p>
<h3>Faster R-CNN (2015)</h3>
<p>Replaces Selective Search with a <strong>Region Proposal Network (RPN)</strong> — a small CNN that slides over the backbone feature map and predicts objectness scores and bounding box offsets at each anchor. The RPN and detection head share the same backbone, making the entire pipeline end-to-end trainable. Speed: ~0.2s per image (VGG-16).</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/two-stage-detector.svg`, alt:`Faster R-CNN: backbone feature map, region proposal network, RoI pooling, then class and box heads`, caption:`Stage one proposes, stage two classifies — accurate but slower than YOLO.` },
    { type: 'code', lang: 'python', src: `import torch
import matplotlib.pyplot as plt
from torchvision.models.detection import fasterrcnn_resnet50_fpn, FasterRCNN_ResNet50_FPN_Weights
from torchvision.io import read_image
from torchvision.transforms.v2.functional import to_dtype
from torchvision.utils import draw_bounding_boxes

# Load pretrained Faster R-CNN (ResNet-50 + FPN backbone, COCO-trained)
weights = FasterRCNN_ResNet50_FPN_Weights.COCO_V1
model = fasterrcnn_resnet50_fpn(weights=weights).eval()
names = weights.meta['categories']

# Inference on a single image
img = read_image('street.jpg')                     # (3, H, W) uint8
img_f = to_dtype(img, torch.float32, scale=True)   # [0, 1] floats

with torch.no_grad():
    pred = model([img_f])[0]                       # dict: boxes, labels, scores

keep = pred['scores'] > 0.7
print(f'Objects with score > 0.7: {keep.sum().item()}')
for box, lab, s in zip(pred['boxes'][keep], pred['labels'][keep], pred['scores'][keep]):
    print(f'  {names[lab]:8s} {s:.2f}  box={[round(v) for v in box.tolist()]}')

drawn = draw_bounding_boxes(img, pred['boxes'][keep], [names[l] for l in pred['labels'][keep]], width=4, colors='yellow')
plt.figure(figsize=(6, 8)); plt.imshow(drawn.permute(1, 2, 0)); plt.axis('off'); plt.title('Faster R-CNN, score > 0.7'); plt.show()`, out: `Objects with score > 0.7: 5
  person   1.00  box=[224, 410, 352, 861]
  person   1.00  box=[48, 402, 246, 903]
  bus      0.99  box=[23, 235, 801, 784]
  person   0.98  box=[674, 464, 810, 878]
  person   0.97  box=[1, 556, 67, 877]` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w4-l2-0.webp', alt:'Chart: Faster R-CNN, score > 0.7', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# --- Fine-tune Faster R-CNN on a custom dataset ---
import torchvision
from torchvision.models.detection import fasterrcnn_resnet50_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

NUM_CLASSES = 3   # background + 2 object classes

model = fasterrcnn_resnet50_fpn(weights='COCO_V1')   # same as FasterRCNN_ResNet50_FPN_Weights.COCO_V1
# Replace the classifier head
in_features = model.roi_heads.box_predictor.cls_score.in_features
model.roi_heads.box_predictor = FastRCNNPredictor(in_features, NUM_CLASSES)

# Training setup
params = [p for p in model.parameters() if p.requires_grad]
optimizer = torch.optim.SGD(params, lr=0.005, momentum=0.9, weight_decay=5e-4)
scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)
print(model.roi_heads.box_predictor)`, out: `FastRCNNPredictor(
  (cls_score): Linear(in_features=1024, out_features=3, bias=True)
  (bbox_pred): Linear(in_features=1024, out_features=12, bias=True)
)` },
    { type: 'tip', body: `Faster R-CNN expects images as a list of float tensors in [0, 1] and targets as a list of dicts with <code>'boxes'</code> (FloatTensor[N,4] in xyxy format) and <code>'labels'</code> (Int64Tensor[N]). Background is class 0 — your actual class indices start at 1.` },
    { type:'exercise', title:`How the score threshold changes what you see`, hint:`Run the COCO Faster R-CNN on street.jpg once, then count detections per class at score thresholds 0.3, 0.5, 0.7 and 0.9.`, solution:`import torch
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
    print(f'score > {t}:', dict(Counter(weights.meta['categories'][l] for l in pred['labels'][keep].tolist())))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using class index 0 for a real object`, wrong:`labels = torch.tensor([0, 1])          # 'cat', 'dog'`, right:`labels = torch.tensor([1, 2])          # 0 is background in torchvision detectors`, why:`torchvision's Faster/Mask R-CNN reserve label 0 for background; num_classes counts it too.` }] },
    { type:'resources', items:[{ title:`Faster R-CNN`, url:`https://arxiv.org/abs/1506.01497`, kind:`Paper` }, { title:`TorchVision object detection fine-tuning tutorial`, url:`https://docs.pytorch.org/tutorials/intermediate/torchvision_tutorial.html`, kind:`Tutorial` }] }
  ]
};

L['cv-w4-l3'] = {
  colab: 'assets/notebooks/cv/week-4.ipynb',
  title: 'YOLO — You Only Look Once (v1 to YOLO26)',
  sections: [
    { type: 'text', body: `<h2>YOLO Architecture</h2>
<p>YOLO (Redmon et al. 2016) reframed detection as a single regression problem. Instead of proposing regions, it divides the image into an S×S grid and, for each cell, directly predicts B bounding boxes and C class probabilities in a single forward pass. This enables real-time speeds (45 FPS for YOLO v1 vs. ≤5 FPS for Faster R-CNN).</p>
<h3>Evolution of YOLO</h3>
<ul>
  <li><strong>v1–v3</strong> — Darknet-based, anchor boxes introduced in v2, multi-scale predictions in v3.</li>
  <li><strong>YOLOv5</strong> (Ultralytics, 2020) — PyTorch rewrite; fast training pipeline; CSP backbone; excellent documentation.</li>
  <li><strong>YOLOv8</strong> (Ultralytics, 2023) — anchor-free; decoupled head (separate classification and regression branches); C2f bottleneck; native support for detect, segment, pose, track, classify.</li>
  <li><strong>YOLO11</strong> (Ultralytics, 2024) — refined backbone and attention blocks; higher accuracy with fewer parameters than YOLOv8.</li>
  <li><strong>YOLO26</strong> (Ultralytics, 2026) — built for edge deployment: drops Distribution Focal Loss, adds an end-to-end head that can skip Non-Maximum Suppression (<code>nms=False</code>), and runs faster on CPUs.</li>
</ul>
<p>YOLO26 is the current Ultralytics recommendation and the focus of this lesson. The <code>ultralytics</code> API is the same across YOLOv8, YOLO11 and YOLO26 — only the weights file name changes, so older tutorials still apply.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/yolo-grid.svg`, alt:`An image divided into a grid; each cell predicts boxes, a confidence and class scores in one pass`, caption:`One forward pass, every cell at once — that is why YOLO is fast.` },
    { type: 'code', lang: 'bash', src: `pip install ultralytics` },
    { type: 'code', lang: 'python', src: `from ultralytics import YOLO
import matplotlib.pyplot as plt

# --- Inference with pretrained YOLO26n (nano) ---
model = YOLO('yolo26n.pt')                     # downloads the small model automatically

results = model('street.jpg', verbose=False)   # path, URL, numpy array or tensor
r = results[0]
for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
    print(f'{r.names[int(cls)]:8s} {float(conf):.2f}  {[round(v) for v in box.tolist()]}')
plt.figure(figsize=(6, 8)); plt.imshow(r.plot()[:, :, ::-1]); plt.axis('off'); plt.title('YOLO26n'); plt.show()   # plot() is BGR

# Batch inference
for res in model(['street.jpg', 'photo.jpg'], verbose=False):
    print(res.path.split('/')[-1].split('\\\\')[-1], '→', len(res.boxes), 'objects')

# Video inference: stream=True returns a lazy generator (one result per frame)
people = [int((res.boxes.cls == 0).sum()) for res in model('street.mp4', stream=True, verbose=False)]
print(f'{len(people)} frames; people per frame: min {min(people)}, max {max(people)}')` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w4-l3-0.webp', alt:'Chart: YOLO26n', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# train_yolo.py — train YOLO26 on your own dataset (needs a GPU and a dataset)
# Dataset must be in YOLO format:
# dataset/
#   images/train/, images/val/
#   labels/train/, labels/val/    ← .txt files: cls cx cy w h (normalised)
# data.yaml: nc, names, train/val paths

from ultralytics import YOLO
model = YOLO('yolo26s.pt')    # start from pretrained small model

results = model.train(
    data='data.yaml',
    epochs=50,
    imgsz=640,
    batch=16,
    device=0,                  # GPU index, or 'cpu'
    workers=4,
    patience=10,               # early stopping
    project='runs/detect',
    name='custom_v1',
)

# Evaluate
metrics = model.val(data='data.yaml')
print(metrics.box.map)         # mAP@0.5:0.95
print(metrics.box.map50)       # mAP@0.5

# Export to ONNX for deployment
model.export(format='onnx', dynamic=True, simplify=True)` },
    { type: 'tip', body: `YOLO26 comes in five sizes: <strong>n</strong> (nano), <strong>s</strong> (small), <strong>m</strong> (medium), <strong>l</strong> (large) and <strong>x</strong> (xlarge) — each step is larger, slower and more accurate. Start with YOLO26s for custom training — it provides a good accuracy/speed balance and overfits less than larger variants on small datasets.` },
    { type:'exercise', title:`YOLO26 at three confidence thresholds`, hint:`Detect objects in street.jpg with yolo26n.pt at conf=0.1, print every box's class and confidence, then count classes at conf 0.1, 0.5 and 0.86. Which detections disappear first?`, solution:`from collections import Counter
from ultralytics import YOLO
model = YOLO('yolo26n.pt')
r = model('street.jpg', conf=0.1, verbose=False)[0]
print(sorted(((r.names[int(c)], round(float(s), 2)) for c, s in zip(r.boxes.cls, r.boxes.conf)), key=lambda x: -x[1]))
for conf in [0.1, 0.5, 0.86]:
    keep = r.boxes.conf >= conf
    print(f'conf {conf}:', dict(Counter(r.names[int(c)] for c in r.boxes.cls[keep])))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Expecting cv2.imshow to work in Colab`, wrong:`cv2.imshow('YOLO', r.plot()); cv2.waitKey(0)`, right:`plt.imshow(r.plot()[:, :, ::-1]); plt.axis('off'); plt.show()`, why:`Colab has no display window, and opencv-python-headless has no GUI at all. Use Matplotlib (convert BGR → RGB).` }] },
    { type:'resources', items:[{ title:`Ultralytics YOLO26`, url:`https://docs.ultralytics.com/models/yolo26/`, kind:`Docs` }, { title:`You Only Look Once (YOLO v1)`, url:`https://arxiv.org/abs/1506.02640`, kind:`Paper` }] }
  ]
};

L['cv-w4-l4'] = {
  colab: 'assets/notebooks/cv/week-4.ipynb',
  title: 'SSD & RetinaNet — Focal Loss & Feature Pyramid Networks',
  sections: [
    { type: 'text', body: `<h2>SSD — Single Shot MultiBox Detector (2016)</h2>
<p>SSD produces detections from multiple feature maps at different scales within a single forward pass. Each feature map cell predicts boxes with multiple default (anchor) aspect ratios. The key improvement over YOLO v1: by using shallow feature maps for large objects and deep maps for small objects, SSD handles multi-scale objects better. Speed: ~59 FPS on a Titan X.</p>
<h3>The Class Imbalance Problem</h3>
<p>Single-stage detectors evaluate thousands of anchor boxes per image, but only a handful correspond to actual objects. The vast majority are "easy negatives" (background). Training on all anchors equally is dominated by these easy negatives — the model learns to predict background without learning to detect objects.</p>
<p>SSD addressed this with <em>Hard Negative Mining</em> (3:1 negative-to-positive ratio). RetinaNet (2017) solved it more elegantly with <strong>Focal Loss</strong>.</p>
<h3>Focal Loss</h3>
<p>FL(p_t) = −(1 − p_t)^γ · log(p_t), where γ (gamma, typically 2.0) is the focusing parameter. For well-classified easy examples p_t → 1, the factor (1 − p_t)^γ → 0, down-weighting their contribution. Hard examples remain near their standard cross-entropy loss. This automatically shifts training focus to hard examples without explicit sampling.</p>` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn.functional as F

def focal_loss(logits, targets, gamma=2.0, alpha=0.25):
    """
    logits: (N, C) raw class scores
    targets: (N,) integer class labels
    """
    ce   = F.cross_entropy(logits, targets, reduction='none')  # (N,)
    p_t  = torch.exp(-ce)                                       # probability of correct class
    loss = alpha * (1 - p_t) ** gamma * ce
    return loss.mean()

# Quick test
torch.manual_seed(0)
logits  = torch.randn(32, 10)
targets = torch.randint(0, 10, (32,))
print(focal_loss(logits, targets).item())`, out: `0.5841593146324158` },
    { type: 'text', body: `<h3>Feature Pyramid Network (FPN)</h3>
<p>FPN (Lin et al. 2017) adds a <em>top-down pathway</em> to a standard CNN backbone. High-level semantic feature maps (small, deep) are upsampled and merged with high-resolution spatial feature maps (large, shallow) via lateral connections. The result: multi-scale feature maps that are both semantically rich AND spatially precise — ideal for detecting objects at all sizes.</p>
<p>FPN is now used in almost every modern detector: Faster R-CNN + FPN, RetinaNet, YOLOv5/v8's neck (PANet variant of FPN), Mask R-CNN, DETR, and more.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/fpn.svg`, alt:`A feature pyramid: a bottom-up backbone, a top-down pathway and lateral connections giving predictions at three scales`, caption:`Small objects are found on the fine maps, large ones on the coarse maps.` },
    { type: 'code', lang: 'python', src: `import torch
from torchvision.models.detection import retinanet_resnet50_fpn, RetinaNet_ResNet50_FPN_Weights
from torchvision.io import read_image
from torchvision.transforms.v2.functional import to_dtype

weights = RetinaNet_ResNet50_FPN_Weights.COCO_V1
model = retinanet_resnet50_fpn(weights=weights).eval()

img = to_dtype(read_image('street.jpg'), torch.float32, scale=True)
with torch.no_grad():
    pred = model([img])[0]
for s, l in zip(pred['scores'][:5], pred['labels'][:5]):
    print(f"{weights.meta['categories'][l]:8s} {s:.3f}")`, out: `bus      0.921
person   0.818
person   0.753
person   0.736
person   0.532` },
    { type: 'tip', body: `RetinaNet with a ResNet-50-FPN backbone achieves ~36.4 mAP on COCO at 5 FPS. It is a strong, well-understood baseline for custom detection projects when you need higher accuracy than YOLO and can tolerate slower inference. Use it via torchvision's <code>retinanet_resnet50_fpn</code> — the focal loss is built into the loss head automatically.` },
    { type:'exercise', title:`How much does focal loss down-weight easy examples?`, hint:`For a correct-class probability p of 0.95 (easy), 0.6 and 0.1 (hard), compute cross-entropy −log p and focal loss −(1−p)^γ·log p for γ = 2, and the ratio focal / CE.`, solution:`import math
for p in [0.95, 0.6, 0.1]:
    ce = -math.log(p)
    fl = (1 - p) ** 2 * ce
    print(f'p={p:4.2f}  CE={ce:.4f}  focal={fl:.4f}  focal/CE={fl / ce:.4f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Feeding probabilities into focal loss`, wrong:`focal_loss(torch.softmax(logits, 1), targets)`, right:`focal_loss(logits, targets)    # raw logits`, why:`The loss applies cross-entropy (with its own softmax) inside.` }] },
    { type:'resources', items:[{ title:`Focal Loss for Dense Object Detection (RetinaNet)`, url:`https://arxiv.org/abs/1708.02002`, kind:`Paper` }, { title:`Feature Pyramid Networks for Object Detection`, url:`https://arxiv.org/abs/1612.03144`, kind:`Paper` }] }
  ]
};

L['cv-w4-l5'] = {
  colab: 'assets/notebooks/cv/week-4.ipynb',
  title: 'Evaluating Object Detectors — mAP & Precision-Recall Curves',
  sections: [
    { type: 'text', body: `<h2>Detection Evaluation Metrics</h2>
<p>Evaluating detection models is more complex than classification because both localisation accuracy and classification accuracy matter.</p>
<h3>Precision & Recall at a Threshold</h3>
<ul>
  <li>A detection is a <strong>True Positive (TP)</strong> if its IoU with a ground-truth box exceeds the threshold AND the class is correct AND that ground-truth box is not already matched.</li>
  <li>A detection with no matching GT box is a <strong>False Positive (FP)</strong>.</li>
  <li>A GT box with no matching detection is a <strong>False Negative (FN)</strong>.</li>
  <li>Precision = TP / (TP + FP); Recall = TP / (TP + FN).</li>
</ul>
<h3>Average Precision (AP)</h3>
<p>AP is the area under the Precision-Recall curve, computed by sorting detections by confidence score and sweeping the threshold. mAP = mean AP across all classes.</p>
<h3>COCO vs. VOC Metrics</h3>
<ul>
  <li><strong>PASCAL VOC</strong>: mAP@0.5 (IoU threshold = 0.5).</li>
  <li><strong>COCO</strong>: mAP@0.5:0.95 = average of mAP at IoU thresholds 0.5, 0.55, ..., 0.95. Harder — rewards precise localisation.</li>
  <li>COCO also reports AP_S, AP_M, AP_L (small/medium/large objects).</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/pr-curve.svg`, alt:`Detections sorted by confidence, building a precision-recall curve whose area is the AP`, caption:`AP summarises the whole curve; COCO averages it over ten IoU thresholds.` },
    { type: 'code', lang: 'python', src: `# pip install torchmetrics
from torchmetrics.detection.mean_ap import MeanAveragePrecision
import torch

metric = MeanAveragePrecision(iou_type='bbox', iou_thresholds=[0.5, 0.75])

# predictions and targets must be lists of dicts
preds = [{'boxes':  torch.tensor([[10,20,80,90],[150,50,200,120]],dtype=torch.float),
           'scores': torch.tensor([0.9, 0.7]),
           'labels': torch.tensor([0, 1])}]
target = [{'boxes':  torch.tensor([[12,22,82,92],[155,55,205,125]],dtype=torch.float),
            'labels': torch.tensor([0, 1])}]

metric.update(preds, target)
result = metric.compute()
print(f"mAP@0.5:   {result['map_50']:.4f}")
print(f"mAP@0.75:  {result['map_75']:.4f}")
print(f"mAP@.5:.95:{result['map']:.4f}")`, out: `mAP@0.5:   1.0000
mAP@0.75:  0.5000
mAP@.5:.95:0.7500` },
    { type: 'code', lang: 'python', src: `# --- Plot Precision-Recall curve manually ---
import numpy as np, matplotlib.pyplot as plt

def compute_pr_curve(all_scores, all_tp, total_gt):
    """Compute P-R curve across confidence thresholds."""
    order  = np.argsort(-all_scores)            # descending confidence
    tp_cum = np.cumsum(all_tp[order])
    fp_cum = np.cumsum(1 - all_tp[order])
    precision = tp_cum / (tp_cum + fp_cum + 1e-8)
    recall    = tp_cum / total_gt
    return precision, recall

# Example dummy data
scores = np.array([0.95, 0.87, 0.78, 0.65, 0.6, 0.5, 0.4])
tp     = np.array([1, 1, 0, 1, 0, 1, 0])
prec, rec = compute_pr_curve(scores, tp, total_gt=4)
ap = np.trapezoid(prec[::-1], rec[::-1])   # np.trapz in NumPy < 2.0
plt.plot(rec, prec, marker='.'); plt.xlabel('Recall'); plt.ylabel('Precision')
plt.title(f'PR Curve — AP = {ap:.3f}'); plt.show()` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w4-l5-1.webp', alt:'Chart: PR Curve — AP = -0.585', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `When comparing detectors, always report the same metric on the same benchmark dataset (COCO val2017 is standard). mAP@0.5:0.95 on COCO is the hardest and most informative. If your application is time-sensitive, always plot the speed-accuracy tradeoff (mAP vs. FPS) rather than reporting accuracy alone.` },
    { type: 'exercise', title: 'Compute mAP for YOLO26n on a small dataset', hint: `Run model.val(data='coco8.yaml') — Ultralytics downloads its 8-image COCO sample — and print mAP@0.5, mAP@0.5:0.95, precision and recall from metrics.box. With your own model, point data= at your data.yaml instead.`, solution: `from ultralytics import YOLO
model = YOLO('yolo26n.pt')                  # or 'runs/detect/custom_v1/weights/best.pt'
metrics = model.val(data='coco8.yaml', imgsz=640, batch=8, conf=0.001, iou=0.6, plots=False, verbose=False)
print(f"mAP@0.5:      {metrics.box.map50:.4f}")
print(f"mAP@0.5:0.95: {metrics.box.map:.4f}")
print(f"Precision:    {metrics.box.mp:.4f}")
print(f"Recall:       {metrics.box.mr:.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Evaluating mAP with a high confidence threshold`, wrong:`model.val(data='data.yaml', conf=0.5)`, right:`model.val(data='data.yaml', conf=0.001)`, why:`mAP integrates over all confidence levels; cutting low-confidence boxes truncates the PR curve and lowers mAP.` }] },
    { type:'resources', items:[{ title:`COCO detection evaluation`, url:`https://cocodataset.org/#detection-eval`, kind:`Docs` }, { title:`Mean Average Precision — TorchMetrics`, url:`https://lightning.ai/docs/torchmetrics/stable/detection/mean_average_precision.html`, kind:`Docs` }] }
  ]
};


/* ─── WEEK 5 — Segmentation ─────────────────────────────────────────────── */


L['cv-w4-quiz'] = {
  title: 'Week 4 Quiz — Object Detection',
  sections: [
    { type: 'text', body: '<h2>Week 4 Quiz — Object Detection</h2><p>Test your knowledge of boxes and IoU, two-stage and one-stage detectors, focal loss, FPN and detection metrics.</p>' }
  ]
};

L['cv-w5-l1'] = {
  colab: 'assets/notebooks/cv/week-5.ipynb',
  title: 'Semantic Segmentation — FCN & U-Net',
  sections: [
    { type: 'text', body: `<h2>Semantic Segmentation</h2>
<p>Semantic segmentation assigns a class label to <em>every pixel</em> in the image. Unlike detection, it gives dense predictions with no notion of individual instances — two adjacent cars of the same class get the same label colour.</p>
<h3>Fully Convolutional Networks (FCN)</h3>
<p>Long et al. (2015) replaced the fully-connected layers of VGG with 1×1 convolutions and added transposed convolutions (deconvolutions) to upsample back to input resolution. Skip connections from earlier layers improved boundary sharpness (FCN-8s uses stride-8 predictions from pool3 + pool4 + fc7).</p>
<h3>U-Net</h3>
<p>Ronneberger et al. (2015) introduced U-Net for biomedical image segmentation. The architecture: a contracting path (encoder, standard conv+pool), a bottleneck, and an expansive path (decoder) that uses transposed convolutions. Crucially, each decoder stage <strong>concatenates</strong> the corresponding encoder feature map — recovering fine spatial detail lost during downsampling. U-Net trains well on very small datasets (tens to hundreds of images) with augmentation.</p>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/unet.svg`, alt:`U-Net encoder, bottleneck and decoder joined by skip connections`, caption:`The skips carry fine detail back to the decoder.` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn as nn, torch.nn.functional as F

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_ch), nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_ch), nn.ReLU(inplace=True),
        )
    def forward(self, x): return self.net(x)

class UNet(nn.Module):
    def __init__(self, in_ch=3, num_classes=2, features=(64, 128, 256, 512)):
        super().__init__()
        self.downs = nn.ModuleList()
        ch = in_ch
        for f in features:                                   # encoder: 64 → 128 → 256 → 512
            self.downs.append(DoubleConv(ch, f)); ch = f
        self.pool = nn.MaxPool2d(2)
        self.bottleneck = DoubleConv(features[-1], features[-1] * 2)          # 1024 channels
        self.ups = nn.ModuleList()
        for f in reversed(features):                         # decoder: up-conv, then DoubleConv on [skip, up]
            self.ups.append(nn.ConvTranspose2d(f * 2, f, kernel_size=2, stride=2))
            self.ups.append(DoubleConv(f * 2, f))
        self.head = nn.Conv2d(features[0], num_classes, 1)

    def forward(self, x):
        skips = []
        for down in self.downs:
            x = down(x); skips.append(x); x = self.pool(x)
        x = self.bottleneck(x)
        for up, conv, skip in zip(self.ups[::2], self.ups[1::2], reversed(skips)):
            x = up(x)
            if x.shape[2:] != skip.shape[2:]:                # odd sizes: match the skip before concatenating
                x = F.interpolate(x, size=skip.shape[2:])
            x = conv(torch.cat([skip, x], dim=1))
        return self.head(x)

unet = UNet(in_ch=3, num_classes=2)
print('U-Net output:', tuple(unet(torch.randn(1, 3, 128, 128)).shape),
      f'| parameters: {sum(p.numel() for p in unet.parameters()) / 1e6:.1f}M')`, out: `U-Net output: (1, 2, 128, 128) | parameters: 31.0M` },
    { type: 'code', lang: 'python', src: `# --- Torchvision FCN (semantic segmentation, 21 Pascal VOC classes) ---
import torch, matplotlib.pyplot as plt
from torchvision.models.segmentation import fcn_resnet50, FCN_ResNet50_Weights
from torchvision.io import read_image

weights = FCN_ResNet50_Weights.COCO_WITH_VOC_LABELS_V1
model = fcn_resnet50(weights=weights).eval()
preprocess = weights.transforms()               # resize + ImageNet normalisation, as in training

img = read_image('street.jpg')
with torch.no_grad():
    out = model(preprocess(img).unsqueeze(0))['out']   # (1, 21, H, W) class scores
pred_mask = out.argmax(1).squeeze()                    # (H, W) class indices
names = weights.meta['categories']
for c in pred_mask.unique().tolist():
    print(f'{names[c]:12s} {(pred_mask == c).float().mean():.1%} of pixels')
plt.figure(figsize=(5, 6)); plt.imshow(pred_mask, cmap='tab20'); plt.axis('off'); plt.title('FCN class map'); plt.show()`, out: `__background__ 57.4% of pixels
bus          28.3% of pixels
person       13.1% of pixels
train        1.2% of pixels` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w5-l1-1.webp', alt:'Chart: FCN class map', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `U-Net's concatenation skip connections carry <em>location information</em> from encoder to decoder, not just gradients. This is why U-Net produces sharp, pixel-precise boundaries despite only being trained on tens of annotated images — the encoder preserves spatial detail that the decoder re-uses for fine boundary prediction.` },
    { type:'exercise', title:`Per-class IoU and mean IoU by hand`, hint:`Make a 3-class 'ground truth' map and a prediction that gets one region slightly wrong (NumPy arrays of class ids). Compute the IoU of every class and the mean IoU.`, solution:`import numpy as np
gt = np.zeros((100, 100), int); gt[20:60, 20:60] = 1; gt[70:95, 10:90] = 2
pred = np.zeros_like(gt); pred[25:65, 20:60] = 1; pred[70:95, 10:80] = 2        # box shifted, strip too short
ious = []
for c in range(3):
    inter = ((gt == c) & (pred == c)).sum(); union = ((gt == c) | (pred == c)).sum()
    ious.append(inter / union)
    print(f'class {c}: IoU = {ious[-1]:.3f}')
print(f'mean IoU = {np.mean(ious):.3f} | pixel accuracy = {(gt == pred).mean():.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Resizing a label mask with bilinear interpolation`, wrong:`mask = cv2.resize(mask, (256, 256))`, right:`mask = cv2.resize(mask, (256, 256), interpolation=cv2.INTER_NEAREST)`, why:`Interpolating class ids invents classes that don't exist (between 1 and 3 you get 2).` }] },
    { type:'resources', items:[{ title:`Fully Convolutional Networks for Semantic Segmentation`, url:`https://arxiv.org/abs/1411.4038`, kind:`Paper` }, { title:`U-Net`, url:`https://arxiv.org/abs/1505.04597`, kind:`Paper` }] }
  ]
};

L['cv-w5-l2'] = {
  colab: 'assets/notebooks/cv/week-5.ipynb',
  title: 'Instance Segmentation — Mask R-CNN',
  sections: [
    { type: 'text', body: `<h2>Instance vs Semantic Segmentation</h2>
<p>Semantic segmentation labels pixels with a class; it cannot distinguish two adjacent objects of the same class. <strong>Instance segmentation</strong> produces a separate binary mask for each detected object instance, combined with a class label and bounding box. Five cars → five distinct masks.</p>
<h3>Mask R-CNN (He et al. 2017)</h3>
<p>Mask R-CNN extends Faster R-CNN with a third parallel head that predicts a binary mask for each RoI. Architecture additions:</p>
<ul>
  <li><strong>RoI Align</strong> — replaces RoI Pooling; uses bilinear interpolation instead of quantisation, preserving precise spatial correspondence critical for mask prediction.</li>
  <li><strong>Mask head</strong> — a small fully-convolutional network (FCN) applied per RoI to predict a K×K binary mask for each of the C classes. The mask for the predicted class is selected at inference.</li>
</ul>
<p>Key insight: the mask head predicts masks for ALL classes, but only the class predicted by the classification head is used. This decouples mask and class predictions, improving both.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/mask-rcnn.svg`, alt:`Mask R-CNN adds a mask head next to the class and box heads, fed by RoI Align`, caption:`One extra small branch turns a detector into an instance segmenter.` },
    { type: 'code', lang: 'python', src: `import torch
from torchvision.models.detection import maskrcnn_resnet50_fpn, MaskRCNN_ResNet50_FPN_Weights
from torchvision.io import read_image
from torchvision.transforms.v2.functional import to_dtype

weights = MaskRCNN_ResNet50_FPN_Weights.COCO_V1
model = maskrcnn_resnet50_fpn(weights=weights).eval()

img = read_image('street.jpg')
img_f = to_dtype(img, torch.float32, scale=True)

with torch.no_grad():
    pred = model([img_f])[0]

# Filter by confidence
keep   = pred['scores'] > 0.7
boxes  = pred['boxes'][keep]    # (N, 4)
labels = pred['labels'][keep]   # (N,)
masks  = pred['masks'][keep]    # (N, 1, H, W) — probabilities
binary_masks = (masks > 0.5).squeeze(1)   # (N, H, W) bool
print(f'{len(boxes)} instances:', [weights.meta['categories'][l] for l in labels])
print('mask pixels per instance:', binary_masks.sum(dim=(1, 2)).tolist())`, out: `5 instances: ['person', 'person', 'bus', 'person', 'person']
mask pixels per instance: [33818, 49013, 255120, 21486, 9817]` },
    { type: 'code', lang: 'python', src: `import numpy as np, cv2, matplotlib.pyplot as plt

COCO_NAMES = weights.meta['categories']        # the 91 COCO category names, '__background__' first

def draw_instances(image_np, boxes, labels, masks, scores):
    out = image_np.copy()
    rng = np.random.default_rng(0)
    for box, lbl, msk, score in zip(boxes, labels, masks, scores):
        col = rng.integers(0, 255, 3)
        out[msk] = (out[msk] * 0.5 + col * 0.5).astype(np.uint8)       # tint the mask
        x1, y1, x2, y2 = box.int().tolist()
        cv2.rectangle(out, (x1, y1), (x2, y2), col.tolist(), 2)
        cv2.putText(out, f'{COCO_NAMES[lbl]} {score:.2f}', (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, col.tolist(), 2)
    return out

image_np = img.permute(1, 2, 0).numpy().copy()     # (H, W, 3) RGB
vis = draw_instances(image_np, boxes, labels, binary_masks.numpy(), pred['scores'][keep])
plt.figure(figsize=(6, 8)); plt.imshow(vis); plt.axis('off'); plt.title('Mask R-CNN instances'); plt.show()` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w5-l2-1.webp', alt:'Chart: Mask R-CNN instances', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `RoI Align matters significantly for mask quality. With RoI Pooling, features are misaligned by up to half a cell due to quantisation — masks look blocky, especially for small objects. RoI Align fixes this at the cost of slightly more computation, improving mask AP by 3–4 points on COCO.` },
    { type:'exercise', title:`How much of the photo is people?`, hint:`Run Mask R-CNN on street.jpg, keep 'person' instances with score > 0.7, and print each person's mask area in pixels and the share of the image covered by people.`, solution:`import torch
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
print(f'people cover {masks.any(0).float().mean():.1%} of the image')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using mask probabilities as masks`, wrong:`area = pred['masks'][i].sum()`, right:`area = (pred['masks'][i, 0] > 0.5).sum()`, why:`Mask R-CNN returns per-pixel probabilities; threshold them before measuring or drawing.` }] },
    { type:'resources', items:[{ title:`Mask R-CNN`, url:`https://arxiv.org/abs/1703.06870`, kind:`Paper` }] }
  ]
};

L['cv-w5-l3'] = {
  colab: 'assets/notebooks/cv/week-5.ipynb',
  title: 'Panoptic Segmentation',
  sections: [
    { type: 'text', body: `<h2>Panoptic Segmentation</h2>
<p>Proposed by Kirillov et al. (2018), panoptic segmentation unifies semantic and instance segmentation into a single output format: every pixel gets both a <strong>semantic class</strong> and an <strong>instance ID</strong>.</p>
<ul>
  <li><strong>"Things"</strong> — countable objects (person, car, dog): assigned unique per-instance IDs.</li>
  <li><strong>"Stuff"</strong> — amorphous regions (sky, road, grass): assigned class label only, instance ID = 0.</li>
</ul>
<p>The evaluation metric is <strong>Panoptic Quality (PQ)</strong>:</p>
<pre>PQ = (TP / (TP + 0.5·FP + 0.5·FN)) × (Σ IoU(p,g) / |TP|)</pre>
<p>PQ = recognition quality × segmentation quality. It can be decomposed into PQ_Things and PQ_Stuff.</p>
<h3>Architectures</h3>
<ul>
  <li><strong>Panoptic FPN</strong> — Adds a semantic segmentation head to Mask R-CNN's FPN; merges instance and semantic predictions via a merge module.</li>
  <li><strong>Panoptic-DeepLab</strong> — Separate dual-ASPP encoder; instance branch uses object centre heatmap prediction, no region proposals.</li>
  <li><strong>Mask2Former</strong> (2022) — Transformer-based; unified query-based architecture handles semantic, instance, and panoptic with the same model by changing the output format.</li>
</ul>` },
    { type: 'code', lang: 'python', src: `# --- Panoptic segmentation with Mask2Former (Hugging Face transformers) ---
import torch, matplotlib.pyplot as plt
from PIL import Image
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation

ckpt = 'facebook/mask2former-swin-tiny-coco-panoptic'
processor = AutoImageProcessor.from_pretrained(ckpt)
model = Mask2FormerForUniversalSegmentation.from_pretrained(ckpt).eval()

image = Image.open('street.jpg').convert('RGB')
with torch.no_grad():
    outputs = model(**processor(images=image, return_tensors='pt'))
result = processor.post_process_panoptic_segmentation(outputs, target_sizes=[image.size[::-1]])[0]
seg, segments = result['segmentation'], result['segments_info']

for s in segments:
    name = model.config.id2label[s['label_id']]
    kind = 'thing' if s['label_id'] < 80 else 'stuff'        # COCO panoptic: 80 things, 53 stuff
    print(f"id {s['id']:2d}  {name:16s} {kind}  {(seg == s['id']).float().mean():.1%} of pixels")
plt.figure(figsize=(5, 6)); plt.imshow(seg, cmap='tab20'); plt.axis('off'); plt.title('Panoptic segments'); plt.show()`, out: `id  1  person           thing  1.3% of pixels
id  2  building-other-merged stuff  19.4% of pixels
id  3  handbag          thing  0.3% of pixels
id  4  tree-merged      stuff  4.8% of pixels
id  5  bus              thing  29.9% of pixels
id  6  car              thing  1.0% of pixels
id  7  person           thing  3.7% of pixels
id  8  person           thing  2.4% of pixels
id  9  pavement-merged  stuff  30.7% of pixels
id 10  person           thing  5.6% of pixels
id 11  handbag          thing  0.2% of pixels` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w5-l3-0.webp', alt:'Chart: Panoptic segments', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `Mask2Former reaches 57.8 PQ on COCO with a Swin-L backbone and is available in the <code>transformers</code> library (used above — the Swin-T version runs even on a CPU). Detectron2, the older Meta toolkit, is in maintenance mode and hard to install on Colab. For faster inference, Panoptic-DeepLab is a good compromise.` },
    { type:'exercise', title:`Compute Panoptic Quality by hand`, hint:`Given matched segment IoUs [0.9, 0.75, 0.6] (true positives), 1 false positive and 2 false negatives, compute segmentation quality (SQ), recognition quality (RQ) and PQ = SQ × RQ.`, solution:`tp_ious, fp, fn = [0.9, 0.75, 0.6], 1, 2
sq = sum(tp_ious) / len(tp_ious)                       # how well matched segments overlap
rq = len(tp_ious) / (len(tp_ious) + 0.5 * fp + 0.5 * fn)  # an F1-style detection score
print(f'SQ = {sq:.3f} | RQ = {rq:.3f} | PQ = {sq * rq:.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Treating 'stuff' like countable objects`, wrong:`count = len([s for s in segments if s['label'] == 'road'])`, right:`# 'stuff' classes (road, sky, grass) have one segment per class, not instances`, why:`Panoptic output gives instance ids only to things; stuff regions are merged per class.` }] },
    { type:'resources', items:[{ title:`Panoptic Segmentation`, url:`https://arxiv.org/abs/1801.00868`, kind:`Paper` }, { title:`Mask2Former — Transformers docs`, url:`https://huggingface.co/docs/transformers/model_doc/mask2former`, kind:`Docs` }] }
  ]
};

L['cv-w5-l4'] = {
  colab: 'assets/notebooks/cv/week-5.ipynb',
  title: 'Medical Image Analysis with U-Net',
  sections: [
    { type: 'text', body: `<h2>Medical Imaging Challenges</h2>
<p>Medical CV differs from natural image CV in several key ways:</p>
<ul>
  <li><strong>Small datasets</strong> — annotation requires expert radiologists; thousands of images is considered large.</li>
  <li><strong>Class imbalance</strong> — lesions and tumours are tiny relative to surrounding tissue; background overwhelmingly dominates.</li>
  <li><strong>3D data</strong> — CT/MRI scans are volumetric; 2D slice-by-slice or full 3D convolutions are both valid approaches.</li>
  <li><strong>Modalities</strong> — X-ray, CT (Hounsfield units), MRI (T1/T2 weighting), histopathology (H&E staining), ultrasound.</li>
  <li><strong>Regulatory constraints</strong> — model interpretability and uncertainty quantification are often required.</li>
</ul>
<h3>Common Tasks</h3>
<ul>
  <li>Organ segmentation (liver, lung, kidney) from CT.</li>
  <li>Tumour/lesion detection and segmentation.</li>
  <li>Cell counting from microscopy images.</li>
  <li>Retinal vessel segmentation from fundus images.</li>
  <li>Chest X-ray classification (pneumonia, COVID, nodules).</li>
</ul>` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn as nn

# --- Dice Loss (better than BCE for imbalanced segmentation) ---
class DiceLoss(nn.Module):
    def __init__(self, smooth=1.0):
        super().__init__()
        self.smooth = smooth

    def forward(self, logits, targets):
        probs = torch.sigmoid(logits)
        probs   = probs.view(-1)
        targets = targets.view(-1)
        intersection = (probs * targets).sum()
        return 1 - (2 * intersection + self.smooth) / \\
                    (probs.sum() + targets.sum() + self.smooth)

# --- Combined BCE + Dice ---
class BCEDiceLoss(nn.Module):
    def __init__(self, alpha=0.5):
        super().__init__()
        self.alpha = alpha
        self.bce  = nn.BCEWithLogitsLoss()
        self.dice = DiceLoss()

    def forward(self, logits, targets):
        return self.alpha * self.bce(logits, targets.float()) + \\
               (1 - self.alpha) * self.dice(logits, targets.float())` },
    { type:'figure', src:`assets/lessons/cv/charts/dice-hd95.webp`, alt:`A true lesion and a slightly smaller, shifted prediction: Dice 0.847, HD95 6.0 pixels`, caption:`The two metrics from the code below on this example: Dice for overlap, HD95 for boundary distance.` },
    { type: 'code', lang: 'python', src: `# --- Evaluation metrics for medical segmentation ---
import numpy as np
from scipy.spatial import cKDTree

def dice_coefficient(pred_mask, gt_mask, smooth=1e-6):
    pred, gt = pred_mask.astype(bool), gt_mask.astype(bool)
    return (2 * (pred & gt).sum() + smooth) / (pred.sum() + gt.sum() + smooth)

def hd95(pred, gt):
    """95th-percentile symmetric Hausdorff distance between two masks' boundary pixels (in pixels)."""
    from scipy.ndimage import binary_erosion
    edge = lambda m: np.argwhere(m & ~binary_erosion(m))
    p, g = edge(pred.astype(bool)), edge(gt.astype(bool))
    if len(p) == 0 or len(g) == 0:
        return float('inf')
    d_pg = cKDTree(g).query(p)[0]          # each predicted boundary point → nearest true one
    d_gp = cKDTree(p).query(g)[0]
    return float(np.percentile(np.concatenate([d_pg, d_gp]), 95))

# A "lesion" (circle) and a prediction shifted 4 px right and slightly too small
yy, xx = np.mgrid[:128, :128]
gt   = (yy - 64) ** 2 + (xx - 64) ** 2 < 20 ** 2
pred = (yy - 64) ** 2 + (xx - 68) ** 2 < 18 ** 2
print(f'Dice: {dice_coefficient(pred, gt):.3f} | HD95: {hd95(pred, gt):.1f} px')`, out: `Dice: 0.847 | HD95: 6.0 px` },
    { type: 'tip', body: `Always use <strong>Dice coefficient</strong> (not pixel accuracy) as your primary metric for medical segmentation. Pixel accuracy is misleading with severe class imbalance — a model predicting all-background achieves 99%+ accuracy on a dataset where lesions cover 1% of pixels, yet it is useless clinically.` },
    { type:'exercise', title:`Why pixel accuracy lies on small lesions`, hint:`Make a 256×256 mask with a small circular lesion (radius 15). Score an empty prediction and a prediction shifted by 8 px with pixel accuracy and Dice.`, solution:`import numpy as np
yy, xx = np.mgrid[:256, :256]
gt = (yy - 128) ** 2 + (xx - 128) ** 2 < 15 ** 2
shifted = (yy - 128) ** 2 + (xx - 136) ** 2 < 15 ** 2
dice = lambda p, g: 2 * (p & g).sum() / (p.sum() + g.sum() + 1e-9)
print(f'lesion covers {gt.mean():.2%} of the image')
for name, p in [('empty', np.zeros_like(gt)), ('shifted 8 px', shifted)]:
    print(f'{name:12s} pixel accuracy {(p == gt).mean():.4f} | Dice {dice(p, gt):.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Reporting pixel accuracy for small lesions`, wrong:`print((pred == gt).mean())        # 0.99 for an empty prediction`, right:`print(dice(pred, gt))             # 0.0 for an empty prediction`, why:`When the lesion is 1% of the image, predicting nothing scores 99% accuracy. Report Dice (and HD95).` }] },
    { type:'resources', items:[{ title:`MONAI — medical imaging with PyTorch`, url:`https://github.com/Project-MONAI/MONAI`, kind:`Library` }, { title:`Metrics Reloaded: recommendations for image analysis validation`, url:`https://arxiv.org/abs/2206.01653`, kind:`Paper` }] }
  ]
};

L['cv-w5-l5'] = {
  colab: 'assets/notebooks/cv/week-5.ipynb',
  title: 'Video Segmentation & Temporal Consistency',
  sections: [
    { type: 'text', body: `<h2>Segmenting Video</h2>
<p>Video segmentation extends image segmentation to temporal sequences. The added challenge: maintaining temporal consistency — the mask for an object should not flicker frame-to-frame.</p>
<h3>Task Taxonomy</h3>
<ul>
  <li><strong>Video Object Segmentation (VOS)</strong> — propagate a mask given in frame 1 through the rest of the video. Two subtypes: semi-supervised (mask provided at frame 1), unsupervised (discover objects automatically).</li>
  <li><strong>Video Instance Segmentation (VIS)</strong> — detect, segment, and track object instances simultaneously across frames. Benchmark: YouTube-VIS.</li>
  <li><strong>Streaming panoptic segmentation</strong> — dense, per-frame panoptic output with temporal consistency.</li>
</ul>
<h3>Approaches</h3>
<ul>
  <li><strong>Per-frame + tracking</strong> — run image segmentation per frame; match masks across frames by IoU or appearance embedding. Simple but flickers.</li>
  <li><strong>Feature-memory methods (STCN, XMem)</strong> — store a memory of past frame features; use attention to look up relevant memory features for current frame segmentation. State-of-the-art for VOS.</li>
  <li><strong>Optical flow warping</strong> — propagate the previous mask using estimated optical flow to initialise the current-frame segmentation.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/charts/segmentation-flicker.webp`, alt:`People segmented per frame of the street video: the count jumps between 1 and 3 although the scene changes smoothly`, caption:`YOLO26n-seg run frame by frame on street.mp4 — this is the flicker that memory-based video models fix.` },
    { type: 'code', lang: 'python', src: `import cv2, torch
from torchvision.models.detection import maskrcnn_resnet50_fpn, MaskRCNN_ResNet50_FPN_Weights
from torchvision.transforms.v2.functional import to_dtype

# --- Simple per-frame instance segmentation on a video ---
model = maskrcnn_resnet50_fpn(weights=MaskRCNN_ResNet50_FPN_Weights.COCO_V1).eval()

cap = cv2.VideoCapture('street.mp4')
fps = cap.get(cv2.CAP_PROP_FPS)
size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
out_writer = cv2.VideoWriter('output.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
torch.manual_seed(0)
counts, i = [], 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    i += 1
    if i % 6:                       # every 6th frame keeps this quick on a CPU
        continue
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)          # the model was trained on RGB
    img_t = to_dtype(torch.from_numpy(rgb).permute(2, 0, 1), torch.float32, scale=True)
    with torch.no_grad():
        pred = model([img_t])[0]
    masks = pred['masks'][pred['scores'] > 0.6].squeeze(1) > 0.5   # bool (N, H, W)
    counts.append(len(masks))
    for mask in masks:              # colour each instance
        colour = torch.randint(0, 255, (3,)).numpy()
        frame[mask.numpy()] = (frame[mask.numpy()] * 0.5 + colour * 0.5).astype('uint8')
    out_writer.write(frame)
cap.release(); out_writer.release()
print(f'{len(counts)} frames segmented; instances per frame: {counts}')`, out: `8 frames segmented; instances per frame: [4, 3, 4, 3, 3, 2, 2, 3]` },
    { type: 'tip', body: `For video segmentation with temporal consistency, start with <strong>SAM 2</strong> (Meta, 2024): click or box an object in one frame and it propagates the mask through the video using a memory of past frames. Memory-based models such as <strong>XMem</strong> (Cheng & Schwing 2022) use the same idea.` },
    { type:'exercise', title:`Does the segmentation flicker?`, hint:`Run yolo26n-seg.pt on every frame of street.mp4, record the number of 'person' masks per frame, and report the mean, standard deviation and how often the count changes between frames.`, solution:`import numpy as np
from ultralytics import YOLO
model = YOLO('yolo26n-seg.pt')
counts = [int((r.boxes.cls == 0).sum()) for r in model('street.mp4', stream=True, conf=0.4, verbose=False)]
changes = sum(a != b for a, b in zip(counts, counts[1:]))
print(f'{len(counts)} frames | people per frame mean {np.mean(counts):.2f}, std {np.std(counts):.2f}')
print(f'count changes between consecutive frames: {changes} times')` },
    { type:'mistakes', lang:`python`, items:[{ title:`BGR frames into an RGB model`, wrong:`img_t = torch.from_numpy(frame).permute(2, 0, 1)`, right:`img_t = torch.from_numpy(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)`, why:`cv2.VideoCapture returns BGR frames; torchvision models were trained on RGB.` }] },
    { type:'resources', items:[{ title:`SAM 2: Segment Anything in Images and Videos`, url:`https://arxiv.org/abs/2408.00714`, kind:`Paper` }, { title:`XMem: Long-Term Video Object Segmentation`, url:`https://arxiv.org/abs/2207.07115`, kind:`Paper` }] }
  ]
};

/* ─── WEEK 6 — Generative Models & Vision Transformers ──────────────────── */


L['cv-w5-quiz'] = {
  title: 'Week 5 Quiz — Segmentation',
  sections: [
    { type: 'text', body: '<h2>Week 5 Quiz — Segmentation</h2><p>Test your knowledge of semantic, instance and panoptic segmentation, medical imaging metrics and video segmentation.</p>' }
  ]
};

L['cv-w6-l1'] = {
  colab: 'assets/notebooks/cv/week-6.ipynb',
  title: 'Autoencoders — Image Compression & Denoising',
  sections: [
    { type: 'text', body: `<h2>Autoencoders</h2>
<p>An autoencoder learns to compress an input into a low-dimensional <em>latent code</em> (encoder) and then reconstruct it back to the original size (decoder). By forcing information through a bottleneck, it learns a compact representation of the data distribution.</p>
<p><strong>Applications:</strong></p>
<ul>
  <li><strong>Dimensionality reduction</strong> — non-linear alternative to PCA.</li>
  <li><strong>Denoising</strong> — train on noisy→clean pairs; the bottleneck forces the model to learn noise-free structure.</li>
  <li><strong>Anomaly detection</strong> — train on normal images; high reconstruction error flags anomalies.</li>
  <li><strong>Pretraining</strong> — masked autoencoders (MAE, He et al. 2022) pretrain ViT at scale.</li>
</ul>
<h3>Variational Autoencoder (VAE)</h3>
<p>The encoder outputs parameters (μ, σ) of a Gaussian distribution instead of a single point. The latent code is sampled as z = μ + σ·ε (ε ~ N(0,I)) — the reparameterisation trick makes this differentiable. A <strong>KL divergence</strong> regularisation term keeps the latent space close to N(0,I), ensuring it is smooth and interpolatable for generation.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/autoencoder.svg`, alt:`Encoder layers shrink the input to a small latent code; decoder layers rebuild it`, caption:`A VAE adds the KL term so the latent space can be sampled.` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn as nn, torch.nn.functional as F

class VAE(nn.Module):
    def __init__(self, latent_dim=128):
        super().__init__()
        # Encoder
        self.enc = nn.Sequential(
            nn.Conv2d(3, 32, 4, 2, 1), nn.ReLU(),   # /2
            nn.Conv2d(32, 64, 4, 2, 1), nn.ReLU(),  # /4
            nn.Conv2d(64, 128, 4, 2, 1), nn.ReLU(), # /8
            nn.Flatten()
        )
        self.fc_mu  = nn.Linear(128*28*28, latent_dim)
        self.fc_var = nn.Linear(128*28*28, latent_dim)

        # Decoder
        self.fc_d   = nn.Linear(latent_dim, 128*28*28)
        self.dec    = nn.Sequential(
            nn.Unflatten(1, (128, 28, 28)),
            nn.ConvTranspose2d(128, 64, 4, 2, 1), nn.ReLU(),
            nn.ConvTranspose2d(64, 32, 4, 2, 1),  nn.ReLU(),
            nn.ConvTranspose2d(32, 3,  4, 2, 1),  nn.Sigmoid(),
        )

    def encode(self, x):
        h = self.enc(x)
        return self.fc_mu(h), self.fc_var(h)

    def reparameterise(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        return mu + std * torch.randn_like(std)

    def forward(self, x):
        mu, logvar = self.encode(x)
        z   = self.reparameterise(mu, logvar)
        out = self.dec(self.fc_d(z))
        return out, mu, logvar

def vae_loss(recon, x, mu, logvar, beta=1.0):
    recon_loss = F.binary_cross_entropy(recon, x, reduction='sum')
    kl = -0.5 * torch.sum(1 + logvar - mu**2 - logvar.exp())
    return recon_loss + beta * kl

torch.manual_seed(0)
vae = VAE()
x = torch.rand(2, 3, 224, 224)                  # the encoder halves 224 three times → 28×28
recon, mu, logvar = vae(x)
print('recon', tuple(recon.shape), '| mu', tuple(mu.shape), f'| loss per image {vae_loss(recon, x, mu, logvar).item() / 2:,.0f}')`, out: `recon (2, 3, 224, 224) | mu (2, 128) | loss per image 104,487` },
    { type: 'tip', body: `β-VAE (Higgins et al. 2017) uses β > 1 to up-weight the KL term, encouraging better disentanglement of latent factors. A β of 4–10 produces latent dimensions that each independently control interpretable factors (e.g. one dimension controls pose, another controls lighting). Start with β=1 (standard VAE) and increase if you need disentanglement.` },
    { type:'exercise', title:`A denoising autoencoder on MNIST`, hint:`Train a small convolutional autoencoder for one epoch to map noisy MNIST digits (Gaussian noise, σ=0.5) back to clean ones. Report the PSNR of the noisy input and of the output on 1,000 test digits.`, solution:`import torch, torch.nn as nn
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
    print(f'PSNR noisy input: {psnr(noisy_test, test_x):.1f} dB | after the autoencoder: {psnr(ae(noisy_test), test_x):.1f} dB')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting the KL term`, wrong:`loss = F.mse_loss(recon, x)`, right:`loss = recon_loss + beta * kl`, why:`Without the KL term a VAE is a plain autoencoder: its latent space has holes and sampling gives garbage.` }] },
    { type:'resources', items:[{ title:`Auto-Encoding Variational Bayes`, url:`https://arxiv.org/abs/1312.6114`, kind:`Paper` }, { title:`Masked Autoencoders Are Scalable Vision Learners`, url:`https://arxiv.org/abs/2111.06377`, kind:`Paper` }] }
  ]
};

L['cv-w6-l2'] = {
  colab: 'assets/notebooks/cv/week-6.ipynb',
  title: 'Generative Adversarial Networks',
  sections: [
    { type: 'text', body: `<h2>GAN Framework</h2>
<p>Goodfellow et al. (2014) introduced GANs as a two-player minimax game:</p>
<ul>
  <li><strong>Generator G</strong> — takes random noise z ~ N(0,I) and produces a fake image G(z). Goal: fool D.</li>
  <li><strong>Discriminator D</strong> — binary classifier; outputs P(real | image). Goal: distinguish real from fake.</li>
</ul>
<p>Objective: min_G max_D [ E[log D(x)] + E[log(1 − D(G(z)))] ]</p>
<p>At Nash equilibrium, G produces samples indistinguishable from the real data distribution, and D outputs 0.5 everywhere.</p>
<h3>Key Challenges</h3>
<ul>
  <li><strong>Mode collapse</strong> — G finds a small set of outputs that fool D; drops diversity.</li>
  <li><strong>Training instability</strong> — adversarial loss can oscillate; both networks must advance together.</li>
  <li><strong>Vanishing gradient</strong> — when D is too strong early on, G's gradients vanish.</li>
</ul>
<h3>Improvements: DCGAN, WGAN, StyleGAN</h3>
<ul>
  <li><strong>DCGAN</strong> — BatchNorm in G and D; no pooling layers; ReLU in G, LeakyReLU in D; stabilises training significantly.</li>
  <li><strong>WGAN / WGAN-GP</strong> — replaces JS divergence with Wasserstein distance; gradient penalty enforces the Lipschitz constraint; trains far more stably and greatly reduces mode collapse.</li>
  <li><strong>StyleGAN2</strong> — set the standard for face synthesis; mapping network → style codes → adaptive instance normalisation; can generate 1024×1024 photo-realistic faces.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/vae-gan.svg`, alt:`A VAE compared with a GAN: encoder–decoder with a sampled latent, versus generator and discriminator`, caption:`GANs give sharper images; the price is unstable training.` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn as nn

# --- DCGAN Generator ---
class Generator(nn.Module):
    def __init__(self, latent_dim=100, img_ch=3, features=64):
        super().__init__()
        self.net = nn.Sequential(
            # (latent_dim) → (features*8, 4, 4)
            nn.ConvTranspose2d(latent_dim, features*8, 4, 1, 0, bias=False),
            nn.BatchNorm2d(features*8), nn.ReLU(True),
            nn.ConvTranspose2d(features*8, features*4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(features*4), nn.ReLU(True),
            nn.ConvTranspose2d(features*4, features*2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(features*2), nn.ReLU(True),
            nn.ConvTranspose2d(features*2, features, 4, 2, 1, bias=False),
            nn.BatchNorm2d(features), nn.ReLU(True),
            nn.ConvTranspose2d(features, img_ch, 4, 2, 1, bias=False),
            nn.Tanh()                        # output in [-1, 1]
        )
    def forward(self, z): return self.net(z)

# --- DCGAN Discriminator ---
class Discriminator(nn.Module):
    def __init__(self, img_ch=3, features=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(img_ch, features, 4, 2, 1, bias=False), nn.LeakyReLU(0.2, True),
            nn.Conv2d(features, features*2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(features*2), nn.LeakyReLU(0.2, True),
            nn.Conv2d(features*2, features*4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(features*4), nn.LeakyReLU(0.2, True),
            nn.Conv2d(features*4, 1, 4, 1, 0, bias=False),
            nn.Sigmoid()
        )
    def forward(self, x): return self.net(x)

torch.manual_seed(0)
G, D = Generator(), Discriminator()
fake = G(torch.randn(4, 100, 1, 1))
print('G: noise (4,100,1,1) →', tuple(fake.shape), '| D on fake 32×32 crops →', tuple(D(fake[:, :, :32, :32]).shape))
print(f'G params {sum(p.numel() for p in G.parameters()) / 1e6:.1f}M | D params {sum(p.numel() for p in D.parameters()) / 1e6:.1f}M')`, out: `G: noise (4,100,1,1) → (4, 3, 64, 64) | D on fake 32×32 crops → (4, 1, 1, 1)
G params 3.6M | D params 0.7M` },
    { type: 'tip', body: `Monitor <strong>FID (Fréchet Inception Distance)</strong> during GAN training, not just loss curves. GAN losses are adversarial and don't monotonically decrease — loss curves are misleading. FID measures the distance between the real and fake image distributions in Inception feature space; lower is better. A decreasing FID confirms the generator is improving even when loss curves look noisy.` },
    { type:'exercise', title:`One DCGAN training step`, hint:`Build the lesson's DCGAN generator and discriminator, then run a single training step on a batch of 16 random 64×64 'real' images (scaled to [-1, 1]). Print the discriminator and generator losses and D's average score on real and fake images.`, solution:`import torch, torch.nn as nn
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
          f'D(real) {torch.sigmoid(D(real)).mean():.3f} | D(fake) {torch.sigmoid(D(fake)).mean():.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Generator outputs in [-1, 1], real images in [0, 1]`, wrong:`real = imgs          # ToTensor() gives [0, 1]`, right:`real = imgs * 2 - 1  # match the generator's Tanh range`, why:`The discriminator can tell real from fake by range alone, and the generator never learns.` }] },
    { type:'resources', items:[{ title:`DCGAN tutorial — PyTorch`, url:`https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html`, kind:`Tutorial` }, { title:`Improved Training of Wasserstein GANs (WGAN-GP)`, url:`https://arxiv.org/abs/1704.00028`, kind:`Paper` }] }
  ]
};

L['cv-w6-l3'] = {
  colab: 'assets/notebooks/cv/week-6.ipynb',
  title: 'Conditional GANs — Pix2Pix & CycleGAN',
  sections: [
    { type: 'text', body: `<h2>Conditional GANs</h2>
<p>Standard GANs generate samples from random noise — no control over output. Conditional GANs (cGAN) condition both G and D on additional information (class label, image, text), enabling controlled generation.</p>
<h3>Pix2Pix (Isola et al. 2017)</h3>
<p>Pix2Pix is an image-to-image translation framework using paired training data (e.g. semantic map → photo, sketch → photo, aerial → map). Generator: U-Net with skip connections. Discriminator: PatchGAN — classifies 70×70 overlapping patches as real/fake rather than the whole image, capturing local texture statistics. Loss = adversarial loss + λ·L1 loss (λ=100 ensures output is close to ground truth).</p>
<h3>CycleGAN (Zhu et al. 2017)</h3>
<p>CycleGAN enables unpaired image translation — no paired examples needed. Two generators (G: A→B, F: B→A) and two discriminators. The key is <strong>cycle-consistency loss</strong>: F(G(x)) ≈ x and G(F(y)) ≈ y. Without pairs, cycle-consistency acts as a self-supervision signal. Applications: horse ↔ zebra, summer ↔ winter, photo ↔ painting.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/cgan.svg`, alt:`Pix2Pix maps a sketch to a photo with paired data; CycleGAN maps horses to zebras and back without pairs`, caption:`Paired data → Pix2Pix. Only two collections → CycleGAN.` },
    { type: 'code', lang: 'python', src: `import torch, torch.nn as nn

# --- PatchGAN Discriminator ---
class PatchGANDiscriminator(nn.Module):
    def __init__(self, in_ch=6):   # 6 = concatenated input + target (3+3)
        super().__init__()
        def block(in_f, out_f, norm=True):
            layers = [nn.Conv2d(in_f, out_f, 4, 2, 1, bias=not norm)]
            if norm: layers.append(nn.InstanceNorm2d(out_f))
            layers.append(nn.LeakyReLU(0.2, True))
            return layers

        self.net = nn.Sequential(
            *block(in_ch, 64, norm=False),
            *block(64, 128), *block(128, 256), *block(256, 512),
            nn.Conv2d(512, 1, 4, 1, 1)    # single channel map of patch scores
        )
    def forward(self, x, y): return self.net(torch.cat([x, y], dim=1))

# --- Cycle-consistency loss ---
def cycle_loss(real_A, fake_B, G_BA, real_B, fake_A, G_AB, lambda_cyc=10):
    cycled_A = G_BA(fake_B)
    cycled_B = G_AB(fake_A)
    return lambda_cyc * (nn.L1Loss()(real_A, cycled_A) +
                         nn.L1Loss()(real_B, cycled_B))

D = PatchGANDiscriminator()
scores = D(torch.randn(1, 3, 256, 256), torch.randn(1, 3, 256, 256))
print('PatchGAN output for a 256×256 pair:', tuple(scores.shape), '— one real/fake score per 70×70 patch')`, out: `PatchGAN output for a 256×256 pair: (1, 1, 15, 15) — one real/fake score per 70×70 patch` },
    { type: 'tip', body: `CycleGAN works best when the source and target domains have similar structure. It struggles with tasks requiring shape change (horse→zebra works because shape is similar; cat→dog is harder). Use <strong>InstanceNorm</strong> in CycleGAN (not BatchNorm) — InstanceNorm normalises per image, which preserves content while allowing style variation, critical for image translation.` },
    { type:'exercise', title:`Why is it a 70×70 PatchGAN?`, hint:`Work backwards through the discriminator's layers (kernel 4; strides 2, 2, 2, 1, 1) with r = r·stride + (kernel − stride) to find the receptive field of one output score.`, solution:`layers = [(4, 2), (4, 2), (4, 2), (4, 1), (4, 1)]    # (kernel, stride) from input to output
r = 1
for k, s in reversed(layers):
    r = r * s + (k - s)
    print(f'after a k={k}, s={s} layer (going back): {r}×{r}')
print(f'each output score sees a {r}×{r} patch of the input')` },
    { type:'mistakes', lang:`python`, items:[{ title:`BatchNorm in a style-transfer generator`, wrong:`nn.BatchNorm2d(c)`, right:`nn.InstanceNorm2d(c)`, why:`Instance norm normalises each image separately, keeping one image's style from leaking into another.` }] },
    { type:'resources', items:[{ title:`Image-to-Image Translation with Conditional GANs (pix2pix)`, url:`https://arxiv.org/abs/1611.07004`, kind:`Paper` }, { title:`Unpaired Image-to-Image Translation (CycleGAN)`, url:`https://arxiv.org/abs/1703.10593`, kind:`Paper` }] }
  ]
};

L['cv-w6-l4'] = {
  colab: 'assets/notebooks/cv/week-6.ipynb',
  title: 'Vision Transformers — ViT & Swin Transformer',
  sections: [
    { type: 'text', body: `<h2>From NLP Transformers to Vision</h2>
<p>The Transformer architecture (Vaswani et al. 2017) uses <strong>self-attention</strong> to model dependencies between all pairs of positions in a sequence — unlike convolutions, which have a fixed local receptive field. ViT (Dosovitskiy et al. 2020) adapted transformers for images:</p>
<ol>
  <li>Split image into fixed-size patches (e.g. 16×16 pixels each).</li>
  <li>Project each patch to a D-dimensional embedding (patch embedding).</li>
  <li>Prepend a learnable [CLS] token.</li>
  <li>Add learnable position embeddings.</li>
  <li>Feed the sequence of (N_patches + 1) tokens through standard Transformer encoder blocks.</li>
  <li>Use the [CLS] token output for classification.</li>
</ol>
<p>With large-scale pretraining (JFT-300M), ViT-H/14 reaches 88.55% top-1 on ImageNet (ViT-L/16: 87.76%) — beating the best CNNs of the time. On smaller datasets, CNNs still win due to their translation equivariance inductive bias.</p>
<h3>Swin Transformer (2021)</h3>
<p>Swin replaces global self-attention (O(N²)) with <strong>shifted window attention</strong> — attention computed within local, non-overlapping windows of patches. Cross-window connections via shifted windows at alternate layers. Hierarchical design (patch merging) produces multi-scale feature maps, making Swin a drop-in backbone for dense prediction (detection, segmentation) tasks.</p>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/vit-patches.svg`, alt:`ViT cuts the image into patches, embeds them as tokens and runs a transformer encoder`, caption:`224×224 with 16×16 patches → 196 tokens + [CLS].` },
    { type: 'code', lang: 'python', src: `import timm, torch

# --- ViT pretrained from timm ---
vit = timm.create_model('vit_base_patch16_224', pretrained=True)
vit.eval()
x = torch.randn(2, 3, 224, 224)
print(vit(x).shape)    # (2, 1000) — ImageNet logits

# --- Fine-tune ViT on custom dataset ---
vit_ft = timm.create_model('vit_small_patch16_224', pretrained=True,
                             num_classes=5)   # replace head automatically
# Freeze patch embeddings and positional embeddings
for name, param in vit_ft.named_parameters():
    if 'patch_embed' in name or 'pos_embed' in name:
        param.requires_grad = False

optimizer = torch.optim.AdamW(
    filter(lambda p: p.requires_grad, vit_ft.parameters()),
    lr=1e-4, weight_decay=0.05)

# --- Swin Transformer ---
swin = timm.create_model('swin_tiny_patch4_window7_224', pretrained=True)
print(f"{sum(p.numel() for p in swin.parameters()) / 1e6:.1f}M params")`, out: `torch.Size([2, 1000])
28.3M params` },
    { type: 'code', lang: 'python', src: `# --- Attention rollout: which patches does the ViT use? ---
import torch, cv2, numpy as np, timm, matplotlib.pyplot as plt

model = timm.create_model('vit_base_patch16_224', pretrained=True).eval()
attentions = []
for block in model.blocks:
    block.attn.fused_attn = False          # make timm compute the attention matrix explicitly
    block.attn.attn_drop.register_forward_hook(lambda m, inp, out: attentions.append(out.detach()))

cfg = timm.data.resolve_data_config({}, model=model)
transform = timm.data.create_transform(**cfg)
from PIL import Image
image = Image.open('photo.jpg').convert('RGB')
with torch.no_grad():
    logits = model(transform(image).unsqueeze(0))
print('top class index:', logits.argmax().item(), '| attention maps captured:', len(attentions), tuple(attentions[0].shape))

# Rollout: average heads, add the residual path, multiply through the layers
rollout = torch.eye(attentions[0].shape[-1])
for attn in attentions:
    a = attn.mean(dim=1)[0]
    a = a + torch.eye(a.shape[0]); a = a / a.sum(dim=-1, keepdim=True)
    rollout = a @ rollout
cls_attention = rollout[0, 1:].reshape(14, 14).numpy()      # [CLS] → 196 patches
heat = cv2.resize(cls_attention / cls_attention.max(), image.size)
plt.figure(figsize=(9, 4.5))
plt.subplot(1, 2, 1); plt.imshow(image); plt.axis('off'); plt.title('Input')
plt.subplot(1, 2, 2); plt.imshow(image); plt.imshow(heat, cmap='jet', alpha=0.5); plt.axis('off'); plt.title('Attention rollout')
plt.tight_layout(); plt.show()`, out: `top class index: 812 | attention maps captured: 12 (1, 12, 197, 197)` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w6-l4-1.webp', alt:'Chart: Input / Attention rollout', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `ViT requires large datasets or strong augmentation (RandAugment, Mixup, CutMix) + weight decay regularisation to match CNN accuracy. If you fine-tune on fewer than ~5,000 images, always start from pretrained weights — DeiT (Data-efficient Image Transformers) showed how to train ViTs on ImageNet-1k alone with distillation and strong augmentation — or use Swin-T, whose local windows add a CNN-like bias.` },
    { type:'exercise', title:`Tokens and attention cost for different ViTs`, hint:`For 224px with 16px patches, 384px with 16px, 224px with 14px and 224px with 32px, print the number of patch tokens (+1 for [CLS]) and the size of one attention matrix. Then compare the parameters of timm's vit_small and vit_base.`, solution:`import timm
for img, patch in [(224, 16), (384, 16), (224, 14), (224, 32)]:
    n = (img // patch) ** 2 + 1
    print(f'{img}px / {patch}px patches: {n:4d} tokens → attention matrix {n}×{n} = {n * n:,} entries per head')
for name in ['vit_small_patch16_224', 'vit_base_patch16_224']:
    m = timm.create_model(name, pretrained=False)
    print(f'{name}: {sum(p.numel() for p in m.parameters()) / 1e6:.1f}M parameters')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Fine-tuning a ViT at a different image size without adjusting positions`, wrong:`timm.create_model('vit_base_patch16_224', pretrained=True)(x_384)`, right:`timm.create_model('vit_base_patch16_224', pretrained=True, img_size=384)   # interpolates the position embeddings`, why:`A 384px image has 576 patches; the 224px model has 196 position embeddings. timm resizes them when told the new size.` }] },
    { type:'resources', items:[{ title:`An Image is Worth 16x16 Words (ViT)`, url:`https://arxiv.org/abs/2010.11929`, kind:`Paper` }, { title:`Swin Transformer`, url:`https://arxiv.org/abs/2103.14030`, kind:`Paper` }, { title:`Quantifying Attention Flow in Transformers (attention rollout)`, url:`https://arxiv.org/abs/2005.00928`, kind:`Paper` }] }
  ]
};

L['cv-w6-l5'] = {
  colab: 'assets/notebooks/cv/week-6.ipynb',
  title: 'CLIP & Multimodal Vision-Language Models',
  sections: [
    { type: 'text', body: `<h2>CLIP — Contrastive Language-Image Pretraining</h2>
<p>Radford et al. (OpenAI, 2021) trained CLIP on 400M (image, text caption) pairs from the internet using contrastive learning. The model jointly trains an <strong>image encoder</strong> (ViT or ResNet) and a <strong>text encoder</strong> (Transformer) to maximise the cosine similarity of matching pairs while minimising similarity of non-matching pairs in a shared embedding space.</p>
<p><strong>Zero-shot classification</strong>: encode the image; encode text prompts like "a photo of a {class}"; find the text embedding with the highest cosine similarity to the image embedding. No fine-tuning needed on the new classes.</p>
<p>The largest CLIP (ViT-L/14 at 336 px) reaches 76.2% zero-shot top-1 on ImageNet — matching a supervised ResNet-50 without seeing a single ImageNet label. The ViT-B/32 model used below scores about 63%.</p>
<h3>Downstream Applications</h3>
<ul>
  <li><strong>DALL-E 2, Stable Diffusion</strong> — use CLIP encoders to guide image generation from text.</li>
  <li><strong>Grounding DINO</strong> — open-vocabulary object detection with a text encoder, in the same spirit as CLIP.</li>
  <li><strong>Segment Anything Model (SAM)</strong> — prompt-based segmentation.</li>
  <li><strong>LLaVA</strong> — a CLIP image encoder + a large language model = a vision-language chatbot.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/dl/diagrams/clip-matrix.svg`, alt:`CLIP's image–caption similarity matrix with matches on the diagonal`, caption:`Any label you can write becomes a classifier.` },
    { type: 'code', lang: 'bash', src: `pip install transformers   # already installed on Colab` },
    { type: 'code', lang: 'python', src: `import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

model = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval()
processor = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')

# --- Zero-shot image classification ---
image = Image.open('cat.jpg')
labels = ['a photo of a dog', 'a photo of a cat', 'a photo of a bird', 'a photo of a person']
with torch.no_grad():
    inputs = processor(text=labels, images=image, return_tensors='pt', padding=True)
    probs = model(**inputs).logits_per_image.softmax(dim=-1)[0]   # cosine similarity × 100, softmaxed
for label, p in zip(labels, probs):
    print(f'{label:20s} {p:.3f}')`, out: `a photo of a dog     0.004
a photo of a cat     0.992
a photo of a bird    0.001
a photo of a person  0.003` },
    { type: 'code', lang: 'python', src: `# --- CLIP for image search ---
def as_tensor(out):   # transformers 5 returns an output object; 4.x returns the tensor
    return out.pooler_output if hasattr(out, 'pooler_output') else out

def embed_images(paths):
    with torch.no_grad():
        feats = as_tensor(model.get_image_features(**processor(images=[Image.open(p).convert('RGB') for p in paths], return_tensors='pt')))
    return feats / feats.norm(dim=-1, keepdim=True)

def clip_search(query, db_features, names, top_k=3):
    with torch.no_grad():
        q = as_tensor(model.get_text_features(**processor(text=[query], return_tensors='pt', padding=True)))
    q = q / q.norm(dim=-1, keepdim=True)
    sims = (q @ db_features.T).squeeze(0)
    return [(names[i], round(sims[i].item(), 3)) for i in sims.topk(top_k).indices]

paths = ['photo.jpg', 'cat.jpg', 'clean.jpg', 'rocket.jpg', 'street.jpg', 'coins.jpg']
db = embed_images(paths)
for query in ['a rocket launch', 'a cup of coffee', 'people waiting for a bus']:
    print(f'{query:26s} →', clip_search(query, db, paths))`, out: `a rocket launch            → [('rocket.jpg', 0.262), ('photo.jpg', 0.19), ('cat.jpg', 0.172)]
a cup of coffee            → [('clean.jpg', 0.29), ('cat.jpg', 0.193), ('street.jpg', 0.187)]
people waiting for a bus   → [('street.jpg', 0.258), ('coins.jpg', 0.18), ('rocket.jpg', 0.161)]` },
    { type: 'tip', body: `CLIP's zero-shot performance is highly sensitive to prompt engineering. "a photo of a {class}" outperforms just "{class}". Use prompt ensembling — average embeddings across multiple prompt templates ("a photo of a {}.", "an image showing a {}.", "a {} in the scene.") to improve accuracy by 3–5% on classification benchmarks.` },
    { type:'exercise', title:`Prompt ensembling for zero-shot CLIP`, hint:`Classify cat.jpg against ['cat', 'dog', 'tiger', 'fox'] twice: with the single template 'a photo of a {}' and with the average text embedding over five templates. Compare the probability of 'cat'.`, solution:`import torch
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
        print(f'{name:20s}', {c: round(p.item(), 3) for c, p in zip(classes, probs)})` },
    { type:'mistakes', lang:`python`, items:[{ title:`Bare class names as CLIP prompts`, wrong:`labels = ['cat', 'dog']`, right:`labels = ['a photo of a cat', 'a photo of a dog']`, why:`CLIP was trained on captions; sentence-like prompts match that distribution and score better.` }] },
    { type:'resources', items:[{ title:`CLIP paper`, url:`https://arxiv.org/abs/2103.00020`, kind:`Paper` }, { title:`CLIP — Transformers docs`, url:`https://huggingface.co/docs/transformers/model_doc/clip`, kind:`Docs` }] }
  ]
};

/* ─── WEEK 7 — 3D Vision & Motion ───────────────────────────────────────── */


L['cv-w6-quiz'] = {
  title: 'Week 6 Quiz — Generative Models & Vision Transformers',
  sections: [
    { type: 'text', body: '<h2>Week 6 Quiz — Generative Models & Vision Transformers</h2><p>Test your knowledge of autoencoders, GANs, image-to-image translation, vision transformers and CLIP.</p>' }
  ]
};

L['cv-w7-l1'] = {
  colab: 'assets/notebooks/cv/week-7.ipynb',
  title: 'Depth Estimation — Stereo Vision & Monocular Depth',
  sections: [
    { type: 'text', body: `<h2>Recovering 3D from 2D</h2>
<p>Depth estimation recovers per-pixel distance from the camera, enabling 3D scene understanding. Two paradigms:</p>
<h3>Stereo Vision</h3>
<p>Uses two calibrated cameras separated by a known baseline B. By epipolar geometry, matching points in the left and right images differ only in their x-coordinate (after rectification). The <strong>disparity</strong> d = x_left − x_right encodes depth: depth Z = f·B/d, where f is the focal length.</p>
<p>Steps: stereo calibration → rectification (align image rows) → disparity computation (block matching or Semi-Global Matching) → depth from disparity.</p>
<h3>Monocular Depth Estimation</h3>
<p>Estimates depth from a single image using deep learning. Ill-posed problem — many 3D scenes project to the same 2D image. Deep networks learn prior knowledge about scene geometry. Key models: MiDaS (multi-dataset training, relative depth), DPT (Dense Prediction Transformer), and Depth Anything V2 (2024) — a strong zero-shot model, used in the code below.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/stereo-depth.svg`, alt:`Two cameras a baseline B apart see a point at different x positions; depth Z equals f times B over the disparity`, caption:`Near objects shift a lot between the views, far ones hardly at all.` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np, matplotlib.pyplot as plt

# --- Stereo disparity with SGBM on a rectified pair (Middlebury "motorcycle") ---
img_left  = cv2.imread('stereo_left.png',  cv2.IMREAD_GRAYSCALE)
img_right = cv2.imread('stereo_right.png', cv2.IMREAD_GRAYSCALE)

stereo = cv2.StereoSGBM_create(
    minDisparity=0, numDisparities=128,   # must be divisible by 16
    blockSize=5,
    P1=8 * 5 ** 2, P2=32 * 5 ** 2,        # smoothness penalties (8·b² and 32·b² for grey images)
    disp12MaxDiff=1, uniquenessRatio=10,
    speckleWindowSize=100, speckleRange=2)

disparity = stereo.compute(img_left, img_right).astype(np.float32) / 16.0   # SGBM returns 16 × disparity
valid = disparity > 0
print(f'valid pixels: {valid.mean():.1%} | disparity range {disparity[valid].min():.0f}–{disparity[valid].max():.0f} px')
# Depth Z = f·B / d — with f (pixels) and baseline B (metres) from your own calibration:
f_px, B_m = 718.856, 0.537                # KITTI's camera, as an example
depth = np.where(valid, f_px * B_m / np.maximum(disparity, 1e-6), 0)

plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1); plt.imshow(img_left, cmap='gray'); plt.axis('off'); plt.title('Left image')
plt.subplot(1, 2, 2); plt.imshow(np.where(valid, disparity, np.nan), cmap='magma'); plt.axis('off'); plt.title('SGBM disparity (bright = near)')
plt.tight_layout(); plt.show()`, out: `valid pixels: 78.9% | disparity range 1–127 px` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w7-l1-0.webp', alt:'Chart: Left image / SGBM disparity (bright = near)', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# --- Monocular depth with Depth Anything V2 (Hugging Face pipeline) ---
import numpy as np, matplotlib.pyplot as plt
from PIL import Image
from transformers import pipeline

depth_model = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')
image = Image.open('street.jpg')
out = depth_model(image)
rel = out['predicted_depth'].squeeze().numpy()      # relative inverse depth: bigger = closer
print(f'output {rel.shape} | relative depth range {rel.min():.2f} – {rel.max():.2f}')
plt.figure(figsize=(9, 6))
plt.subplot(1, 2, 1); plt.imshow(image); plt.axis('off'); plt.title('Input')
plt.subplot(1, 2, 2); plt.imshow(out['depth'], cmap='magma'); plt.axis('off'); plt.title('Depth Anything V2 (bright = near)')
plt.tight_layout(); plt.show()`, out: `output (1080, 810) | relative depth range 0.13 – 8.26` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w7-l1-1.webp', alt:'Chart: Input / Depth Anything V2 (bright = near)', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `MiDaS produces <em>relative</em> (inverse) depth — higher values mean closer objects but units are arbitrary. To convert to metric depth, you need scale and shift alignment against sparse LIDAR or stereo ground truth. <strong>Depth Anything V2</strong> outperforms MiDaS out of the box on most benchmarks, and also has fine-tuned versions that output metric depth for indoor and outdoor scenes.` },
    { type:'exercise', title:`Block size in stereo matching`, hint:`Compute SGBM disparity on the stereo pair with blockSize 3, 7 and 15 (set P1 = 8·b², P2 = 32·b²). Print the share of valid pixels and the median disparity for each.`, solution:`import cv2, numpy as np
L = cv2.imread('stereo_left.png', cv2.IMREAD_GRAYSCALE); R = cv2.imread('stereo_right.png', cv2.IMREAD_GRAYSCALE)
for b in [3, 7, 15]:
    sgbm = cv2.StereoSGBM_create(0, 128, b, P1=8 * b * b, P2=32 * b * b, uniquenessRatio=10, speckleWindowSize=100, speckleRange=2)
    d = sgbm.compute(L, R).astype(np.float32) / 16
    print(f'blockSize {b:2d}: valid {np.mean(d > 0):.1%} | median disparity {np.median(d[d > 0]):.1f} px')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting SGBM's fixed-point output`, wrong:`depth = f * B / stereo.compute(L, R)`, right:`disp = stereo.compute(L, R).astype(np.float32) / 16
depth = f * B / disp[disp > 0]`, why:`SGBM returns disparity × 16 as int16; dividing by the raw values gives depths 16× too small.` }] },
    { type:'resources', items:[{ title:`Depth map from stereo images — OpenCV`, url:`https://docs.opencv.org/4.x/dd/d53/tutorial_py_depthmap.html`, kind:`Tutorial` }, { title:`Depth Anything V2`, url:`https://arxiv.org/abs/2406.09414`, kind:`Paper` }] }
  ]
};

L['cv-w7-l2'] = {
  colab: 'assets/notebooks/cv/week-7.ipynb',
  title: '3D Point Clouds & LiDAR Processing',
  sections: [
    { type: 'text', body: `<h2>3D Point Clouds</h2>
<p>A point cloud is a set of (x, y, z) coordinates — and optionally colour, intensity, or surface normals — representing sampled surface points in 3D space. Point clouds are captured by:</p>
<ul>
  <li><strong>LiDAR</strong> — rotating laser scanner; automotive-grade (Velodyne HDL-64E) captures about 1.3 million points per second out to roughly 120 m.</li>
  <li><strong>Depth cameras</strong> — Intel RealSense, Microsoft Kinect; structured-light or time-of-flight; shorter range.</li>
  <li><strong>Stereo reconstruction</strong> — dense stereo disparity converted to 3D via camera intrinsics.</li>
  <li><strong>Structure from Motion (SfM)</strong> — sparse 3D from multi-view images (COLMAP).</li>
</ul>
<h3>Processing Libraries</h3>
<ul>
  <li><strong>Open3D</strong> — comprehensive Python library for 3D data processing, visualisation, and registration.</li>
  <li><strong>PyTorch3D</strong> — differentiable 3D operators for deep learning.</li>
  <li><strong>PointNet / PointNet++</strong> — architectures for learning directly from unordered point sets.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/charts/point-cloud-voxel.webp`, alt:`Open3D's sample scan with 113,662 points and the same scan after 0.05 voxel downsampling with 2,756 points`, caption:`41× fewer points, same shape — downsample before normals, clustering and ICP.` },
    { type: 'code', lang: 'bash', src: `pip install open3d` },
    { type: 'code', lang: 'python', src: `import open3d as o3d
import numpy as np

# --- Load a sample scan that ships with Open3D's dataset helpers (downloads once) ---
pcd = o3d.io.read_point_cloud(o3d.data.PCDPointCloud().path)
print(f'Points: {len(pcd.points):,}')
# o3d.visualization.draw_geometries([pcd])   # opens a 3-D window on your own computer

# --- Voxel downsampling (reduce density) ---
pcd_down = pcd.voxel_down_sample(voxel_size=0.05)
print(f'After downsampling: {len(pcd_down.points):,}')

# --- Estimate normals ---
pcd_down.estimate_normals(
    search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30))

# --- Statistical outlier removal ---
cl, ind = pcd_down.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
print(f'Inliers after outlier removal: {len(ind):,}')

# --- DBSCAN clustering ---
labels = np.array(pcd_down.cluster_dbscan(eps=0.1, min_points=10, print_progress=False))
print(f'Found {labels.max() + 1} clusters ({(labels < 0).sum()} points marked as noise)')`, out: `Points: 113,662
After downsampling: 2,756
Inliers after outlier removal: 2,692
Found 4 clusters (8 points marked as noise)` },
    { type: 'code', lang: 'python', src: `# --- ICP (Iterative Closest Point): align two overlapping scans ---
demo = o3d.data.DemoICPPointClouds()
source = o3d.io.read_point_cloud(demo.paths[0])
target = o3d.io.read_point_cloud(demo.paths[1])
init = np.array([[0.862, 0.011, -0.507, 0.5], [-0.139, 0.967, -0.215, 0.7],
                 [0.487, 0.255, 0.835, -1.4], [0.0, 0.0, 0.0, 1.0]])   # rough initial guess
for pc in (source, target):
    pc.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30))

before = o3d.pipelines.registration.evaluate_registration(source, target, 0.02, init)
result_icp = o3d.pipelines.registration.registration_icp(
    source, target, max_correspondence_distance=0.02, init=init,
    estimation_method=o3d.pipelines.registration.TransformationEstimationPointToPlane())
print(f'before ICP: fitness {before.fitness:.3f}, RMSE {before.inlier_rmse:.4f}')
print(f'after ICP:  fitness {result_icp.fitness:.3f}, RMSE {result_icp.inlier_rmse:.4f}')
print('Transformation:\\n', np.round(result_icp.transformation, 3))`, out: `before ICP: fitness 0.175, RMSE 0.0118
after ICP:  fitness 0.621, RMSE 0.0066
Transformation:
 [[       0.84       0.006      -0.542       0.647]
 [     -0.148       0.965      -0.217       0.811]
 [      0.521       0.262       0.812      -1.484]
 [          0           0           0           1]]` },
    { type: 'tip', body: `Always downsample before ICP (voxel size = 5–10% of the object size). ICP is O(N·k) per iteration where k is the KD-tree neighbourhood size — running it on raw LiDAR (millions of points) is prohibitively slow. Voxel downsampling to ~10K–50K points makes ICP run in under a second while preserving geometric fidelity.` },
    { type:'exercise', title:`Voxel size vs number of points`, hint:`Load Open3D's sample PCD point cloud and downsample it with voxel sizes 0.01, 0.02, 0.05 and 0.1. Print the number of points left and the reduction factor.`, solution:`import open3d as o3d
pcd = o3d.io.read_point_cloud(o3d.data.PCDPointCloud().path)
n0 = len(pcd.points)
for v in [0.01, 0.02, 0.05, 0.1]:
    n = len(pcd.voxel_down_sample(v).points)
    print(f'voxel {v:4.2f}: {n:7,} points ({n0 / n:5.1f}× fewer)')` },
    { type:'mistakes', lang:`python`, items:[{ title:`ICP without an initial alignment`, wrong:`registration_icp(source, target, 0.02)        # identity start, far apart`, right:`registration_icp(source, target, 0.02, init=global_registration_result.transformation)`, why:`ICP only refines. Start it near the answer (manual guess or RANSAC on FPFH features), or it converges to the wrong pose.` }] },
    { type:'resources', items:[{ title:`Open3D documentation`, url:`https://www.open3d.org/docs/release/`, kind:`Docs` }, { title:`PointNet`, url:`https://arxiv.org/abs/1612.00593`, kind:`Paper` }] }
  ]
};

L['cv-w7-l3'] = {
  colab: 'assets/notebooks/cv/week-7.ipynb',
  title: 'Object Tracking — SORT, DeepSORT & ByteTrack',
  sections: [
    { type: 'text', body: `<h2>Multi-Object Tracking (MOT)</h2>
<p>MOT detects all objects in each frame and assigns consistent track IDs across time. The tracking-by-detection paradigm: (1) detect objects in each frame independently, (2) associate detections to existing tracks.</p>
<h3>SORT — Simple Online and Realtime Tracking (2016)</h3>
<p>SORT uses two components: a <strong>Kalman Filter</strong> per track (models motion as constant velocity) and the <strong>Hungarian Algorithm</strong> (optimal assignment of detections to tracks based on IoU cost matrix). Fast (~260 FPS), but uses only position information — fails on occlusions when two tracks temporarily merge.</p>
<h3>DeepSORT (2017)</h3>
<p>Adds a deep appearance descriptor (a small CNN re-ID network) to SORT. The assignment cost combines IoU distance + appearance distance (cosine distance of re-ID embeddings). Re-ID features allow maintaining a track through short occlusions by matching on appearance rather than position alone.</p>
<h3>ByteTrack (2022)</h3>
<p>Key insight: low-confidence detections (0.1 &lt; score &lt; 0.5) still contain useful information for tracking occluded objects. ByteTrack associates high-confidence detections first, then uses the leftover tracks to associate with low-confidence detections. Achieves state-of-the-art MOT17 performance without any re-ID network.</p>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/tracking-by-detection.svg`, alt:`Each frame: detect, predict existing tracks with a Kalman filter, match with the Hungarian algorithm, update or create tracks`, caption:`SORT, DeepSORT and ByteTrack differ mainly in the matching step.` },
    { type: 'code', lang: 'bash', src: `pip install lap ultralytics  # ultralytics includes ByteTrack` },
    { type: 'code', lang: 'python', src: `from collections import defaultdict
from ultralytics import YOLO
import cv2

# YOLO26 + ByteTrack (built into ultralytics)
model = YOLO('yolo26n.pt')
track_frames = defaultdict(int)

cap = cv2.VideoCapture('street.mp4')
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    results = model.track(frame, persist=True,      # persist: keep track state across calls
                          tracker='bytetrack.yaml',
                          classes=[0],               # 0 = person in COCO
                          conf=0.3, verbose=False)
    if results[0].boxes.id is not None:
        for box, tid in zip(results[0].boxes.xyxy.cpu().numpy(), results[0].boxes.id.int().cpu().numpy()):
            track_frames[int(tid)] += 1
            x1, y1, x2, y2 = map(int, box)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f'ID:{tid}', (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    last = frame
cap.release()
print(f'{len(track_frames)} people tracked; frames per track ID: {dict(sorted(track_frames.items()))}')`, out: `3 people tracked; frames per track ID: {1: 31, 2: 48, 3: 5}` },
    { type: 'tip', body: `Set <code>persist=True</code> in the Ultralytics <code>model.track()</code> call — this tells the tracker to maintain state (Kalman filter predictions, track history) across successive frames. Without it, the tracker resets on each call and track IDs are not persistent across frames.` },
    { type:'exercise', title:`ByteTrack vs BoT-SORT`, hint:`Track people in street.mp4 with tracker='bytetrack.yaml' and with 'botsort.yaml'. For each, print how many distinct track IDs appear and the longest track in frames — fewer IDs for the same people means fewer identity switches.`, solution:`from collections import Counter
from ultralytics import YOLO
for tracker in ['bytetrack.yaml', 'botsort.yaml']:
    model = YOLO('yolo26n.pt')               # a fresh model resets the tracker state
    ids = Counter()
    for r in model.track('street.mp4', stream=True, tracker=tracker, classes=[0], conf=0.3, verbose=False):
        if r.boxes.id is not None:
            ids.update(r.boxes.id.int().tolist())
    print(f'{tracker:15s} distinct IDs: {len(ids)} | longest track: {max(ids.values())} frames')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Calling track() without persist`, wrong:`for frame in frames:
    model.track(frame)`, right:`for frame in frames:
    model.track(frame, persist=True)`, why:`Without persist=True the tracker restarts on every call and IDs change every frame.` }] },
    { type:'resources', items:[{ title:`ByteTrack`, url:`https://arxiv.org/abs/2110.06864`, kind:`Paper` }, { title:`Multi-object tracking — Ultralytics`, url:`https://docs.ultralytics.com/modes/track/`, kind:`Docs` }] }
  ]
};

L['cv-w7-l4'] = {
  colab: 'assets/notebooks/cv/week-7.ipynb',
  title: 'Optical Flow — Lucas-Kanade & Deep Methods',
  sections: [
    { type: 'text', body: `<h2>Optical Flow</h2>
<p>Optical flow estimates the apparent motion of pixels between consecutive frames — a vector field (u, v) per pixel indicating displacement. It enables action recognition, video stabilisation, object tracking, and autonomous driving.</p>
<h3>Lucas-Kanade (Sparse)</h3>
<p>Assumes local flow is constant within a small window. Uses the brightness constancy assumption (I(x,y,t) = I(x+u,y+v,t+1)) and solves a 2×2 linear system per window using least squares. Applied iteratively in an image pyramid (coarse-to-fine) for large motions. Tracks a sparse set of keypoints — not dense.</p>
<h3>Farneback (Dense)</h3>
<p>Approximates each pixel neighbourhood as a polynomial and estimates flow by comparing polynomial coefficients between frames. Gives a dense flow field (one vector per pixel) but is slower than LK.</p>
<h3>Deep Optical Flow</h3>
<ul>
  <li><strong>FlowNet</strong> (2015) — first end-to-end CNN for optical flow on synthetic data.</li>
  <li><strong>PWC-Net</strong> (2018) — lightweight, uses feature warping and coarse-to-fine estimation.</li>
  <li><strong>RAFT</strong> (2020) — iterative updates on a 4D correlation volume; state-of-the-art on Sintel/KITTI.</li>
</ul>` },
    { type: 'code', lang: 'python', src: `import cv2, numpy as np

cap = cv2.VideoCapture('video.mp4')            # the camera pans 3 px right per frame
ret, prev = cap.read()
prev_gray = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)

# Shi-Tomasi corners to track
p0 = cv2.goodFeaturesToTrack(prev_gray, maxCorners=100, qualityLevel=0.01, minDistance=10, blockSize=7)
steps = []
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # --- Lucas-Kanade sparse tracking ---
    p1, status, err = cv2.calcOpticalFlowPyrLK(prev_gray, gray, p0, None, winSize=(21, 21), maxLevel=3)
    good_new, good_prev = p1[status == 1], p0[status == 1]
    steps.append(np.median(good_new - good_prev, axis=0))   # typical (dx, dy) of the tracked points
    for new, old in zip(good_new, good_prev):
        cv2.arrowedLine(frame, tuple(old.astype(int)), tuple(new.astype(int)), (0, 255, 0), 2)
    prev_gray = gray.copy(); p0 = good_new.reshape(-1, 1, 2)
cap.release()
dx, dy = np.mean(steps, axis=0)
print(f'tracked {len(steps)} frame pairs; {len(p0)} points survived; mean motion dx={dx:.2f}, dy={dy:.2f} px/frame')`, out: `tracked 47 frame pairs; 79 points survived; mean motion dx=-3.00, dy=-0.00 px/frame` },
    { type: 'code', lang: 'python', src: `# --- Farneback dense optical flow + HSV visualisation ---
import cv2, numpy as np, matplotlib.pyplot as plt

cap = cv2.VideoCapture('video.mp4')
ret, prev = cap.read()
prev_gray = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
hsv = np.zeros_like(prev); hsv[..., 1] = 255
mean_u = []
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, pyr_scale=0.5, levels=3, winsize=15,
                                        iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
    mean_u.append(flow[..., 0].mean())
    mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
    hsv[..., 0] = ang * 180 / np.pi / 2          # hue encodes direction
    hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
    prev_gray = gray
cap.release()
print(f'mean horizontal flow: {np.mean(mean_u):.2f} px/frame (the content moves left as the camera pans right)')
plt.figure(figsize=(8, 4))
plt.subplot(1, 2, 1); plt.imshow(cv2.cvtColor(frame if ret else prev, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.title('Frame')
plt.subplot(1, 2, 2); plt.imshow(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)); plt.axis('off'); plt.title('Flow (hue = direction)')
plt.tight_layout(); plt.show()`, out: `mean horizontal flow: -2.41 px/frame (the content moves left as the camera pans right)` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w7-l4-1.webp', alt:'Chart: Frame / Flow (hue = direction)', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `For production video analytics, use <strong>RAFT</strong> optical flow (available via torchvision as <code>torchvision.models.optical_flow.raft_large</code>). It outperforms Farneback significantly on challenging scenes with fast motion, occlusions, and lighting changes — at the cost of GPU and ~50ms per frame pair.` },
    { type:'exercise', title:`Measure the camera's pan speed`, hint:`street.mp4 was made by moving a crop window 4 px to the right each frame. Estimate that speed from Farneback dense flow (median horizontal flow over all frame pairs).`, solution:`import cv2, numpy as np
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
print(f'median horizontal flow: {np.median(u):.2f} px/frame → the camera moves {-np.median(u):.1f} px/frame to the right')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Tracking lost points forever`, wrong:`p0 = p1                         # including points with status 0`, right:`p0 = p1[status == 1].reshape(-1, 1, 2)`, why:`Points that LK failed to track drift randomly; keep only status == 1 and re-detect corners when too few remain.` }] },
    { type:'resources', items:[{ title:`Optical flow — OpenCV`, url:`https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html`, kind:`Tutorial` }, { title:`RAFT: Recurrent All-Pairs Field Transforms`, url:`https://arxiv.org/abs/2003.12039`, kind:`Paper` }] }
  ]
};

L['cv-w7-l5'] = {
  colab: 'assets/notebooks/cv/week-7.ipynb',
  title: 'Human Pose Estimation',
  sections: [
    { type: 'text', body: `<h2>Pose Estimation</h2>
<p>Human pose estimation localises anatomical keypoints (joints): shoulders, elbows, wrists, hips, knees, ankles, and facial landmarks. Applications include sports analytics, physical therapy, gesture control, animation retargeting, and action recognition.</p>
<h3>Approaches</h3>
<ul>
  <li><strong>Heatmap regression</strong> — predict a Gaussian heatmap per keypoint; peak location gives the keypoint coordinates. Output is robust and spatially precise. Used by HRNet, HigherHRNet.</li>
  <li><strong>Direct regression</strong> — directly regress (x, y) coordinates; simpler but less accurate.</li>
  <li><strong>Top-down</strong> — detect people first (object detector), then run single-person pose estimation in each crop. Higher accuracy; slower for crowded scenes.</li>
  <li><strong>Bottom-up</strong> — detect all keypoints, then group into people. Faster; better for many people.</li>
</ul>
<h3>MediaPipe BlazePose</h3>
<p>Google's BlazePose (MediaPipe's Pose Landmarker) detects 33 body keypoints (including 3D z-coordinate) in real time on mobile devices using a two-stage pipeline: a fast body detector produces a tight crop, then a lightweight landmark regression network predicts 3D keypoints within that crop at 30+ FPS on mobile CPUs.</p>` },
    { type: 'code', lang: 'bash', src: `pip install mediapipe   # 0.10.x and 1.x use the Tasks API below (the old mp.solutions API was removed)` },
    { type: 'code', lang: 'python', src: `import urllib.request, cv2, matplotlib.pyplot as plt
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# Download the pose model once (lite = fastest; full and heavy are more accurate)
url = ('https://storage.googleapis.com/mediapipe-models/pose_landmarker/'
       'pose_landmarker_lite/float16/latest/pose_landmarker_lite.task')
urllib.request.urlretrieve(url, 'pose_landmarker_lite.task')

options = vision.PoseLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path='pose_landmarker_lite.task'),
    running_mode=vision.RunningMode.IMAGE)      # VIDEO and LIVE_STREAM modes exist for webcams
with vision.PoseLandmarker.create_from_options(options) as landmarker:
    result = landmarker.detect(mp.Image.create_from_file('photo.jpg'))

lm = result.pose_landmarks[0]                   # 33 landmarks for the first person
L = vision.PoseLandmark
print(f'{len(result.pose_landmarks)} person, {len(lm)} landmarks')
print(f'left wrist: x={lm[L.LEFT_WRIST].x:.3f}, y={lm[L.LEFT_WRIST].y:.3f} (fractions of the image)')

img = cv2.cvtColor(cv2.imread('photo.jpg'), cv2.COLOR_BGR2RGB)
h, w = img.shape[:2]
for p in lm:
    if p.visibility > 0.5:
        cv2.circle(img, (int(p.x * w), int(p.y * h)), 5, (255, 220, 0), -1)
plt.figure(figsize=(5, 5)); plt.imshow(img); plt.axis('off'); plt.title('Visible pose landmarks'); plt.show()`, out: `1 person, 33 landmarks
left wrist: x=0.512, y=0.841 (fractions of the image)` },
    { type:'figure', src:'assets/lessons/cv/charts/cv-w7-l5-0.webp', alt:'Chart: Visible pose landmarks', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# --- Angle computation for rep counting (e.g. bicep curl) ---
import numpy as np

def angle_between(a, b, c):
    """Angle at point b in the triangle a-b-c. Returns degrees."""
    a, b, c = np.array(a), np.array(b), np.array(c)
    ba = a - b; bc = c - b
    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
    return np.degrees(np.arccos(np.clip(cosine, -1, 1)))

# Example: elbow angle from the shoulder, elbow and wrist landmarks found above
shoulder = [lm[L.LEFT_SHOULDER].x, lm[L.LEFT_SHOULDER].y]
elbow    = [lm[L.LEFT_ELBOW].x,    lm[L.LEFT_ELBOW].y]
wrist    = [lm[L.LEFT_WRIST].x,    lm[L.LEFT_WRIST].y]
print(f'Elbow angle: {angle_between(shoulder, elbow, wrist):.1f}°')`, out: `Elbow angle: 137.2°` },
    { type: 'tip', body: `For multi-person pose in sports or crowd analytics, use <strong>YOLO26-pose</strong> (ultralytics) — it detects 17 COCO keypoints alongside bounding boxes in a single forward pass and runs at 30+ FPS on a modern GPU. Call <code>model = YOLO("yolo26n-pose.pt")</code> and use <code>results[0].keypoints</code> for keypoint access.` },
    { type:'exercise', title:`Elbow angles for everyone in a photo`, hint:`Run yolo26n-pose.pt on street.jpg. For each detected person, compute the left elbow angle from COCO keypoints 5 (left shoulder), 7 (left elbow) and 9 (left wrist), skipping people whose keypoint confidence is below 0.5.`, solution:`import numpy as np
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
    print(f'person {i}: left elbow angle {angle(p[5], p[7], p[9]):.0f}°')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using normalised landmarks as pixels`, wrong:`cv2.circle(img, (lm.x, lm.y), 5, (0, 255, 0))`, right:`cv2.circle(img, (int(lm.x * w), int(lm.y * h)), 5, (0, 255, 0))`, why:`MediaPipe returns x and y as fractions of the image width and height.` }] },
    { type:'resources', items:[{ title:`Pose landmark detection guide — MediaPipe`, url:`https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker`, kind:`Docs` }, { title:`Pose estimation — Ultralytics`, url:`https://docs.ultralytics.com/tasks/pose/`, kind:`Docs` }] }
  ]
};

/* ─── WEEK 8 — Production CV & Capstone ─────────────────────────────────── */


L['cv-w7-quiz'] = {
  title: 'Week 7 Quiz — 3D Vision & Motion',
  sections: [
    { type: 'text', body: '<h2>Week 7 Quiz — 3D Vision & Motion</h2><p>Test your knowledge of stereo and monocular depth, point clouds, tracking, optical flow and pose estimation.</p>' }
  ]
};

L['cv-w8-l1'] = {
  colab: 'assets/notebooks/cv/week-8.ipynb',
  title: 'Model Optimisation — Quantisation, ONNX & TensorRT',
  sections: [
    { type: 'text', body: `<h2>Why Optimise?</h2>
<p>A PyTorch model trained in FP32 may be too slow or too large for edge deployment. Optimisation reduces latency and memory without significant accuracy loss.</p>
<h3>Quantisation</h3>
<ul>
  <li><strong>Post-training INT8 quantisation</strong> — after training, convert weights and activations from FP32 to INT8 (or FP16). Reduces model size ~4× and enables integer arithmetic units for faster inference. Requires a small calibration dataset to estimate activation ranges.</li>
  <li><strong>Quantisation-aware training (QAT)</strong> — simulate quantisation during training; the model learns to compensate for quantisation error. Higher accuracy than PTQ, especially for harder tasks.</li>
</ul>
<h3>Export Formats</h3>
<ul>
  <li><strong>ONNX</strong> — hardware-agnostic intermediate format; export once, run anywhere via ONNX Runtime.</li>
  <li><strong>TensorRT</strong> — NVIDIA's high-performance inference engine; applies layer fusion, kernel auto-tuning, and INT8/FP16 precision for maximum GPU throughput.</li>
  <li><strong>CoreML</strong> — Apple ecosystem; runs on Apple Neural Engine on iPhone/Mac.</li>
  <li><strong>TFLite / OpenVINO</strong> — mobile (TFLite) and Intel edge devices (OpenVINO).</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/charts/onnx-latency.webp`, alt:`Median CPU latency for ResNet-18: about 98 ms in eager PyTorch and 21 ms in ONNX Runtime`, caption:`Measured on a 4-core desktop CPU; your numbers will differ, the gap usually does not.` },
    { type: 'code', lang: 'python', src: `import torch
from torchvision.models import resnet50, ResNet50_Weights

model = resnet50(weights=ResNet50_Weights.IMAGENET1K_V2).eval()

# --- Export to ONNX ---
dummy_input = torch.randn(1, 3, 224, 224)
torch.onnx.export(                       # PyTorch ≥ 2.9 uses the torch.export-based exporter (pip install onnxscript)
    model, (dummy_input,), 'resnet50.onnx',
    input_names=['image'], output_names=['logits'],
    dynamic_shapes={'x': {0: torch.export.Dim('batch')}},   # 'x' = the name of ResNet's forward() argument
)
print('ONNX export done')

# --- Run with ONNX Runtime (CPU) ---
import onnxruntime as ort, numpy as np
sess = ort.InferenceSession('resnet50.onnx',
                             providers=['CPUExecutionProvider'])
x_np  = np.random.randn(1, 3, 224, 224).astype(np.float32)
logits = sess.run(['logits'], {'image': x_np})[0]
with torch.no_grad():
    print('PyTorch and ONNX Runtime agree:', np.allclose(model(torch.from_numpy(x_np)).numpy(), logits, atol=1e-3))`, out: `[torch.onnx] Obtain model graph for \`ResNet([...]\` with \`torch.export.export(..., strict=False)\`...
[torch.onnx] Obtain model graph for \`ResNet([...]\` with \`torch.export.export(..., strict=False)\`... ✅
[torch.onnx] Run decompositions...
[torch.onnx] Run decompositions... ✅
[torch.onnx] Translate the graph into ONNX...
[torch.onnx] Translate the graph into ONNX... ✅
[torch.onnx] Optimize the ONNX graph...
[torch.onnx] Optimize the ONNX graph... ✅
ONNX export done
PyTorch and ONNX Runtime agree: True` },
    { type: 'code', lang: 'python', src: `# export_tensorrt.py — YOLO26 INT8 export via ultralytics (needs an NVIDIA GPU with TensorRT)
from ultralytics import YOLO

model = YOLO('yolo26s.pt')

# Export to TensorRT INT8 with calibration
model.export(
    format='engine',       # TensorRT engine
    half=False,            # True for FP16
    int8=True,             # INT8 quantisation
    data='data.yaml',      # calibration dataset
    batch=8
)
# Generates yolo26s.engine

# Load and run the TensorRT engine
trt_model = YOLO('yolo26s.engine')
results = trt_model.predict('image.jpg')` },
    { type: 'code', lang: 'python', src: `# --- A ready-quantised INT8 ResNet-50 from torchvision (CPU, fbgemm backend) ---
import io, torch
from PIL import Image
from torchvision.models import resnet50, ResNet50_Weights
from torchvision.models.quantization import resnet50 as qresnet50, ResNet50_QuantizedWeights

def size_mb(m):
    buf = io.BytesIO(); torch.save(m.state_dict(), buf); return buf.tell() / 1e6

fp32 = resnet50(weights=ResNet50_Weights.IMAGENET1K_V2).eval()
qweights = ResNet50_QuantizedWeights.IMAGENET1K_FBGEMM_V2
int8 = qresnet50(weights=qweights, quantize=True).eval()      # fused, calibrated and converted already
x = qweights.transforms()(Image.open('cat.jpg')).unsqueeze(0)
names = qweights.meta['categories']
with torch.no_grad():
    for name, m in [('FP32', fp32), ('INT8', int8)]:
        p = m(x).softmax(1)[0]
        print(f'{name}: {size_mb(m):6.1f} MB | top-1 = {names[p.argmax()]} ({p.max():.2f})')
# To quantise your own CNN: insert QuantStub/DeQuantStub, fuse Conv-BN-ReLU, prepare, calibrate, convert —
# or use torchao, where PyTorch is moving all quantisation work.` },
    { type: 'tip', body: `FP16 (half precision) is the easiest win on NVIDIA GPUs — it halves memory bandwidth requirements and is natively accelerated by Tensor Cores. Enable it with <code>model.half()</code> + <code>img = img.half()</code>. INT8 gives a further 2× speedup but requires calibration and sometimes accuracy tuning. Start with FP16 and only move to INT8 if you need the extra speed.` },
    { type:'exercise', title:`ONNX Runtime vs PyTorch on a CPU`, hint:`Export ResNet-18 to ONNX, check that ONNX Runtime gives the same logits as PyTorch, and time 20 single-image runs of each.`, solution:`import time, numpy as np, torch, onnxruntime as ort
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
print(f'same outputs: {same} | PyTorch {t_pt:.1f} ms | ONNX Runtime {t_ort:.1f} ms per image')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Benchmarking without warm-up`, wrong:`t0 = time.time(); model(x); print(time.time() - t0)`, right:`for _ in range(5): model(x)          # warm-up
t0 = time.perf_counter(); [model(x) for _ in range(50)]`, why:`The first call includes memory allocation and kernel selection; time many runs after a warm-up.` }] },
    { type:'resources', items:[{ title:`Export — Ultralytics`, url:`https://docs.ultralytics.com/modes/export/`, kind:`Docs` }, { title:`Quantized models — torchvision`, url:`https://docs.pytorch.org/vision/stable/models.html#quantized-models`, kind:`Docs` }] }
  ]
};

L['cv-w8-l2'] = {
  colab: 'assets/notebooks/cv/week-8.ipynb',
  title: 'Real-Time Inference with FastAPI & Video Streaming',
  sections: [
    { type: 'text', body: `<h2>Production CV Service Architecture</h2>
<p>A production CV service typically has:</p>
<ul>
  <li><strong>FastAPI</strong> endpoint — async HTTP API accepting image uploads or JSON payloads.</li>
  <li><strong>Model worker</strong> — loads model once on startup, serves predictions from a shared pool.</li>
  <li><strong>Video stream processor</strong> — decodes frames from RTSP/WebSocket, runs inference, streams annotated output.</li>
  <li><strong>Result store</strong> — Redis or database for async result retrieval in high-volume scenarios.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/cv-service.svg`, alt:`Clients send images to a FastAPI app that holds a model loaded once; video frames stream back as MJPEG`, caption:`Load once, serve many — never load the model inside the request.` },
    { type: 'code', lang: 'python', src: `# main.py — requirements: fastapi uvicorn ultralytics pillow python-multipart
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from ultralytics import YOLO
from PIL import Image
import io, numpy as np
from contextlib import asynccontextmanager

model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    model = YOLO('yolo26s.pt')
    print('Model loaded')
    yield
    model = None

app = FastAPI(title='CV Detection API', lifespan=lifespan)

@app.post('/detect')
async def detect(file: UploadFile = File(...), conf: float = 0.5):
    contents = await file.read()
    img = Image.open(io.BytesIO(contents)).convert('RGB')
    results = model(np.array(img), conf=conf)[0]
    detections = []
    for box in results.boxes:
        detections.append({
            'class':      int(box.cls),
            'label':      results.names[int(box.cls)],
            'confidence': round(float(box.conf), 4),
            'box':        box.xyxy[0].tolist()
        })
    return JSONResponse({'detections': detections, 'count': len(detections)})` },
    { type: 'code', lang: 'python', src: `# main.py (continued) — MJPEG video stream endpoint
from fastapi.responses import StreamingResponse
import cv2, asyncio

async def frame_generator(camera_id: int, conf: float):
    cap = cv2.VideoCapture(camera_id)
    try:
        while True:
            ret, frame = cap.read()
            if not ret: break
            results = model(frame, conf=conf, verbose=False)[0]
            annotated = results.plot()
            _, jpg = cv2.imencode('.jpg', annotated,
                                   [cv2.IMWRITE_JPEG_QUALITY, 75])
            yield (b'--frame\\r\\nContent-Type: image/jpeg\\r\\n\\r\\n'
                   + jpg.tobytes() + b'\\r\\n')
            await asyncio.sleep(0)  # yield control to event loop
    finally:
        cap.release()

@app.get('/stream')
async def stream(camera: int = 0, conf: float = 0.5):
    return StreamingResponse(
        frame_generator(camera, conf),
        media_type='multipart/x-mixed-replace; boundary=frame')` },
    { type: 'code', lang: 'bash', src: `# Run the API
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Test with curl
curl -X POST http://localhost:8000/detect \\
  -F "file=@photo.jpg" -F "conf=0.5"

# View live stream in browser
# Open: http://localhost:8000/stream?camera=0` },
    { type: 'tip', body: `Load the model <strong>once</strong> in the lifespan context (or at module import), not per request. Model loading takes 500ms–5s; per-request loading will make your API 100× slower than it needs to be. Use FastAPI's <code>lifespan</code> context manager (FastAPI 0.93+) rather than the deprecated <code>startup</code> event handler.` },
    { type:'exercise', title:`Test the API without starting a server`, hint:`Build the /detect endpoint (YOLO26n, loaded once) and call it with FastAPI's TestClient by uploading street.jpg. Print the status code, the number of detections and the first one.`, solution:`import io, numpy as np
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
print(resp.status_code, '| count:', resp.json()['count'], '| first:', resp.json()['detections'][0])` },
    { type:'mistakes', lang:`python`, items:[{ title:`Loading the model inside the request`, wrong:`@app.post('/detect')
async def detect(...):
    model = YOLO('yolo26s.pt')`, right:`model = YOLO('yolo26s.pt')   # once, at start-up (or in lifespan)
@app.post('/detect')
async def detect(...): ...`, why:`Loading takes hundreds of milliseconds to seconds — paid on every request.` }] },
    { type:'resources', items:[{ title:`FastAPI tutorial`, url:`https://fastapi.tiangolo.com/tutorial/`, kind:`Docs` }, { title:`Testing — FastAPI`, url:`https://fastapi.tiangolo.com/tutorial/testing/`, kind:`Docs` }] }
  ]
};

L['cv-w8-l3'] = {
  colab: 'assets/notebooks/cv/week-8.ipynb',
  title: 'MLOps for Computer Vision — Data Versioning & Experiment Tracking',
  sections: [
    { type: 'text', body: `<h2>MLOps Challenges in CV</h2>
<p>CV models fail silently in production when the input distribution shifts — new lighting conditions, camera angles, or object appearances that weren't in training data. MLOps addresses systematic model lifecycle management.</p>
<h3>Key Practices</h3>
<ul>
  <li><strong>Data versioning</strong> — track which image + annotation versions produced each model. Large files (images) can't go in Git; DVC (Data Version Control) links them.</li>
  <li><strong>Experiment tracking</strong> — log hyperparameters, metrics, loss curves, and sample predictions per run. MLflow and Weights & Biases (W&B) are standard.</li>
  <li><strong>Model registry</strong> — version models with metadata; promote from staging → production with approval workflows.</li>
  <li><strong>Monitoring</strong> — track prediction confidence distributions and alert on distribution shift indicating model degradation.</li>
  <li><strong>Annotation pipelines</strong> — Label Studio, CVAT, Roboflow for managing labelling workflows and quality.</li>
</ul>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/cv-mlops-loop.svg`, alt:`Collect, label, version, train and track, register and monitor, with a loop back when drift is found`, caption:`Version data, runs and models — or you cannot explain a model later.` },
    { type: 'code', lang: 'bash', src: `pip install dvc mlflow wandb` },
    { type: 'code', lang: 'python', src: `# train_mlflow.py — MLflow experiment tracking around a YOLO training run (needs a dataset)
import mlflow
from ultralytics import YOLO

mlflow.set_experiment('yolo26_detection')

with mlflow.start_run(run_name='yolo26s_baseline'):
    mlflow.log_params({
        'model': 'yolo26s', 'epochs': 50,
        'imgsz': 640, 'batch': 16, 'lr0': 0.01
    })

    model = YOLO('yolo26s.pt')
    results = model.train(data='data.yaml', epochs=50, imgsz=640,
                          batch=16, project='runs')

    # Log metrics
    metrics = model.val(data='data.yaml')
    mlflow.log_metrics({
        'mAP50':    float(metrics.box.map50),
        'mAP50_95': float(metrics.box.map),
        'precision':float(metrics.box.mp),
        'recall':   float(metrics.box.mr),
    })

    # Log the best weights as an artifact
    mlflow.log_artifact(str(results.save_dir / 'weights' / 'best.pt'))` },
    { type: 'code', lang: 'bash', src: `# --- DVC data versioning ---
# Initialise DVC in your project
dvc init
git add .dvc .gitignore && git commit -m "Initialise DVC"

# Track the dataset directory
dvc add data/images/
git add data/images.dvc data/.gitignore
git commit -m "Track image dataset v1"

# Push to remote storage (S3, GCS, Azure, SSH)
dvc remote add -d myremote s3://my-bucket/dvc-store
dvc push

# Reproduce the entire pipeline (data → train → evaluate)
dvc repro    # reads dvc.yaml pipeline definition` },
    { type: 'tip', body: `Set up a DVC pipeline (<code>dvc.yaml</code>) that defines stages: preprocess → train → evaluate. Each stage declares its dependencies (data, code) and outputs (model weights, metrics). Running <code>dvc repro</code> re-executes only the stages whose inputs have changed, making experiments fully reproducible and avoiding redundant computation.` },
    { type:'exercise', title:`Spot a lighting shift from model confidence`, hint:`Monitoring often watches the model's confidence. Run YOLO26n on street.jpg, on a very dark copy (pixels × 0.05) and on a heavily blurred copy (GaussianBlur 31×31). Compare the number of detections and their mean confidence — which change would your monitor notice?`, solution:`import cv2, numpy as np
from ultralytics import YOLO
model = YOLO('yolo26n.pt')
img = cv2.imread('street.jpg')
for name, im in [('normal', img), ('very dark (×0.05)', (img * 0.05).astype(np.uint8)),
                 ('blurred (31×31)', cv2.GaussianBlur(img, (31, 31), 0))]:
    c = model(im, conf=0.25, verbose=False)[0].boxes.conf.numpy()
    print(f'{name:18s} detections {len(c):2d} | mean confidence {c.mean() if len(c) else 0:.3f}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`No record of which data trained a model`, wrong:`python train.py      # on whatever is in data/ today`, right:`dvc add data/images && git commit -m 'data v3'
mlflow.log_param('data_version', 'v3')`, why:`Without versioned data you cannot reproduce or explain a model's behaviour later.` }] },
    { type:'resources', items:[{ title:`DVC documentation`, url:`https://dvc.org/doc`, kind:`Docs` }, { title:`MLflow tracking`, url:`https://mlflow.org/docs/latest/ml/tracking/`, kind:`Docs` }] }
  ]
};

L['cv-w8-l4'] = {
  colab: 'assets/notebooks/cv/week-8.ipynb',
  title: 'CV in Industry — Retail, Healthcare & Autonomous Vehicles',
  sections: [
    { type: 'text', body: `<h2>Real-World CV Applications</h2>
<p>Computer Vision is deployed across industries with very different constraints on accuracy, latency, safety, and interpretability.</p>
<h3>Retail</h3>
<ul>
  <li><strong>Cashierless checkout</strong> (Amazon Go) — overhead cameras + weight sensors; detection + tracking + re-ID associate items with customers in real time.</li>
  <li><strong>Shelf monitoring</strong> — detect out-of-stock shelves, misplaced products; runs on edge cameras daily.</li>
  <li><strong>Customer analytics</strong> — foot traffic heatmaps (anonymised), queue length, dwell time.</li>
</ul>
<h3>Healthcare</h3>
<ul>
  <li><strong>Radiology AI</strong> — chest X-ray triage (pneumonia, COVID), CT lesion segmentation, mammography screening.</li>
  <li><strong>Pathology</strong> — whole-slide image (WSI) analysis; CNNs classify gigapixel H&E stained slides for cancer grading.</li>
  <li><strong>Regulatory</strong> — FDA/CE clearance required; model performance must be validated on external cohorts; uncertainty must be communicated to clinicians.</li>
</ul>
<h3>Autonomous Vehicles</h3>
<ul>
  <li><strong>Sensor fusion</strong> — camera + LiDAR + radar; camera provides colour/texture, LiDAR provides precise depth.</li>
  <li><strong>Perception stack</strong> — 3D object detection, lane detection, driveable surface segmentation, traffic sign recognition, depth estimation.</li>
  <li><strong>Safety requirements</strong> — ISO 26262 functional safety; the system must fail safely; redundancy and out-of-distribution detection are critical.</li>
</ul>` },
    { type: 'code', lang: 'python', src: `# --- Uncertainty estimation with Monte Carlo Dropout ---
import torch, torch.nn as nn

def enable_dropout(model):
    """Keep dropout layers active at inference time."""
    for m in model.modules():
        if isinstance(m, (nn.Dropout, nn.Dropout2d)):
            m.train()

def mc_predict(model, img_tensor, n_samples=30):
    model.eval(); enable_dropout(model)
    with torch.no_grad():
        preds = torch.stack([torch.sigmoid(model(img_tensor)) for _ in range(n_samples)])
    return preds.mean(0), preds.std(0)        # mean prediction, spread across samples

# A tiny segmentation network with dropout, on one fake 64×64 "CT slice"
torch.manual_seed(0)
seg_model = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3),
                          nn.Conv2d(16, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3),
                          nn.Conv2d(16, 1, 1))
ct_slice = torch.randn(1, 1, 64, 64)
mean, uncertainty = mc_predict(seg_model, ct_slice)
flagged = (uncertainty > 0.05).float().mean()
print(f'mean prediction range {mean.min():.2f}–{mean.max():.2f} | max std {uncertainty.max():.3f} | '
      f'{flagged:.1%} of pixels would go to human review (std > 0.05)')`, out: `mean prediction range 0.42–0.58 | max std 0.060 | 0.1% of pixels would go to human review (std > 0.05)` },
    { type:'figure', src:`assets/lessons/cv/charts/mc-dropout.webp`, alt:`Mean prediction and per-pixel standard deviation from 30 dropout passes of the toy segmentation model`, caption:`Bright pixels in the right map are where the model is least sure — candidates for human review.` },
    { type: 'tip', body: `In healthcare and autonomous vehicles, knowing <em>when the model doesn't know</em> is as important as the prediction itself. Always include an uncertainty or confidence estimate in production CV systems for safety-critical applications. Reject-on-uncertainty (route uncertain cases to human review) is a pragmatic strategy that maintains high accuracy where the model is confident.` },
    { type:'exercise', title:`How many samples does MC Dropout need?`, hint:`Using the lesson's tiny segmentation model and fake slice, compute the uncertainty map with 5, 30 and 100 samples. Print the mean and max standard deviation and the share of pixels above 0.05 each time.`, solution:`import torch, torch.nn as nn
torch.manual_seed(0)
model = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3),
                      nn.Conv2d(16, 16, 3, padding=1), nn.ReLU(), nn.Dropout2d(0.3), nn.Conv2d(16, 1, 1))
x = torch.randn(1, 1, 64, 64)
model.train()                                   # keeps dropout on (no BatchNorm in this model)
for n in [5, 30, 100]:
    with torch.no_grad():
        preds = torch.stack([torch.sigmoid(model(x)) for _ in range(n)])
    s = preds.std(0)
    print(f'{n:3d} samples: mean std {s.mean():.3f} | max std {s.max():.3f} | > 0.05: {(s > 0.05).float().mean():.1%}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`Reporting accuracy on the same hospital's data`, wrong:`evaluate(model, test_split_from_same_scanner)`, right:`evaluate(model, external_test_set_from_another_site)`, why:`Medical models often drop sharply on other scanners and populations; regulators expect an external validation.` }] },
    { type:'resources', items:[{ title:`Dropout as a Bayesian Approximation (MC Dropout)`, url:`https://arxiv.org/abs/1506.02142`, kind:`Paper` }] }
  ]
};

L['cv-w8-l5'] = {
  colab: 'assets/notebooks/cv/week-8.ipynb',
  title: 'Capstone — End-to-End Object Detection Pipeline',
  sections: [
    { type: 'text', body: `<h2>Capstone Project: End-to-End CV Pipeline</h2>
<p>This capstone integrates everything from Weeks 1–8 into a production-ready object detection system. The system detects and tracks objects in real-time video, exposes a REST API, and logs metrics to an experiment tracker.</p>
<h3>Architecture</h3>
<ol>
  <li><strong>Data preparation</strong> — annotate images with Roboflow, export in YOLO format, version with DVC.</li>
  <li><strong>Training</strong> — fine-tune YOLO26s with albumentations augmentation, log to W&B.</li>
  <li><strong>Optimisation</strong> — export to ONNX; optionally TensorRT INT8.</li>
  <li><strong>Service</strong> — FastAPI with detection + tracking endpoints, MJPEG stream.</li>
  <li><strong>Monitoring</strong> — log confidence distributions; alert on drift.</li>
</ol>` },
    { type:'figure', src:`assets/lessons/cv/diagrams/capstone-arch.svg`, alt:`Data, training, optimisation, serving and monitoring stages of the capstone pipeline`, caption:`The two code files below implement the serve and monitor stages.` },
    { type: 'code', lang: 'python', src: `# pipeline.py — Complete end-to-end pipeline
import cv2, numpy as np, torch, time, json
from ultralytics import YOLO
from collections import deque, defaultdict

class DetectionTracker:
    """End-to-end real-time detection + tracking + analytics."""

    def __init__(self, model_path: str, conf: float = 0.4, iou: float = 0.5):
        self.model = YOLO(model_path)
        self.conf  = conf
        self.iou   = iou
        self.track_history: dict[int, deque] = defaultdict(lambda: deque(maxlen=30))
        self.class_counts: dict[str, int]    = defaultdict(int)
        self.frame_latencies: list[float]    = []

    def process_frame(self, frame: np.ndarray) -> tuple[np.ndarray, dict]:
        t0 = time.perf_counter()
        results = self.model.track(frame, conf=self.conf, iou=self.iou,
                                   persist=True, verbose=False)[0]
        latency_ms = (time.perf_counter() - t0) * 1000
        self.frame_latencies.append(latency_ms)

        annotations = []
        if results.boxes.id is not None:
            for box, cls, tid, conf in zip(
                    results.boxes.xyxy, results.boxes.cls,
                    results.boxes.id, results.boxes.conf):
                class_name = results.names[int(cls)]
                track_id   = int(tid)
                x1,y1,x2,y2 = map(int, box.tolist())
                cx, cy = (x1+x2)//2, (y1+y2)//2
                self.track_history[track_id].append((cx, cy))
                self.class_counts[class_name] += 1
                annotations.append({
                    'id': track_id, 'class': class_name,
                    'conf': round(float(conf), 3), 'box': [x1,y1,x2,y2]
                })
                # Draw track trail
                pts = list(self.track_history[track_id])
                for i in range(1, len(pts)):
                    cv2.line(frame, pts[i-1], pts[i], (0,255,255), 2)
                cv2.rectangle(frame, (x1,y1),(x2,y2),(0,200,0),2)
                cv2.putText(frame, f'{class_name} #{track_id} {conf:.2f}',
                            (x1, y1-6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,200,0), 1)

        # HUD overlay
        cv2.putText(frame, f'FPS: {1000/latency_ms:.1f}  Latency: {latency_ms:.0f}ms',
                    (10,25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        return frame, {'latency_ms': latency_ms, 'detections': annotations}

    def analytics(self) -> dict:
        lats = self.frame_latencies
        return {
            'total_frames': len(lats),
            'avg_latency_ms': float(np.mean(lats)) if lats else 0,
            'p95_latency_ms': float(np.percentile(lats, 95)) if lats else 0,
            'class_counts': dict(self.class_counts),
        }` },
    { type: 'code', lang: 'python', src: `# main.py — FastAPI service wrapping DetectionTracker
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from pipeline import DetectionTracker
import numpy as np, cv2, io, asyncio
from PIL import Image
from contextlib import asynccontextmanager

tracker = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global tracker
    tracker = DetectionTracker('yolo26s.pt', conf=0.4)
    yield

app = FastAPI(title='CV Capstone Pipeline', lifespan=lifespan)

@app.post('/detect')
async def detect_image(file: UploadFile = File(...)):
    data  = await file.read()
    img   = np.array(Image.open(io.BytesIO(data)).convert('RGB'))[:,:,::-1]
    frame, meta = tracker.process_frame(img.copy())
    return JSONResponse(meta)

@app.get('/analytics')
async def get_analytics():
    return JSONResponse(tracker.analytics())

@app.get('/stream')
async def live_stream(source: str = '0'):
    async def generate():
        src = int(source) if source.isdigit() else source
        cap = cv2.VideoCapture(src)
        try:
            while True:
                ret, frame = cap.read()
                if not ret: break
                annotated, _ = tracker.process_frame(frame)
                _, jpg = cv2.imencode('.jpg', annotated,
                                       [cv2.IMWRITE_JPEG_QUALITY, 80])
                yield b'--frame\\r\\nContent-Type: image/jpeg\\r\\n\\r\\n' + jpg.tobytes() + b'\\r\\n'
                await asyncio.sleep(0)
        finally:
            cap.release()
    return StreamingResponse(generate(),
                              media_type='multipart/x-mixed-replace; boundary=frame')` },
    { type: 'tip', body: `Package the capstone as a Docker container for reproducible deployment: <code>FROM python:3.11-slim</code> + install requirements + <code>COPY</code> model weights + <code>CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]</code>. This ensures the same environment on your laptop, CI server, and production GPU instance.` },
    { type: 'exercise', title: 'Extend the pipeline with a zone alert', hint: `Define a polygon zone in normalised (0–1) coordinates, track people in street.mp4 with model.track(..., persist=True), count tracked box centres inside the zone with cv2.pointPolygonTest, and record the frames where the count exceeds a threshold.`, solution: `import cv2, numpy as np
from ultralytics import YOLO

model = YOLO('yolo26n.pt')
ZONE = np.array([[0.2, 0.3], [0.8, 0.3], [0.8, 0.9], [0.2, 0.9]], dtype=np.float32)   # normalised polygon
THRESHOLD = 1
alerts, counts = [], []
cap = cv2.VideoCapture('street.mp4')
frame_no = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    frame_no += 1
    h, w = frame.shape[:2]
    zone_px = (ZONE * [w, h]).astype(np.int32)
    r = model.track(frame, persist=True, classes=[0], conf=0.3, verbose=False)[0]
    inside = 0
    for x1, y1, x2, y2 in r.boxes.xyxy.tolist():
        if cv2.pointPolygonTest(zone_px, ((x1 + x2) / 2, (y1 + y2) / 2), False) >= 0:
            inside += 1
    counts.append(inside)
    if inside > THRESHOLD:
        alerts.append(frame_no)
cap.release()
print(f'people in zone per frame: max {max(counts)}, mean {np.mean(counts):.1f}')
print(f'alert frames (> {THRESHOLD} people): {len(alerts)} of {frame_no}')` },
    { type:'mistakes', lang:`python`, items:[{ title:`No latency budget`, wrong:`# ship it — it works on my GPU`, right:`assert p95_latency_ms < 100, 'too slow for 10 FPS'`, why:`Real-time systems fail on the slowest frames. Measure p95 latency on the target hardware.` }] },
    { type:'resources', items:[{ title:`Ultralytics guides`, url:`https://docs.ultralytics.com/guides/`, kind:`Docs`, note:`deployment, region counting and more` }, { title:`Docker for Python developers — FastAPI in containers`, url:`https://fastapi.tiangolo.com/deployment/docker/`, kind:`Docs` }] }
  ]
};


L['cv-w8-quiz'] = {
  title: 'Week 8 Quiz — Production CV & Capstone',
  sections: [
    { type: 'text', body: '<h2>Week 8 Quiz — Production CV & Capstone</h2><p>Test your knowledge of optimisation and export, serving models, MLOps, safety-critical CV and the capstone.</p>' }
  ]
};

})();
