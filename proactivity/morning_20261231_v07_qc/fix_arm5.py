from PIL import Image, ImageDraw, ImageFilter
import numpy as np
src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame.jpg').convert('RGB')
def fix(dx,dy):
 mask=Image.new('L',src.size,0); d=ImageDraw.Draw(mask)
 d.polygon([(1235,612),(1340,605),(1452,652),(1455,708),(1395,708),(1310,670),(1245,650)],fill=255)
 mask=mask.filter(ImageFilter.GaussianBlur(8))
 patch=Image.fromarray(np.roll(np.asarray(src),(dy,dx),axis=(0,1)))
 sb=np.asarray(src.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 pb=np.asarray(patch.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 adj=np.clip(np.asarray(patch).astype(np.float32)+(sb-pb)*0.6,0,255).astype(np.uint8)
 return Image.composite(Image.fromarray(adj),src,mask)
offs=[(-315,65),(-600,80),(320,40),(-450,120)]
sheet=Image.new('RGB',(1800,1560))
for i,o in enumerate(offs):
 sheet.paste(fix(*o).crop((850,300,1750,1080)),((i%2)*900,(i//2)*780))
sheet.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/arm_fix_variants5.jpg',quality=90)
print(offs)
