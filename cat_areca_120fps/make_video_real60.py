import math, subprocess, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BG = "workspace/imagine_media/media-generation-edit-the-provided-image-remove-0-c854725a-7c5a-4fee-902c-1cd7600739c9.webp"
SPRITE = "workspace/imagine_media/media-generation-edit-the-provided-image-into-a-0-95954af5-a0c9-4830-aec8-0d65838f51dc.webp"
OUT = "workspace/cat_areca_120fps/meo_treo_cay_cau_60fps_chan_tu_nhien.mp4"
W, H, FPS, DURATION, SS = 720, 1280, 60, 10.0, 2
FRAMES = int(FPS * DURATION)

bg = Image.open(BG).convert("RGB").resize((W * SS, H * SS), Image.LANCZOS)

# --- chroma-key the single cat sprite (one texture only: no crossfade) ---
a = np.asarray(Image.open(SPRITE).convert("RGB")).astype(np.int16)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
d = g - np.maximum(r, b)
alpha = np.clip((70 - d) / 60.0, 0, 1)
g2 = np.where(d > 0, np.minimum(g, np.maximum(r, b) + 12), g)
rgba = np.dstack([r, g2, b, alpha * 255]).astype(np.uint8)
cat_full = Image.fromarray(rgba, "RGBA")
cat_full = cat_full.crop(cat_full.getchannel("A").point(
    lambda v: 255 if v > 12 else 0).getbbox())

WORK_H = 760
WORK_W = round(cat_full.width * WORK_H / cat_full.height)
cat = cat_full.resize((WORK_W, WORK_H), Image.LANCZOS)
print("working cat size:", cat.size)

def part_mask(points, feather=3, discs=()):
    m = Image.new("L", cat.size, 0)
    dr = ImageDraw.Draw(m)
    dr.polygon([(x * WORK_W, y * WORK_H) for x, y in points], fill=255)
    for cx, cy, rad in discs:  # joint discs keep limbs attached when rotated
        dr.ellipse([(cx - rad) * WORK_W, (cy - rad * WORK_W / WORK_H) * WORK_H,
                    (cx + rad) * WORK_W, (cy + rad * WORK_W / WORK_H) * WORK_H],
                   fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather))
    # intersect with cat alpha
    ca = np.asarray(cat.getchannel("A")).astype(np.float32) / 255
    mm = np.asarray(m).astype(np.float32) / 255
    return Image.fromarray((np.minimum(ca, mm) * 255).astype(np.uint8))

def make_part(points, discs=()):
    p = cat.copy()
    p.putalpha(part_mask(points, discs=discs))
    return p

# movable parts, in normalized sprite coordinates
tail = make_part([(0, 0.58), (0.30, 0.64), (0.33, 0.84), (0.26, 1.0), (0, 1.0)],
                 discs=[(0.30, 0.84, 0.13)])
arm = make_part([(0.67, 0), (1, 0), (1, 0.38), (0.74, 0.45), (0.63, 0.35)],
                discs=[(0.66, 0.40, 0.16)])
hind = make_part([(0.65, 0.60), (1, 0.62), (1, 0.90), (0.70, 0.93), (0.61, 0.76)],
                 discs=[(0.67, 0.72, 0.17)])
head = make_part([(0, 0), (0.62, 0), (0.70, 0.28), (0.58, 0.44),
                  (0.30, 0.48), (0, 0.42)],
                 discs=[(0.38, 0.42, 0.20)])

# Base body: tail region becomes transparent (it sits against the garden),
# but arm/hind regions are inpainted with plain fur instead of holes, so no
# background streaks show through the belly when a leg moves away. The
# original limb silhouettes remain as the far-side legs gripping the trunk.
from scipy import ndimage as _ndi
base_arr = np.asarray(cat).astype(np.float32)
orig_alpha = base_arr[..., 3].copy()
tail_erase = np.asarray(part_mask(
    [(0, 0.60), (0.27, 0.66), (0.30, 0.84), (0.24, 1.0), (0, 1.0)],
    feather=2)).astype(np.float32) / 255
limb_erase = np.zeros_like(tail_erase)
for pts in ([(0.70, 0), (1, 0), (1, 0.36), (0.76, 0.42), (0.67, 0.34)],
            [(0.68, 0.62), (1, 0.64), (1, 0.88), (0.72, 0.90), (0.65, 0.76)]):
    limb_erase = np.maximum(limb_erase, np.asarray(
        part_mask(pts, feather=2)).astype(np.float32) / 255)
hole = (limb_erase > 0.5) & (orig_alpha > 200)
valid = (orig_alpha > 200) & ~hole
_, nearest = _ndi.distance_transform_edt(~valid, return_indices=True)
filled = base_arr[nearest[0], nearest[1]]
blend = np.clip(limb_erase, 0, 1)[..., None]
base_arr[..., :3] = base_arr[..., :3] * (1 - blend) + filled[..., :3] * blend
# remove the original paw silhouettes outside the body core (they would
# otherwise linger as pale blocks against the trunk), keep interior fur
yy, xx = np.mgrid[0:WORK_H, 0:WORK_W]
xn, yn = xx / WORK_W, yy / WORK_H
boundary = np.where(yn < 0.5, 0.70, 0.76)
outside = np.clip((xn - boundary) / 0.04, 0, 1)
alpha_erase = limb_erase * outside
alpha_erase = np.asarray(Image.fromarray(
    (alpha_erase * 255).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
base_arr[..., 3] = orig_alpha * (1 - tail_erase) * (1 - alpha_erase)
base = Image.fromarray(np.clip(base_arr, 0, 255).astype(np.uint8), "RGBA")

shadow_src = Image.new("RGBA", cat.size, (20, 30, 15, 0))
shadow_src.putalpha(cat.getchannel("A").point(lambda v: int(v * 0.28)))
shadow_src = shadow_src.filter(ImageFilter.GaussianBlur(6))

TAIL_PIVOT = (0.30 * WORK_W, 0.84 * WORK_H)
ARM_PIVOT = (0.66 * WORK_W, 0.40 * WORK_H)
HIND_PIVOT = (0.67 * WORK_W, 0.72 * WORK_H)
HEAD_PIVOT = (0.38 * WORK_W, 0.42 * WORK_H)

def shaped(x, k=1.7):
    """Sine with dwell at the extremes: paw reaches, grips, then pulls."""
    return math.tanh(k * math.sin(x)) / math.tanh(k)

def assemble(phase):
    """One cat, articulated parts, strong natural climbing gait."""
    reach = shaped(phase)                    # front paw: reach up / pull down
    push = shaped(phase + math.pi)           # hind paw opposite phase
    canvas = Image.new("RGBA", cat.size, (0, 0, 0, 0))
    # tail counterbalances with a lag, wide swing
    canvas.alpha_composite(
        tail.rotate(16 * shaped(phase - 1.1, 1.2),
                    resample=Image.BICUBIC, center=TAIL_PIVOT),
        (round(6 * math.sin(phase - 1.1)), 0))
    canvas.alpha_composite(base)
    # hind leg steps up then pushes down hard
    canvas.alpha_composite(
        hind.rotate(14 * push, resample=Image.BICUBIC, center=HIND_PIVOT),
        (round(5 * push), round(-16 * push)))
    # front paw reaches high, grips (dwell), pulls the body up
    canvas.alpha_composite(
        arm.rotate(15 * reach, resample=Image.BICUBIC, center=ARM_PIVOT),
        (round(7 * math.cos(phase)), round(-22 * reach)))
    # body stretches on the reach, scrunches on the push; slight tilt
    stretch = 1 + 0.065 * shaped(phase + 0.5, 1.3)
    squash = 1 - 0.030 * shaped(phase + 0.5, 1.3)
    canvas = canvas.resize((round(WORK_W * squash), round(WORK_H * stretch)),
                           Image.BICUBIC)
    canvas = canvas.rotate(2.6 * shaped(phase - 0.4, 1.2),
                           resample=Image.BICUBIC, expand=True)
    return canvas

def smootherstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)

if "--test" in sys.argv:
    sheet = Image.new("RGB", (8 * 300, 560), (255, 255, 255))
    bg_small = bg.resize((W, H), Image.BOX)
    for j in range(8):
        ph = j * math.pi / 4
        spr = assemble(ph)
        spr = spr.resize((round(spr.width * 430 / spr.height), 430), Image.LANCZOS)
        tile = bg_small.crop((230, 330, 530, 890)).copy()
        tile.paste(spr, (150 - spr.width // 2, 500 - spr.height), spr)
        sheet.paste(tile, (j * 300, 0))
    sheet.save("workspace/cat_areca_120fps/preview_gait_extremes.jpg", quality=90)
    print("test sheet saved")
    sys.exit(0)

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-crf", "16",
       "-preset", "fast", "-tune", "animation",
       "-x264-params", "scenecut=0:keyint=1200:min-keyint=1200",
       "-movflags", "+faststart", OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

TOTAL_CYCLES = 5.2

def state(t):
    p = smootherstep((t - 0.4) / 8.4)          # climb 0.4s -> 8.8s
    phase = 2 * math.pi * TOTAL_CYCLES * p     # limbs tied to distance
    height = 355 + (245 - 355) * p
    bottom = 1195 + (372 - 1195) * p
    trunk_cx = 492 + (444 - 492) * p
    center_x = trunk_cx - (88 + (62 - 88) * p)
    if 0 < p < 1:
        env = math.sin(math.pi * p)
        # body surges up on each pull, settles on each grip
        bottom += 5.5 * math.sin(phase - math.pi / 2) * env
        center_x += 3.5 * math.sin(phase) * env
    else:
        phase += 2 * math.pi * 0.06 * max(0.0, t - 8.8)
    return phase, height, bottom, center_x

for i in range(FRAMES):
    t = i / FPS
    phase, height, bottom, center_x = state(t)
    target_h = round(height * SS)
    target_w = round(WORK_W * target_h / WORK_H)
    shadow = shadow_src.resize((target_w, target_h), Image.LANCZOS)

    # temporal supersampling: average 3 sub-frames for real-camera motion
    # blur on the fast limbs, which also removes strobing at 60fps
    pad = 24
    sprite = Image.new("RGBA", (target_w + 2 * pad, target_h + 2 * pad),
                       (0, 0, 0, 0))
    for dt, weight in ((-0.5 / FPS, 0.25), (0.0, 0.5), (0.5 / FPS, 0.25)):
        ph, hgt, bot, cx = state(t + dt)
        sub = assemble(ph)
        sh = round(hgt * SS)
        sw = round(sub.width * sh / sub.height)
        sub = sub.resize((sw, sh), Image.LANCZOS)
        sub.putalpha(sub.getchannel("A").point(
            lambda v, w=weight: min(255, int(v * w * 2.2))))
        sprite.alpha_composite(sub, (
            pad + round((cx - center_x) * SS + (target_w - sw) / 2),
            pad + round((bot - bottom) * SS + (target_h - sh))))
    target_w, target_h = sprite.size

    frame = bg.copy()
    left = round(center_x * SS - (target_w - 2 * pad) / 2) - pad
    top = round(bottom * SS - (target_h - 2 * pad)) - pad
    frame.paste(shadow, (left + pad + 11 * SS, top + pad + 9 * SS), shadow)
    frame.paste(sprite, (left, top), sprite)
    frame = frame.resize((W, H), Image.BOX)
    proc.stdin.write(frame.tobytes())
    if i % 150 == 0:
        print(f"frame {i}/{FRAMES}")

proc.stdin.close()
proc.wait()
print("ffmpeg exit:", proc.returncode, "size:", os.path.getsize(OUT))
