#!/usr/bin/env python3
"""v11: 16:9 landscape, over-the-shoulder camera alternating behind each
fighter (behind the woman looking at the man, then behind the man looking
at the woman). Same engine primitives/script/characters as v10."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
import scene_v09_kimdung  # sets Kim Dung characters into engine
import anime_engine as E
import rig_fight as R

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
    # letterbox-safe vignette
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, 26], fill=(0, 0, 0, 70))
    vd.rectangle([0, H - 26, W, H], fill=(0, 0, 0, 70))
    frame.alpha_composite(vig)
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
            im.save(os.path.join(E.ROOT, "preview", f"ots169_{t:.2f}.png"))
            thumbs.append(im.resize((512, 288))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (512 * 3, 288 * 4), (20, 20, 20))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % 3) * 512, (i // 3) * 288))
        sheet.save(os.path.join(E.ROOT, "preview", "ots169_contact.png"))
        print("preview done")
    elif mode == "render":
        wav = os.path.join(E.ROOT, "audio_engine.wav")
        out = os.path.join(E.ROOT, "clips", "v13_169_fixarmcoat.mp4")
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
