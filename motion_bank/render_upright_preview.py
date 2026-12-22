#!/usr/bin/env python3
"""Render the 8 upright-corrected Kinemiq animations as one sequential
720x1280/60fps preview, and measure torso lean / head pitch across every
frame (not just the mid-clip still) plus start/end pose seam for looping.
Camera follows hips XZ so walk cycles show true root motion, no treadmill."""
import os, sys, subprocess, json, math
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/workspace/anime_fight_rig/assets/animations_cc0')
sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import retarget_render_v22 as R
from render_kinemiq_sheets import LABELS, font
from render_upright_fix import NAMES, CORR, straighten, measure

FPS = 60

def main():
    rt = R.Retargeter(); mesh = R.MeshData(rt.tgt)
    proc = subprocess.Popen([os.path.join(SRC, 'raster'),
                             os.path.join(SRC, 'v22_static.bin')],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    os.makedirs(os.path.join(HERE, 'clips'), exist_ok=True)
    out = os.path.join(HERE, 'clips', 'v01_kinemiq_upright_preview.mp4')
    ff = subprocess.Popen(
        ['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{R.W}x{R.H}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
         '-movflags', '+faststart', out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fnt = font(34); small = font(26)
    qc = {}
    total = 0
    for idx, name in enumerate(NAMES):
        clip = R.Clip(os.path.join(HERE, 'kinemiq_glb', 'GLB', name + '.glb'))
        n = max(2, int(round(clip.duration * FPS)))
        leans, pitches = [], []
        q_start = q_end = None
        for i in range(n):
            t = clip.duration * i / (n - 1)
            q, hips = rt.pose(clip, t)
            q = straighten(rt, q)
            if i == 0: q_start = q
            if i == n - 1: q_end = q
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
            dr = ImageDraw.Draw(img)
            dr.rectangle([0, 0, R.W - 1, 96], fill=(10, 12, 20))
            dr.text((24, 14), f'{idx + 1}/8 · {LABELS[name]}', font=fnt, fill=(255, 230, 120))
            dr.text((24, 58), f'{name} · {clip.duration:.2f}s · đã chỉnh đứng thẳng', font=small, fill=(200, 210, 230))
            ff.stdin.write(np.asarray(img).tobytes())
            total += 1
        # loop seam: mean joint-angle difference start vs end (degrees)
        diffs = []
        for node in set(q_start) & set(q_end):
            d = abs(float(np.dot(q_start[node], q_end[node])))
            diffs.append(math.degrees(2 * math.acos(min(1.0, d))))
        qc[name] = {
            'label_vi': LABELS[name], 'duration_s': round(clip.duration, 3),
            'frames': n,
            'torso_lean_deg': {'min': round(min(leans), 1), 'mean': round(float(np.mean(leans)), 1), 'max': round(max(leans), 1)},
            'head_pitch_deg': {'min': round(min(pitches), 1), 'mean': round(float(np.mean(pitches)), 1), 'max': round(max(pitches), 1)},
            'loop_seam_mean_joint_deg': round(float(np.mean(diffs)), 1) if diffs else None,
            'loop_seam_max_joint_deg': round(max(diffs), 1) if diffs else None,
        }
        print(name, qc[name], flush=True)
    proc.stdin.close(); proc.wait()
    ff.stdin.close(); ff.wait()
    profile = {
        'correction_deg_backward_pitch': CORR,
        'applies_to': NAMES,
        'excluded_note': 'Walk_carrying excluded (source already leans back); crouch/climb/fall/zombie excluded by design.',
        'qc_60fps_full_clip': qc,
        'preview': 'clips/v01_kinemiq_upright_preview.mp4',
        'total_frames': total, 'fps': FPS,
    }
    with open(os.path.join(HERE, 'upright_profile.json'), 'w', encoding='utf-8') as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)
    print(out, 'frames', total)

if __name__ == '__main__':
    main()
