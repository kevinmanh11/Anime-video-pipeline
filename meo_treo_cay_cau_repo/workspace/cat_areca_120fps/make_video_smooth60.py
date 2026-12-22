import math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BG = "workspace/imagine_media/media-generation-edit-the-provided-image-remove-0-c854725a-7c5a-4fee-902c-1cd7600739c9.webp"
SPRITE = "workspace/imagine_media/media-generation-edit-the-provided-image-into-a-0-95954af5-a0c9-4830-aec8-0d65838f51dc.webp"
OUT = "workspace/cat_areca_120fps/meo_treo_cay_cau_60fps_muot_khong_nhap_nhay.mp4"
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

def part_mask(points, feather=3):
    m = Image.new("L", cat.size, 0)
    ImageDraw.Draw(m).polygon(
        [(x * WORK_W, y * WORK_H) for x, y in points], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather))
    # intersect with cat alpha
    ca = np.asarray(cat.getchannel("A")).astype(np.float32) / 255
    mm = np.asarray(m).astype(np.float32) / 255
    return Image.fromarray((np.minimum(ca, mm) * 255).astype(np.uint8))

def make_part(points):
    p = cat.copy()
    p.putalpha(part_mask(points))
    return p

# movable parts, in normalized sprite coordinates
tail = make_part([(0, 0.58), (0.30, 0.64), (0.33, 0.84), (0.26, 1.0), (0, 1.0)])
arm = make_part([(0.67, 0), (1, 0), (1, 0.38), (0.74, 0.45), (0.63, 0.35)])
hind = make_part([(0.65, 0.60), (1, 0.62), (1, 0.90), (0.70, 0.93), (0.61, 0.76)])

# base body: erase slightly smaller regions so joints keep an overlap
base_alpha = np.asarray(cat.getchannel("A")).astype(np.float32)
for pts in ([(0, 0.60), (0.27, 0.66), (0.30, 0.84), (0.24, 1.0), (0, 1.0)],
            [(0.70, 0), (1, 0), (1, 0.36), (0.76, 0.42), (0.67, 0.34)],
            [(0.68, 0.62), (1, 0.64), (1, 0.88), (0.72, 0.90), (0.65, 0.76)]):
    erase = np.asarray(part_mask(pts, feather=2)).astype(np.float32) / 255
    base_alpha *= (1 - erase)
base = cat.copy()
base.putalpha(Image.fromarray(base_alpha.astype(np.uint8)))

shadow_src = Image.new("RGBA", cat.size, (20, 30, 15, 0))
shadow_src.putalpha(cat.getchannel("A").point(lambda v: int(v * 0.28)))
shadow_src = shadow_src.filter(ImageFilter.GaussianBlur(6))

TAIL_PIVOT = (0.30 * WORK_W, 0.84 * WORK_H)
ARM_PIVOT = (0.66 * WORK_W, 0.40 * WORK_H)
HIND_PIVOT = (0.67 * WORK_W, 0.72 * WORK_H)

def assemble(phase):
    """One cat, parts rotated by smooth sinusoids. No blending of poses."""
    s = math.sin(phase)
    canvas = Image.new("RGBA", cat.size, (0, 0, 0, 0))
    canvas.alpha_composite(tail.rotate(7 * math.sin(phase - 0.9),
                                       resample=Image.BICUBIC, center=TAIL_PIVOT))
    canvas.alpha_composite(base)
    canvas.alpha_composite(hind.rotate(-5 * math.sin(phase + math.pi),
                                       resample=Image.BICUBIC, center=HIND_PIVOT))
    canvas.alpha_composite(arm.rotate(6.5 * s,
                                      resample=Image.BICUBIC, center=ARM_PIVOT))
    # gentle whole-body stretch / squash + tilt, anchored later at the paws
    stretch = 1 + 0.038 * math.sin(phase + 0.6)
    squash = 1 - 0.018 * math.sin(phase + 0.6)
    canvas = canvas.resize((round(WORK_W * squash), round(WORK_H * stretch)),
                           Image.BICUBIC)
    canvas = canvas.rotate(1.1 * math.sin(phase - 0.4),
                           resample=Image.BICUBIC, expand=True)
    return canvas

def smootherstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-crf", "16",
       "-preset", "medium", "-tune", "animation",
       "-x264-params", "scenecut=0:keyint=1200:min-keyint=1200",
       "-movflags", "+faststart", OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

TOTAL_CYCLES = 4.5
for i in range(FRAMES):
    t = i / FPS
    p = smootherstep((t - 0.4) / 8.4)          # climb 0.4s -> 8.8s
    phase = 2 * math.pi * TOTAL_CYCLES * p     # limbs tied to distance
    height = 355 + (245 - 355) * p
    bottom = 1195 + (372 - 1195) * p
    trunk_cx = 492 + (444 - 492) * p
    center_x = trunk_cx - (88 + (62 - 88) * p)
    if 0 < p < 1:
        env = math.sin(math.pi * p)
        bottom += 2.2 * math.sin(phase - math.pi / 2) * env
        center_x += 1.4 * math.sin(phase) * env
    else:
        phase += 2 * math.pi * 0.06 * max(0.0, t - 8.8)  # gentle breathing sway

    sprite = assemble(phase)
    target_h = round(height * SS)
    target_w = round(sprite.width * target_h / sprite.height)
    sprite = sprite.resize((target_w, target_h), Image.LANCZOS)
    shadow = shadow_src.resize((target_w, target_h), Image.LANCZOS)

    frame = bg.copy()
    left = round(center_x * SS - target_w / 2)
    top = round(bottom * SS - target_h)
    frame.paste(shadow, (left + 11 * SS, top + 9 * SS), shadow)
    frame.paste(sprite, (left, top), sprite)
    frame = frame.resize((W, H), Image.BOX)
    proc.stdin.write(frame.tobytes())
    if i % 150 == 0:
        print(f"frame {i}/{FRAMES}")

proc.stdin.close()
proc.wait()
print("ffmpeg exit:", proc.returncode, "size:", os.path.getsize(OUT))
