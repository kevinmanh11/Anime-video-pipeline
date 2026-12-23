import os, math
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('layers_front',exist_ok=True); os.makedirs('frames_v13',exist_ok=True)
S=768
def load(p): return Image.open(p).convert('RGB').resize((S,S),Image.LANCZOS)
orig=load('input_face_1280.png')
closed=load('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp')
vis={'A':'visemes_front/media-generation-edit-the-first-image-exact-sam-0-ff2b9061-2952-410c-b9e6-479167cc58e7.webp',
'I':'visemes_front/media-generation-edit-the-first-image-exact-sam-0-79d21295-baad-4b00-9337-82b9029cadca.webp',
'U':'visemes_front/media-generation-edit-the-first-image-exact-sam-0-2ff8a037-e46a-4f2c-b785-c6b9f2051285.webp',
'O':'visemes_front/media-generation-edit-the-first-image-exact-sam-0-09810395-6ed9-4f59-a7a2-0b9635d679c2.webp'}
def patch(img,box,feather,name):
    m=Image.new('L',(S,S),0); ImageDraw.Draw(m).ellipse(box,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(feather))
    out=img.convert('RGBA'); out.putalpha(m); out.save(f'layers_front/{name}.png'); return out
L={}
L['eye_l']=patch(orig,(225,270,380,360),10,'eye_l')
L['eye_r']=patch(orig,(390,270,545,360),10,'eye_r')
L['eyes_closed']=patch(closed,(215,265,555,365),12,'eyes_closed')
L['brow']=patch(orig,(220,240,550,300),9,'brow')
L['nose']=patch(orig,(345,350,430,465),12,'nose')
L['mouth_closed']=patch(orig,(295,405,480,520),10,'mouth_closed')
for k,p in vis.items(): L['mouth_'+k]=patch(load(p),(285,395,490,530),10,'mouth_'+k)
orig.save('layers_front/face_base.png')
def place(c,layer,dx=0,dy=0,alpha=1.0):
    if alpha<=0: return
    l=layer
    if alpha<1:
        l=layer.copy(); l.putalpha(l.split()[3].point(lambda v:int(v*alpha)))
    c.alpha_composite(l,(int(round(dx)),int(round(dy))))
seq=[('closed',0.4),('A',0.16),('I',0.13),('closed',0.08),('O',0.16),('U',0.14),('closed',0.1),
('A',0.18),('closed',0.07),('I',0.14),('A',0.16),('closed',0.12),('U',0.15),('O',0.16),('A',0.2),('closed',0.5)]
full=[];a=0
while a<6:
    for v,d in seq: full.append((v,d));a+=d
def mouth_at(t):
    acc=0
    for i,(v,d) in enumerate(full):
        if acc<=t<acc+d: return (full[i-1][0] if i else 'closed'),v,min(1,(t-acc)/0.04)
        acc+=d
    return 'closed','closed',1
for n in range(360):
    t=n/60; c=orig.convert('RGBA')
    place(c,L['nose'])
    gaze=7*math.sin(t*1.4)
    blink=0
    for bt in (1.2,3.1,4.8):
        d=abs(t-bt)
        if d<0.053: blink=max(blink,math.cos(d/0.053*math.pi/2)**2)
    place(c,L['brow'],dy=-4*max(0,math.sin(t*0.9))**3)
    place(c,L['eye_l'],dx=gaze,alpha=1-blink); place(c,L['eye_r'],dx=gaze,alpha=1-blink)
    if blink>0: place(c,L['eyes_closed'],alpha=blink)
    prev,cur,k=mouth_at(t)
    if k<1: place(c,L['mouth_'+prev],alpha=1-k)
    place(c,L['mouth_'+cur],alpha=k)
    dy=int(round(2*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(S,S),(205,205,205)); out.paste(c.convert('RGB'),(0,dy))
    out.save(f'frames_v13/f{n:03d}.png')
print('done')
