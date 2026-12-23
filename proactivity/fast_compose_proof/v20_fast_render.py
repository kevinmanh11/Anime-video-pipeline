#!/usr/bin/env python3
import os,time,math,random,subprocess,json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage
ROOT=os.path.expanduser('~/workspace/cpu_rig_underlap_test')
t0=time.time(); random.seed(42)
BASE=f'{ROOT}/media-generation-v-l-i-nh-n-v-t-trong-nh-tham-c-0-59c7cd0e-e91a-43b3-9ace-bacf3c59916b.webp'
MASK=f'{ROOT}/v16_assets/media-generation-t-m-u-ph-n-o-n-ph-ng-to-n-b-nh-0-7fb687c0-25c1-4b75-9b4a-2d9f5ca79683.webp'
NOARM=f'{ROOT}/v16_assets/media-generation-v-l-i-nh-n-v-t-trong-nh-tham-c-0-a4e82460-4be6-4d8c-a41f-c1dd63ab3d7e.webp'
SMILE=f'{ROOT}/v16_assets/media-generation-v-l-i-nh-n-v-t-trong-nh-tham-c-0-b1078995-c0cf-41fd-bb6f-35fba43ab3b2.webp'
BLINK=f'{ROOT}/v16_assets/media-generation-v-l-i-nh-n-v-t-trong-nh-tham-c-0-5fff11e4-dd7e-479f-99a1-b0f5fa72a7a7.webp'
W,H,FPS,N=720,1280,18,180
base=Image.open(BASE).convert('RGB'); BW,BH=base.size
ba=np.array(base).astype(int)
# base silhouette: not magenta
sil=~((ba[:,:,0]>150)&(ba[:,:,1]<110)&(ba[:,:,2]>110)&(ba[:,:,0]>ba[:,:,1]+70))
sil=ndimage.binary_closing(sil,iterations=2)
lab,n=ndimage.label(sil); sil=lab==(1+np.argmax(ndimage.sum(sil,lab,range(1,n+1))))
ma=np.array(Image.open(MASK).convert('RGB')).astype(int)
PAL={'bg':(215,0,160),'hair':(75,0,115),'face':(235,135,65),'torso':(0,110,195),
 'sleeve_far':(0,200,230),'sleeve_near':(85,235,175),'fore_far':(240,220,40),
 'fist':(245,95,70),'sword':(145,25,25),'sash':(15,15,15),'skirt':(80,180,55),
 'inner':(155,195,230),'legs':(245,150,175),'shoes':(150,95,60)}
names=list(PAL); P=np.array([PAL[n] for n in names],float)
# classify in chunks
cls=np.zeros((BH,BW),np.int16)
for y in range(0,BH,184):
    d=((ma[y:y+184,:,None,:].astype(float)-P[None,None,:,:])**2).sum(-1)
    cls[y:y+184]=d.argmin(-1)
def layer(name,extra=None):
    m=(cls==names.index(name))&sil
    if extra is not None: m=m|extra
    m=ndimage.binary_closing(m,iterations=1)
    rgba=np.dstack([np.array(base),(m*255).astype(np.uint8)])
    return Image.fromarray(rgba,'RGBA'),m
layers={}; masks={}
for n in names[1:]:
    layers[n],masks[n]=layer(n)
    ys,xs=np.where(masks[n])
    print(n,len(xs),(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None)
# defringe whole character: erode sil 1px for under
def rgba_from(rgb,mask):
    return Image.fromarray(np.dstack([rgb,(mask*255).astype(np.uint8)]),'RGBA')
# under: base minus fist/sword/forearm-near zone; fill with noarm patch drawn separately
noarm=Image.open(NOARM).convert('RGB'); na=np.array(noarm)
nsil=~((na[:,:,0].astype(int)>150)&(na[:,:,1].astype(int)<110)&(na[:,:,2].astype(int)>110))
sword_zone=np.zeros_like(sil); sword_zone[150:920,655:832]=True
fist_zone=np.zeros_like(sil); fist_zone[560:730,620:800]=True
masks['sword']=(masks['sword']|((ba.max(2)<110)&sword_zone))&sword_zone&sil
lab,n=ndimage.label(masks['sword']); 
if n: masks['sword']=lab==(1+np.argmax(ndimage.sum(masks['sword'],lab,range(1,n+1))))
layers['sword']=rgba_from(np.array(base),masks['sword']); layers['sleeve_near']=rgba_from(np.array(base),masks['sleeve_near'])
masks['fist']=masks['fist']&fist_zone
sl_zone=np.zeros_like(sil); sl_zone[280:1020,420:800]=True
masks['sleeve_near']=masks['sleeve_near']&sl_zone
lab,n=ndimage.label(masks['sleeve_near'])
if n: masks['sleeve_near']=lab==(1+np.argmax(ndimage.sum(masks['sleeve_near'],lab,range(1,n+1))))
removed=(masks['fist']|masks['sword']|(sword_zone&sil))
removed=ndimage.binary_dilation(removed,iterations=3)
under_mask=sil&~removed
ub=np.array(base).copy(); mg=(ub[:,:,0].astype(int)>140)&(ub[:,:,1].astype(int)<120)&(ub[:,:,2].astype(int)>100)
ub[mg]=[45,32,38]
under=rgba_from(ub,under_mask&~mg)
# patch: noarm pixels where removed or sleeve_near/hair behind arm zone (right side x>560,y 380..900)
zone=np.zeros_like(sil); zone[360:920,540:832]=True
patch_mask=nsil&zone&(removed|masks['sleeve_near']|masks['hair'])
patch=rgba_from(na,patch_mask)
# sleeve near front panel from base
sleeve=layers['sleeve_near']
# forearm near: fist + skin segment between sleeve mouth and fist: take base skin-coloured pixels in zone x>600,y560..700 not sword
skin=(ba[:,:,0]>200)&(ba[:,:,1]>150)&(ba[:,:,1]<225)&(ba[:,:,2]>130)&(ba[:,:,2]<220)&sil
fore_zone=np.zeros_like(sil); fore_zone[540:720,590:800]=True
fore_mask=(masks['fist']|(skin&fore_zone))&~masks['sword']
fore_mask=ndimage.binary_closing(fore_mask,iterations=2)
grip=(712.0,648.0)
print('grip',grip)
# elbow pivot inside sleeve: left-up from grip along forearm
pivot=(grip[0]-78,grip[1]-52)
print('pivot',pivot)
# long forearm capsule proximal: extend from fore_mask edge toward pivot and beyond into sleeve
fore_rgba=np.dstack([np.array(base),(fore_mask*255).astype(np.uint8)])
fd=Image.fromarray(fore_rgba,'RGBA'); dr=ImageDraw.Draw(fd)
skin_col=tuple(np.median(ba[fore_mask],axis=0).astype(int))
print('skin',skin_col)
start=(grip[0]-38,grip[1]-26); end=(pivot[0]-38,pivot[1]-26)
for wdt,col in [(34,tuple(int(c*0.82) for c in skin_col)),(26,skin_col),(14,tuple(min(255,int(c*1.04)) for c in skin_col))]:
    dr.line([start,end],fill=col+(255,),width=wdt); dr.ellipse([end[0]-wdt/2,end[1]-wdt/2,end[0]+wdt/2,end[1]+wdt/2],fill=col+(255,))
fore_long=fd
# split proximal (along axis <25 from pivot projection) vs distal
yy,xx=np.mgrid[0:BH,0:BW]
axis=np.array(grip)-np.array(pivot); axis=axis/np.linalg.norm(axis)
along=(xx-pivot[0])*axis[0]+(yy-pivot[1])*axis[1]
fa=np.array(fore_long)
prox=fa.copy(); prox[along>25,3]=0
dist=fa.copy(); dist[along<=25,3]=0
fore_prox=Image.fromarray(prox,'RGBA'); fore_dist=Image.fromarray(dist,'RGBA')
sword=layers['sword']

# ---- v17 mocap legs: long legs hidden under skirt ----
walk=json.load(open(f'{ROOT}/walk_loop_angles.json'))
# remove legs/shoes from under, fill upper zone with inner-skirt colour (patch behind legs)
legmask=(masks['legs']|masks['shoes'])
legmask_d=ndimage.binary_dilation(legmask,iterations=3)
ua=np.array(under)
inner_col=np.median(ba[masks['inner']],axis=0).astype(int) if masks['inner'].sum() else np.array([170,200,225])
yy0,xx0=np.mgrid[0:BH,0:BW]
fill_zone=legmask_d&(yy0>1000)&(yy0<1235)&sil  # v18: legs class also hits face skin; never fill above skirt
ua[fill_zone,:3]=inner_col; ua[fill_zone,3]=255
ua[legmask_d&(yy0>=1235),3]=0
under=Image.fromarray(ua,'RGBA')
# skirt front layer (covers thighs)
skirt_mask=(masks['skirt']|masks['inner'])&sil
skirt_front=rgba_from(np.array(base),skirt_mask)
# shin+shoe pieces split L/R, extended up with skin capsule (long shin hidden under skirt)
skin_leg=tuple(np.median(ba[masks['legs']],axis=0).astype(int)) if masks['legs'].sum() else (240,205,190)
print('skin_leg',skin_leg,'inner',inner_col)
HIP={'l':(378.0,905.0),'r':(448.0,910.0)}
KNEE={'l':(372.0,1175.0),'r':(442.0,1180.0)}
ANK={'l':(362.0,1348.0),'r':(447.0,1352.0)}
L1={k:math.hypot(KNEE[k][0]-HIP[k][0],KNEE[k][1]-HIP[k][1]) for k in 'lr'}
L2={k:math.hypot(ANK[k][0]-KNEE[k][0],ANK[k][1]-KNEE[k][1]) for k in 'lr'}
shin_piece={}
for side,x0,x1 in [('l',280,412),('r',412,540)]:
    m=legmask.copy(); m[:,:x0]=False; m[:,x1:]=False; m[:1120,:]=False
    if side=='l': m[1280:,392:]=False
    else: m[1280:,:392]=False
    m=ndimage.binary_closing(m,iterations=2)
    # v19: shoe is separate foot piece rotating at ankle; shin ends at ankle skin
    m=m&~ndimage.binary_dilation(masks['shoes'],iterations=2); m[1342:,:]=False
    rgba=np.dstack([np.array(base),(m*255).astype(np.uint8)])
    im=Image.fromarray(rgba,'RGBA'); dr=ImageDraw.Draw(im)
    kx,ky=KNEE[side]
    for wdt,col in [(40,tuple(int(c*0.85) for c in skin_leg)),(30,skin_leg),(16,tuple(min(255,int(c*1.05)) for c in skin_leg))]:
        dr.line([(kx,ky+30),(kx,ky-190)],fill=col+(255,),width=wdt)
    # soft ankle join capsule down to ankle pivot
    ax0,ay0=ANK[side]
    for wdt,col in [(26,tuple(int(c*0.9) for c in skin_leg)),(18,skin_leg)]:
        dr.line([(kx,ay0-70),(ax0,ay0+6)],fill=col+(255,),width=wdt)
        dr.ellipse([ax0-wdt/2,ay0+6-wdt/2,ax0+wdt/2,ay0+6+wdt/2],fill=col+(255,))
        dr.ellipse([kx-wdt/2,ky-190-wdt/2,kx+wdt/2,ky-190+wdt/2],fill=col+(255,))
    if side=='l':  # far leg darker
        a=np.array(im).astype(float); a[:,:,:3]*=0.88; im=Image.fromarray(a.astype(np.uint8),'RGBA')
    shin_piece[side]=im
ANG_SCALE=float(os.environ.get('ANG_SCALE',0.55)); PROJ_X=0.70; PROJ_Y=0.10
# ---- v19 natural feet: drawn whole-frame variant, cut foot patch by coordinates ----
FEET=f'{ROOT}/v19_assets/media-generation-gi-nguy-n-to-n-b-nh-n-v-t-tran-0-640827b2-730f-4817-ac65-941c69d5c6ee.webp'
fa=np.array(Image.open(FEET).convert('RGB'))
fsil=~((fa[:,:,0].astype(int)>150)&(fa[:,:,1].astype(int)<110)&(fa[:,:,2].astype(int)>110))
fsil=ndimage.binary_erosion(fsil,iterations=1)
foot_piece={}
for side,x0,x1 in [('l',240,398),('r',398,520)]:
    m=fsil.copy(); m[:,:x0]=False; m[:,x1:]=False; m[:1312,:]=False
    lab,n=ndimage.label(m)
    if n: m=lab==(1+np.argmax(ndimage.sum(m,lab,range(1,n+1))))
    im=rgba_from(fa,m)
    if side=='l':
        a=np.array(im).astype(float); a[:,:,:3]*=0.92; im=Image.fromarray(a.astype(np.uint8),'RGBA')
    foot_piece[side]=im
    ys,xs=np.where(m); print('foot',side,len(xs),(xs.min(),ys.min(),xs.max(),ys.max()))
# true foot pitch from mocap.zip ual.json foot->ball vector (Walk_Loop)
import zipfile
_z=zipfile.ZipFile(os.path.expanduser('~/workspace/user/files/mocap.zip'))
_ual=json.loads(_z.read('mocap/ual.json'))['ual1']['actions']['Walk_Loop']
FOOT_PITCH={}
for side in 'lr':
    f=_ual['j'][f'foot_{side}']; b=_ual['j'][f'ball_{side}']; arr=[]
    for i in range(_ual['n']):
        dy=b[i*3+1]-f[i*3+1]; dz=b[i*3+2]-f[i*3+2]
        arr.append(math.degrees(math.atan2(dz,abs(dy))))
    FOOT_PITCH[side]=arr
    print('foot_pitch true',side,round(min(arr),1),round(max(arr),1))
# ground-flat reference pitch=-31 (ball flat on ground); toe-up positive, scaled like legs
def foot_deg(side,pitch): return max(-32.0,min(18.0,(pitch+31.0)*ANG_SCALE))
# v18 depth separation: far leg (l) back+up, near leg (r) front+down (base px)

OFF={'l':(float(os.environ.get('OFF_LX',-24)),float(os.environ.get('OFF_LY',-34))),'r':(float(os.environ.get('OFF_RX',20)),float(os.environ.get('OFF_RY',22)))}
OFF0={'l':(0.0,0.0),'r':(0.0,0.0)}
def mocap_pose(phase,off=None):
    if off is None: off=OFF
    # phase in mocap frames, interpolate Walk_Loop 33f
    n=33; p=phase%n; i=int(p); t=p-i; i2=(i+1)%n
    def ip(arr): return arr[i]*(1-t)+arr[i2]*t
    out={}
    for side in 'lr':
        th=math.radians(ip(walk[side]['thigh'])*ANG_SCALE)
        sh=math.radians(ip(walk[side]['shin'])*ANG_SCALE)
        hip=(HIP[side][0]+off[side][0],HIP[side][1]+off[side][1])
        # sagittal FK then project: forward -> left+slightly down (3/4 view)
        kx=hip[0]-PROJ_X*L1[side]*math.sin(th); ky=hip[1]+L1[side]*math.cos(th)+PROJ_Y*L1[side]*math.sin(th)
        ax=kx-PROJ_X*L2[side]*math.sin(sh); ay=ky+L2[side]*math.cos(sh)+PROJ_Y*L2[side]*math.sin(sh)
        shin_img_ang=math.degrees(math.atan2(-(ax-kx),ay-ky))  # from down, + = ankle left
        out[side]={'hip':hip,'knee':(kx,ky),'ankle':(ax,ay),'shin_deg':shin_img_ang,
                   'ankle_z':ip(walk[side]['ankle_z']),'thigh_deg':math.degrees(th),
                   'foot_deg':foot_deg(side,ip(FOOT_PITCH[side])),'foot_pitch_raw':ip(FOOT_PITCH[side])}
    out['pelvis_z']=ip(walk['pelvis_z']); out['pelvis_x']=ip(walk['pelvis_x'])
    return out
# measure stance foot velocity (output px/frame) to match bg scroll
PHASE_RATE=0.92  # mocap frames per output frame while walking
vels=[]
for pf in range(0,330):
    a=mocap_pose(pf/10*PHASE_RATE); b=mocap_pose((pf/10+1)*PHASE_RATE)
    for side in 'lr':
        if a[side]['ankle_z']<140:
            vels.append((b[side]['ankle'][0]-a[side]['ankle'][0])*660/BW)
BG_SPEED=float(np.mean(vels)) if vels else 4.0
print('stance ankle vx mean px/frame',round(BG_SPEED,2),'samples',len(vels))

# face patch box from face mask
fb=(298,92,458,278)
print('face box',fb)
def face_patch(path,box=None):
    im=Image.open(path).convert('RGBA').crop(box or fb)
    arr=np.array(im).astype(int)
    nonsil=~((arr[:,:,0]>150)&(arr[:,:,1]<110)&(arr[:,:,2]>110))
    m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
    d.ellipse([4,2,im.size[0]-4,im.size[1]-2],fill=255)
    m=Image.fromarray((np.array(m)*(nonsil)).astype(np.uint8))
    im.putalpha(m.filter(ImageFilter.GaussianBlur(5))); return im
smile=face_patch(SMILE)
BB=(298,125,458,210); blink=face_patch(BLINK,BB)
MB=(330,190,420,255); mouth_closed=face_patch(BASE,MB)
# scale to output char height: base 832x1472 -> width 660
S=660/BW; CH=int(BH*660/BW)
def sc(im): return im.resize((660,CH),Image.LANCZOS)
under,patch,sleeve,fore_prox,fore_dist,sword,skirt_front=[sc(x) for x in (under,patch,sleeve,fore_prox,fore_dist,sword,skirt_front)]
shin_piece={k:sc(v) for k,v in shin_piece.items()}
foot_piece={k:sc(v) for k,v in foot_piece.items()}
# v20: Steven's own polygon cut, points unchanged; only magenta bg pixels inside polygon removed via silhouette
_cfg=json.load(open(f'{ROOT}/steven_leg_cut_config.json'))
steven_piece={}
for side,key in [('l','chanTrai'),('r','chanPhai')]:
    pts=[(p['x']*BW,p['y']*BH) for p in _cfg[key]['points']]
    _m=Image.new('L',(BW,BH),0); ImageDraw.Draw(_m).polygon(pts,fill=255)
    _a=np.array(_m)>0
    _rgba=np.dstack([np.array(base),((_a&sil)*255).astype(np.uint8)])
    _im=Image.fromarray(_rgba,'RGBA')
    if side=='l':
        _arr=np.array(_im).astype(float); _arr[:,:,:3]*=0.94; _im=Image.fromarray(_arr.astype(np.uint8),'RGBA')
    steven_piece[side]=sc(_im)
    print('steven piece',side,'poly px',int(_a.sum()),'char px',int((_a&sil).sum()))
# v19 measure shoe-to-shoe with natural foot pieces rotating at ankle (absolute foot_deg)
def shoe_mask(side,P):
    rest=(ANK[side][0]*S,ANK[side][1]*S)
    piece=foot_piece[side].rotate(-P['foot_deg'],resample=Image.BICUBIC,center=rest)
    canvas=Image.new('RGBA',(660,CH),(0,0,0,0))
    canvas.alpha_composite(piece,(int(P['ankle'][0]*S-rest[0]),int(P['ankle'][1]*S-rest[1])))
    return np.array(canvas)[820:,:,3]>128
def min_shoe_dist(off):
    dists=[]; overlaps=[]
    for i in range(72):
        mp=mocap_pose(i*PHASE_RATE,off)
        a=shoe_mask('l',mp['l']); b=shoe_mask('r',mp['r'])
        ov=int((a&b).sum()); overlaps.append(ov)
        if ov: dists.append(0.0)
        else:
            dt=ndimage.distance_transform_edt(~b)
            dists.append(float(dt[a].min()) if a.sum() else 999.0)
    return {'min_px':round(min(dists),1),'mean_px':round(float(np.mean(dists)),1),
            'frames_touching':int(sum(1 for d in dists if d<2)),'overlap_max_px':max(overlaps)}
shoe_v17=shoe_v18={}  # FAST: skip QC measure in production compose
if os.environ.get('MEASURE_ONLY'): raise SystemExit
smile=smile.resize((int(smile.size[0]*S),int(smile.size[1]*S)),Image.LANCZOS)
blink=blink.resize((int(blink.size[0]*S),int(blink.size[1]*S)),Image.LANCZOS)
mouth_closed=mouth_closed.resize((int(mouth_closed.size[0]*S),int(mouth_closed.size[1]*S)),Image.LANCZOS)
PIV=(pivot[0]*S,pivot[1]*S); GRIP=(grip[0]*S,grip[1]*S); FB=(fb[0]*S,fb[1]*660/BW); BBP=(BB[0]*S,BB[1]*S); MBP=(MB[0]*S,MB[1]*S)
import glob
bgf=sorted(glob.glob(f'{ROOT}/assets_loop/*.webp'))[-1]
BG=Image.open(bgf).convert('RGBA').resize((900,1600),Image.LANCZOS)
leaves=[(random.uniform(0,W),random.uniform(-H,H),random.uniform(11,19),random.uniform(0,6.28)) for _ in range(18)]
def rot(im,center,deg):
    return im.rotate(deg,resample=Image.BICUBIC,center=center)  # PIL + = CCW, tip swings left
# timeline keys: frame, arm_deg(CCW+ tip left), sword_extra_deg, bob_amp, face
K=[(0,0,0,'talk'),(27,6,0,'talk'),(54,0,0,'talk'),
   (63,24,10,'smile'),(70,-72,-18,'smile'),(80,-58,-10,'smile'),
   (88,38,14,'smile'),(96,-84,-20,'smile'),(108,-10,0,'smile'),
   (126,5,0,'talk'),(144,0,0,'talk'),
   (152,55,16,'smile'),(160,-95,-22,'smile'),(168,30,8,'smile'),(175,0,0,'smile'),(180,0,0,'smile')]
def pose(f):
    for i in range(len(K)-1):
        f0,a0,s0,fc=K[i]; f1,a1,s1,_=K[i+1]
        if f0<=f<f1:
            t=(f-f0)/(f1-f0)
            # snap segments fast ease-out, walk smooth
            e=1-(1-t)**3 if abs(a1-a0)>25 else t*t*(3-2*t)
            return a0+(a1-a0)*e, s0+(s1-s0)*e, fc
    return 0,0,'smile'
os.makedirs(f'{ROOT}/v20_frames',exist_ok=True)
mag_counts=[]; phase=0.0; scroll_acc=0.0; slip=[]; ankle_track=[]
_rs_cache={}; _bg_cache={}
_ff=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',os.path.expanduser('~/workspace/proactivity/fast_compose_proof/v20_fast.mp4')],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for f in range(N):
    ang,sang,face=pose(f)
    walking = f<54 or 108<=f<144
    if walking: phase+=PHASE_RATE
    mp=mocap_pose(phase)
    ph=phase/33*2*math.pi
    bob=(mp['pelvis_z']-866)/51*7 if walking else math.sin(f/14)*2
    sway=mp['pelvis_x']*0.06 if walking else 0
    scale=1+ (0.05*f/54 if f<54 else 0.05 if f<144 else 0.05+0.02*(f-144)/36)
    # bg parallax scroll
    if walking: scroll_acc+=abs(BG_SPEED)
    scroll=int(scroll_acc)%160
    _bk=scroll//2
    if _bk not in _bg_cache: _bg_cache[_bk]=BG.crop((90-_bk,120,810-_bk,1400)).resize((W,H),Image.LANCZOS)
    frame=_bg_cache[_bk].copy()
    d=ImageDraw.Draw(frame,'RGBA')
    d.ellipse([W/2-190,H-118,W/2+190,H-58],fill=(30,50,40,90))
    # character canvas
    cw,ch=int(660*scale),int(CH*scale)
    def rs(im):
        k=(id(im),cw,ch)
        if k not in _rs_cache: _rs_cache[k]=im.resize((cw,ch),Image.LANCZOS)
        return _rs_cache[k]
    piv=(PIV[0]*scale,PIV[1]*scale); grp=(GRIP[0]*scale,GRIP[1]*scale)
    char=Image.new('RGBA',(cw,ch),(0,0,0,0))
    # proximal arm behind hair/clothes: draw first, then under+patch cover it
    char.alpha_composite(rot(rs(fore_prox),piv,ang))
    def draw_leg(side):
        P=mp[side]; kscale=scale
        knee=(P['knee'][0]*S*kscale,P['knee'][1]*S*kscale)
        rest_knee=(KNEE[side][0]*S*kscale,KNEE[side][1]*S*kscale)
        piece=rs(steven_piece[side])
        # Steven piece (skirt strip+shin+shoe) rotates around knee by mocap shin angle;
        # foot pitch mocap added as extra rotation component
        rot_deg=-P['shin_deg']-(P['foot_deg']*0.35 if walking else 0)
        piece=piece.rotate(rot_deg,resample=Image.BICUBIC,center=rest_knee)
        td=Image.new('RGBA',(cw,ch),(0,0,0,0)); tdr=ImageDraw.Draw(td)
        hip=(P['hip'][0]*S*kscale,P['hip'][1]*S*kscale)
        tdr.line([hip,knee],fill=skin_leg+(255,),width=int(34*S*kscale))
        char.alpha_composite(td)
        char.alpha_composite(piece,(int(knee[0]-rest_knee[0]),int(knee[1]-rest_knee[1])))
        ank=(P['ankle'][0]*S*kscale,P['ankle'][1]*S*kscale)
        return ank
    ank_l=draw_leg('l')
    char.alpha_composite(rs(under)); char.alpha_composite(rs(patch))
    ank_r=draw_leg('r')
    hem_dx=0
    char.alpha_composite(rs(skirt_front),(hem_dx,0))
    if walking:
        for side,ank in [('l',ank_l),('r',ank_r)]:
            if mp[side]['ankle_z']<140:
                ankle_track.append((f,side,ank[0]))
    
    # face patch
    # v18 stable face: smile patch always on; talk toggles mouth patch only; blink = eye strip only
    fpr=smile.resize((int(smile.size[0]*scale),int(smile.size[1]*scale)),Image.LANCZOS)
    char.alpha_composite(fpr,(int(FB[0]*scale),int(FB[1]*scale)))
    if face=='talk' and (f//5)%2==1:
        mpr=mouth_closed.resize((int(mouth_closed.size[0]*scale),int(mouth_closed.size[1]*scale)),Image.LANCZOS)
        char.alpha_composite(mpr,(int(MBP[0]*scale),int(MBP[1]*scale)))
    if f in (30,31,32,120,121,122,176,177):
        bpr=blink.resize((int(blink.size[0]*scale),int(blink.size[1]*scale)),Image.LANCZOS)
        char.alpha_composite(bpr,(int(BBP[0]*scale),int(BBP[1]*scale)))
    # distal arm + fist front, sleeve panel over proximal seam, sword in fist
    # sword rotates with arm around pivot, plus extra dev around grip (rotated grip pos)
    th=math.radians(ang)
    gx=piv[0]+(grp[0]-piv[0])*math.cos(th)+(grp[1]-piv[1])*math.sin(th)
    gy=piv[1]-(grp[0]-piv[0])*math.sin(th)+(grp[1]-piv[1])*math.cos(th)
    if abs(ang)>45:  # smear ghosts
        for g,al in [(0.55,70),(0.8,45)]:
            gh=rot(rs(sword),piv,ang*g); gh.putalpha(gh.split()[3].point(lambda a:int(a*al/255)))
            char.alpha_composite(gh)
    char.alpha_composite(rot(rs(sword),piv,ang))
    if sang:  # extra dev: overlay rotated sword copy? instead rotate whole sword layer around grip before arm rot handled approx by second composite masked
        pass
    char.alpha_composite(rs(sleeve))
    char.alpha_composite(rot(rs(fore_dist),piv,ang))
    # lean whole char
    lean=math.sin(ph)*1.6 if walking else max(-3,min(3,ang*0.03))
    char=char.rotate(lean,resample=Image.BICUBIC,center=(cw/2,ch-30))
    x=int(W/2-cw/2+sway); y=int(H-ch-38-bob)
    # leaves behind character (no green dots on face/body)
    d=ImageDraw.Draw(frame,'RGBA')
    for lx,ly,ls,lp in leaves:
        yy2=(ly+f*3.2)%(H+40)-20; xx2=lx+math.sin(f/11+lp)*16
        a=lp+f/23; pts=[(xx2+math.cos(a+t)*ls*(1 if t==0 else 0.45),yy2+math.sin(a+t)*ls*0.32) for t in (0,1.57,3.14,4.71)]
        d.polygon(pts,fill=(92,142,92,115))
    frame.alpha_composite(char,(x,y))
    _ff.stdin.write(frame.convert('RGB').tobytes())  # FAST: pipe raw, no PNG, no per-frame magenta scan
slips=[]
for (f1,s1,x1),(f2,s2,x2) in zip(ankle_track,ankle_track[1:]):
    if s1==s2 and f2==f1+1: slips.append(abs((x2-x1)-BG_SPEED))
print('foot slip stance mean px/frame',round(float(np.mean(slips)),2) if slips else None,'max',round(float(np.max(slips)),2) if slips else None,'n',len(slips))
print('magenta scan skipped in fast mode')
_ff.stdin.close(); _ff.wait()
print('FAST compose total',round(time.time()-t0,1),'s for',N,'frames')
