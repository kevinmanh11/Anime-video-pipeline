"""Software-render the skinned GLB animation over snow background -> mp4 frames via ffmpeg.
Flat-shaded triangle rasterizer (PIL polygons, painter sort). CPU only."""
import json, math, struct, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from pygltflib import GLTF2

import os
GLB = os.environ.get('GLB','out/swordswoman_costume.glb')
g = GLTF2().load(GLB)
blob = g.binary_blob()
COMP = {5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}
NCOMP = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc_data(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]
    fmt, sz = COMP[a.componentType]; n = NCOMP[a.type]
    off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    stride = bv.byteStride or sz*n
    out = np.empty((a.count, n), dtype=np.float64 if fmt=='f' else np.int64)
    for k in range(a.count):
        out[k] = struct.unpack_from('<'+fmt*n, blob, off + k*stride)
    return out

def quat_mat(q):
    x,y,z,w = q
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def trs(t,r,s):
    m = np.eye(4); m[:3,:3] = quat_mat(r) @ np.diag(s); m[:3,3] = t; return m

parents = {}
for i,n in enumerate(g.nodes):
    for c in (n.children or []): parents[c] = i
anim = g.animations[0]
channels = []  # (node, path, times, values)
for ch in anim.channels:
    s = anim.samplers[ch.sampler]
    channels.append((ch.target.node, ch.target.path, acc_data(s.input)[:,0], acc_data(s.output)))
dur = max(c[2][-1] for c in channels)
print('anim duration', dur, 'channels', len(channels))

def sample(times, vals, t):
    if t <= times[0]: return vals[0]
    if t >= times[-1]: return vals[-1]
    k = np.searchsorted(times, t) - 1
    u = (t - times[k]) / max(1e-9, times[k+1]-times[k])
    if vals.shape[1] == 4:  # quaternion slerp-ish nlerp
        a,b = vals[k], vals[k+1]
        if np.dot(a,b) < 0: b = -b
        v = a*(1-u)+b*u; return v/np.linalg.norm(v)
    return vals[k]*(1-u)+vals[k+1]*u

def node_mats(t):
    local = []
    for n in g.nodes:
        local.append([np.array(n.translation or [0,0,0],float),
                      np.array(n.rotation or [0,0,0,1],float),
                      np.array(n.scale or [1,1,1],float)])
    for node,path,times,vals in channels:
        if path not in ('translation','rotation','scale'): continue
        v = sample(times, vals, t)
        local[node][{'translation':0,'rotation':1,'scale':2}[path]] = v
    world = [None]*len(g.nodes)
    def solve(i):
        if world[i] is not None: return world[i]
        m = trs(*local[i])
        if i in parents: m = solve(parents[i]) @ m
        world[i] = m; return m
    for i in range(len(g.nodes)): solve(i)
    return world

SKINS = [(sk.joints, acc_data(sk.inverseBindMatrices).reshape(-1,4,4).transpose(0,2,1)) for sk in (g.skins or [])]
meshes = []
for ni,n in enumerate(g.nodes):
    if n.mesh is None: continue
    m = g.meshes[n.mesh]
    for p in m.primitives:
        pos = acc_data(p.attributes.POSITION)
        idx = acc_data(p.indices)[:,0].astype(int).reshape(-1,3)
        col = (0.85,0.88,0.92)
        if p.material is not None and g.materials[p.material].pbrMetallicRoughness:
            c = g.materials[p.material].pbrMetallicRoughness.baseColorFactor
            if c: col = tuple(c[:3])
        skinned = p.attributes.JOINTS_0 is not None
        jnt = acc_data(p.attributes.JOINTS_0).astype(int) if skinned else None
        wgt = acc_data(p.attributes.WEIGHTS_0) if skinned else None
        meshes.append((ni,pos,idx,col,skinned,jnt,wgt,n.skin if n.skin is not None else 0))
print('meshes', [(g.nodes[m[0]].name, len(m[2])) for m in meshes])

BG = Image.open('../anime_fight_rig/assets/media-generation-vertical-anime-background-art-0-e08a1e87-b42e-4b72-80d2-d3be52aa33ae.webp').convert('RGB')
W,H = 720,1280
bg = BG.crop((80,760,BG.width-80,760+int((BG.width-160)*H/W))).resize((W,H), Image.LANCZOS)
rng = np.random.default_rng(5)
SNOW = [(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(20,70),rng.uniform(1,3)) for _ in range(220)]

def frame(t):
    world = node_mats(t % dur)
    jms = [np.stack([world[j] @ ibm[k] for k,j in enumerate(joints)]) for joints,ibm in SKINS]
    tris = []
    for ni,pos,idx,col,skinned,jnt,wgt,skin_i in meshes:
        jm = jms[skin_i] if SKINS else None
        if skinned:
            p4 = np.concatenate([pos, np.ones((len(pos),1))],1)
            wp = np.zeros((len(pos),3))
            for k in range(4):
                wp += wgt[:,k:k+1] * (p4 @ jm[jnt[:,k]].transpose(0,2,1))[:,:3] if False else \
                      wgt[:,k:k+1] * np.einsum('nij,nj->ni', jm[jnt[:,k]], p4)[:,:3]
        else:
            p4 = np.concatenate([pos, np.ones((len(pos),1))],1)
            wp = (world[ni] @ p4.T).T[:,:3]
        # camera: orbit slowly, look at (0,0.95,0)
        ang = math.radians(128 + 24*math.sin(t*2*math.pi/4.8))
        dist = float(os.environ.get('CAM_DIST','4.2'))
        cam = np.array([math.sin(ang)*dist, 1.55, math.cos(ang)*dist])
        fwd = np.array([0,0.95,0]) - cam; fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd,[0,1,0]); right /= np.linalg.norm(right)
        up = np.cross(right,fwd)
        rel = wp - cam
        cx = rel @ right; cy = rel @ up; cz = rel @ fwd
        f = H*1.05
        sx = W/2 + cx*f/np.maximum(cz,0.1); sy = H*0.52 - cy*f/np.maximum(cz,0.1)
        for tri in idx:
            z = cz[tri].mean()
            if z < 0.3: continue
            a,b,c = wp[tri[0]],wp[tri[1]],wp[tri[2]]
            nrm = np.cross(b-a,c-a); ln = np.linalg.norm(nrm)
            if ln < 1e-9: continue
            nrm /= ln
            light = 0.45 + 0.55*abs(np.dot(nrm, np.array([0.4,0.8,0.45])))
            cc = tuple(int(min(255,255*col[i]*light)) for i in range(3))
            tris.append((z, [(sx[i],sy[i]) for i in tri], cc))
    img = bg.copy(); d = ImageDraw.Draw(img)
    for z,pts,cc in sorted(tris, key=lambda x:-x[0]):
        d.polygon(pts, fill=cc)
    for x,y,sp,r in SNOW:
        yy=(y+sp*t*2.2)%H; xx=(x+math.sin(t+sp)*12)%W
        d.ellipse([xx-r,yy-r,xx+r,yy+r], fill=(255,255,255))
    return img

if __name__ == '__main__':
    if '--preview' in sys.argv:
        sheet = Image.new('RGB',(W*2,H//2),(20,24,32))
        for i,t in enumerate([0.2,0.45,0.8,1.3]):
            sheet.paste(frame(t).resize((W//2,H//2)),(i*(W//2),0))
        sheet.save('out/clip3d_preview.png'); print('preview'); sys.exit()
    out = os.environ.get('OUT','../anime_fight_rig/clips/v17_3d_swordswoman.mp4')
    fps, total = 30, 144
    proc = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
        '-r',str(fps),'-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
        '-g','10000','-keyint_min','10000','-sc_threshold','0',out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(total):
        proc.stdin.write(frame(i/fps).tobytes())
    proc.stdin.close(); proc.wait()
    print('rendered', out)
