import json, struct, io, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

class GLB:
    def __init__(self,path):
        d=open(path,'rb').read(); ln=struct.unpack('<I',d[12:16])[0]
        self.g=json.loads(d[20:20+ln]); off=20+ln
        bln=struct.unpack('<I',d[off:off+4])[0]
        self.buf=bytearray(d[off+8:off+8+bln])
    def acc(self,i):
        a=self.g['accessors'][i]; bv=self.g['bufferViews'][a['bufferView']]
        dt=DT[a['componentType']]; n=NC[a['type']]
        start=bv.get('byteOffset',0)+a.get('byteOffset',0)
        arr=np.frombuffer(bytes(self.buf),dtype=dt,count=a['count']*n,offset=start).reshape(a['count'],n).copy()
        if a.get('normalized'): arr=arr.astype(np.float32)/np.iinfo(dt).max
        return arr
    def add_data(self,data,target=None):
        while len(self.buf)%4: self.buf.append(0)
        off=len(self.buf); self.buf+=data
        bv={'buffer':0,'byteOffset':off,'byteLength':len(data)}
        if target: bv['target']=target
        self.g['bufferViews'].append(bv); return len(self.g['bufferViews'])-1
    def add_acc(self,arr,typ,comp=5126,norm=False):
        arr=np.ascontiguousarray(arr)
        bv=self.add_data(arr.tobytes(),34962 if typ!='SCALAR' else 34963)
        a={'bufferView':bv,'componentType':comp,'count':len(arr),'type':typ}
        if norm: a['normalized']=True
        if typ in ('VEC3','VEC2'):
            a['min']=arr.min(0).astype(float).tolist(); a['max']=arr.max(0).astype(float).tolist()
        self.g['accessors'].append(a); return len(self.g['accessors'])-1
    def save(self,path):
        self.g['buffers'][0]['byteLength']=len(self.buf)
        js=json.dumps(self.g,separators=(',',':')).encode()
        js+=b' '*((4-len(js)%4)%4)
        bb=bytes(self.buf); bb+=b'\0'*((4-len(bb)%4)%4)
        total=12+8+len(js)+8+len(bb)
        with open(path,'wb') as f:
            f.write(struct.pack('<III',0x46546C67,2,total))
            f.write(struct.pack('<II',len(js),0x4E4F534A)); f.write(js)
            f.write(struct.pack('<II',len(bb),0x004E4942)); f.write(bb)
        print(path,total)

def hexc(h): return np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
def sst(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[:,None] if np.ndim(t) else t
    return np.array(a)*(1-t)+np.array(b)*t

# ---------- Kaguya ----------
def kaguya():
    m=GLB('/home/hatch/workspace/your_files/eclipse_kaguya.glb'); g=m.g
    SKIN=np.array([0.99,0.83,0.72]); SUIT=np.array([0.20,0.17,0.38]); VIO=np.array([0.62,0.42,0.98])
    WHITE=np.array([0.965,0.955,0.985]); GOLD=np.array([0.93,0.76,0.46]); DARK=np.array([0.10,0.085,0.20])
    # frame-body vertex colors: simplified bake of frame_suit.js st==2 (Yoi-Fuji) + PAL_KAGUYA
    p=g['meshes'][22]['primitives'][0]; pos=m.acc(p['attributes']['POSITION']).astype(np.float64)
    x,y,z=pos[:,0],pos[:,1],pos[:,2]; ax=np.abs(x)
    q=np.stack([ax-0.141,y-1.408,z+0.012],1)  # SHOULDER_HALF approx 0.185
    armT=q@np.array([0.70711,-0.70711,0]); perp=q-np.outer(armT,[0.70711,-0.70711,0]); armR=np.linalg.norm(perp,axis=1)
    isArm=(armT>0.02)&(armR<0.065); isLeg=(~isArm)&(y<0.862+np.maximum(0,ax-0.02)*0.2); isTorso=~isArm&~isLeg
    col=np.tile(SUIT,(len(pos),1))
    # torso: violet satin lapel band, side panels darker, belt, white flank inserts, gold piping, blossoms
    front=sst(-0.02,0.02,z)
    yoke=1.392-0.046*np.exp(-(ax/0.032)**2)-0.012*sst(0.09,0.13,ax)
    lapel=isTorso&(y>1.248)&(y<yoke)
    col[lapel]=mix(SUIT,VIO,0.35)
    dart=ax-(0.038+0.046*sst(1.11,1.31,y))
    side=isTorso&(dart>0)&(y>1.064)&(y<yoke-0.018)
    col[side]=mix(col[side],VIO,0.12)*0.72
    belt=isTorso&(np.abs(y-1.056-0.027*np.sign(x)*0.3)<0.014)
    col[belt]=mix(np.array([0.095,0.075,0.155]),VIO,0.45)
    t=(y-1.13)/0.115; w=0.102+0.083*sst(1.11,0.92,y)+0.037*sst(1.14,1.31,y)
    sec=isTorso&(np.abs(t)<1)&(ax>w*(0.64+0.36*t*t))
    col[sec]=mix(col[sec],WHITE,0.62)
    skinT=isTorso&(y>=yoke)
    col[skinT]=SKIN
    pipe=isTorso&(((np.abs(y-yoke+0.002)<0.0025))|(np.abs(dart+0.009)<0.0018)&(y>1.064)&(y<yoke)|(np.abs(np.abs(y-1.056)-0.014)<0.002))
    col[pipe]=GOLD
    for cx,cy,s in [(0.05,1.343,1.0),(0.03,1.329,0.59),(0.063,1.323,0.59)]:
        d=np.hypot(x-cx,y-cy); bl=isTorso&(front>0.5)&(d<0.016*s)
        col[bl]=mix(VIO,WHITE,0.55)
    seal=isTorso&(front>0.5)&(np.abs(ax+np.abs(y-1.307)*0.444-0.0148)<0.0012)
    col[seal]=GOLD
    # arms
    col[isArm&(armT<0.066)]=SKIN
    col[isArm&(armT>=0.066)&(armT<0.114)]=WHITE
    col[isArm&(armT>=0.335)&(armT<0.455)]=mix(WHITE,VIO,0.18)
    col[isArm&(((armT>0.064)&(armT<0.072))|((armT>0.109)&(armT<0.117))|((armT>0.463)&(armT<0.471)))]=GOLD
    glow=isArm&(armT>0.128)&(armT<0.325)&(np.abs(np.arctan2(perp[:,2],perp[:,0]*0.70711+perp[:,1]*0.70711))<0.05)
    col[glow]=VIO*1.25
    # legs: suit, gold ankle band + heel, violet sole
    col[isLeg&(y>0.128)&(y<0.136)]=GOLD
    col[isLeg&(y<0.092)&(z<-0.03)]=GOLD
    col[isLeg&(y<0.016)]=VIO
    col[isLeg&(y>0.55)&(y<0.99)]=mix(col[isLeg&(y>0.55)&(y<0.99)],VIO,0.15)
    # gentle vertical shading variation so cloth is not flat
    col*= (0.94+0.10*sst(0.0,1.5,y))[:,None]
    p['attributes']['COLOR_0']=m.add_acc(np.clip(col,0,1).astype(np.float32),'VEC3')
    # clean stretched triangles in frame-body
    idx=m.acc(p['indices']).reshape(-1,3).astype(np.int64)
    a,b,c=pos[idx[:,0]],pos[idx[:,1]],pos[idx[:,2]]
    el=np.max([np.linalg.norm(a-b,axis=1),np.linalg.norm(b-c,axis=1),np.linalg.norm(c-a,axis=1)],axis=0)
    keep=el<0.06
    print('frame-body tris',len(idx),'removed',int((~keep).sum()))
    p['indices']=m.add_acc(idx[keep].reshape(-1).astype(np.uint32),'SCALAR',5125)
    # yoi outfit mesh colors: indigo->violet gradient, pale hem trim, gold collar accents
    p2=g['meshes'][23]['primitives'][0]; pos2=m.acc(p2['attributes']['POSITION']).astype(np.float64)
    tt=sst(1.45,0.70,pos2[:,1]); col2=mix(np.array([0.24,0.20,0.52]),np.array([0.42,0.28,0.78]),tt)
    col2[pos2[:,1]<0.76]=mix(col2[pos2[:,1]<0.76],WHITE,0.35)
    col2[pos2[:,1]>1.40]=GOLD
    p2['attributes']['COLOR_0']=m.add_acc(np.clip(col2,0,1).astype(np.float32),'VEC3')
    idx2=m.acc(p2['indices']).reshape(-1,3).astype(np.int64)
    a,b,c=pos2[idx2[:,0]],pos2[idx2[:,1]],pos2[idx2[:,2]]
    el=np.max([np.linalg.norm(a-b,axis=1),np.linalg.norm(b-c,axis=1),np.linalg.norm(c-a,axis=1)],axis=0)
    keep2=el<0.22; print('yoi tris',len(idx2),'removed',int((~keep2).sum()))
    p2['indices']=m.add_acc(idx2[keep2].reshape(-1).astype(np.uint32),'SCALAR',5125)
    # hair gradient vertex colors
    ph=g['meshes'][1]['primitives'][0]; posh=m.acc(ph['attributes']['POSITION']).astype(np.float64)
    th=sst(1.72,1.50,posh[:,1]); colh=mix(hexc('#342c55'),hexc('#8652c9'),th**1.4)
    hi=np.clip(np.sin(posh[:,0]*160)*0.5+0.5,0,1)*sst(0.02,0.10,posh[:,2])*0.35
    colh=mix(colh,np.array([0.74,0.68,1.0]),hi)
    ph['attributes']['COLOR_0']=m.add_acc(np.clip(colh,0,1).astype(np.float32),'VEC3')
    # materials per mesh
    def mat(i,color,metal=0.0,rough=0.7,emis=None,name=None):
        mm=g['materials'][i]; mm['name']=name or mm.get('name','material')
        mm['pbrMetallicRoughness']={'baseColorFactor':[float(color[0]),float(color[1]),float(color[2]),1.0],'metallicFactor':metal,'roughnessFactor':rough}
        if emis is not None: mm['emissiveFactor']=[float(v) for v in emis]
    mat(0,SKIN,rough=0.55,name='skin'); mat(1,[1,1,1],rough=0.45,name='hair-vertex')
    for i in (2,3): mat(i,GOLD,metal=0.85,rough=0.3,name='gold-accessory')
    for i in (4,5,6): mat(i,VIO,metal=0.3,rough=0.35,emis=VIO*0.25,name='violet-gem')
    for i in (7,8): mat(i,SKIN,rough=0.55,name='hands-skin')
    for i in range(9,20): mat(i,[0.32,0.30,0.42],metal=0.8,rough=0.35,name='sword-metal')
    for i in (20,21): mat(i,[0.627,0.376,1.0],rough=0.25,emis=[0.28,0.13,0.55],name='blade-violet')
    mat(22,[1,1,1],rough=0.5,name='suit-vertex'); mat(23,[1,1,1],rough=0.55,name='outfit-vertex')
    # ---- face decal ----
    head=m.acc(g['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(np.float64)
    xs=np.linspace(-0.068,0.068,61); ys=np.linspace(1.515,1.685,71)
    verts=[]; uvs=[]
    for yy in ys:
        for xx in xs:
            d=np.hypot(head[:,0]-xx,(head[:,1]-yy)*1.4)
            near=d<0.018
            zz=head[near,2].max() if near.any() else 0.06
            verts.append([xx,yy,zz+0.0016]); uvs.append([(xx+0.068)/0.136,(yy-1.515)/0.17])
    verts=np.array(verts); uvs=np.array(uvs); tris=[]
    for r in range(len(ys)-1):
        for cix in range(len(xs)-1):
            i0=r*len(xs)+cix; tris += [[i0,i0+1,i0+len(xs)],[i0+1,i0+len(xs)+1,i0+len(xs)]]
    tris=np.array(tris)
    tex=face_texture()
    bv=m.add_data(tex)
    g.setdefault('images',[]).append({'bufferView':bv,'mimeType':'image/png','name':'face-decal'})
    g.setdefault('samplers',[]).append({'magFilter':9729,'minFilter':9729,'wrapS':33071,'wrapT':33071})
    g.setdefault('textures',[]).append({'source':len(g['images'])-1,'sampler':len(g['samplers'])-1})
    g['materials'].append({'name':'face-decal','pbrMetallicRoughness':{'baseColorTexture':{'index':len(g['textures'])-1},'metallicFactor':0,'roughnessFactor':0.6},
                            'alphaMode':'BLEND','doubleSided':True})
    prim={'attributes':{'POSITION':m.add_acc(verts.astype(np.float32),'VEC3'),'TEXCOORD_0':m.add_acc(uvs.astype(np.float32),'VEC2')},
          'indices':m.add_acc(tris.reshape(-1).astype(np.uint32),'SCALAR',5125),'material':len(g['materials'])-1}
    g['meshes'].append({'name':'face-decal','primitives':[prim]})
    g['nodes'].append({'name':'face-decal','mesh':len(g['meshes'])-1})
    g['nodes'][8].setdefault('children',[]).append(len(g['nodes'])-1)
    m.save('/home/hatch/workspace/your_files/eclipse_kaguya_v2.glb')

def face_texture():
    S=1024; img=Image.new('RGBA',(S,S),(0,0,0,0)); dr=ImageDraw.Draw(img)
    # patch x[-0.068,0.068] y[1.515,1.685]; texture v=0 bottom -> PIL y flipped
    def PX(x,y): return ((x+0.068)/0.136*S,(1-(y-1.515)/0.17)*S)
    def ell(cx,cy,rx,ry,**kw):
        x0,y0=PX(cx-rx,cy+ry); x1,y1=PX(cx+rx,cy-ry); dr.ellipse([x0,y0,x1,y1],**kw)
    for s in (-1,1):
        cx=s*0.0365; cy=1.6105
        ell(s*0.052,1.580,0.013,0.0055,fill=(255,112,132,42))          # blush
        ell(cx,cy,0.0165,0.0145,fill=(244,241,255,255))               # sclera
        # iris gradient bands (sumire palette from face_tex.js)
        for i,(col,rr) in enumerate([('#190a45',1.0),('#4a22c4',0.92),('#8a4dff',0.78),('#c98cff',0.55),('#ffc4ee',0.34)]):
            ell(cx,cy-0.001*i,0.0128*rr,0.0139*rr,fill=tuple(int(col[j:j+2],16) for j in (1,3,5))+(255,))
        ell(cx,cy,0.0042,0.0062,fill=(14,6,36,255))                   # pupil
        ell(cx-0.004,cy+0.006,0.0032,0.0042,fill=(255,255,255,245))   # highlight
        ell(cx+0.005,cy-0.007,0.0018,0.0024,fill=(190,240,255,220))
        # upper lash: thick arc + wing
        pts=[]
        for t in np.linspace(0,1,40):
            ang=math.pi*(1-t); pts.append(PX(cx+math.cos(ang)*0.0175,cy+0.004+math.sin(ang)*0.0135))
        dr.line(pts,fill=(33,21,41,255),width=17)
        wx,wy=PX(cx+s*0.0175,cy+0.004); wx2,wy2=PX(cx+s*0.024,cy+0.010)
        dr.line([wx,wy,wx2,wy2],fill=(33,21,41,255),width=11)
        pts=[PX(cx+math.cos(math.pi*(1-t))*0.0155,cy-0.002-math.sin(math.pi*t)*0.0115) for t in np.linspace(0.15,0.85,30)]
        dr.line(pts,fill=(76,38,62,200),width=5)                      # lower lash
        # brow
        pts=[PX(cx+math.cos(math.pi*(1-t))*0.018,1.643+math.sin(math.pi*t)*0.006) for t in np.linspace(0.05,0.95,30)]
        dr.line(pts,fill=(58,44,84,235),width=8)
    # nose + mouth
    x0,y0=PX(0.0015,1.580); x1,y1=PX(-0.0015,1.570); dr.line([x0,y0,x1,y1],fill=(206,120,122,190),width=4)
    ell(0,1.552,0.0062,0.0026,fill=(240,108,132,150))
    pts=[PX(-0.008+0.016*t,1.5535-math.sin(math.pi*t)*0.0018) for t in np.linspace(0,1,24)]
    dr.line(pts,fill=(134,51,72,255),width=6)
    img=img.filter(ImageFilter.GaussianBlur(1.1))
    b=io.BytesIO(); img.save(b,'PNG'); return b.getvalue()

# ---------- Vespers ----------
def vespers():
    m=GLB('/home/hatch/workspace/your_files/vespers_knight.glb'); g=m.g
    for mesh in g['meshes']:
        for p in mesh['primitives']:
            if 'COLOR_0' not in p['attributes']: continue
            col=m.acc(p['attributes']['COLOR_0']).astype(np.float64)[:,:3]
            if col.max()>1.5: col/=255.0
            lifted=1-(1-np.clip(col,0,1))**0.38
            out=0.20+0.80*lifted
            red=(col[:,0]>col[:,1]*1.25)&(col[:,0]>col[:,2]*1.25)
            out[red,0]=np.clip(out[red,0]*1.18,0,1); out[red,1]*=0.82; out[red,2]*=0.82
            p['attributes']['COLOR_0']=m.add_acc(np.clip(out,0,1).astype(np.float32),'VEC3')
    mm=g['materials'][0]; mm['name']='armor-vertex-lifted'
    mm['pbrMetallicRoughness']={'baseColorFactor':[1,1,1,1],'metallicFactor':0.55,'roughnessFactor':0.42}
    m.save('/home/hatch/workspace/your_files/vespers_knight_v2.glb')

if __name__=='__main__':
    kaguya(); vespers()
