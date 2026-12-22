#!/usr/bin/env python3
"""v14: same 16:9 OTS scene as v13, QA fixes found by frame audit:
weapon grip anchored on the drawn fist, far arm no longer ghost-grey,
3/4 scarf/coat pivots on the cloth (not in empty space) and smaller,
letterbox bars removed."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
import scene_v09_kimdung  # sets Kim Dung characters into engine
import anime_engine as E
import rig_fight as R


# --- v14 QA overrides (clips v01-v13 unchanged on disk) ---
import math as _math
def _fix(char, hand_frac, grip_pivot, scarf=None, coat=None):
    char.conf["hand_frac"] = hand_frac
    char.conf["pivot"]["weapon"] = grip_pivot
    px, py = grip_pivot; tx, ty = char.conf["weapon_tip"]
    char.weapon_img_theta = _math.degrees(_math.atan2(char.conf["f0"] * (tx - px), (ty - py)))
    char.conf["far_arm_alpha"] = 0.92
    if scarf: char.conf["pivot"]["scarf"], char.conf["size"]["scarf"] = scarf
    if coat: char.conf["pivot"]["coat"], char.conf["size"]["coat"] = coat
    char._cache.clear()
_fix(R.CHAR_A,  (0.84, 0.88), (0.22, 0.16), scarf=((0.93, 0.55), 120), coat=((0.14, 0.06), 105))
_fix(R.CHAR_A3, (0.79, 0.82), (0.21, 0.15), scarf=((0.28, 0.04), 65), coat=((0.24, 0.02), 105))
_fix(R.CHAR_B,  (0.30, 0.88), (0.82, 0.15), scarf=((0.07, 0.55), 110), coat=((0.86, 0.06), 100))
_fix(R.CHAR_B3, (0.30, 0.92), (0.80, 0.17), scarf=((0.72, 0.04), 60),  coat=((0.62, 0.04), 100))

def _strip_tassel(char):
    import numpy as _np
    from scipy import ndimage as _ndi
    from PIL import Image as _Image
    for flipped in (False, True):
        img = char.sets[flipped]["weapon"]
        arr = _np.asarray(img).copy()
        lab, n = _ndi.label(arr[..., 3] > 20)
        if n > 1:
            sizes = _ndi.sum(_np.ones_like(lab), lab, range(1, n + 1))
            keep = 1 + int(_np.argmax(sizes))
            arr[lab != keep] = 0
            char.sets[flipped]["weapon"] = _Image.fromarray(arr, "RGBA")
    char._cache.clear()
for _c in (R.CHAR_A, R.CHAR_A3, R.CHAR_B, R.CHAR_B3):
    _strip_tassel(_c)

W, H, FPS, DUR = 1280, 720, 60, 12.0
R.W, R.H = W, H
E.W, E.H = W, H

# shots: (start, end, behind_who) 0=behind female, 1=behind male
SHOTS = [(0.0, 2.35, 0), (2.35, 4.4, 1), (4.4, 6.35, 0),
         (6.35, 8.8, 1), (8.8, 10.9, 0), (10.9, 12.0, 1)]
HIT_TIMES = [1.30, 2.17, 2.99, 6.02, 6.89, 7.77, 8.55, 9.44, 11.50]

def shot_at(t):
    for a, b, who in SHOTS:
        if a <= t < b:
            return a, b, who
    return SHOTS[-1]

def background(t, behind):
    # landscape crop of the same snowy bg, slow pan per shot
    a, b, _ = shot_at(t)
    u = (t - a) / max(0.01, b - a)
    pan = int((u - 0.5) * 60) * (1 if behind == 0 else -1)
    bg = R.BG.crop((0, 1280, 1152, 1280 + 648)).resize((1400, 788), Image.BILINEAR)
    x0 = 60 + pan
    return bg.crop((x0, 34, x0 + W, 34 + H)).convert("RGBA")

def fighter_screen(who, t, behind, shot_start):
    keys = E.KEYS_A if who == 0 else E.KEYS_B
    st = R.sample(keys, t)
    base = R.sample(keys, shot_start)
    pose = E.build_pose(st)
    prev = R.sample(keys, max(0, t - 0.05))
    vel = ((st["x"] - prev["x"]) / 0.05, (st["y"] - prev["y"]) / 0.05)
    dx = st["x"] - base["x"]
    dy = (st["y"] - 792) * 0.55
    if who == behind:
        # foreground: large, cropped at frame edge, seen from behind-side
        sx = 235 if who == 0 else 1045
        sy = 452 + dy
        scale = 1.62
        sx += dx * 0.75
    else:
        # opponent across the arena, smaller, facing camera-side
        sx = 905 if behind == 0 else 375
        sy = 408 + dy
        scale = 0.98
        sx += dx * 0.6
    pose["x"], pose["y"] = sx, sy
    return pose, scale, vel, st

def render_frame(t):
    a, b, behind = shot_at(t)
    # hitstop feel: tiny time dip near impacts
    te = t
    for ht in HIT_TIMES:
        age = t - ht
        if -0.02 < age < 0.07:
            te -= 0.022 * math.sin(math.pi * (age + 0.02) / 0.09)
    frame = background(te, behind)
    cam = (640, 360, 1.0)
    R.draw_snow(frame, t, cam, foreground=False)
    chars = [(R.CHAR_A, R.CHAR_A3), (R.CHAR_B, R.CHAR_B3)]
    # opponent first (far), foreground fighter last (near, cropped)
    order = [1 - behind, behind]
    screens = {}
    for who in order:
        pose, scale, vel, st = fighter_screen(who, te, behind, a)
        screens[who] = (pose, scale)
        char = chars[who][1] if who == behind else chars[who][0]
        gy = pose["y"] + 252 * scale
        R.draw_character(frame, char, pose, cam, te, vel=vel,
                         scale_mul=scale, ground_gy=gy)
    # charge aura glow
    if 4.4 <= te <= 6.1 or 9.6 <= te <= 10.9:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        for who, col in [(0, R.CHAR_A.conf["aura"]), (1, R.CHAR_B.conf["aura"])]:
            pose, scale = screens[who]
            r = (80 + 14 * math.sin(te * 11)) * scale
            gd.ellipse([pose["x"] - r, pose["y"] - 90 * scale - r * 1.2,
                        pose["x"] + r, pose["y"] - 90 * scale + r * 1.2], fill=col + (30,))
        frame.alpha_composite(glow)
    # impact bursts at opponent chest height
    for ht in HIT_TIMES:
        age = te - ht
        if 0 <= age < 0.30:
            opp_pose, opp_scale = screens[1 - behind]
            cxp, cyp = opp_pose["x"], opp_pose["y"] - 120 * opp_scale
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            r = 30 + age * 420
            alpha = int(200 * (1 - age / 0.30))
            d.ellipse([cxp - r, cyp - r, cxp + r, cyp + r],
                      outline=(210, 240, 255, alpha), width=5)
            for k in range(10):
                ang = k * math.pi / 5 + ht
                d.line([cxp + math.cos(ang) * r * 0.35, cyp + math.sin(ang) * r * 0.35,
                        cxp + math.cos(ang) * r * 1.15, cyp + math.sin(ang) * r * 1.15],
                       fill=(255, 255, 255, alpha), width=3)
            frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1.2)))
    R.draw_snow(frame, t, cam, foreground=True)
    return frame.convert("RGB")

def _frame_bytes(i):
    return render_frame(i / FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        times = [0.4, 1.3, 2.17, 2.99, 3.9, 5.2, 6.02, 6.89, 8.55, 9.44, 10.4, 11.5]
        thumbs = []
        for t in times:
            im = render_frame(t)
            im.save(os.path.join(E.ROOT, "preview", f"v14_{t:.2f}.png"))
            thumbs.append(im.resize((512, 288))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (512 * 3, 288 * 4), (20, 20, 20))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % 3) * 512, (i // 3) * 288))
        sheet.save(os.path.join(E.ROOT, "preview", "v14_contact.png"))
        print("preview done")
    elif mode == "render":
        wav = os.path.join(E.ROOT, "audio_engine.wav")
        out = os.path.join(E.ROOT, "clips", "v14_169_fixgrip.mp4")
        cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-i", wav,
               "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
               "-g", "10000", "-keyint_min", "10000", "-sc_threshold", "0",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        from multiprocessing import Pool
        total = int(FPS * DUR)
        with Pool(4) as pool:
            for i, raw in enumerate(pool.imap(_frame_bytes, range(total), chunksize=2)):
                proc.stdin.write(raw)
                if i % 60 == 0: print(f"{i}/{total}", flush=True)
        proc.stdin.close(); proc.wait()
        print("rendered", out, proc.returncode)

if __name__ == "__main__":
    main()
