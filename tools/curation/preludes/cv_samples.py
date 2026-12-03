# Sample files for the Computer Vision course — creates every file the lessons read. Run once per folder.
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
                                        "street.jpg", "video.mp4", "street.mp4"]))
