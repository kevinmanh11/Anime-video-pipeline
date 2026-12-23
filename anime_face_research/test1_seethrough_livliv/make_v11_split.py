import os, math
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('layers_split',exist_ok=True); os.makedirs('frames_v11',exist_ok=True)
S=768
def load(p): return Image.open(p).convert('RGB').resize((S,S),Image.LANCZOS)
orig=load('input_face_34view_1280.png')
closed=load('drawn_layers_34/media-generation-edit-the-first-image-into-an-e-0-7d5d8d5e-9922-4624-b43a-dddf0ef2cf02.webp')
base=Image.open('drawn_layers_34/layers/blank_base.png').convert('RGB').resize((S,S),Image.LANCZOS)
hair=Image.open('drawn_layers_34/layers/front_hair_despill.png').convert('RGBA').resize((S,S),Image.LANCZOS)
vis={'A':'visemes/media-generation-edit-the-first-image-exact-sam-0-8dfc0b24-8a1d-4990-84b7-c7c05b71b53a.webp',
'I':'visemes/media-generation-edit-the-first-image-exact-sam-0-27ba77ca-8662-4ae3-af28-01e051d4ef61.webp',
'U':'visemes/media-generation-edit-the-first-image-exact-sam-0-6218d7a0-7614-47bf-b6cf-e46562695b55.webp',
'O':'visemes/media-generation-edit-the-first-image-exact-sam-0-3f02341e-c626-405c-a7d4-0da646107446.webp'}
def patch(img,box,feather,name):
    m=Image.new('L',(S,S),0); ImageDraw.Draw(m).ellipse(box,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(feather))
    out=img.convert('RGBA'); out.putalpha(m); out.save(f'layers_split/{name}.png'); return out
# boxes at 768 scale, 3/4 face
layers={}
layers['eye_far']=patch(orig,(215,275,330,355),10,'eye_far')
layers['eye_near']=patch(orig,(360,270,520,360),10,'eye_near')
layers['eye_far_closed']=patch(closed,(215,275,330,355),10,'eye_far_closed')
layers['eye_near_closed']=patch(closed,(360,270,520,360),10,'eye_near_closed')
layers['brow']=patch(orig,(210,245,525,300),9,'brow')
layers['nose']=patch(orig,(300,350,400,465),12,'nose')
layers['mouth_closed']=patch(orig,(235,405,405,515),10,'mouth_closed')
for k,p in vis.items(): layers['mouth_'+k]=patch(load(p),(225,395,415,525),10,'mouth_'+k)
base.save('layers_split/face_base_blank.png'); hair.save('layers_split/front_hair.png')
print('layers',list(layers))
def warp_hair(t):
    out=Image.new('RGBA',(S,S),(0,0,0,0)); strip=6
    for y in range(0,S,strip):
        frac=y/S; dx=int(round(14*(frac**1.6)*math.sin(t*3.2-y*0.01)+5*frac*math.sin(t*1.7)))
        out.paste(hair.crop((0,y,S,y+strip)),(dx,y))
    return out
def place(canvas,layer,dx=0,dy=0,alpha=1.0):
    if alpha<=0: return
    l=layer
    if alpha<1:
        l=layer.copy(); a=l.split()[3].point(lambda v:int(v*alpha)); l.putalpha(a)
    canvas.alpha_composite(l,(int(round(dx)),int(round(dy))))
# speaking timeline: syllables (viseme, dur) sentence rhythm
seq=[('closed',0.4),('A',0.16),('I',0.13),('closed',0.08),('O',0.16),('U',0.14),('closed',0.1),
('A',0.18),('closed',0.07),('I',0.14),('A',0.16),('closed',0.12),('U',0.15),('O',0.16),('A',0.2),('closed',0.5)]
# repeat with variation to 6s
full=[]; tacc=0
while tacc<6:
    for v,d in seq: full.append((v,d)); tacc+=d
def mouth_at(t):
    acc=0
    for i,(v,d) in enumerate(full):
        if acc<=t<acc+d:
            # 40ms crossfade at start
            k=min(1,(t-acc)/0.04)
            prev=full[i-1][0] if i>0 else 'closed'
            return prev,v,k
        acc+=d
    return 'closed','closed',1
FPS=60;N=360
for n in range(N):
    t=n/FPS
    canvas=base.convert('RGBA')
    place(canvas,layers['nose'])
    gaze=7*math.sin(t*1.4)  # smooth continuous
    blink=0
    for bt in (1.2,3.1,4.8):
        d=abs(t-bt)
        if d<0.053: blink=max(blink,math.cos(d/0.053*math.pi/2)**2)
    brow_up=-4*max(0,math.sin(t*0.9))**3
    place(canvas,layers['brow'],dy=brow_up)
    place(canvas,layers['eye_far'],dx=gaze*0.7,alpha=1-blink)
    place(canvas,layers['eye_near'],dx=gaze,alpha=1-blink)
    if blink>0:
        place(canvas,layers['eye_far_closed'],alpha=blink)
        place(canvas,layers['eye_near_closed'],alpha=blink)
    prev,cur,k=mouth_at(t)
    if k<1: place(canvas,layers['mouth_'+prev],alpha=1-k)
    place(canvas,layers['mouth_'+cur],alpha=k)
    canvas.alpha_composite(warp_hair(t))
    dy=int(round(2*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(S,S),(205,205,205)); out.paste(canvas.convert('RGB'),(0,dy))
    out.save(f'frames_v11/f{n:03d}.png')
print('frames done')
