#!/usr/bin/env python3
"""Snow walk/run/jump puppet from still image (repo has no model file)."""
import math, random, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path('/home/hatch/workspace/anime_character_studio_research/deep_read/openvibemodel/examples/snow/output/Full.webp')
OUT = Path('/home/hatch/workspace/snow_motion/clips/v07_snow_walk_run_jump_10s.mp4')
W, H, FPS, DUR = 540, 960, 24, 10
N = FPS * DUR

im = Image.open(SRC).convert('RGB')
arr = np.asarray(im).astype(np.float32)
bg = np.array([234, 240, 247], np.float32)
dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
alpha = Image.fromarray((np.clip((dist - 14) / 26, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
char = im.convert('RGBA'); char.putalpha(alpha)
char = char.crop(alpha.getbbox())          # 741x1692
S = 880 / char.height
char = char.resize((round(char.width * S), 880), Image.LANCZOS)
CW, CH = char.size
print('char', char.size, flush=True)
del arr, dist

def poly_mask(points):
    m = Image.new('L', (CW, CH), 0)
    ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in points], fill=255)
    return m.filter(ImageFilter.GaussianBlur(1.5))

# polygons in cropped-char coordinates (741x1692 space)
LEG_L = [(130, 810), (272, 810), (268, 1692), (98, 1692)]
LEG_R = [(330, 810), (430, 810), (472, 1692), (318, 1692)]
TAIL = [(0, 800), (150, 800), (120, 1450), (0, 1450)]
TAIL2 = [(470, 950), (741, 1000), (741, 1420), (480, 1400)]

def extract(mask):
    part = char.copy()
    a = np.minimum(np.asarray(char.split()[3]), np.asarray(mask))
    part.putalpha(Image.fromarray(a.astype(np.uint8)))
    return part

legL, legR = extract(poly_mask(LEG_L)), extract(poly_mask(LEG_R))
tail_mask = Image.fromarray(np.maximum(np.asarray(poly_mask(TAIL)), np.asarray(poly_mask(TAIL2))).astype(np.uint8))
tail = extract(tail_mask)
body = char.copy()
ba = np.asarray(body.split()[3]).astype(np.int16)
for m in (poly_mask(LEG_L), poly_mask(LEG_R), tail_mask):
    ba = np.minimum(ba, 255 - np.asarray(m).astype(np.int16))
body.putalpha(Image.fromarray(np.clip(ba, 0, 255).astype(np.uint8)))
HIP_L, HIP_R = (200 * S, 800 * S), (390 * S, 800 * S)
EYES = [(269 * S, 179 * S), (404 * S, 179 * S)]
EYE_R = (24 * S, 27 * S)

random.seed(11)
flakes = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1, 2.6), random.uniform(12, 38), random.uniform(0, 6.28)) for _ in range(90)]

def background():
    top = np.array([214, 230, 244], float); bot = np.array([243, 248, 252], float)
    grad = np.linspace(0, 1, H)[:, None, None]
    img = np.repeat((top * (1 - grad) + bot * grad).astype(np.uint8), W, axis=1)
    base = Image.fromarray(img).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for cx, cy, r in [(70, 160, 110), (480, 120, 130), (460, 760, 150), (50, 810, 120)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 42))
    d.ellipse([-120, 850, W + 120, 1020], fill=(255, 255, 255, 165))
    base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(14)))
    return base

BG = background()

def paste_part(canvas, part, pivot, dest, angle, sy=1.0):
    p = part
    px, py = pivot
    if sy != 1.0:
        p = p.resize((CW, round(CH * sy)), Image.BILINEAR); py *= sy
    if angle:
        p = p.rotate(angle, resample=Image.BILINEAR, center=(px, py))
    canvas.alpha_composite(p, (round(dest[0] - px), round(dest[1] - py)))

def smooth(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)

def blink(t):
    for c in (1.8, 5.2, 8.9):
        d = abs(t - c)
        if d < 0.11:
            return math.cos(d / 0.11 * math.pi / 2) ** 1.5
    return 0.0

proc = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
    '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', str(OUT)],
    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for i in range(N):
    t = i / FPS
    # timeline parameters
    if t < 0.5:
        mode, scale, freq, swing, bob_amp = 'idle', 0.78, 0, 0, 2
        phase = 0
    elif t < 3.5:
        u = (t - 0.5) / 3; mode = 'walk'; scale = 0.78 + 0.08 * u
        freq, swing, bob_amp = 1.7, 6, 5; phase = (t - 0.5) * freq * 2 * math.pi
    elif t < 6.5:
        u = (t - 3.5) / 3; mode = 'run'; scale = 0.86 + 0.02 * u
        freq, swing, bob_amp = 2.7, 9, 11; phase = 3 * 1.7 * 2 * math.pi + (t - 3.5) * freq * 2 * math.pi
    elif t < 7.0:
        mode, scale, swing, bob_amp = 'crouch', 0.88, 0, 0; phase = 0
    elif t < 8.2:
        mode, scale, swing, bob_amp = 'jump', 0.88, 0, 0; phase = 0
    elif t < 8.6:
        mode, scale, swing, bob_amp = 'land', 0.88, 0, 0; phase = 0
    else:
        mode, scale, swing, bob_amp = 'idle', 0.88, 0, 2; phase = 0

    jump_h = 0; squash = 1.0; leg_tuck = 0
    if mode == 'crouch':
        squash = 1 - 0.10 * smooth(6.5, 7.0, t)
    elif mode == 'jump':
        u = (t - 7.0) / 1.2; jump_h = 100 * 4 * u * (1 - u)
        squash = 1.05; leg_tuck = math.sin(u * math.pi)
    elif mode == 'land':
        squash = 1 - 0.09 * math.sin((t - 8.2) / 0.4 * math.pi)

    bob = -abs(math.sin(phase)) * bob_amp if mode in ('walk', 'run') else math.sin(t * 1.75) * bob_amp
    roll = math.sin(phase) * (2.2 if mode == 'run' else 1.4) if mode in ('walk', 'run') else math.sin(t * 1.3) * 0.5
    sway_x = math.sin(t * 1.31) * 4

    # compose character on own canvas
    pad = 90
    cc = Image.new('RGBA', (CW + pad * 2, CH + 40), (0, 0, 0, 0))
    ox, oy = pad, 20
    tail_ang = math.sin(t * (3.4 if mode == 'run' else 2.0) - 1.0) * (7 if mode == 'run' else 4)
    paste_part(cc, tail, (CW / 2, 500 * S), (ox + CW / 2, oy + 500 * S + bob * 0.4), tail_ang)
    if mode in ('walk', 'run'):
        aL = math.sin(phase) * swing; aR = math.sin(phase + math.pi) * swing
        liftL = max(0, math.cos(phase)) * (16 if mode == 'run' else 9)
        liftR = max(0, -math.cos(phase)) * (16 if mode == 'run' else 9)
        syL = 1 - 0.05 * max(0, math.cos(phase)); syR = 1 - 0.05 * max(0, -math.cos(phase))
    elif mode == 'jump':
        aL, aR = 14 * leg_tuck, -14 * leg_tuck; liftL = liftR = 26 * leg_tuck
        syL = syR = 1 - 0.18 * leg_tuck
    elif mode in ('crouch', 'land'):
        aL, aR = 6, -6; liftL = liftR = 0; syL = syR = 0.94
    else:
        aL = aR = liftL = liftR = 0; syL = syR = 1.0
    # dark backing so gaps between swinging legs read as shadow, not white slits
    back = Image.new('RGBA', cc.size, (0, 0, 0, 0))
    ImageDraw.Draw(back).polygon([(ox + x * S, oy + y * S + bob) for x, y in
        [(252, 810), (348, 810), (360, 1692), (240, 1692)]], fill=(35, 38, 46, 210))
    cc.alpha_composite(back.filter(ImageFilter.GaussianBlur(2)))
    paste_part(cc, legL, HIP_L, (ox + HIP_L[0], oy + HIP_L[1] + bob - liftL), aL, syL)
    paste_part(cc, legR, HIP_R, (ox + HIP_R[0], oy + HIP_R[1] + bob - liftR), aR, syR)
    paste_part(cc, body, (CW / 2, CH), (ox + CW / 2 + sway_x, oy + CH + bob), roll, squash)

    # blink
    ba = blink(t)
    if ba > 0.03:
        d = ImageDraw.Draw(cc, 'RGBA')
        for ex, ey in EYES:
            cx, cy = ox + ex + sway_x, oy + ey + bob
            rx, ry = EYE_R[0] * 1.05, EYE_R[1] * 0.72 * ba
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(250, 243, 238, int(235 * ba)))
            d.arc([cx - rx, cy - ry, cx + rx, cy + ry], 15, 165, fill=(70, 70, 85, int(220 * ba)), width=2)

    nw, nh = round(cc.width * scale), round(cc.height * scale)
    cc = cc.resize((nw, nh), Image.BILINEAR)
    frame = BG.copy()
    ground_y = 905
    # shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    swd = 230 * scale * (1 - jump_h / 900)
    sd.ellipse([W/2 - swd/2, ground_y - 14, W/2 + swd/2, ground_y + 16],
               fill=(90, 115, 140, int(75 * (1 - jump_h / 420))))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    # dust
    dust = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dust)
    if mode == 'run':
        for k in range(3):
            u = ((t * 2.7 + k / 3) % 1)
            cx = W/2 + (k - 1) * 55; r = 12 + u * 30
            dd.ellipse([cx - r, ground_y - r * 0.45, cx + r, ground_y + r * 0.45],
                       fill=(255, 255, 255, int(120 * (1 - u))))
    if mode == 'land':
        u = (t - 8.2) / 0.4; r = 40 + u * 130
        dd.ellipse([W/2 - r, ground_y - r * 0.22, W/2 + r, ground_y + r * 0.22],
                   outline=(255, 255, 255, int(170 * (1 - u))), width=5)
    frame.alpha_composite(dust.filter(ImageFilter.GaussianBlur(4)))
    frame.alpha_composite(cc, ((W - nw) // 2, round(ground_y - nh + 18 - jump_h)))
    # snow
    d = ImageDraw.Draw(frame, 'RGBA')
    for fx, fy0, r, speed, ph in flakes:
        yy = (fy0 + t * speed) % (H + 16) - 8
        xx = fx + math.sin(t * 0.9 + ph) * 9
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 205))
    proc.stdin.write(frame.convert('RGB').tobytes())
    if i % 48 == 0:
        print(f'{i}/{N} {mode}', flush=True)
proc.stdin.close(); proc.wait()
print('done', OUT, OUT.stat().st_size)
