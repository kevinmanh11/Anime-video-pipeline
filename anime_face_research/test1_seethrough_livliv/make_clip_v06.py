from PIL import Image
import math, os
os.makedirs('frames_v06',exist_ok=True)
front=Image.open('input_face_1280.png').convert('RGB').resize((768,768),Image.LANCZOS)
mid=Image.open('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-f60236de-9e74-410a-82eb-9a363e29cc43.webp').convert('RGB').resize((768,768),Image.LANCZOS)
front_closed=Image.open('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp').convert('RGB').resize((768,768),Image.LANCZOS)
def smooth(k): return k*k*(3-2*k)
def squeeze(im,k):
    # horizontal squeeze + shift left to simulate turning
    w=int(768*(1-0.10*k)); small=im.resize((w,768),Image.LANCZOS)
    out=Image.new('RGB',(768,768),(205,205,205))
    out.paste(small,((768-w)//2-int(26*k),0))
    return out
FPS=24;N=168 #7s
for i in range(N):
    t=i/FPS
    # v04 frame index loop
    v04=Image.open(f'frames_v04/f{min(143,int(t*24)):03d}.png').convert('RGB')
    # front with blink at 0.7
    f=front
    for bt in (0.7,6.4):
        d=abs(t-bt)
        if d<0.14:
            from PIL import ImageDraw,ImageFilter
            m=Image.new('L',(768,768),0); ImageDraw.Draw(m).ellipse((190,230,590,360),fill=255)
            m=m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*(1-d/0.14)))
            f=Image.composite(front_closed,f,m)
    if t<1.0: frame=f
    elif t<1.9:
        k=smooth((t-1.0)/0.9)
        frame=Image.blend(squeeze(f,k*0.5),squeeze(mid,(1-k)*0.5),k)
    elif t<2.8:
        k=smooth((t-1.9)/0.9)
        frame=Image.blend(squeeze(mid,k*0.5),v04,k)
    elif t<5.2: frame=v04
    elif t<6.0:
        k=smooth((t-5.2)/0.8)
        frame=Image.blend(v04,squeeze(mid,(1-k)*0.5),k)
    elif t<6.8:
        k=smooth((t-6.0)/0.8)
        frame=Image.blend(squeeze(mid,k*0.5),squeeze(f,(1-k)*0.5),k)
    else: frame=f
    frame.save(f'frames_v06/f{i:03d}.png')
print('done')
