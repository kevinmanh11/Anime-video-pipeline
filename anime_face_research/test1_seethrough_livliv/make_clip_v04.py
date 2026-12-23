from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, os
os.makedirs('frames_v04',exist_ok=True)
orig=Image.open('input_face_34view_1280.png').convert('RGB')
closed=Image.open('drawn_layers_34/media-generation-edit-the-first-image-into-an-e-0-7d5d8d5e-9922-4624-b43a-dddf0ef2cf02.webp').convert('RGB').resize((1280,1280),Image.LANCZOS)
base=Image.open('drawn_layers_34/layers/blank_base.png').convert('RGB')
hair=Image.open('drawn_layers_34/layers/front_hair_despill.png').convert('RGBA')
def mask(box,feather):
    m=Image.new('L',(1280,1280),0); ImageDraw.Draw(m).ellipse(box,fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
face_mask=mask((300,380,950,920),26)      # features from orig onto blank base
eye_mask=mask((330,420,920,640),22)
mouth_mask=mask((420,750,640,870),16)
brow_mask=mask((330,400,920,540),18)
def warp_hair(hair,t):
    # horizontal strip wave, amplitude grows downward
    out=Image.new('RGBA',(1280,1280),(0,0,0,0))
    strip=8
    for y in range(0,1280,strip):
        frac=y/1280
        dx=int(round(26*(frac**1.6)*math.sin(t*3.2 - y*0.006) + 10*frac*math.sin(t*1.7)))
        piece=hair.crop((0,y,1280,y+strip))
        out.paste(piece,(dx,y))
    return out
FPS=24;N=144  # 6s
for i in range(N):
    t=i/FPS
    # face: blank base + original features
    frame=Image.composite(orig,base,face_mask)
    # gaze: shift eye patch horizontally
    gaze=0
    if 0.6<t<2.2: gaze=-10*math.sin((t-0.6)/1.6*math.pi)      # look left
    elif 2.6<t<4.4: gaze=10*math.sin((t-2.6)/1.8*math.pi)     # look right
    if abs(gaze)>0.5:
        shifted=Image.new('RGB',(1280,1280)); shifted.paste(orig,(int(round(gaze)),0))
        # fill exposed edge with orig
        frame=Image.composite(shifted,frame,eye_mask)
    # brow raise at 4.6-5.4
    if 4.6<t<5.5:
        up=int(round(-7*math.sin((t-4.6)/0.9*math.pi)))
        if up:
            shifted=Image.new('RGB',(1280,1280)); shifted.paste(orig,(0,up))
            frame=Image.composite(shifted,frame,brow_mask)
    # blink x3
    blink=0
    for bt in (1.1,3.3,5.2):
        d=abs(t-bt)
        if d<0.14: blink=max(blink,1-d/0.14)
    if blink>0:
        frame=Image.composite(closed,frame,eye_mask.point(lambda v:int(v*blink)))
    # mouth talk 1.8-5.6, stronger amplitude + vertical scale via patch from closed variant
    if 1.8<t<5.6:
        amp=max(0,math.sin(t*20))*0.75+max(0,math.sin(t*8.7))*0.35
        amp=min(1,amp)
        if amp>0.06:
            # scale mouth region of closed variant vertically
            region=closed.crop((420,750,640,870))
            scaled=region.resize((220,int(120*(1+0.45*amp))),Image.LANCZOS)
            canvas=frame.copy()
            canvas.paste(scaled,(420,int(810-60*(1+0.45*amp))))
            frame=Image.composite(canvas,frame,mouth_mask.point(lambda v:int(v*amp)))
    # hair flying over face
    comp=frame.convert('RGBA')
    comp.alpha_composite(warp_hair(hair,t))
    # breath sway
    dy=int(round(3*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(1280,1280),(205,205,205)); out.paste(comp.convert('RGB'),(0,dy))
    out.resize((768,768),Image.LANCZOS).save(f'frames_v04/f{i:03d}.png')
print('done',N)
