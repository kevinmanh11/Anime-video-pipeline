#!/usr/bin/env python3
"""CPU-only image->video benchmark: camera move + sine warp + particles.
No GPU, numpy+PIL -> ffmpeg rawvideo pipe. 1152x640, 18fps, 5s."""
import subprocess, time, math, random
import numpy as np
from PIL import Image, ImageDraw

SRC = "workspace/proactivity/maple_keyframe/maple_key.png"
OUT = "workspace/cpu_image_video_research/clips/v01_cpu_parallax_warp_la.mp4"
W, H, FPS, DUR = 1152, 640, 18, 5
N = FPS * DUR
random.seed(42)

img = Image.open(SRC).convert("RGB")
# overscan canvas 1.12x for pan/zoom headroom
big = img.resize((int(W*1.12), int(H*1.12)), Image.LANCZOS)
BW, BH = big.size
base = np.asarray(big).astype(np.int16)

# falling leaves: x, y, speed, size, phase, hue-ish color
leaves = [(random.uniform(0, W), random.uniform(-H, H), random.uniform(28, 70),
           random.uniform(3, 8), random.uniform(0, 6.28),
           random.choice([(220,60,30),(240,110,40),(200,40,25),(255,150,60)]))
          for _ in range(90)]

yy, xx = np.mgrid[0:H, 0:W]
# warp weight: stronger at top (canopy/hair), near zero at ground/feet
weight = np.clip(1.0 - yy / (H*0.85), 0, 1) ** 1.5

cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
       "-pix_fmt", "yuv420p", OUT]
t0 = time.time()
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(N):
    t = f / FPS
    p = f / (N - 1)                      # 0..1 progress
    zoom = 1.0 + 0.05 * p                # slow push-in
    cw, ch = int(BW / zoom), int(BH / zoom)
    cx = int((BW - cw) * (0.25 + 0.5 * p))   # pan right
    cy = int((BH - ch) * 0.45)
    frame = base[cy:cy+ch, cx:cx+cw]
    frame = np.asarray(Image.fromarray(frame.astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.int16)
    # sine warp (wind sway), amplitude ~3px at top
    dx = (3.0 * weight * np.sin(yy / 55.0 + t * 2.2)).astype(np.int32)
    sx = np.clip(xx + dx, 0, W - 1)
    frame = frame[yy, sx]
    # warm light breathing +-2%
    frame = np.clip(frame * (1.0 + 0.02 * math.sin(t * 1.4)), 0, 255).astype(np.uint8)
    im = Image.fromarray(frame)
    d = ImageDraw.Draw(im, "RGBA")
    for (lx, ly, sp, sz, ph, col) in leaves:
        x = (lx + 26 * math.sin(t * 1.7 + ph) + t * 14) % (W + 40) - 20
        y = (ly + sp * t) % (H + 40) - 20
        a = 150 + int(70 * math.sin(t * 3 + ph))
        d.ellipse([x-sz, y-sz*0.55, x+sz, y+sz*0.55], fill=col + (a,))
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()
el = time.time() - t0
print(f"v01 {W}x{H} {FPS}fps {DUR}s frames={N} render={el:.2f}s "
      f"ratio={el/DUR:.2f}s-may/1s-phim seed=42(la) rc={proc.returncode}")
