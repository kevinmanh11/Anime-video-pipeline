from PIL import Image, ImageDraw, ImageFilter
import numpy as np
def fix(src,dx,dy):
 mask=Image.new('L',src.size,0); d=ImageDraw.Draw(mask)
 d.polygon([(1235,612),(1340,605),(1452,652),(1455,708),(1395,708),(1310,670),(1245,650)],fill=255)
 mask=mask.filter(ImageFilter.GaussianBlur(8))
 patch=Image.fromarray(np.roll(np.asarray(src),(dy,dx),axis=(0,1)))
 sb=np.asarray(src.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 pb=np.asarray(patch.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
 adj=np.clip(np.asarray(patch).astype(np.float32)+(sb-pb)*0.6,0,255).astype(np.uint8)
 return Image.composite(Image.fromarray(adj),src,mask)
offs=[(-315,120),(-450,65),(-250,110),(-380,20)]
sheet=Image.new('RGB',(1800,3120))
for r,f in enumerate(['frame_19_1.jpg','final_frame.jpg']):
 src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/'+f).convert('RGB')
 for c,o in enumerate(offs):
  sheet.paste(fix(src,*o).crop((850,300,1750,1080)).resize((450,390)),(c*450,r*1560))
  sheet.paste(fix(src,*o).crop((850,300,1750,1080)).resize((450,390)),(c*450,r*1560+390))
# simpler: redo grid 4 cols x2 rows big
sheet=Image.new('RGB',(3600,1560))
for r,f in enumerate(['frame_19_1.jpg','final_frame.jpg']):
 src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/'+f).convert('RGB')
 for c,o in enumerate(offs):
  sheet.paste(fix(src,*o).crop((850,300,1750,1080)),(c*900,r*780))
sheet.resize((2400,1040)).save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/arm_fix_variants6.jpg',quality=90)
print(offs)
