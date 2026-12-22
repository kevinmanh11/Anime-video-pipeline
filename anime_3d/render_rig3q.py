"""Image -> relief 3D: chroma-key character, inflate silhouette by distance transform,
textured triangle mesh rendered with orbiting camera over snow background."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SRC = 'assets/media-generation-full-body-anime-character-refe-0-a9296ec8-2710-4e8b-a8b1-fa646d7ec662.webp'
im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(np.float32)
# chroma key green
greenness = a[:,:,1] - np.maximum(a[:,:,0], a[:,:,2])
alpha = np.clip(1 - (greenness - 18) / 70, 0, 1)
# despill
a[:,:,1] = np.minimum(a[:,:,1], np.maximum(a[:,:,0], a[:,:,2]) + 25)
ys, xs = np.where(alpha > 0.5)
y0,y1,x0,x1 = ys.min(), ys.max(), xs.min(), xs.max()
print('bbox', x0,x1,y0,y1)
crop_a = alpha[y0:y1+1, x0:x1+1]; crop_c = a[y0:y1+1, x0:x1+1]
# depth: distance inside silhouette, normalized, smoothed
dist = ndimage.distance_transform_edt(crop_a > 0.5)
depth = np.clip(dist / 90.0, 0, 1) ** 0.65
depth = ndimage.gaussian_filter(depth, 6)
lum = crop_c.mean(2) / 255.0
depth = depth * (0.82 + 0.18 * lum)

GX, GY = 150, 260
Hc, Wc = crop_a.shape
gx = np.linspace(0, Wc-1, GX).astype(int); gy = np.linspace(0, Hc-1, GY).astype(int)
verts = []; cols = []
aspect = Wc / Hc; height_m = 1.72
for j,y in enumerate(gy):
    for i,x in enumerate(gx):
        verts.append([(x/Wc-0.5)*height_m*aspect, (1-y/Hc)*height_m, depth[y,x]*0.34])
        cols.append(crop_c[y,x])
verts = np.array(verts); cols = np.array(cols)
alphas = crop_a[np.ix_(gy,gx)].ravel()
tris = []
for j in range(GY-1):
    for i in range(GX-1):
        a0=j*GX+i; b0=a0+1; c0=a0+GX; d0=c0+1
        if min(alphas[a0],alphas[b0],alphas[c0]) > 0.35: tris.append((a0,b0,c0))
        if min(alphas[b0],alphas[d0],alphas[c0]) > 0.35: tris.append((b0,d0,c0))
tris = np.array(tris)
print('verts', len(verts), 'tris', len(tris))

BG = Image.open('../anime_fight_rig/assets/media-generation-vertical-anime-background-art-0-e08a1e87-b42e-4b72-80d2-d3be52aa33ae.webp').convert('RGB')
W,H = 720,1280
bg = BG.crop((80,760,BG.width-80,760+int((BG.width-160)*H/W))).resize((W,H), Image.LANCZOS)
rng = np.random.default_rng(5)
SNOW = [(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(20,70),rng.uniform(1,3)) for _ in range(220)]

def frame(t):
    ang = math.radians(8*math.sin(t*2*math.pi/6.4))
    cam = np.array([math.sin(ang)*3.4, 1.35, math.cos(ang)*3.4])
    sway = math.sin(t*2*math.pi/3.0)*0.012
    v = verts.copy(); v[:,0] += sway * (v[:,1]/height_m)**2
    # --- rig: bone weights by region (normalized x: -0.5..0.5 of width, y: 0..1.72) ---
    xn = verts[:,0]/(height_m*aspect); yn = verts[:,1]/height_m
    def smoothstep(a,b,x):
        u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
    def seg(tt,keys):
        for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
            if tt<=t1:
                u=smoothstep(t0,t1,np.array([tt]))[0]; return v0+(v1-v0)*u
        return keys[-1][1]
    tt = t % 3.2
    arm_ang = math.radians(seg(tt,[(0,0),(0.9,0),(1.35,-48),(1.55,34),(1.95,28),(2.6,0),(3.2,0)]))
    # sword arm + sword: left region of image, rotate around shoulder
    w_arm = smoothstep(-0.26,-0.40,xn) * smoothstep(0.88,0.72,yn) * smoothstep(0.18,0.34,yn)
    shx, shy = -0.16*height_m*aspect, 0.72*height_m
    ca,sa = math.cos(arm_ang), math.sin(arm_ang)
    rx = shx + (v[:,0]-shx)*ca - (v[:,1]-shy)*sa
    ry = shy + (v[:,0]-shx)*sa + (v[:,1]-shy)*ca
    v[:,0] = v[:,0]*(1-w_arm) + rx*w_arm
    v[:,1] = v[:,1]*(1-w_arm) + ry*w_arm
    # head sway
    w_head = smoothstep(0.80,0.88,yn)
    v[:,0] += w_head*math.sin(t*2*math.pi/3.2)*0.008
    # skirt + ribbon flutter
    w_skirt = smoothstep(0.45,0.05,yn)
    v[:,0] += w_skirt*np.sin(t*3.4+yn*6)*0.010
    w_rib = smoothstep(0.10,0.38,xn)*smoothstep(0.15,0.55,yn)
    v[:,0] += w_rib*np.sin(t*2.8+yn*8)*0.016
    v[:,2] += w_rib*np.sin(t*3.1+yn*7)*0.02
    # breathing bob (feet planted)
    v[:,1] += smoothstep(0.08,0.5,yn)*math.sin(t*2*math.pi/2.6)*0.006
    fwd = np.array([0,0.88,0]) - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd,[0,1,0]); right /= np.linalg.norm(right)
    up = np.cross(right,fwd)
    rel = v - cam
    cx, cy, cz = rel@right, rel@up, rel@fwd
    f = H*1.02
    sx = W/2 + cx*f/np.maximum(cz,0.1); sy = H*0.54 - cy*f/np.maximum(cz,0.1)
    img = bg.copy(); d = ImageDraw.Draw(img)
    order = np.argsort(-cz[tris].mean(1))
    for k in order:
        tri = tris[k]
        c = cols[tri].mean(0)
        d.polygon([(sx[i],sy[i]) for i in tri], fill=tuple(int(x) for x in c))
    for x,y,sp,r in SNOW:
        yy=(y+sp*t*2.2)%H; xx=(x+math.sin(t+sp)*12)%W
        d.ellipse([xx-r,yy-r,xx+r,yy+r], fill=(255,255,255))
    return img

if __name__ == '__main__':
    if '--preview' in sys.argv:
        sheet = Image.new('RGB',(W*2,H//2),(20,24,32))
        for i,t in enumerate([0.4,1.35,1.6,2.2]):
            sheet.paste(frame(t).resize((W//2,H//2)),(i*(W//2),0))
        sheet.save('out/rig3q_preview.png'); print('preview'); sys.exit()
    out = '../anime_fight_rig/clips/v20_3q_rig.mp4'
    fps,total = 30,192
    proc = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
        '-r',str(fps),'-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
        '-g','10000','-keyint_min','10000','-sc_threshold','0',out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(total):
        proc.stdin.write(frame(i/fps).tobytes())
    proc.stdin.close(); proc.wait(); print('rendered',out)
