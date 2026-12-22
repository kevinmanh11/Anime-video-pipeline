#!/usr/bin/env python3
"""All-anime 2.5D scene: layered cel background + anime cast in scene + parallax."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1280, 720, 24, 8.0

def load(p): return Image.open(os.path.join(ROOT, p)).convert('RGBA')
back = load('assets25d_anime/backwall.webp')
counter = load('assets25d_anime/counter.png')
table = load('assets25d_anime/table_only.png')
chair = load('assets25d_anime/chair_only.png')
linh = load('assets_anime_cast/linh.png')
minh = load('assets_anime_cast/minh.png')
hanh = load('assets_anime_cast/hanh.png')

def scaled(img, h):
    return img.resize((max(1, round(img.width * h / img.height)), h), Image.LANCZOS)

def shadow(frame, cx, cy, w):
    sh = Image.new('RGBA', (w, w // 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([0, 0, w, w // 4], fill=(30, 18, 8, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    frame.alpha_composite(sh, (cx - w // 2, cy - w // 8))

def render(t):
    k = t / DUR
    # camera dolly-in + pan right, layers move at different rates (parallax)
    zoom = 1.0 + 0.07 * k
    pan = -26 * k
    frame = Image.new('RGBA', (W, H), (26, 18, 12, 255))
    # backwall
    bw = scaled(back, round(H * 1.22 * zoom))
    frame.alpha_composite(bw, (round((W - bw.width) / 2 + pan * 0.4), round(H - bw.height + 26 * zoom)))
    # chair behind Minh
    # Minh seated at table (left)
    bob_m = math.sin(t * 1.6) * 2
    mn = scaled(minh, round(330 * zoom))
    shadow(frame, round(285 + pan), 618, 190)
    frame.alpha_composite(mn, (round(180 + pan), round(292 + bob_m - 8 * k)))
    # Hanh standing center
    bob_h = abs(math.sin(t * 2.2)) * 4
    hn = scaled(hanh, round(360 * zoom))
    shadow(frame, round(615 + pan), 628, 150)
    frame.alpha_composite(hn, (round(565 + pan), round(258 - bob_h - 8 * k)))
    # Linh behind counter (right), waist-up asset
    bob_l = math.sin(t * 1.3 + 1) * 2.5
    ln = scaled(linh, round(330 * zoom))
    frame.alpha_composite(ln, (round(905 + pan * 1.1), round(238 + bob_l - 8 * k)))
    # table foreground left (occludes Minh lower body)
    tb = scaled(table, round(330 * zoom))
    frame.alpha_composite(tb, (round(28 + pan * 1.5), round(318 - 10 * k)))
    # counter foreground right (occludes Linh lower body)
    ct = scaled(counter, round(300 * zoom))
    frame.alpha_composite(ct, (round(700 + pan * 1.5), round(408 - 10 * k)))
    return frame.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for t in (0.5, 3.0, 6.0):
            render(t).save(os.path.join(ROOT, f'frames/anime25d_still_{t}.jpg'), quality=92)
            print('still', t)
    else:
        out = os.path.join(ROOT, 'clips/v06_all_anime_25d_scene.mp4')
        proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                 '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                                 '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', out],
                                stdin=subprocess.PIPE)
        n = int(FPS * DUR)
        for i in range(n):
            proc.stdin.write(render(i / FPS).tobytes())
            if i % 48 == 0: print('frame', i, '/', n, flush=True)
        proc.stdin.close(); proc.wait()
        print('VIDEO', out)
