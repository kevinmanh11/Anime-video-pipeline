import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('frames_v08',exist_ok=True)
def load(p): return cv2.resize(cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB),(768,768))
angles=[
 load('input_face_1280.png'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-191ebb0c-d451-4caa-86e7-a859f3be7c47.webp'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-f60236de-9e74-410a-82eb-9a363e29cc43.webp'),
 load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-434905f5-a72f-45d8-9028-06e8ded1ed0c.webp'),
 load('input_face_34view_1280.png'),
]
def flow(a,b):
    return cv2.calcOpticalFlowFarneback(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.cvtColor(b,cv2.COLOR_RGB2GRAY),None,0.5,4,21,4,7,1.5,0)
print('flows 8...')
flows={}
for i in range(4):
    flows[(i,i+1)]=flow(angles[i],angles[i+1])
    flows[(i+1,i)]=flow(angles[i+1],angles[i])
H=W=768
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def warp(img,f,k):
    return cv2.remap(img,gx-f[:,:,0]*k,gy-f[:,:,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def sharpen(img):
    blur=cv2.GaussianBlur(img,(0,0),1.2)
    return cv2.addWeighted(img,1.6,blur,-0.6,0)
def morph_single(i,j,k):
    # one source only: nearer keyframe warped to position k
    if k<0.5:
        return sharpen(warp(angles[i],flows[(i,j)],k))
    else:
        return sharpen(warp(angles[j],flows[(j,i)],k-1))
def smooth(k): return k*k*(3-2*k)
front_closed=Image.open('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp').convert('RGB').resize((768,768),Image.LANCZOS)
FPS=24;N=168
for n in range(N):
    t=n/FPS
    v04=np.asarray(Image.open(f'frames_v04/f{min(143,int(t*24)):03d}.png').convert('RGB'))
    if t<1.0:
        frame=angles[0].copy()
        d=abs(t-0.7)
        if d<0.14:
            m=Image.new('L',(768,768),0); ImageDraw.Draw(m).ellipse((190,230,590,360),fill=255)
            m=m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*(1-d/0.14)))
            frame=np.asarray(Image.composite(front_closed,Image.fromarray(frame),m))
    elif t<2.8:
        seg=min(3,int((t-1.0)/0.45)); k=smooth(((t-1.0)-seg*0.45)/0.45)
        frame=morph_single(seg,seg+1,k)
    elif t<3.0:
        frame=angles[4] if t<2.9 else v04
    elif t<5.2:
        frame=v04
    elif t<5.4:
        frame=v04 if t<5.3 else angles[4]
    elif t<6.8:
        seg=min(3,int((t-5.4)/0.35)); k=smooth(((t-5.4)-seg*0.35)/0.35)
        frame=morph_single(4-seg,3-seg,k)
    else:
        frame=angles[0].copy()
    Image.fromarray(frame).save(f'frames_v08/f{n:03d}.png')
print('done')
