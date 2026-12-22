import math, subprocess, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

BG = "workspace/imagine_media/media-generation-edit-the-provided-image-remove-0-c854725a-7c5a-4fee-902c-1cd7600739c9.webp"
SHEET = "workspace/imagine_media/media-generation-create-an-anime-animation-spri-0-60d5a22b-f284-4c6e-9b36-7b90825baf48.webp"
SITTING = "workspace/imagine_media/media-generation-edit-the-provided-image-keep-t-0-734c1d2e-eea0-4de3-bd73-0a86b07213c9.webp"
OUT = "workspace/cat_areca_120fps/meo_treo_cay_cau_60fps_anime_muot.mp4"
W, H, FPS, DURATION, SS = 720, 1280, 60, 10.0, 2
FRAMES = int(FPS * DURATION)

bg = Image.open(BG).convert("RGB").resize((W * SS, H * SS), Image.LANCZOS)

def chroma(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = g - np.maximum(r, b)
    alpha = np.clip((70 - d) / 60.0, 0, 1)
    g2 = np.where(d > 0, np.minimum(g, np.maximum(r, b) + 12), g)
    return np.dstack([r, g2, b, alpha * 255]).astype(np.uint8)

def extract(path, count, rows=1):
    rgba = chroma(path)
    mask = rgba[..., 3] > 12
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, n + 1))
    order = np.argsort(sizes)[::-1][:count] + 1
    items = []
    for lab in order:
        ys, xs = np.where(labels == lab)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1].copy()
        crop[..., 3] = np.where(labels[y0:y1, x0:x1] == lab, crop[..., 3], 0)
        items.append(((ys.mean(), xs.mean()), Image.fromarray(crop, "RGBA")))
    if count > 1:
        row_h = rgba.shape[0] / rows
        items.sort(key=lambda p: (int(p[0][0] // row_h), p[0][1]))
    return [p[1] for p in items]

poses = extract(SHEET, 12, rows=3)
sitting = extract(SITTING, 1)[0]
print("pose sizes:", [p.size for p in poses])
MED_H = float(np.median([p.height for p in poses]))

def make_shadow(img):
    s = Image.new("RGBA", img.size, (20, 30, 15, 0))
    s.putalpha(img.getchannel("A").point(lambda v: int(v * 0.30)))
    return s.filter(ImageFilter.GaussianBlur(5))

shadows = [make_shadow(p) for p in poses]
sitting_shadow = make_shadow(sitting)

cache = {}
def get_sprite(idx, height_ss, alpha_q):
    """idx 0-11 cycle poses, 12 = sitting. height in supersampled px."""
    height_ss = max(20, round(height_ss / 2) * 2)
    key = (idx, height_ss, alpha_q)
    if key not in cache:
        src = poses[idx] if idx < 12 else sitting
        sh = shadows[idx] if idx < 12 else sitting_shadow
        w = max(1, round(src.width * height_ss / src.height))
        c = src.resize((w, height_ss), Image.LANCZOS)
        s = sh.resize((w, height_ss), Image.LANCZOS)
        if alpha_q < 20:
            f = alpha_q / 20
            c.putalpha(c.getchannel("A").point(lambda v: int(v * f)))
            s.putalpha(s.getchannel("A").point(lambda v: int(v * f)))
        cache[key] = (c, s)
    return cache[key]

def smootherstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-crf", "18",
       "-preset", "veryfast", "-movflags", "+faststart", OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

TOTAL_CYCLES = 4.4   # leg cycles over the whole climb, tied to distance

for i in range(FRAMES):
    t = i / FPS
    # climb 0.4s -> 8.4s with very smooth ease in/out (zero accel at ends)
    p = smootherstep((t - 0.4) / 8.0)
    nominal_h = 355 + (242 - 355) * p
    bottom = 1195 + (368 - 1195) * p
    trunk_cx = 492 + (444 - 492) * p
    center_x = trunk_cx - (86 + (60 - 86) * p)

    # pose phase tied to distance climbed -> legs slow down with the body
    phase = p * TOTAL_CYCLES * 12          # in pose units
    # tiny smooth surge synced to the leg cycle (continuous derivative)
    if 0 < p < 1:
        bottom += 2.5 * math.sin(2 * math.pi * phase / 12 - math.pi / 2) * math.sin(math.pi * p)
        center_x += 1.5 * math.sin(2 * math.pi * phase / 12) * math.sin(math.pi * p)

    layers = []
    if t < 8.4:
        k = int(math.floor(phase)) % 12
        frac = phase - math.floor(phase)
        w_next = smootherstep(frac)        # continuous in-between blend
        for idx, wgt in ((k, 1 - w_next), ((k + 1) % 12, w_next)):
            if wgt > 0.01:
                h = nominal_h * poses[idx].height / MED_H
                layers.append((idx, h, center_x, bottom, round(wgt * 20)))
    else:
        f = smootherstep((t - 8.4) / 0.8)
        k = int(math.floor(phase)) % 12
        sit_bottom = 368 + (308 - 368) * f
        sit_cx = center_x + (398 - center_x) * f
        if f < 0.99:
            h = nominal_h * poses[k].height / MED_H
            layers.append((k, h, center_x, bottom, round((1 - f) * 20)))
        layers.append((12, 232, sit_cx, sit_bottom + math.sin(t * 1.6) * 0.8,
                       round(f * 20) if f < 0.99 else 20))

    frame = bg.copy()
    for shadow_pass in (True, False):
        for idx, h, cx, bot, aq in layers:
            if aq <= 0:
                continue
            c, s = get_sprite(idx, h * SS, aq)
            img = s if shadow_pass else c
            left = round(cx * SS - img.width / 2) + (11 * SS if shadow_pass else 0)
            top = round(bot * SS - img.height) + (9 * SS if shadow_pass else 0)
            frame.paste(img, (left, top), img)
    frame = frame.resize((W, H), Image.BOX)
    proc.stdin.write(frame.tobytes())
    if i % 150 == 0:
        print(f"frame {i}/{FRAMES}")

proc.stdin.close()
proc.wait()
print("ffmpeg exit:", proc.returncode, "size:", os.path.getsize(OUT))
