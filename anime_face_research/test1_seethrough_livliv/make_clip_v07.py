import cv2, numpy as np, os, math
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('frames_v07',exist_ok=True)
def load(p): return cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
front=load('input_face_1280.png'); front=cv2.resize(front,(768,768))
mid=cv2.resize(load('drawn_layers_34/media-generation-edit-the-first-image-the-exact-0-f60236de-9e74-410a-82eb-9a363e29cc43.webp'),(768,768))
ang=cv2.resize(load('input_face_34view_1280.png'),(768,768))
def flow(a,b):
    ga=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY)
    return cv2.calcOpticalFlowFarneback(ga,gb,None,0.5,4,25,4,7,1.5,0)
print('flows...')
f_fm=flow(front,mid); f_mf=flow(mid,front); f_ma=flow(mid,ang); f_am=flow(ang,mid)
H,W=768,768
grid_x,grid_y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def morph(a,b,fab,fba,k):
    # warp a forward k, b backward 1-k, blend
    map_a_x=grid_x-fab[:,:,0]*k; map_a_y=grid_y-fab[:,:,1]*k
    wa=cv2.remap(a,map_a_x,map_a_y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    map_b_x=grid_x-fba[:,:,0]*(1-k); map_b_y=grid_y-fba[:,:,1]*(1-k)
    wb=cv2.remap(b,map_b_x,map_b_y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa,1-k,wb,k,0)
def smooth(k): return k*k*(3-2*k)
front_closed=Image.open('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp').convert('RGB').resize((768,768),Image.LANCZOS)
FPS=24;N=168
for i in range(N):
    t=i/FPS
    v04=np.asarray(Image.open(f'frames_v04/f{min(143,int(t*24)):03d}.png').convert('RGB'))
    if t<1.0:
        frame=front.copy()
        # blink 0.7
        d=abs(t-0.7)
        if d<0.14:
            m=Image.new('L',(768,768),0); ImageDraw.Draw(m).ellipse((190,230,590,360),fill=255)
            m=m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*(1-d/0.14)))
            frame=np.asarray(Image.composite(front_closed,Image.fromarray(frame),m))
    elif t<1.9:
        frame=morph(front,mid,f_fm,f_mf,smooth((t-1.0)/0.9))
    elif t<2.8:
        frame=morph(mid,ang,f_ma,f_am,smooth((t-1.9)/0.9))
    elif t<3.0:
        k=smooth((t-2.8)/0.2); frame=cv2.addWeighted(ang,1-k,v04,k,0)
    elif t<5.2:
        frame=v04
    elif t<5.4:
        k=smooth((t-5.2)/0.2); frame=cv2.addWeighted(v04,1-k,ang,k,0)
    elif t<6.1:
        frame=morph(ang,mid,f_am,f_ma,smooth((t-5.4)/0.7))
    elif t<6.8:
        frame=morph(mid,front,f_mf,f_fm,smooth((t-6.1)/0.7))
    else:
        frame=front.copy()
    Image.fromarray(frame).save(f'frames_v07/f{i:03d}.png')
print('done')
