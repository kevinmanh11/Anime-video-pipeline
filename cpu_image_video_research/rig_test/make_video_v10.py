#!/usr/bin/env python3
import math, random, subprocess, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

OUT = "/home/hatch/workspace/cpu_image_video_research/rig_test/textrig/out/"
BG = "/home/hatch/workspace/proactivity/maple_keyframe/maple_key.png"
W, H, FPS, DUR = 720, 1280, 18, 20.0
random.seed(42)

def gif_frames(name):
    im = Image.open(OUT + name); fr = []
    for i in range(im.n_frames):
        im.seek(i); fr.append(im.convert("RGB").copy())
    return fr

def key_bg(frame):
    a = np.asarray(frame).astype(int)
    dark = (a.max(axis=2) < 70).astype(np.uint8)
    n, lab = cv2.connectedComponents(dark, 4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    return Image.fromarray(np.dstack([np.asarray(frame), alpha]))

swing = [key_bg(f) for f in gif_frames("hanfu4seg_swing.gif")]  # 60f 2s
idle = [key_bg(f) for f in gif_frames("hanfu4seg_idle.gif")]    # 120f 4s
bg0 = Image.open(BG).convert("RGB")
# portrait crop center, darken+blur slightly
bw, bh = bg0.size; cw = int(bh * W / H)
bg = bg0.crop(((bw-cw)//2, 0, (bw+cw)//2, bh)).resize((W, H)).filter(ImageFilter.GaussianBlur(2))
bg = Image.blend(bg, Image.new("RGB", (W, H), (20, 24, 48)), 0.25)

leaves = [(random.random()*W, random.random()*H, random.uniform(30, 70),
           random.uniform(0, 6.28), random.uniform(6, 13)) for _ in range(36)]

# scene plan: (kind, start, end, zoom)
scenes = [("idle", 0, 4, 1.0), ("swing", 4, 6, 1.15), ("swing", 6, 8, 0.95),
          ("idle", 8, 12, 1.25), ("swing", 12, 14, 1.3), ("swing", 14, 16, 1.0),
          ("idle", 16, 20, 1.1)]

def char_at(t):
    for kind, s, e, zoom in scenes:
        if s <= t < e:
            src = swing if kind == "swing" else idle
            idx = int((t - s) * 30) % len(src)
            return src[idx], zoom, kind, t - s
    return idle[0], 1.0, "idle", 0

t0 = time.time(); frames = []
for f in range(int(DUR * FPS)):
    t = f / FPS
    # bg parallax drift
    dx = int(14 * math.sin(t * 0.35)); dy = int(8 * math.cos(t * 0.27))
    canvas = Image.new("RGB", (W, H), (20, 24, 48))
    canvas.paste(bg, (dx - 14, dy - 8))
    ch, zoom, kind, lt = char_at(t)
    size = int(1080 * zoom)
    ch_r = ch.resize((size, size), Image.LANCZOS)
    shake = 0
    if kind == "swing" and 0.8 < lt < 1.0:
        shake = int(10 * math.sin(t * 90))
    x = (W - size)//2 + shake; y = H - size - 30
    canvas.paste(ch_r, (x, y), ch_r)
    d = ImageDraw.Draw(canvas, "RGBA")
    # slash arc + speed lines at slash moment
    if kind == "swing" and 0.78 < lt < 1.05:
        k = 1 - abs(lt - 0.9) / 0.15
        d.arc([W//2-330, 260, W//2+380, 900], -70, 55, fill=(190, 230, 255, int(220*k)), width=14)
        d.arc([W//2-290, 300, W//2+340, 860], -65, 50, fill=(255, 255, 255, int(200*k)), width=6)
        for i in range(14):
            yy = 180 + i * 62 + int(20*math.sin(i*7))
            d.line([0, yy, 150+((i*53) % 160), yy-26], fill=(255, 255, 255, int(120*k)), width=3)
            d.line([W, yy+30, W-150-((i*41) % 160), yy+4], fill=(255, 255, 255, int(120*k)), width=3)
    # falling leaves
    for (lx, ly, sp, ph, sz) in leaves:
        yy = (ly + t * sp) % (H + 40) - 20
        xx = lx + 26 * math.sin(t * 1.3 + ph)
        d.ellipse([xx, yy, xx+sz, yy+sz*0.55], fill=(232, 130, 60, 200))
    frames.append(canvas)
el = time.time() - t0
out = "/home/hatch/workspace/cpu_image_video_research/clips/v10_hanfu_20s_cpu.mp4"
proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
    "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for fr in frames: proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
idx = [18, 90, 117, 180, 234, 324]
strip = Image.new("RGB", (240*len(idx), 427), "white")
for i, ix in enumerate(idx): strip.paste(frames[ix].resize((240, 427)), (i*240, 0))
strip.save("/home/hatch/workspace/cpu_image_video_research/frames/v10_strip.png")
print(f"frames={len(frames)} compose={el:.1f}s rc={proc.returncode}")
