import json, struct, numpy as np
from PIL import Image, ImageDraw

DT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

def load(path):
    d=open(path,'rb').read(); ln=struct.unpack('<I',d[12:16])[0]
    g=json.loads(d[20:20+ln]); off=20+ln
    bln=struct.unpack('<I',d[off:off+4])[0]; buf=d[off+8:off+8+bln]
    return g,buf

def acc(g,buf,i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]
    dt=DT[a['componentType']]; n=NC[a['type']]
    start=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride')
    if stride and stride!=np.dtype(dt).itemsize*n:
        raw=np.frombuffer(buf,dtype=np.uint8,count=stride*a['count'],offset=start).reshape(a['count'],stride)
        arr=raw[:,:np.dtype(dt).itemsize*n].copy().view(dt).reshape(a['count'],n)
    else:
        arr=np.frombuffer(buf,dtype=dt,count=a['count']*n,offset=start).reshape(a['count'],n).copy()
    if a.get('normalized'):
        arr=arr.astype(np.float32)/np.iinfo(dt).max
    return arr

def quat_mat(q):
    x,y,z,w=q; return np.array([
      [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0],
      [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0],
      [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0],[0,0,0,1]],dtype=np.float64)

def node_mat(n):
    if 'matrix' in n: return np.array(n['matrix'],dtype=np.float64).reshape(4,4).T
    m=np.eye(4)
    if 'rotation' in n: m=quat_mat(n['rotation'])
    s=n.get('scale',[1,1,1]); m[:3,:3]*=np.array(s)
    m[:3,3]=n.get('translation',[0,0,0]); return m

def world_mats(g):
    W=[None]*len(g['nodes'])
    def rec(i,parent):
        W[i]=parent@node_mat(g['nodes'][i])
        for c in g['nodes'][i].get('children',[]): rec(c,W[i])
    for r in g['scenes'][g.get('scene',0)]['nodes']: rec(r,np.eye(4))
    return W

def collect(path):
    g,buf=load(path); W=world_mats(g); parts=[]
    skins=[]
    for sk in g.get('skins',[]):
        ibm=acc(g,buf,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        skins.append([W[j]@ibm[k] for k,j in enumerate(sk['joints'])])
    for ni,n in enumerate(g['nodes']):
        if 'mesh' not in n: continue
        for p in g['meshes'][n['mesh']]['primitives']:
            pos=acc(g,buf,p['attributes']['POSITION']).astype(np.float64)
            idx=acc(g,buf,p['indices']).reshape(-1,3).astype(np.int64) if 'indices' in p else np.arange(len(pos)).reshape(-1,3)
            col=None
            if 'COLOR_0' in p['attributes']:
                col=acc(g,buf,p['attributes']['COLOR_0']).astype(np.float64)[:,:3]
                if col.max()>1.5: col/=255.0
            if 'skin' in n and 'JOINTS_0' in p['attributes']:
                J=acc(g,buf,p['attributes']['JOINTS_0']).astype(int)
                Wt=acc(g,buf,p['attributes']['WEIGHTS_0']).astype(np.float64)
                mats=np.array(skins[n['skin']])  # J x4x4
                # skinned = sum w * M_j * pos
                ph=np.concatenate([pos,np.ones((len(pos),1))],axis=1)
                out=np.zeros_like(pos)
                for k in range(4):
                    Mk=mats[J[:,k]]  # N x4x4
                    out+=Wt[:,k:k+1]*np.einsum('nij,nj->ni',Mk,ph)[:,:3]
                pos=out
            else:
                ph=np.concatenate([pos,np.ones((len(pos),1))],axis=1)
                pos=(W[ni]@ph.T).T[:,:3]
            mat=g.get('materials',[{}])[p['material']] if 'material' in p else {}
            base=mat.get('pbrMetallicRoughness',{}).get('baseColorFactor')
            parts.append(dict(node=ni,name=n.get('name'),mesh=n['mesh'],pos=pos,idx=idx,col=col,base=base))
    return parts

ECLIPSE_COLORS={
 # node: (rgb, label) - temporary preview colors except sword blade purple from GLB material
 8:(0.98,0.80,0.68),   # head/face skin
 9:(0.23,0.16,0.30),   # hair
 11:(0.85,0.65,0.25),12:(0.85,0.65,0.25),13:(0.85,0.65,0.25),
 14:(0.35,0.20,0.55),15:(0.35,0.20,0.55),16:(0.35,0.20,0.55),
 23:(0.98,0.80,0.68),28:(0.98,0.80,0.68),  # hands
 52:(0.98,0.80,0.68),  # frame-body skin
 53:(0.30,0.22,0.62),  # outfit indigo-violet
}
SWORD=(0.78,0.80,0.86)

def render(path,out,kind,Wpx=900,Hpx=1200,flip=False):
    parts=collect(path)
    allpos=np.concatenate([p['pos'] for p in parts])
    lo=np.percentile(allpos,0.05,axis=0); hi=np.percentile(allpos,99.95,axis=0)
    cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
    scale=min((Wpx*0.92)/(hi[0]-lo[0]),(Hpx*0.94)/(hi[1]-lo[1]))
    tris=[]  # (depth, pts2d, rgb)
    light=np.array([-0.45,0.75,-0.85 if flip else 0.85]); light/=np.linalg.norm(light)
    for p in parts:
        pos=p['pos']; idx=p['idx']
        a,b,c=pos[idx[:,0]],pos[idx[:,1]],pos[idx[:,2]]
        nrm=np.cross(b-a,c-a); ln=np.linalg.norm(nrm,axis=1); ln[ln==0]=1; nrm/=ln[:,None]
        fmask=(nrm[:,2]>0) if flip else (nrm[:,2]<0); nrm[fmask]*=-1
        shade=0.78+0.45*np.clip(nrm@light,0,1)
        if kind=='vespers' and p['col'] is not None:
            base=p['col'][idx].mean(axis=1)
            base=1-(1-np.clip(base,0,1))**0.32  # lift dark armor, keep hue
            base=np.clip(0.34+0.72*base,0,1)  # strong lift: vertex colors are near-black
        elif kind=='eclipse':
            if p['base'] is not None:
                base=np.tile(np.array(p['base'][:3]),(len(idx),1))
            elif p['node'] in ECLIPSE_COLORS:
                base=np.tile(np.array(ECLIPSE_COLORS[p['node']]),(len(idx),1))
            else:
                base=np.tile(np.array(SWORD),(len(idx),1))  # sword parts
        else:
            base=np.tile(np.array([0.7,0.7,0.75]),(len(idx),1))
        rgb=np.clip(base*shade[:,None],0,1)
        if kind=='eclipse':
            el=np.max([np.linalg.norm(a-b,axis=1),np.linalg.norm(b-c,axis=1),np.linalg.norm(c-a,axis=1)],axis=0)
            keep=el<(0.06 if p['node']==52 else 0.22); idx=idx[keep]; rgb=rgb[keep]
        sx=(-(pos[:,0]-cx) if flip else (pos[:,0]-cx))*scale+Wpx/2; sy=Hpx/2-(pos[:,1]-cy)*scale
        pts=np.stack([sx,sy],axis=1)
        depth=pos[idx].mean(axis=1)[:,2]
        for i in range(len(idx)):
            tris.append((depth[i],pts[idx[i]],rgb[i]))
    tris.sort(key=lambda t:-t[0] if flip else t[0])
    img=Image.new('RGB',(Wpx,Hpx),(238,240,244))
    dr=ImageDraw.Draw(img)
    # soft ground shadow ellipse
    dr.ellipse([Wpx*0.22,Hpx*0.945,Wpx*0.78,Hpx*0.985],fill=(205,210,218))
    for _,pts,rgb in tris:
        dr.polygon([tuple(pts[0]),tuple(pts[1]),tuple(pts[2])],fill=tuple((rgb*255).astype(int)))
    img.save(out)
    print(out,'parts',len(parts),'tris',len(tris),'bbox lo',lo.round(2),'hi',hi.round(2))

if __name__=='__main__':
    render('/home/hatch/workspace/your_files/vespers_knight.glb','/home/hatch/workspace/your_files/vespers_knight_preview.png','vespers',flip=True)
    render('/home/hatch/workspace/your_files/eclipse_kaguya.glb','/home/hatch/workspace/your_files/eclipse_kaguya_preview.png','eclipse')
