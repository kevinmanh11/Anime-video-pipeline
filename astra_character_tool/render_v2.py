import sys, io
sys.path.insert(0,'/home/hatch/workspace/astra_character_tool')
import numpy as np
from PIL import Image, ImageDraw
from render_preview import load, acc, world_mats

def collect2(path):
    g,buf=load(path); W=world_mats(g); parts=[]; skins=[]
    for sk in g.get('skins',[]):
        ibm=acc(g,buf,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        skins.append([W[j]@ibm[k] for k,j in enumerate(sk['joints'])])
    tex=None
    if g.get('images'):
        bv=g['bufferViews'][g['images'][0]['bufferView']]
        raw=buf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        tex=np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA')).astype(np.float64)/255
    for ni,n in enumerate(g['nodes']):
        if 'mesh' not in n: continue
        for p in g['meshes'][n['mesh']]['primitives']:
            pos=acc(g,buf,p['attributes']['POSITION']).astype(np.float64)
            idx=acc(g,buf,p['indices']).reshape(-1,3).astype(np.int64)
            col=None
            if 'COLOR_0' in p['attributes']:
                col=acc(g,buf,p['attributes']['COLOR_0']).astype(np.float64)[:,:3]
            uv=acc(g,buf,p['attributes']['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in p['attributes'] else None
            if 'skin' in n and 'JOINTS_0' in p['attributes']:
                J=acc(g,buf,p['attributes']['JOINTS_0']).astype(int)
                Wt=acc(g,buf,p['attributes']['WEIGHTS_0']).astype(np.float64)
                mats=np.array(skins[n['skin']]); ph=np.concatenate([pos,np.ones((len(pos),1))],1)
                out=np.zeros_like(pos)
                for k in range(4):
                    out+=Wt[:,k:k+1]*np.einsum('nij,nj->ni',mats[J[:,k]],ph)[:,:3]
                pos=out
            else:
                ph=np.concatenate([pos,np.ones((len(pos),1))],1); pos=(W[ni]@ph.T).T[:,:3]
            mat=g['materials'][p['material']] if 'material' in p else {}
            base=mat.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3]
            parts.append(dict(node=ni,name=n.get('name'),pos=pos,idx=idx,col=col,uv=uv,base=np.array(base),
                              emis=np.array(mat.get('emissiveFactor',[0,0,0])),tex=tex if (uv is not None and n.get('name')=='face-decal') else None))
    return parts

def render(path,out,flip=False,crop=None,Wpx=900,Hpx=1200):
    parts=collect2(path)
    allpos=np.concatenate([p['pos'] for p in parts])
    if crop: lo,hi=np.array(crop[0]),np.array(crop[1])
    else:
        lo=np.percentile(allpos,0.05,axis=0); hi=np.percentile(allpos,99.95,axis=0)
    cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
    scale=min((Wpx*0.92)/(hi[0]-lo[0]),(Hpx*0.94)/(hi[1]-lo[1]))
    light=np.array([-0.45,0.75,-0.85 if flip else 0.85]); light/=np.linalg.norm(light)
    tris=[]
    for p in parts:
        pos,idx=p['pos'],p['idx']
        a,b,c=pos[idx[:,0]],pos[idx[:,1]],pos[idx[:,2]]
        nrm=np.cross(b-a,c-a); ln=np.linalg.norm(nrm,axis=1); ln[ln==0]=1; nrm/=ln[:,None]
        fm=(nrm[:,2]>0) if flip else (nrm[:,2]<0); nrm[fm]*=-1
        shade=0.80+0.42*np.clip(nrm@light,0,1)
        if p['tex'] is not None:
            uv=p['uv'][idx].mean(1); H,Wd=p['tex'].shape[:2]
            px=np.clip((uv[:,0]*(Wd-1)).astype(int),0,Wd-1); py=np.clip(((1-uv[:,1])*(H-1)).astype(int),0,H-1)
            rgba=p['tex'][py,px]; keep=rgba[:,3]>0.25
            idx=idx[keep]; shade=shade[keep]; base=rgba[keep,:3]
        elif p['col'] is not None:
            base=p['col'][idx].mean(1)*p['base']
        else:
            base=np.tile(p['base'],(len(idx),1))
        rgb=np.clip(base*shade[:,None]+p['emis']*0.55,0,1)
        sx=(-(pos[:,0]-cx) if flip else (pos[:,0]-cx))*scale+Wpx/2; sy=Hpx/2-(pos[:,1]-cy)*scale
        pts=np.stack([sx,sy],1); depth=pos[idx].mean(1)[:,2]
        for i in range(len(idx)): tris.append((depth[i],pts[idx[i]],rgb[i]))
    tris.sort(key=lambda t:-t[0] if flip else t[0])
    img=Image.new('RGB',(Wpx,Hpx),(238,240,244)); dr=ImageDraw.Draw(img)
    if not crop: dr.ellipse([Wpx*0.22,Hpx*0.945,Wpx*0.78,Hpx*0.985],fill=(205,210,218))
    for _,pts,rgb in tris:
        dr.polygon([tuple(pts[0]),tuple(pts[1]),tuple(pts[2])],fill=tuple((rgb*255).astype(int)))
    img.save(out); print(out,len(tris))

if __name__=='__main__':
    render('/home/hatch/workspace/your_files/vespers_knight_v2.glb','/home/hatch/workspace/your_files/vespers_knight_v2_preview.png',flip=True)
    render('/home/hatch/workspace/your_files/eclipse_kaguya_v2.glb','/home/hatch/workspace/your_files/eclipse_kaguya_v2_preview.png')
    render('/home/hatch/workspace/your_files/eclipse_kaguya_v2.glb','/home/hatch/workspace/your_files/eclipse_kaguya_v2_face.png',
           crop=([-0.16,1.36,-1],[0.16,1.70,1]),Wpx=800,Hpx=850)
