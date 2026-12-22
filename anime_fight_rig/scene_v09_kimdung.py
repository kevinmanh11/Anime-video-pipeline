#!/usr/bin/env python3
"""v09: Kim Dung pair (white-robed swordswoman + teal-robed hero) into same engine.
Only the character configuration changes; primitives, script, camera,
effects and render pipeline are imported unchanged from anime_engine."""
import os, subprocess, sys
from PIL import Image
import anime_engine as E
import rig_fight as R

F_FILE = "media-generation-anime-2d-rigging-character-par-0-843486f5-6dfb-4192-975f-b66d6b1e6e4f.webp"
F3_FILE = "media-generation-anime-2d-rigging-character-par-0-4910bcc8-9064-4bd9-a981-63fc4b062902.webp"
M_FILE = "media-generation-anime-2d-rigging-character-par-0-aa2ddc54-b1f1-474f-a0da-39ed205706f8.webp"
M3_FILE = "media-generation-anime-2d-rigging-character-par-0-def10919-3a10-44bd-b7c0-4fca795609a8.webp"

CHAR_F = R.Character("A", F_FILE, dict(
    color=(170, 220, 255), aura=(150, 210, 255), far_dark=0.88,
    pivot=dict(head=(.62, .48), torso=(.47, .97), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.52, .07), shin=(.42, .04), scarf=(.93, .55), weapon=(.16, .08), coat=(.14, .06)),
    size=dict(head=200, torso=198, upperarm=108, forearm=118, thigh=165, shin=158,
              scarf=160, weapon=272, coat=125),
    weapon_tip=(.97, .98)))
CHAR_F3 = R.Character("A", F3_FILE, dict(
    color=(170, 220, 255), aura=(150, 210, 255), far_dark=0.88,
    mirror_parts=["shin"], weapon_tip=(.97, .98),
    pivot=dict(head=(.55, .72), torso=(.50, .97), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.52, .08), shin=(.45, .04), scarf=(.30, .10), weapon=(.14, .06), coat=(.16, .08)),
    size=dict(head=185, torso=196, upperarm=106, forearm=116, thigh=160, shin=156,
              scarf=165, weapon=272, coat=130)))
CHAR_M = R.Character("B", M_FILE, dict(
    color=(80, 205, 195), aura=(60, 200, 190), far_dark=0.80,
    pivot=dict(head=(.42, .66), torso=(.50, .97), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.50, .05), shin=(.54, .04), scarf=(.07, .55), weapon=(.84, .10), coat=(.86, .06)),
    size=dict(head=185, torso=194, upperarm=116, forearm=126, thigh=152, shin=162,
              scarf=140, weapon=288, coat=120),
    weapon_tip=(.04, .98)))
CHAR_M3 = R.Character("B", M3_FILE, dict(
    color=(80, 205, 195), aura=(60, 200, 190), far_dark=0.80,
    mirror_scarf=False, mirror_coat=False, weapon_tip=(.04, .98),
    pivot=dict(head=(.42, .70), torso=(.50, .96), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.50, .06), shin=(.52, .04), scarf=(.30, .12), weapon=(.84, .10), coat=(.40, .08)),
    size=dict(head=185, torso=192, upperarm=114, forearm=124, thigh=150, shin=160,
              scarf=145, weapon=288, coat=125)))

# recolor B's sweep slash to C's violet
R.SLASHES = [sl[:7] + ((80, 205, 195),) + sl[8:] if sl[7] == (255, 120, 85) else sl
             for sl in R.SLASHES]

# swap both characters in the engine; scene script untouched
R.CHAR_A = CHAR_F
R.CHAR_A3 = CHAR_F3
R.CHAR_B = CHAR_M
R.CHAR_B3 = CHAR_M3

def _frame_bytes(i):
    return E.render_frame(i / E.FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        times = [0.4, 1.3, 2.17, 2.99, 3.9, 5.2, 6.02, 6.89, 8.55, 9.44, 10.4, 11.5]
        thumbs = []
        for t in times:
            im = E.render_frame(t)
            im.save(os.path.join(E.ROOT, "preview", f"kimdung_{t:.2f}.png"))
            thumbs.append(im.resize((288, 512))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*4, 512*3), (20, 20, 20))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % 4)*288, (i // 4)*512))
        sheet.save(os.path.join(E.ROOT, "preview", "kimdung_contact.png"))
        print("preview done")
    elif mode == "render":
        R.DUR = E.DUR
        wav = os.path.join(E.ROOT, "audio_engine.wav")
        out = os.path.join(E.ROOT, "clips", "v10_kimdung_fixhead.mp4")
        cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{E.W}x{E.H}",
               "-r", str(E.FPS), "-i", "-", "-i", wav,
               "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
               "-g", "10000", "-keyint_min", "10000", "-sc_threshold", "0",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        from multiprocessing import Pool
        total = int(E.FPS * E.DUR)
        with Pool(4) as pool:
            for i, raw in enumerate(pool.imap(_frame_bytes, range(total), chunksize=2)):
                proc.stdin.write(raw)
                if i % 60 == 0: print(f"{i}/{total}", flush=True)
        proc.stdin.close(); proc.wait()
        print("rendered", out, proc.returncode)

if __name__ == "__main__":
    main()
