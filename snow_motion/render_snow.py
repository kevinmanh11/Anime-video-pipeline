#!/usr/bin/env python3
"""Animate Snow still (no model file in repo) as 2.5D idle: sway, breathe, blink, snow."""
import math, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path('/home/hatch/workspace/anime_character_studio_research/deep_read/openvibemodel/examples/snow/output/Full.webp')
OUT = Path('/home/hatch/workspace/snow_motion/clips/v02_snow_idle_10s.mp4')
W, H, FPS, DUR = 720, 1280, 24, 10
N = FPS * DUR

im = Image.open(SRC).convert('RGB')
arr = np.asarray(im).astype(np.float32)
bg = np.array([234, 240, 247], dtype=np.float32)
dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
alpha = np.clip((dist - 14) / 26.0, 0, 1)
# keep interior whites: only fade near-bg pixels connected-ish via blur of alpha
alpha_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
char = im.convert('RGBA'); char.putalpha(alpha_img)
bbox = alpha_img.getbbox()
char = char.crop(bbox)
print('char', char.size, 'bbox', bbox, flush=True)

# scale character to height 1120
target_h = 1120
scale = target_h / char.height
char = char.resize((round(char.width * scale), target_h), Image.LANCZOS)
cw, ch = char.size
char_np = np.asarray(char)

# eye positions estimated on cropped/scaled char (fractions from viewing Full.webp)
# original eyes approx x 500/635 of 1134, y 205 of 1800; bbox offset applied below
ox, oy = bbox[0], bbox[1]
def to_char(x, y):
    return ((x - ox) * scale, (y - oy) * scale)
EYES = [to_char(505, 208), to_char(640, 208)]
EYE_R = (26 * scale, 30 * scale)
print('eyes', EYES, EYE_R, flush=True)

random.seed(7)
flakes = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.2, 3.4), random.uniform(14, 42), random.uniform(0, 6.28)) for _ in range(130)]

def background(t):
    top = np.array([214, 230, 244], float); bot = np.array([243, 248, 252], float)
    grad = np.linspace(0, 1, H)[:, None, None]
    img = (top * (1 - grad) + bot * grad).astype(np.uint8)
    img = np.repeat(img, W, axis=1)
    base = Image.fromarray(img).convert('RGBA')
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for cx, cy, r in [(90, 210, 150), (640, 150, 180), (610, 1010, 210), (70, 1080, 170)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 42))
    d.ellipse([-160, 1135, W + 160, 1360], fill=(255, 255, 255, 165))
    base.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(18)))
    return base

def warp(t):
    """Horizontal slice displacement: hair/tail sway more, feet planted."""
    out = np.zeros_like(char_np)
    breathe = math.sin(t * 2 * math.pi / 3.6)
    for y in range(ch):
        fy = y / ch  # 0 top, 1 feet
        sway_amp = 7.0 * (1 - fy) ** 1.6 + 2.0 * fy * (1 - fy)
        dx = int(round(math.sin(t * 2 * math.pi / 4.8 - fy * 1.7) * sway_amp))
        # tail zone (lower sides) extra lag
        if fy > 0.52:
            dx += int(round(math.sin(t * 2 * math.pi / 3.1 - 1.2) * 3.0 * (fy - 0.52) * 2))
        if dx > 0:
            out[y, dx:] = char_np[y, :-dx]
        elif dx < 0:
            out[y, :dx] = char_np[y, -dx:]
        else:
            out[y] = char_np[y]
    img = Image.fromarray(out)
    # breathing scale around feet
    sx = 1 + 0.006 * breathe; sy = 1 + 0.008 * breathe
    nw, nh = round(cw * sx), round(ch * sy)
    img = img.resize((nw, nh), Image.BILINEAR)
    canvas = Image.new('RGBA', (cw + 40, ch + 10), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((cw + 40 - nw) // 2, ch + 10 - nh))
    # gentle whole-body tilt around feet
    ang = math.sin(t * 2 * math.pi / 4.8) * 0.55
    canvas = canvas.rotate(ang, resample=Image.BILINEAR, center=(canvas.width / 2, canvas.height - 6))
    return canvas, breathe

def blink_amount(t):
    # blinks at ~1.6s, 4.4s, 7.1s, 9.3s; 0.22s each
    for c in (1.6, 4.4, 7.1, 9.3):
        d = abs(t - c)
        if d < 0.11:
            return math.cos(d / 0.11 * math.pi / 2) ** 1.5
    return 0.0

proc = subprocess.Popen([
    'ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
    '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', str(OUT)],
    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for i in range(N):
    t = i / FPS
    frame = background(t)
    body, breathe = warp(t)
    bob = int(round(math.sin(t * 2 * math.pi / 3.6 - 0.6) * 4))
    x = (W - body.width) // 2 + int(round(math.sin(t * 2 * math.pi / 9.6) * 6))
    y = H - 92 - body.height + bob
    # shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sw = 300 - bob * 3
    sd.ellipse([W/2 - sw/2, 1172, W/2 + sw/2, 1212], fill=(90, 115, 140, 70))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    frame.alpha_composite(body, (x, y))
    # blink overlay (approx eye pos follows body placement)
    ba = blink_amount(t)
    if ba > 0.03:
        d = ImageDraw.Draw(frame, 'RGBA')
        for ex, ey in EYES:
            cx = x + 20 + ex; cy = y + 10 + (ch - target_h) + ey + bob * 0
            rx, ry = EYE_R[0] * 1.05, EYE_R[1] * 0.72 * ba
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(250, 243, 238, int(235 * ba)))
            d.arc([cx - rx, cy - ry * 0.9, cx + rx, cy + ry * 0.9], 15, 165, fill=(70, 70, 85, int(220 * ba)), width=3)
    # falling snow
    d = ImageDraw.Draw(frame, 'RGBA')
    for fx, fy0, r, speed, ph in flakes:
        yy = (fy0 + t * speed) % (H + 20) - 10
        xx = fx + math.sin(t * 0.9 + ph) * 12
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 205))
    proc.stdin.write(frame.convert('RGB').tobytes())
    if i % 48 == 0:
        print(f'{i}/{N}', flush=True)
proc.stdin.close(); proc.wait()
print('done', OUT, OUT.stat().st_size)
