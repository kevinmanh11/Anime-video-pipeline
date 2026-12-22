import math, subprocess, os
import numpy as np
from PIL import Image, ImageFilter

BG = "workspace/imagine_media/media-generation-edit-the-provided-image-remove-0-c854725a-7c5a-4fee-902c-1cd7600739c9.webp"
SPRITE = "workspace/imagine_media/media-generation-edit-the-provided-image-into-a-0-95954af5-a0c9-4830-aec8-0d65838f51dc.webp"
OUT = "workspace/cat_areca_120fps/meo_treo_cay_cau_120fps.mp4"
W, H = 720, 1280
FPS = 120
DURATION = 8.0
FRAMES = int(FPS * DURATION)

bg = Image.open(BG).convert("RGB").resize((W, H), Image.LANCZOS)

# --- chroma-key the cat sprite ---
sp = Image.open(SPRITE).convert("RGB")
a = np.asarray(sp).astype(np.int16)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
d = g - np.maximum(r, b)                     # greenness
alpha = np.clip((70 - d) / 60.0, 0, 1)       # d>=70 -> 0, d<=10 -> 1
# despill: cap green channel near edges
g2 = np.where(d > 0, np.minimum(g, np.maximum(r, b) + 12), g)
rgba = np.dstack([r, g2, b, (alpha * 255).astype(np.int16)]).astype(np.uint8)
cat = Image.fromarray(rgba, "RGBA")
bbox = cat.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
cat = cat.crop(bbox)
print("cat sprite bbox size:", cat.size)

# soft shadow silhouette
shadow = Image.new("RGBA", cat.size, (20, 30, 15, 0))
shadow.putalpha(cat.getchannel("A").point(lambda v: int(v * 0.35)))
shadow = shadow.filter(ImageFilter.GaussianBlur(6))

cache = {}
def get_cat(height, angle):
    key = (height, round(angle * 4) / 4)
    if key not in cache:
        w = max(1, round(cat.width * height / cat.height))
        c = cat.resize((w, height), Image.LANCZOS)
        s = shadow.resize((w, height), Image.LANCZOS)
        if key[1]:
            c = c.rotate(key[1], resample=Image.BICUBIC, expand=True)
            s = s.rotate(key[1], resample=Image.BICUBIC, expand=True)
        cache[key] = (c, s)
    return cache[key]

def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * x)   # easeInOutSine

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "5.1",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-crf", "19",
       "-preset", "veryfast", "-movflags", "+faststart", OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for i in range(FRAMES):
    t = i / FPS
    # hold 0.4s at base, climb until 7.4s, hold at top
    x = min(1.0, max(0.0, (t - 0.4) / 7.0))
    p = ease(x)
    climbing = 0.0 < x < 1.0

    height = round(350 + (238 - 350) * p)
    bottom = 1195 + (362 - 1195) * p
    # trunk centre drifts slightly left as it rises
    trunk_cx = 492 + (444 - 492) * p
    width = cat.width * height / cat.height
    left = trunk_cx - 10 - 0.90 * width
    top = bottom - height

    angle = 0.0
    if climbing:
        step = (t - 0.4) / 0.45            # one step every 0.45s
        top -= 3.0 * abs(math.sin(math.pi * step))
        left += 3.0 * math.sin(2 * math.pi * step / 2)
        angle = 1.3 * math.sin(math.pi * step)

    c, s = get_cat(height, angle)
    # rotation with expand shifts the box; recentre approximately
    dx = (c.width - width) / 2
    dy = (c.height - height) / 2
    frame = bg.copy()
    frame.paste(s, (round(left - dx) + 12, round(top - dy) + 10), s)
    frame.paste(c, (round(left - dx), round(top - dy)), c)
    proc.stdin.write(frame.tobytes())
    if i % 240 == 0:
        print(f"frame {i}/{FRAMES}")

proc.stdin.close()
proc.wait()
print("ffmpeg exit:", proc.returncode, "size:", os.path.getsize(OUT))
