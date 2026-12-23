#!/usr/bin/env python3
import math, subprocess, time
from PIL import Image, ImageDraw

OUT = "/home/hatch/workspace/cpu_image_video_research/rig_test/textrig/out/"
src = Image.open("/home/hatch/workspace/cpu_image_video_research/rig_test/hanfu2/source.png").convert("RGBA")
face_bg = Image.new("RGBA", src.size, (24, 26, 44, 255)); face_bg.alpha_composite(src)
face_crop = face_bg.crop((185, 55, 365, 265)).convert("RGB")  # 180x210, eyes ~(57,85)/(110,77), mouth (85,137)

def face_frame(t):
    im = face_crop.copy(); d = ImageDraw.Draw(im)
    # blink: 0.11s every 2.7s
    ph = t % 2.7
    if ph < 0.11:
        k = math.sin(ph / 0.11 * math.pi)
        for (ex, ey, ew) in [(66, 84, 32), (118, 76, 36)]:
            h = int(16 * k)
            d.ellipse([ex-ew//2, ey-h//2-2, ex+ew//2, ey+h//2+2], fill=(246, 226, 214))
            d.arc([ex-ew//2, ey-6, ex+ew//2, ey+8], 15, 165, fill=(60, 45, 45), width=2)
    # mouth speech during idle part t in [2.6,5.6]: A/O shapes
    if 2.6 < t < 5.6:
        s = math.sin((t - 2.6) * 9.0)
        if s > 0.25:
            h = 4 + int(7 * s)
            d.ellipse([93-9, 131-h//2, 93+9, 131+h//2], fill=(146, 74, 78))
            d.ellipse([93-5, 131, 93+5, 131+h//2], fill=(196, 116, 120))
    return im.resize((216, 252), Image.LANCZOS)

def gif_frames(name):
    im = Image.open(OUT + name); frames = []
    for i in range(im.n_frames):
        im.seek(i); frames.append(im.convert("RGB").copy())
    return frames

swing = gif_frames("hanfu2_swing.gif")   # 60f / 2s
idle = gif_frames("hanfu2_idle.gif")     # 120f / 4s
seq = swing + idle                        # 30fps source
fps = 18; total = int(6.0 * fps)
t0 = time.time(); frames = []
for f in range(total):
    t = f / fps
    base = seq[min(len(seq)-1, int(t * 30))].crop((140, 0, 580, 720)).resize((540, 884))
    canvas = Image.new("RGB", (540, 960), (24, 26, 44))
    canvas.paste(base, (0, 76))
    inset = face_frame(t)
    canvas.paste(inset, (540-216-10, 10))
    ImageDraw.Draw(canvas).rectangle([540-216-10, 10, 540-11, 261], outline=(150, 170, 220), width=2)
    frames.append(canvas)
el = time.time() - t0
out = "/home/hatch/workspace/cpu_image_video_research/clips/v07_dragonbones_nearhand_face.mp4"
proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", "540x960", "-r", "18", "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
    "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for fr in frames: proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
idx = [0, 11, 15, 27, 54, 90]
strip = Image.new("RGB", (270*len(idx), 480), "white")
for i, ix in enumerate(idx): strip.paste(frames[ix].resize((270, 480)), (i*270, 0))
strip.save("/home/hatch/workspace/cpu_image_video_research/frames/v07_strip.png")
print(f"frames={len(frames)} assemble={el:.1f}s rc={proc.returncode}")
