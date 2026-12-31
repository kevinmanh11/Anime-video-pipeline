import subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
t0=time.time(); W,H=1920,1080; START=1140
inp='/home/hatch/workspace/ve65_20261230/clips/v07_fix_chieu_cao_nhan_vat_1920x1080_60fps.mp4'
out='/home/hatch/workspace/ve65_20261230/clips/v08_xoa_tay_thua_cuoi_1920x1080_60fps.mp4'
box=(1080,520,1560,800)
mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
d.polygon([(1235,612),(1340,605),(1452,652),(1455,708),(1395,708),(1310,670),(1245,650)],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(8)).crop(box)
ma=np.asarray(mask).astype(np.float32)/255.0
dec=subprocess.Popen(['ffmpeg','-v','error','-i',inp,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-movflags','+faststart',out],stdin=subprocess.PIPE)
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    frame=np.frombuffer(buf,dtype=np.uint8).reshape(H,W,3).copy()
    if n>=START:
        patch=np.roll(frame,(65,-450),axis=(0,1))
        fc=Image.fromarray(frame[box[1]:box[3],box[0]:box[2]])
        pc=Image.fromarray(patch[box[1]:box[3],box[0]:box[2]])
        sb=np.asarray(fc.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
        pb=np.asarray(pc.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
        adj=np.clip(np.asarray(pc).astype(np.float32)+(sb-pb)*0.6,0,255)
        crop=(np.asarray(fc)*(1-ma[...,None])+adj*ma[...,None]).astype(np.uint8)
        frame[box[1]:box[3],box[0]:box[2]]=crop
        reg=frame[590:675,1150:1300].astype(int)
        gm=(reg[...,1]>reg[...,0]+15)&(reg[...,1]>reg[...,2]+15)
        reg[...,1]=np.where(gm,(reg[...,0]+reg[...,2])//2,reg[...,1])
        frame[590:675,1150:1300]=reg.astype(np.uint8)
    enc.stdin.write(frame.tobytes()); n+=1
enc.stdin.close(); enc.wait(); dec.wait()
print('frames',n,'seconds',round(time.time()-t0,1))
