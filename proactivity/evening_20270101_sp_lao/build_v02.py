from PIL import Image, ImageDraw, ImageFont
import numpy as np, os, json, time, zipfile
from scipy import ndimage
t0=time.time()
base=os.path.expanduser("~/workspace/sp_chem_20270101")
frames=[]
for s in range(1,5):
    im=Image.open(f"{base}/sp-lao-to{s}.webp").convert("RGB")
    assert im.size==(3200,1408), (s,im.size)
    W,H=im.size
    for r in range(2):
        for c in range(3):
            frames.append(im.crop((round(c*W/3),r*H//2,round((c+1)*W/3),(r+1)*H//2)))
def keyed(im):
    a=np.asarray(im).astype(np.int16)
    d=np.sqrt(((a-np.array([0,178,65]))**2).sum(axis=2))
    alpha=np.clip((d-40)/60*255,0,255).astype(np.uint8)
    out=np.asarray(im).copy()
    g=out[:,:,1].astype(np.int16); cap=np.maximum(out[:,:,0],out[:,:,2]).astype(np.int16)+30
    out[:,:,1]=np.where(g>cap,cap,g).astype(np.uint8)
    lab,n=ndimage.label(alpha>128)
    removed=[]
    if n>1:
        sizes=ndimage.sum(alpha>128,lab,range(1,n+1))
        keep=np.argmax(sizes)+1
        removed=sorted([int(x) for i,x in enumerate(sizes,1) if i!=keep],reverse=True)
        alpha=np.where(lab==keep,alpha,0).astype(np.uint8)
    return Image.fromarray(np.dstack([out,alpha]),"RGBA"),removed
kf=[]; removed_all=[]
for f in frames:
    k,rem=keyed(f); kf.append(k); removed_all.append(rem)
masks=[np.asarray(k)[:,:,3]>128 for k in kf]
def stats(m):
    ys,xs=np.where(m)
    return dict(area=int(m.sum()),cx=float(xs.mean()),cy=float(ys.mean()),x0=int(xs.min()),x1=int(xs.max()),y0=int(ys.min()),y1=int(ys.max()),h=int(ys.max()-ys.min()+1),w=int(xs.max()-xs.min()+1))
st=[stats(m) for m in masks]
rows=[]
for i in range(23):
    a,b=masks[i],masks[i+1]; h=min(a.shape[0],b.shape[0]); w=min(a.shape[1],b.shape[1]); a,b=a[:h,:w],b[:h,:w]
    rows.append((i+1,i+2,float((a&b).sum()/(a|b).sum()),float(st[i+1]['cx']-st[i]['cx']),float(st[i+1]['cy']-st[i]['cy'])))
for r in rows: print(f"{r[0]:2d}->{r[1]:2d} IoU {r[2]:.3f} dx {r[3]:+6.1f} dy {r[4]:+6.1f}")
print("heights",[s['h'] for s in st]); print("widths",[s['w'] for s in st])
print("cx",[round(s['cx']) for s in st]); print("top y0",[s['y0'] for s in st]); print("feet y1",[s['y1'] for s in st])
print("areas",[s['area']//1000 for s in st]); print("removed fragments px per frame",removed_all)
ious=[r[2] for r in rows]; print(f"IoU min {min(ious):.3f} median {sorted(ious)[len(ious)//2]:.3f} mean {sum(ious)/len(ious):.3f}")
json.dump({"rows":rows,"stats":st,"removed":removed_all},open(os.path.expanduser("~/workspace/proactivity/evening_20270101_sp_lao/metrics_v02.json"),"w"),indent=1)
def compose(k,idx=None):
    canvas=Image.new("RGB",(1280,720),(242,242,242)); d=ImageDraw.Draw(canvas)
    d.line([(0,712),(1280,712)],fill=(180,180,180),width=2)
    canvas.paste(k,(106,8),k)
    if idx is not None:
        d.rectangle([16,16,116,76],fill=(20,20,20))
        font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
        d.text((30,24),f"{idx:02d}",fill=(255,255,255),font=font)
    return canvas
normal=[compose(k) for k in kf]
normal[0].save(f"{base}/clips/v02_sp-lao_24frame_1280x720_18fps.gif",save_all=True,append_images=normal[1:],duration=56,loop=0)
slow=[]
for i,k in enumerate(kf,1): slow += [compose(k,i)]*12
slow[0].save(f"{base}/clips/v02_sp-lao_slowmo-danhso_1280x720_60fps.gif",save_all=True,append_images=slow[1:],duration=17,loop=0)
cs=Image.new("RGB",(6*320,4*180),(242,242,242))
for i,im in enumerate(normal): cs.paste(im.resize((320,180)),((i%6)*320,(i//6)*180))
cs.save(f"{base}/clips/v02_contact.jpg",quality=90)
with zipfile.ZipFile(f"{base}/sp-lao-chem.zip","w",zipfile.ZIP_DEFLATED) as z:
    for s in range(1,5): z.write(f"{base}/sp-lao-to{s}.webp",f"sp-lao-to{s}.webp")
with zipfile.ZipFile(f"{base}/sp-lao-chem.zip") as z: print("zip test",z.testzip(),z.namelist())
for f in ["v02_sp-lao_24frame_1280x720_18fps.gif","v02_sp-lao_slowmo-danhso_1280x720_60fps.gif","v02_contact.jpg"]:
    print(f,os.path.getsize(f"{base}/clips/{f}"))
print("zip bytes",os.path.getsize(f"{base}/sp-lao-chem.zip"))
print(f"build_seconds {time.time()-t0:.1f}")
