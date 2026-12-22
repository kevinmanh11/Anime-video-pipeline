"""Solo clip: female Kim Dung only, using Steven's part_positions_steven.json arrangement.
6s, 720x1280, 60fps. Idle breathing, scarf/coat flutter, two sword slashes with trails, snow."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = {'head':(450,170,230),'torso':(450,400,270),'upperarm_sword':(545,420,170),
 'forearm_sword':(600,560,180),'upperarm_free':(355,420,160),'forearm_free':(310,550,170),
 'thigh':(465,620,210),'shin':(475,800,220),'thigh_far':(415,620,200),'shin_far':(405,795,210),
 'scarf':(300,330,150),'weapon':(660,520,360),'coat':(330,640,220)}
SRC = {'upperarm_sword':'upperarm','forearm_sword':'forearm','upperarm_free':'upperarm',
 'forearm_free':'forearm','thigh_far':'thigh','shin_far':'shin'}
CFG = json.load(open('part_positions_steven.json'))['F_kimdung_white_swordswoman_side']
PARTS = {}
for p in BASE:
    im = Image.open(f"../part_editor/parts/F_kimdung_white_swordswoman_side/{SRC.get(p,p)}.png").convert('RGBA')
    s = CFG.get(p, {'dx':0,'dy':0,'scale':1,'rot':0,'alpha':1})
    x,y,h = BASE[p]; h = int(h*s['scale']*1.32); w = int(h*im.width/im.height)
    im = im.resize((w,h), Image.LANCZOS)
    if s['alpha'] < 1:
        im.putalpha(im.getchannel('A').point(lambda v:int(v*s['alpha'])))
    PARTS[p] = (im, 450+(x+s['dx']-450)*1.32+40, 760+(y+s['dy']-760)*1.32)
BG = Image.open('assets/media-generation-vertical-anime-background-art-0-e08a1e87-b42e-4b72-80d2-d3be52aa33ae.webp').convert('RGB')
W,H,FPS,DUR = 720,1280,60,6.0
rng = np.random.default_rng(7)
SNOW = [(rng.uniform(0,W), rng.uniform(0,H), rng.uniform(14,60), rng.uniform(1.2,3.4)) for _ in range(260)]

def smooth(a,b,x):
    t = min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def seg(t, keys):
    for (t0,v0),(t1,v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = smooth(t0,t1,t); return v0+(v1-v0)*u
    return keys[-1][1]

def sword_angle(t):
    # degrees, negative = raise sword up/back, positive = slash down-forward
    return seg(t, [(0,0),(1.4,0),(2.0,-72),(2.25,42),(2.7,36),(3.3,0),
                   (3.9,-82),(4.15,50),(4.6,44),(5.3,0),(6,0)])

def paste_rot(canvas, im, cx, cy, angle_deg, pivot=None):
    if abs(angle_deg) < 0.01:
        canvas.alpha_composite(im, (int(cx-im.width/2), int(cy-im.height/2))); return
    px, py = pivot if pivot else (cx, cy)
    # rotate around pivot: place im on big layer at its position, rotate layer about pivot
    layer = Image.new('RGBA', canvas.size, (0,0,0,0))
    layer.alpha_composite(im, (int(cx-im.width/2), int(cy-im.height/2)))
    rot = layer.rotate(-angle_deg, resample=Image.BICUBIC, center=(px,py))
    canvas.alpha_composite(rot)

def frame(t):
    zoom = 1.0 + 0.10*smooth(0,6,t)
    bw, bh = int(BG.width/zoom), int(BG.height/zoom)
    bg = BG.crop(((BG.width-bw)//2, int((BG.height-bh)*0.62), (BG.width+bw)//2, int((BG.height-bh)*0.62)+bh)).resize((W,H), Image.LANCZOS)
    canvas = bg.convert('RGBA')
    bob = math.sin(t*2*math.pi/2.4)*4
    sway = math.sin(t*2*math.pi/3.1)*3
    ang = sword_angle(t)
    # sword trail during fast slash
    prev = sword_angle(max(0,t-0.045))
    if abs(ang-prev) > 6:
        im,cx,cy = PARTS['weapon']
        for k in range(1,5):
            ghost = im.copy(); ghost.putalpha(ghost.getchannel('A').point(lambda v:int(v*0.16)))
            paste_rot(canvas, ghost, cx+sway, cy+bob+330, prev+(ang-prev)*k/5, pivot=(497+sway, 536+bob+330))
    for p in reversed(CFG['_layers']):
        im,cx,cy = PARTS[p]
        dx = sway; dy = bob + 330  # shift character down into frame
        if p == 'scarf': dx += math.sin(t*3.1)*10; dy += math.sin(t*2.3)*6
        if p == 'coat':  dx += math.sin(t*2.6+1)*8; dy += math.sin(t*3.0)*5
        if p == 'head':  dy += math.sin(t*2*math.pi/2.4+0.4)*2
        if p in ('shin','shin_far','thigh','thigh_far'): dy = 330  # feet planted
        if p == 'weapon':
            # grip point follows the hand: hand rotates around elbow by forearm angle
            fa = math.radians(ang*0.7); ex,ey = 464+sway, 417+bob+330
            gx,gy = 497+sway, 536+bob+330
            ngx = ex + (gx-ex)*math.cos(fa) - (gy-ey)*math.sin(fa)
            ngy = ey + (gx-ex)*math.sin(fa) + (gy-ey)*math.cos(fa)
            paste_rot(canvas, im, cx+dx+(ngx-gx), cy+dy+(ngy-gy), ang, pivot=(ngx,ngy))
        elif p == 'forearm_sword':
            paste_rot(canvas, im, cx+dx, cy+dy, ang*0.7, pivot=(464+sway, 417+bob+330))
        elif p == 'upperarm_sword':
            paste_rot(canvas, im, cx+dx, cy+dy, ang*0.35, pivot=(483+sway, 311+bob+330))
        elif p in ('torso','head','upperarm_free','forearm_free'):
            paste_rot(canvas, im, cx+dx, cy+dy, ang*0.06, pivot=(490+sway, 760+330))
        else:
            canvas.alpha_composite(im, (int(cx+dx-im.width/2), int(cy+dy-im.height/2)))
    d = ImageDraw.Draw(canvas, 'RGBA')
    for x,y,sp,r in SNOW:
        yy = (y + sp*t*3) % H; xx = (x + math.sin(t+sp)*14) % W
        d.ellipse([xx-r,yy-r,xx+r,yy+r], fill=(255,255,255,190))
    return canvas.convert('RGB')

def audio():
    sr = 44100; n = int(sr*DUR); out = np.zeros(n)
    rng2 = np.random.default_rng(3)
    for t0 in (2.05, 3.95):  # whoosh on each slash
        m = int(sr*0.35); seg_n = rng2.normal(0,1,m)
        env = np.sin(np.linspace(0,math.pi,m))**2
        # simple sweep feel via cumulative smoothing
        seg_n = np.convolve(seg_n, np.ones(40)/40, mode='same')*6
        out[int(sr*t0):int(sr*t0)+m] += seg_n*env*0.5
    for t0 in (2.25, 4.15):  # soft impact thump
        m = int(sr*0.25); tt = np.arange(m)/sr
        out[int(sr*t0):int(sr*t0)+m] += np.sin(2*math.pi*70*tt)*np.exp(-tt*14)*0.35
    out = np.clip(out, -0.9, 0.9)
    return (out*32767).astype('<i2').tobytes()

if __name__ == '__main__':
    if '--preview' in sys.argv:
        imgs = [frame(t) for t in (0.5, 2.0, 2.3, 4.2)]
        sheet = Image.new('RGB', (W*2, H//2), (0,0,0))
        for i,im in enumerate(imgs):
            sheet.paste(im.resize((W//2,H//2)), ((i%2)*(W//2), (i//2)*(H//4)))
        sheet = Image.new('RGB', (W*2, H//2), (0,0,0))
        for i,im in enumerate(imgs):
            sheet.paste(im.resize((W//2,H//2)), (i*(W//2), 0))
        sheet.save('preview/solo_F_preview.png'); print('preview saved'); sys.exit()
    out = 'clips/v16_solo_fixgrip.mp4'
    proc = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
        '-r',str(FPS),'-i','-','-f','s16le','-ar','44100','-ac','1','-i','-',
        '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-g','10000','-keyint_min','10000',
        '-sc_threshold','0','-c:a','aac','-shortest',out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # feed audio via second pipe is complex; write wav temp instead
    proc.kill()
    import wave
    with wave.open('/tmp/solo_f.wav','wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(44100); wf.writeframes(audio())
    proc = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
        '-r',str(FPS),'-i','-','-i','/tmp/solo_f.wav',
        '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-g','10000','-keyint_min','10000',
        '-sc_threshold','0','-c:a','aac','-shortest',out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(int(FPS*DUR)):
        proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print('rendered', out, os.path.getsize(out))
