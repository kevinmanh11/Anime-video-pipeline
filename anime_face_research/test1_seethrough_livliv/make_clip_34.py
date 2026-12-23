from PIL import Image, ImageDraw, ImageFilter
import math, os
os.makedirs('frames34',exist_ok=True)
orig=Image.open('input_face_34view_1280.png').convert('RGB')
closed=Image.open('drawn_layers_34/media-generation-edit-the-first-image-into-an-e-0-7d5d8d5e-9922-4624-b43a-dddf0ef2cf02.webp').convert('RGB').resize((1280,1280),Image.LANCZOS)
def mask(box,feather):
    m=Image.new('L',(1280,1280),0); ImageDraw.Draw(m).ellipse(box,fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
eye_mask=mask((330,420,920,640),22)
mouth_mask=mask((420,750,640,870),16)
FPS=24;N=120
for i in range(N):
    t=i/FPS; frame=orig.copy()
    blink=0
    for bt in (1.0,3.9):
        d=abs(t-bt)
        if d<0.14: blink=max(blink,1-d/0.14)
    if blink>0:
        frame=Image.composite(closed,frame,eye_mask.point(lambda v:int(v*blink)))
    if 2.0<t<4.6:
        amp=max(0,math.sin(t*22))*0.7+max(0,math.sin(t*9.3))*0.3
        if amp>0.08:
            frame=Image.composite(closed,frame,mouth_mask.point(lambda v:int(v*min(1,amp))))
    dy=int(round(3*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(1280,1280),(205,205,205)); out.paste(frame,(0,dy))
    out.resize((768,768),Image.LANCZOS).save(f'frames34/f{i:03d}.png')
print('done')
