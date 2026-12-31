import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame.jpg').convert('RGB')
# diffusion inpaint on crop
box=(1100,540,1520,780)
crop=np.asarray(src.crop(box)).astype(np.float32)
mask=Image.new('L',(box[2]-box[0],box[3]-box[1]),0); d=ImageDraw.Draw(mask)
poly=[(1170,595),(1340,600),(1450,655),(1455,710),(1380,705),(1260,660),(1170,650)]
d.polygon([(x-box[0],y-box[1]) for x,y in poly],fill=255)
m=np.asarray(mask)>0
# init masked with mean of border
crop[m]=crop[~m].mean(axis=0)
for it in range(3000):
    avg=(np.roll(crop,1,0)+np.roll(crop,-1,0)+np.roll(crop,1,1)+np.roll(crop,-1,1))/4
    crop[m]=avg[m]
out=src.copy(); out.paste(Image.fromarray(np.clip(crop,0,255).astype(np.uint8)),box)
out.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame_fixed_test.jpg',quality=95)
a=src.crop((850,300,1750,1080)); b=out.crop((850,300,1750,1080))
sheet=Image.new('RGB',(1800,780)); sheet.paste(a,(0,0)); sheet.paste(b,(900,0))
sheet.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/arm_fix_compare.jpg',quality=92)
print('ok')
