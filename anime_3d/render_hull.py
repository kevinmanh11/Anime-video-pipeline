"""Multi-view visual hull: front+side+back silhouettes carve a true 3D voxel model,
colored by projecting onto the nearest source view. Camera orbits 360 degrees."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VIEWS = {
 'front':'assets/media-generation-full-body-anime-character-refe-0-0fd8790d-f1bf-45db-b3e7-c19e6c09fa17.webp',
 'side':'assets/media-generation-the-same-anime-swordswoman-fro-0-267f5cf1-cdaa-4ddd-a23f-dbb442c6c567.webp',
 'back':'assets/media-generation-the-same-anime-swordswoman-fro-0-4fd37dc4-42d6-4ac0-aca4-a74de887468e.webp',
}
def load(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.float32)
    g = a[:,:,1] - np.maximum(a[:,:,0], a[:,:,2])
    alpha = np.clip(1-(g-18)/70, 0, 1)
    a[:,:,1] = np.minimum(a[:,:,1], np.maximum(a[:,:,0],a[:,:,2])+25)
    ys,xs = np.where(alpha>0.5)
    return a[ys.min():ys.max()+1, xs.min():xs.max()+1], alpha[ys.min():ys.max()+1, xs.min():xs.max()+1]
data = {k:load(v) for k,v in VIEWS.items()}
for k,(c,al) in data.items(): print(k, c.shape)

NY, NX, NZ = 220, 110, 70
def resample(al, ny, nx):
    im = Image.fromarray((al*255).astype(np.uint8)).resize((nx,ny), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)/255
front_a = resample(data['front'][1], NY, NX)
side_a  = resample(data['side'][1], NY, NZ)
occ = (front_a[:,None,:] > 0.45) & (side_a[:,:,None] > 0.45)  # [y,z,x]
occ = ndimage.binary_opening(occ, iterations=1)
# surface voxels
er = ndimage.binary_erosion(occ)
surf = occ & ~er
ys,zs,xs = np.where(surf)
print('surface voxels', len(ys))
height_m = 1.72
px = (xs/(NX-1)-0.5)*height_m*0.62
py = (1-ys/(NY-1))*height_m
pz = (zs/(NZ-1)-0.5)*height_m*0.40
pts = np.stack([px,py,pz],1)

# inpaint green background pixels with row-wise character median so hull sides never sample green
for k in list(data):
    c,al = data[k]
    green = (al < 0.5)
    for y in range(c.shape[0]):
        ok = ~green[y]
        if ok.any(): c[y,green[y]] = np.median(c[y,ok],axis=0)
    data[k]=(c,al)
def sample(view, u, v):
    c,_ = data[view]; h,w,_ = c.shape
    xi = np.clip((u*w).astype(int),0,w-1); yi = np.clip((v*h).astype(int),0,h-1)
    return c[yi,xi]
u_front = xs/(NX-1); v_all = ys/(NY-1); u_side = zs/(NZ-1)
col_front = sample('front', u_front, v_all)
col_back  = sample('back', 1-u_front, v_all)
col_side  = sample('side', u_side, v_all)
col_side2 = sample('side', 1-u_side, v_all)

BG = Image.open('../anime_fight_rig/assets/media-generation-vertical-anime-background-art-0-e08a1e87-b42e-4b72-80d2-d3be52aa33ae.webp').convert('RGB')
W,H = 720,1280
bg = BG.crop((80,760,BG.width-80,760+int((BG.width-160)*H/W))).resize((W,H), Image.LANCZOS)
rng = np.random.default_rng(5)
SNOW = [(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(20,70),rng.uniform(1,3)) for _ in range(200)]

def frame(t):
    ang = t*2*math.pi/8.0
    cam = np.array([math.sin(ang)*3.3, 1.4, math.cos(ang)*3.3])
    fwd = np.array([0,0.9,0])-cam; fwd/=np.linalg.norm(fwd)
    right = np.cross(fwd,[0,1,0]); right/=np.linalg.norm(right)
    up = np.cross(right,fwd)
    rel = pts-cam
    cx,cy,cz = rel@right, rel@up, rel@fwd
    f = H*1.02
    sx = W/2+cx*f/np.maximum(cz,0.1); sy = H*0.54-cy*f/np.maximum(cz,0.1)
    # pick source view by camera quadrant
    cols = np.where((pz>0)[:,None], col_front, col_back)
    img = bg.copy(); d = ImageDraw.Draw(img)
    order = np.argsort(-cz)
    r = 3.2
    for k in order:
        if cz[k] < 0.5: continue
        c = cols[k]
        d.rectangle([sx[k]-r,sy[k]-r,sx[k]+r,sy[k]+r], fill=tuple(int(v) for v in c))
    for x,y,sp,rr in SNOW:
        yy=(y+sp*t*2.2)%H; xx=(x+math.sin(t+sp)*12)%W
        d.ellipse([xx-rr,yy-rr,xx+rr,yy+rr], fill=(255,255,255))
    return img

if __name__=='__main__':
    if '--preview' in sys.argv:
        sheet = Image.new('RGB',(W*2,H//2),(20,24,32))
        for i,t in enumerate([0.0,1.0,2.0,4.0]):
            sheet.paste(frame(t).resize((W//2,H//2)),(i*(W//2),0))
        sheet.save('out/hull_preview.png'); print('preview'); sys.exit()
    out='../anime_fight_rig/clips/v21_visual_hull_360.mp4'; fps,total=30,240
    proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-g','10000','-keyint_min','10000','-sc_threshold','0',out],
        stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for i in range(total): proc.stdin.write(frame(i/fps).tobytes())
    proc.stdin.close(); proc.wait(); print('rendered',out)
