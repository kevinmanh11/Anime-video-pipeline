#!/usr/bin/env python3
"""Posture correction: straighten torso/head for upright Kinemiq animations.
Measured before: torso lean 3-7deg, head pitch down 10-15deg systematically.
Correction distributed over spine/chest/upperChest/neck/head local pitch."""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/workspace/anime_fight_rig/assets/animations_cc0')
sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import retarget_render_v22 as R
from render_kinemiq_sheets import LABELS, font

NAMES = ['Idle_relaxed','Idle_talking','Idle_arms_folded_waiting','Action_interact',
         'Walk_forwards','Walk_formal','Idle_sitting','Action_dance']
# degrees of backward pitch per bone (total torso ~4.5, head ~13.5)
CORR = {'spine':1.5,'chest':1.5,'upperChest':1.5,'neck':4.0,'head':5.0}

def q_axis(axis, deg):
    a = math.radians(deg)/2
    return np.array([axis[0]*math.sin(a), axis[1]*math.sin(a), axis[2]*math.sin(a), math.cos(a)])
def q_mul(a, b):
    x1,y1,z1,w1 = a; x2,y2,z2,w2 = b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])

def straighten(rt, q):
    q = dict(q); hb = rt.tgt.hb
    for bone, deg in CORR.items():
        node = hb[bone]
        old = q.get(node, np.array(rt.tgt.nodes[node].get('rotation',[0,0,0,1]), float))
        q[node] = R.q_norm(q_mul(q_axis((1,0,0), deg), old))
    return q

def measure(rt, q, hips):
    G = rt.tgt.globals(q, hips); hb = rt.tgt.hb
    v = G[hb['neck']][:3,3] - G[hb['hips']][:3,3]
    lean = math.degrees(math.acos(v[1]/np.linalg.norm(v)))
    fwd = G[hb['head']][:3,:3] @ np.array([0,0,-1.0])
    pitch = math.degrees(math.asin(max(-1,min(1,fwd[1]))))
    return lean, pitch

def main():
    rt = R.Retargeter(); mesh = R.MeshData(rt.tgt)
    static_bin = os.path.join(SRC, 'v22_static.bin')
    raster_bin = os.path.join(SRC, 'raster')
    proc = subprocess.Popen([raster_bin, static_bin], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    tiles = {}
    for name in NAMES:
        clip = R.Clip(os.path.join(HERE,'kinemiq_glb','GLB',name+'.glb'))
        _, hips0 = rt.pose(clip, 0.0)
        row = []
        for variant in ('before','after'):
            frames = []
            for f in (0.25,0.50,0.75):
                q, hips_t = rt.pose(clip, clip.duration*f)
                if variant == 'after': q = straighten(rt, q)
                hips_t = hips_t.copy(); hips_t[0]=hips0[0]; hips_t[2]=hips0[2]
                if f == 0.50:
                    lean, pitch = measure(rt, q, hips_t)
                    print(f'{name:32s} {variant:6s} torso lean {lean:5.1f}deg head pitch {pitch:6.1f}deg')
                G = rt.tgt.globals(q, hips_t); pos, nor = mesh.skin(G)
                cam, right, up, fwd, focal, look = R.camera(0.5,1.0,(hips_t[0],hips_t[2]))
                hdr = np.array([*cam,*right,*up,*fwd,focal,R.W/2], np.float32)
                proc.stdin.write(hdr.tobytes()); proc.stdin.write(pos.tobytes()); proc.stdin.write(nor.tobytes())
                proc.stdin.flush()
                rgba = np.frombuffer(proc.stdout.read(R.W*R.H*4), np.uint8).reshape(R.H,R.W,4).astype(np.float32)/255.0
                bg = R.background(cam,right,up,fwd,focal,(hips_t[0],hips_t[2]))
                img = rgba[...,:3] + bg*(1-rgba[...,3:4])
                frames.append(Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).crop((90,170,630,1130)).resize((180,320)))
            row.append(frames)
        tiles[name] = row
    proc.stdin.close(); proc.wait()
    # sheet: per animation 2 rows (before/after), 4 animations per sheet row-block -> 2 cols
    cols = 2; blocks = (len(NAMES)+cols-1)//cols
    tw, th, lab = 180*3, 320, 34
    sheet = Image.new('RGB',(cols*tw, blocks*2*(th+lab)),(24,28,38))
    dr = ImageDraw.Draw(sheet); fnt = font(19)
    for i,name in enumerate(NAMES):
        bx, by = (i%cols)*tw, (i//cols)*2*(th+lab)
        for v,variant in enumerate(['TRƯỚC','SAU KHI ĐỨNG THẲNG']):
            y = by + v*(th+lab)
            for k,fr in enumerate(tiles[name][v]): sheet.paste(fr,(bx+k*180,y+lab))
            dr.rectangle([bx,y,bx+tw-1,y+lab-1],fill=(10,12,20) if v==0 else (12,60,30))
            dr.text((bx+8,y+6),f'{LABELS[name]} · {variant}',font=fnt,fill=(255,230,120))
    out = os.path.join(HERE,'kinemiq_upright_before_after.png')
    sheet.save(out); print(out, sheet.size)

if __name__ == '__main__':
    main()
