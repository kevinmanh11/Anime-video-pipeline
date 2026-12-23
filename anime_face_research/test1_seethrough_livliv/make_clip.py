from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, os
os.makedirs('frames',exist_ok=True)
order=['back_hair','neck','topwear','ears','face','nose','mouth','eyewhite','irides','eyelash','eyebrow','headwear','front_hair']
layers={n:Image.open(f'layers/{n}.png').convert('RGBA') for n in order}
# clean back-hair background speckle: drop weak alpha
bh=np.asarray(layers['back_hair']).copy(); bh[bh[:,:,3]<60,3]=0
layers['back_hair']=Image.fromarray(bh)

# clean topwear grey-blue inpaint inside collar V (neck skin should show)
tw=np.asarray(layers['topwear']).copy()
r,g,b,a=[tw[:,:,i].astype(int) for i in range(4)]
yy,xx=np.mgrid[0:768,0:768]
collar=(xx>290)&(xx<480)&(yy>440)&(yy<575)&(a>10)&(b>r+4)&(r>100)
tw[collar,3]=0
layers['topwear']=Image.fromarray(tw)
print('collar cleaned px',int(collar.sum()))
edited=Image.open('media-generation-edit-the-first-image-keep-the-0-8bc11d20-101c-42a3-b107-365375a6d12c.webp').convert('RGB').resize((768,768),Image.LANCZOS)
def ellipse_mask(box,feather=18):
    m=Image.new('L',(768,768),0); d=ImageDraw.Draw(m); d.ellipse(box,fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
eye_mask=ellipse_mask((225,225,545,340),14)
mouth_mask=ellipse_mask((330,375,445,440),10)
FPS=24; N=120
for i in range(N):
    t=i/FPS
    # gaze shift irides
    gx=int(round(8*math.sin((t-1.2)/2.6*math.pi))) if 1.2<t<3.8 else 0
    comp=Image.new('RGBA',(768,768),(205,205,205,255))
    for n in order:
        im=layers[n]
        if n=='irides' and gx:
            shifted=Image.new('RGBA',(768,768),(0,0,0,0)); shifted.paste(im,(gx,0)); im=shifted
        if n=='mouth':
            # talk amplitude
            amp=0
            if 2.0<t<4.6:
                amp=max(0,math.sin(t*22))*0.7+max(0,math.sin(t*9.3))*0.3
            if amp>0.05:
                # scale mouth layer vertically around mouth center y=405
                scaled=im.resize((768,int(768*(1+0.55*amp))),Image.LANCZOS)
                canvas=Image.new('RGBA',(768,768),(0,0,0,0))
                canvas.paste(scaled,(0,int(405-405*(1+0.55*amp))))
                im=canvas
        comp.alpha_composite(im)
    frame=comp.convert('RGB')
    # blink crossfade to edited closed eyes
    blink=0
    for bt in (1.0,3.9):
        d=abs(t-bt)
        if d<0.14: blink=max(blink,1-d/0.14)
    if blink>0:
        frame=Image.composite(edited,frame,eye_mask.point(lambda v:int(v*blink)))
    # open mouth patch while talking
    if 2.0<t<4.6:
        amp=max(0,math.sin(t*22))*0.7+max(0,math.sin(t*9.3))*0.3
        if amp>0.08:
            frame=Image.composite(edited,frame,mouth_mask.point(lambda v:int(v*min(1,amp))))
    # gentle breath/head sway: whole-frame translate
    dy=int(round(2*math.sin(t*2*math.pi/2.8)))
    out=Image.new('RGB',(768,768),(205,205,205)); out.paste(frame,(0,dy))
    out.save(f'frames/f{i:03d}.png')
print('frames',N)
