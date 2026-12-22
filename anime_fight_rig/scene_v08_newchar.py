#!/usr/bin/env python3
"""v08: proof of reuse - new character C into the same engine/scene as v07.
Only the character configuration changes; primitives, script, camera,
effects and render pipeline are imported unchanged from anime_engine."""
import os, subprocess, sys
from PIL import Image
import anime_engine as E
import rig_fight as R

C_FILE = "media-generation-anime-2d-rigging-character-par-0-85497c8b-064c-4986-81bc-135ce4574f8c.webp"
C3_FILE = "media-generation-anime-2d-rigging-character-par-0-9dfd438c-fd16-41da-9a64-4a50a527e2aa.webp"

CHAR_C = R.Character("B", C_FILE, dict(
    color=(190, 120, 255), aura=(170, 90, 255),
    pivot=dict(head=(.30, .80), torso=(.50, .97), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.50, .06), shin=(.52, .04), scarf=(.07, .55), weapon=(.66, .32), coat=(.14, .06)),
    size=dict(head=196, torso=192, upperarm=122, forearm=130, thigh=150, shin=162,
              scarf=180, weapon=300, coat=178),
    weapon_tip=(.03, .99)))
CHAR_C3 = R.Character("B", C3_FILE, dict(
    color=(190, 120, 255), aura=(170, 90, 255),
    mirror_scarf=False, mirror_coat=False, weapon_tip=(.03, .99),
    pivot=dict(head=(.34, .86), torso=(.50, .96), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.50, .06), shin=(.52, .04), scarf=(.16, .30), weapon=(.66, .32), coat=(.30, .08)),
    size=dict(head=190, torso=190, upperarm=120, forearm=128, thigh=148, shin=160,
              scarf=195, weapon=300, coat=190)))

# recolor B's sweep slash to C's violet
R.SLASHES = [sl[:7] + ((190, 120, 255),) + sl[8:] if sl[7] == (255, 120, 85) else sl
             for sl in R.SLASHES]

# swap character B -> C in the engine; scene script untouched
R.CHAR_B = CHAR_C
R.CHAR_B3 = CHAR_C3

def _frame_bytes(i):
    return E.render_frame(i / E.FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        times = [0.4, 1.3, 2.17, 2.99, 3.9, 5.2, 6.02, 6.89, 8.55, 9.44, 10.4, 11.5]
        thumbs = []
        for t in times:
            im = E.render_frame(t)
            im.save(os.path.join(E.ROOT, "preview", f"newchar_{t:.2f}.png"))
            thumbs.append(im.resize((288, 512))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*4, 512*3), (20, 20, 20))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % 4)*288, (i // 4)*512))
        sheet.save(os.path.join(E.ROOT, "preview", "newchar_contact.png"))
        print("preview done")
    elif mode == "render":
        R.DUR = E.DUR
        wav = os.path.join(E.ROOT, "audio_engine.wav")
        out = os.path.join(E.ROOT, "clips", "v08_newchar.mp4")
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
