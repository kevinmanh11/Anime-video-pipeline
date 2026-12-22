import math, subprocess, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

BG = "workspace/imagine_media/media-generation-edit-the-provided-image-remove-0-c854725a-7c5a-4fee-902c-1cd7600739c9.webp"
SHEET = "workspace/imagine_media/media-generation-create-a-3-columns-by-2-rows-s-0-2d94f4be-3f66-4ba0-8ef6-f7486ee0d88e.webp"
SITTING = "workspace/imagine_media/media-generation-edit-the-provided-image-keep-t-0-734c1d2e-eea0-4de3-bd73-0a86b07213c9.webp"
OUT = "workspace/cat_areca_120fps/meo_treo_cay_cau_60fps_nhieu_tu_the.mp4"
W, H, FPS, DURATION = 720, 1280, 60, 9.5
FRAMES = int(FPS * DURATION)

bg = Image.open(BG).convert("RGB").resize((W, H), Image.LANCZOS)

def chroma(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = g - np.maximum(r, b)
    alpha = np.clip((70 - d) / 60.0, 0, 1)
    g2 = np.where(d > 0, np.minimum(g, np.maximum(r, b) + 12), g)
    return np.dstack([r, g2, b, alpha * 255]).astype(np.uint8)

def extract_poses(path, count):
    rgba = chroma(path)
    mask = rgba[..., 3] > 12
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, n + 1))
    order = np.argsort(sizes)[::-1][:count] + 1
    poses = []
    for lab in order:
        ys, xs = np.where(labels == lab)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1].copy()
        crop[..., 3] = np.where(labels[y0:y1, x0:x1] == lab, crop[..., 3], 0)
        poses.append(((ys.mean(), xs.mean()), Image.fromarray(crop, "RGBA")))
    if count > 1:  # sort top row then bottom row, left to right
        poses.sort(key=lambda p: (0 if p[0][0] < 1000 else 1, p[0][1]))
    return [p[1] for p in poses]

poses = extract_poses(SHEET, 6)
sitting = extract_poses(SITTING, 1)[0]
print("pose sizes:", [p.size for p in poses], "sitting:", sitting.size)

def make_shadow(img):
    s = Image.new("RGBA", img.size, (20, 30, 15, 0))
    s.putalpha(img.getchannel("A").point(lambda v: int(v * 0.32)))
    return s.filter(ImageFilter.GaussianBlur(5))

shadows = [make_shadow(p) for p in poses]
sitting_shadow = make_shadow(sitting)

cache = {}
def get_sprite(idx, height, alpha_q):
    """idx 0-5 climbing poses, 6 = sitting. alpha_q 0..10"""
    height = max(10, round(height / 4) * 4)
    key = (idx, height, alpha_q)
    if key not in cache:
        src = poses[idx] if idx < 6 else sitting
        sh = shadows[idx] if idx < 6 else sitting_shadow
        w = max(1, round(src.width * height / src.height))
        c = src.resize((w, height), Image.LANCZOS)
        s = sh.resize((w, height), Image.LANCZOS)
        if alpha_q < 10:
            f = alpha_q / 10
            c.putalpha(c.getchannel("A").point(lambda v: int(v * f)))
            s.putalpha(s.getchannel("A").point(lambda v: int(v * f)))
        cache[key] = (c, s)
    return cache[key]

# climbing pose cycle (sheet indices): scrunched, reach, stretch, reach-other,
# step-up, reach, stretch, reach-other, step-up, look-down, then repeat-ish
CYCLE = [3, 0, 1, 2, 4, 0, 1, 2, 4, 5, 3, 0, 1, 2, 4, 0, 1, 2]
STEP = 0.42          # seconds per pose
FADE = 0.14          # crossfade seconds

def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * x)

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-crf", "19",
       "-preset", "veryfast", "-movflags", "+faststart", OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for i in range(FRAMES):
    t = i / FPS
    x = min(1.0, max(0.0, (t - 0.5) / 7.5))     # climb 0.5s -> 8.0s
    p = ease(x)
    nominal_h = 360 + (245 - 360) * p
    bottom = 1195 + (365 - 1195) * p
    trunk_cx = 492 + (444 - 492) * p
    center_x = trunk_cx - (88 + (62 - 88) * p)
    if 0 < x < 1:  # stepping bob / sway
        ph = (t - 0.5) / STEP
        bottom -= 3.5 * abs(math.sin(math.pi * ph))
        center_x += 3.0 * math.sin(math.pi * ph)

    frame = bg.copy()
    layers = []  # (sprite_idx, display_height, center_x, bottom, alpha_q)

    if t < 8.0:
        step_f = max(0.0, (t - 0.5)) / STEP
        k = int(step_f)
        frac = step_f - k
        cur = CYCLE[k % len(CYCLE)]
        nxt = CYCLE[(k + 1) % len(CYCLE)]
        fade_start = 1 - FADE / STEP
        if t > 0.5 and frac > fade_start:
            f = (frac - fade_start) / (1 - fade_start)
            layers.append((cur, nominal_h * poses[cur].height / 720,
                           center_x, bottom, round((1 - f) * 10)))
            layers.append((nxt, nominal_h * poses[nxt].height / 720,
                           center_x, bottom, round(f * 10)))
        else:
            layers.append((cur, nominal_h * poses[cur].height / 720,
                           center_x, bottom, 10))
    else:
        # crossfade from last climbing pose to sitting proudly at the top
        f = min(1.0, (t - 8.0) / 0.6)
        last = CYCLE[int(7.5 / STEP) % len(CYCLE)]
        sit_bottom = 365 + (305 - 365) * f
        sit_cx = center_x + (398 - center_x) * f
        if f < 1:
            layers.append((last, nominal_h * poses[last].height / 720,
                           center_x, bottom, round((1 - f) * 10)))
        layers.append((6, 232, sit_cx, sit_bottom + math.sin(t * 2) * 1.0,
                       round(f * 10) if f < 1 else 10))

    for idx, hgt, cx, bot, aq in layers:
        if aq <= 0:
            continue
        c, s = get_sprite(idx, hgt, aq)
        left, top = round(cx - c.width / 2), round(bot - c.height)
        frame.paste(s, (left + 11, top + 9), s)
    for idx, hgt, cx, bot, aq in layers:
        if aq <= 0:
            continue
        c, s = get_sprite(idx, hgt, aq)
        left, top = round(cx - c.width / 2), round(bot - c.height)
        frame.paste(c, (left, top), c)

    proc.stdin.write(frame.tobytes())
    if i % 150 == 0:
        print(f"frame {i}/{FRAMES}")

proc.stdin.close()
proc.wait()
print("ffmpeg exit:", proc.returncode, "size:", os.path.getsize(OUT))
