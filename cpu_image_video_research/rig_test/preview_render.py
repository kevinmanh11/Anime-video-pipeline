#!/usr/bin/env python3
"""CPU preview: rigid-piece transform from TextRig markup (bones+polygons).
Approximates rig motion for QC; deform pieces move rigid on first bone."""
import json, math, subprocess, time
import numpy as np
from PIL import Image, ImageDraw

BASE = "workspace/cpu_image_video_research/rig_test/hanfu/"
src = Image.open(BASE + "source.png").convert("RGBA")
W, H = src.size
bones = {b["name"]: b for b in json.load(open(BASE + "skeleton.json"))}
anims = json.load(open(BASE + "animations.json"))
pieces = json.load(open(BASE + "pieces.json"))["pieces"]

# cut pieces by polygon
cuts = []
for pc in pieces:
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in pc["source"]["polygon"]], fill=255)
    img = src.copy()
    a = np.minimum(np.asarray(src.getchannel("A")), np.asarray(mask))
    img.putalpha(Image.fromarray(a))
    bone = pc.get("bone") or pc["bones"][0]
    cuts.append((pc["name"], bone, img))

def ease(name, u):
    if name == "sineInOut": return 0.5 - 0.5 * math.cos(math.pi * u)
    if name == "sineIn": return 1 - math.cos(u * math.pi / 2)
    if name == "sineOut": return math.sin(u * math.pi / 2)
    if name == "quadIn": return u * u
    if name == "quadOut": return 1 - (1 - u) ** 2
    if name == "quadInOut": return 2*u*u if u < .5 else 1 - (-2*u+2)**2/2
    return u

def track_val(anim, bone, t):
    for tr in anim["tracks"]:
        if tr.get("bone") == bone and tr["prop"] == "rotation":
            ks = tr["keys"]
            if t <= ks[0]["t"]: return ks[0]["v"]
            for i in range(len(ks) - 1):
                if ks[i]["t"] <= t <= ks[i+1]["t"]:
                    u = (t - ks[i]["t"]) / max(1e-9, ks[i+1]["t"] - ks[i]["t"])
                    return ks[i]["v"] + (ks[i+1]["v"] - ks[i]["v"]) * ease(ks[i].get("ease"), u)
            return ks[-1]["v"]
    return 0.0

def bone_world(anim, t):
    """joint pos + cumulative delta rotation per bone"""
    out = {}
    def solve(name):
        if name in out: return out[name]
        b = bones[name]; d = track_val(anim, name, t)
        if b["parent"] is None:
            out[name] = ((b["x"], b["y"]), d)
        else:
            (px, py), pd = solve(b["parent"])
            pb = bones[b["parent"]]
            vx, vy = b["x"] - pb["x"], b["y"] - pb["y"]
            r = math.radians(pd); c, s = math.cos(r), math.sin(r)
            out[name] = ((px + vx*c - vy*s, py + vx*s + vy*c), pd + d)
        return out[name]
    for n in bones: solve(n)
    return out

def render(anim_name, fps=18):
    anim = anims[anim_name]; dur = anim["duration"]; n = int(dur * fps)
    frames = []
    for f in range(n):
        t = f / fps
        world = bone_world(anim, t)
        canvas = Image.new("RGBA", (W, H), (238, 242, 248, 255))
        for name, bone, img in cuts:
            (jx, jy), cum = world[bone]
            b = bones[bone]
            # rotate piece around rest joint, then translate joint delta
            rot = img.rotate(-cum, resample=Image.BILINEAR, center=(b["x"], b["y"]))
            canvas.alpha_composite(rot, (round(jx - b["x"]), round(jy - b["y"])))
        frames.append(canvas.convert("RGB"))
    return frames

t0 = time.time()
all_frames = render("sword_swing") + render("idle")
el = time.time() - t0
out = "workspace/cpu_image_video_research/clips/v05_textrig_hanfu_swing_idle.mp4"
proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
    "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "18", "-i", "-",
    "-vf", "scale=540:974", "-c:v", "libx264", "-preset", "veryfast",
    "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for fr in all_frames: proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
# strip: swing keys t=0,0.6,0.85,1.3 + idle mid
idx = [0, 11, 15, 23, 36 + 18]
strip = Image.new("RGB", (370 * len(idx), 668), "white")
for i, ix in enumerate(idx):
    strip.paste(all_frames[ix].resize((370, 668)), (i * 370, 0))
strip.save("workspace/cpu_image_video_research/frames/v05_strip.png")
print(f"frames={len(all_frames)} render_preview={el:.2f}s for {len(all_frames)/18:.1f}s film "
      f"ratio={el/(len(all_frames)/18):.2f}s/s rc={proc.returncode}")
