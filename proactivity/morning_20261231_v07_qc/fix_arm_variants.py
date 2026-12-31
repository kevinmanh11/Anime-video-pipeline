from PIL import Image, ImageDraw, ImageFilter
import numpy as np
src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame.jpg').convert('RGB')
def fix(box):
 mask=Image.new('L',src.size,0); d=ImageDraw.Draw(mask)
 d.polygon([(1235,612),(1340,605),(1452,652),(1455,708),(1395,708),(1310,670),(1245,650)],fill=255)
 mask=mask.filter(ImageFilter.GaussianBlur(10))
 reg=src.crop(box).resize((280,110)); patch=Image.new('RGB',src.size)
 for yy in range(0,src.size[1],110):
  for xx in range(0,src.size[0],280): patch.paste(reg,(xx,yy))
 sb=np.asarray(src.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 pb=np.asarray(patch.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 adj=np.clip(np.asarray(patch).astype(np.float32)+(sb-pb)*0.7,0,255).astype(np.uint8)
 return Image.composite(Image.fromarray(adj),src,mask)
boxes=[(1550,540,1850,680),(650,470,950,610),(1450,500,1750,640),(700,520,1000,660)]
sheet=Image.new('RGB',(1800,1560))
for i,b in enumerate(boxes):
 im=fix(b).crop((850,300,1750,1080)); sheet.paste(im,((i%2)*900,(i//2)*780))
sheet.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/arm_fix_variants.jpg',quality=90)
print(boxes)
