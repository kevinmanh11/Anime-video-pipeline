import cv2, numpy as np, os, math
from PIL import Image, ImageDraw, ImageFilter
def load(p): return cv2.resize(cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB),(768,768))
angles=[load('input_face_1280.png'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-191ebb0c-d451-4caa-86e7-a859f3be7c47.webp'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-f60236de-9e74-410a-82eb-9a363e29cc43.webp'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-434905f5-a72f-45d8-9028-06e8ded1ed0c.webp'),
 load('input_face_34view_1280.png')]
def flow(a,b):
    return cv2.calcOpticalFlowFarneback(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.cvtColor(b,cv2.COLOR_RGB2GRAY),None,0.5,4,21,4,7,1.5,0)
flows={}
for i in range(4):
    flows[(i,i+1)]=flow(angles[i],angles[i+1]); flows[(i+1,i)]=flow(angles[i+1],angles[i])
gx,gy=np.meshgrid(np.arange(768,dtype=np.float32),np.arange(768,dtype=np.float32))
def warp(img,f,k):
    return cv2.remap(img,gx-f[:,:,0]*k,gy-f[:,:,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def sharpen(img):
    return cv2.addWeighted(img,1.5,cv2.GaussianBlur(img,(0,0),1.2),-0.5,0)
def angle_at(pos):
    # pos 0..4 continuous, single-source nearest segment, no blend
    pos=max(0,min(4,pos)); seg=min(3,int(pos)); k=pos-seg
    if k<0.5: return sharpen(warp(angles[seg],flows[(seg,seg+1)],k))
    return sharpen(warp(angles[seg+1],flows[(seg+1,seg)],k-1))
def ease(k): return k*k*k*(k*(k*6-15)+10)  # smootherstep, zero vel+accel ends
# animated 34 segment assets at 768
orig34=Image.fromarray(angles[4])
closed34=Image.open('drawn_layers_34/media-generation-edit-the-first-image-into-an-e-0-7d5d8d5e-9922-4624-b43a-dddf0ef2cf02.webp').convert('RGB').resize((768,768),Image.LANCZOS)
base=Image.open('drawn_layers_34/layers/blank_base.png').convert('RGB').resize((768,768),Image.LANCZOS)
hair=Image.open('drawn_layers_34/layers/front_hair_despill.png').convert('RGBA').resize((768,768),Image.LANCZOS)
front_closed=Image.open('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp').convert('RGB').resize((768,768),Image.LANCZOS)
def mask(box,feather):
    m=Image.new('L',(768,768),0); ImageDraw.Draw(m).ellipse(box,fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
face_mask=mask((180,228,570,552),16); eye_mask=mask((198,252,552,384),13)
mouth_mask=mask((252,450,384,522),10); brow_mask=mask((198,240,552,324),11)
front_eye_mask=mask((190,230,590,360),14)
def warp_hair(t):
    out=Image.new('RGBA',(768,768),(0,0,0,0)); strip=6
    for y in range(0,768,strip):
        frac=y/768
        dx=int(round(16*(frac**1.6)*math.sin(t*3.2-y*0.01)+6*frac*math.sin(t*1.7)))
        out.paste(hair.crop((0,y,768,y+strip)),(dx,y))
    return out
def animated34(t):
    frame=Image.composite(orig34,base,face_mask)
    gaze=0
    if 0.6<t<2.2: gaze=-6*math.sin((t-0.6)/1.6*math.pi)
    elif 2.6<t<4.4: gaze=6*math.sin((t-2.6)/1.8*math.pi)
    if abs(gaze)>0.3:
        shifted=Image.new('RGB',(768,768)); shifted.paste(orig34,(int(round(gaze)),0))
        frame=Image.composite(shifted,frame,eye_mask)
    if 4.6<t<5.5:
        up=int(round(-4*math.sin((t-4.6)/0.9*math.pi)))
        if up:
            shifted=Image.new('RGB',(768,768)); shifted.paste(orig34,(0,up))
            frame=Image.composite(shifted,frame,brow_mask)
    blink=0
    for bt in (1.1,3.3,5.2):
        d=abs(t-bt)
        if d<0.053: blink=max(blink,math.cos(d/0.053*math.pi/2)**2)
    if blink>0:
        frame=Image.composite(closed34,frame,eye_mask.point(lambda v:int(v*blink)))
    if 1.8<t<5.6:
        amp=min(1,max(0,math.sin(t*20))*0.75+max(0,math.sin(t*8.7))*0.35)
        if amp>0.06:
            region=closed34.crop((252,450,384,522))
            scaled=region.resize((132,int(72*(1+0.45*amp))),Image.LANCZOS)
            canvas=frame.copy(); canvas.paste(scaled,(252,int(486-36*(1+0.45*amp))))
            frame=Image.composite(canvas,frame,mouth_mask.point(lambda v:int(v*amp)))
    comp=frame.convert('RGBA'); comp.alpha_composite(warp_hair(t))
    dy=int(round(2*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(768,768),(205,205,205)); out.paste(comp.convert('RGB'),(0,dy))
    return np.asarray(out)
# v09 smooth 60fps
os.makedirs('frames_v09',exist_ok=True)
FPS=60;N=420
for n in range(N):
    t=n/FPS
    if t<1.0:
        frame=angles[0].copy()
        d=abs(t-0.7)
        if d<0.053:
            b=math.cos(d/0.053*math.pi/2)**2
            frame=np.asarray(Image.composite(front_closed,Image.fromarray(frame),front_eye_mask.point(lambda v:int(v*b))))
    elif t<2.8:
        frame=angle_at(4*ease((t-1.0)/1.8))
    elif t<5.2:
        frame=animated34(t-2.8+2.8)  # t in v04 timeline approx: use t-0? keep phase
        frame=animated34(t)
    elif t<6.8:
        frame=angle_at(4*(1-ease((t-5.2)/1.6)))
    else:
        frame=angles[0].copy()
    Image.fromarray(frame).save(f'frames_v09/f{n:03d}.png')
print('v09 done')
# v10 fast snap 60fps, 5s: hold, snap turn 0.25s with horizontal motion blur, talk, snap back
os.makedirs('frames_v10',exist_ok=True)
N=300
for n in range(N):
    t=n/60
    if t<1.0: frame=angles[0].copy()
    elif t<1.25:
        k=ease((t-1.0)/0.25); frame=angle_at(4*k)
        frame=cv2.blur(frame,(15,1))
    elif t<3.6: frame=animated34(t+1.6)
    elif t<3.85:
        k=ease((t-3.6)/0.25); frame=angle_at(4*(1-k)); frame=cv2.blur(frame,(15,1))
    else: frame=angles[0].copy()
    Image.fromarray(frame).save(f'frames_v10/f{n:03d}.png')
print('v10 done')
