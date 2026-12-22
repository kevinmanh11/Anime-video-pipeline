#!/usr/bin/env python3
"""v02: sitting straightened fully (torso correction 13.5deg) + sword removed
from all 8 daily-life poses. Renders preview clip, contact sheet, QC numbers."""
import os, sys, subprocess, json, math, struct
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/workspace/anime_fight_rig/assets/animations_cc0')
sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import retarget_render_v22 as R
from render_kinemiq_sheets import LABELS, font
import render_upright_fix as U
from render_upright_fix import NAMES, measure

FPS = 60
SIT_CORR = {'spine': 4.5, 'chest': 4.5, 'upperChest': 4.5, 'neck': 0.0, 'head': 0.0}

def write_static_nosword(mesh, path):
    keep = np.array([not (mesh.shade[t] == 2).any() for t in mesh.tris])
    tris = mesh.tris[keep]
    print(f'static nosword: {len(mesh.tris)} -> {len(tris)} tris (removed {(~keep).sum()} sword tris)')
    with open(path, 'wb') as f:
        f.write(struct.pack('<4i', 0x563232, mesh.nverts, len(tris), len(mesh.texs)))
        for i in range(mesh.nverts):
            f.write(struct.pack('<2fi', mesh.uv[i, 0], mesh.uv[i, 1], mesh.shade[i]))
        for t, cf, tex, am, b in zip(tris, mesh.tris_cf[keep], mesh.tris_tex[keep],
                                     mesh.tris_am[keep], mesh.tris_blend[keep]):
            f.write(struct.pack('<3i4f3i', *t, *cf, tex, am, b))
        for tex in mesh.texs:
            f.write(struct.pack('<2i', tex.shape[1], tex.shape[0]))
            f.write(tex.tobytes())
    return int((~keep).sum())

def main():
    rt = R.Retargeter(); mesh = R.MeshData(rt.tgt)
    static_bin = os.path.join(HERE, 'static_nosword.bin')
    removed = write_static_nosword(mesh, static_bin)
    proc = subprocess.Popen([os.path.join(SRC, 'raster'), static_bin],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    out = os.path.join(HERE, 'clips', 'v02_kinemiq_upright_nosword_preview.mp4')
    ff = subprocess.Popen(
        ['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{R.W}x{R.H}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
         '-movflags', '+faststart', out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fnt = font(34); small = font(26)
    qc = {}; total = 0; thumbs = []
    for idx, name in enumerate(NAMES):
        U.CORR = SIT_CORR if name == 'Idle_sitting' else {'spine':1.5,'chest':1.5,'upperChest':1.5,'neck':4.0,'head':5.0}
        clip = R.Clip(os.path.join(HERE, 'kinemiq_glb', 'GLB', name + '.glb'))
        n = max(2, int(round(clip.duration * FPS)))
        leans, pitches = [], []
        for i in range(n):
            t = clip.duration * i / (n - 1)
            q, hips = rt.pose(clip, t); q = U.straighten(rt, q)
            lean, pitch = measure(rt, q, hips)
            leans.append(lean); pitches.append(pitch)
            G = rt.tgt.globals(q, hips); pos, nor = mesh.skin(G)
            cam, right, up, fwd, focal, look = R.camera(0.5, 1.0, (hips[0], hips[2]))
            hdr = np.array([*cam, *right, *up, *fwd, focal, R.W / 2], np.float32)
            proc.stdin.write(hdr.tobytes()); proc.stdin.write(pos.tobytes()); proc.stdin.write(nor.tobytes())
            proc.stdin.flush()
            rgba = np.frombuffer(proc.stdout.read(R.W * R.H * 4), np.uint8).reshape(R.H, R.W, 4).astype(np.float32) / 255.0
            bg = R.background(cam, right, up, fwd, focal, (hips[0], hips[2]))
            img = Image.fromarray((np.clip(rgba[..., :3] + bg * (1 - rgba[..., 3:4]), 0, 1) * 255).astype(np.uint8))
            if i == n // 2:
                thumbs.append((name, img.crop((90, 170, 630, 1130)).resize((270, 480))))
            dr = ImageDraw.Draw(img)
            dr.rectangle([0, 0, R.W - 1, 96], fill=(10, 12, 20))
            dr.text((24, 14), f'{idx + 1}/8 · {LABELS[name]}', font=fnt, fill=(255, 230, 120))
            dr.text((24, 58), f'{name} · {clip.duration:.2f}s · đứng thẳng · không kiếm', font=small, fill=(200, 210, 230))
            ff.stdin.write(np.asarray(img).tobytes()); total += 1
        qc[name] = {'torso_lean_mean': round(float(np.mean(leans)), 1),
                    'torso_lean_max': round(max(leans), 1),
                    'head_pitch_mean': round(float(np.mean(pitches)), 1)}
        print(name, qc[name], flush=True)
    proc.stdin.close(); proc.wait(); ff.stdin.close(); ff.wait()
    # contact sheet 4x2
    sheet = Image.new('RGB', (4 * 270, 2 * (480 + 34)), (24, 28, 38))
    dr = ImageDraw.Draw(sheet); lf = font(19)
    for i, (name, th) in enumerate(thumbs):
        x, y = (i % 4) * 270, (i // 4) * (480 + 34)
        sheet.paste(th, (x, y + 34))
        dr.rectangle([x, y, x + 269, y + 33], fill=(10, 12, 20))
        dr.text((x + 8, y + 6), LABELS[name], font=lf, fill=(255, 230, 120))
    sheet.save(os.path.join(HERE, 'kinemiq_upright_v02_contact.png'))
    # update profile
    ppath = os.path.join(HERE, 'upright_profile.json')
    profile = json.load(open(ppath, encoding='utf-8'))
    profile['v02'] = {'sitting_correction_deg': SIT_CORR, 'sword_removed_tris': removed,
                      'preview': 'clips/v02_kinemiq_upright_nosword_preview.mp4',
                      'qc': qc, 'total_frames': total, 'fps': FPS}
    json.dump(profile, open(ppath, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(out, 'frames', total)

if __name__ == '__main__':
    main()
