from PIL import Image, ImageDraw, ImageFilter
src=Image.open('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame.jpg').convert('RGB')
mask=Image.new('L',src.size,0); d=ImageDraw.Draw(mask)
d.polygon([(1180,600),(1335,605),(1452,652),(1455,708),(1395,708),(1320,675),(1240,655),(1175,640)],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(3))
# clone patch shifted from blossom area left-center, mirrored for variety
patch=src.transform(src.size,Image.AFFINE,(1,0,560,0,1,30),resample=Image.BICUBIC)
out=Image.composite(patch,src,mask)
out.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/final_frame_fixed_test2.jpg',quality=95)
a=src.crop((850,300,1750,1080)); b=out.crop((850,300,1750,1080))
sheet=Image.new('RGB',(1800,780)); sheet.paste(a,(0,0)); sheet.paste(b,(900,0))
sheet.save('/home/hatch/workspace/proactivity/morning_20261231_v07_qc/arm_fix_compare2.jpg',quality=92)
print('ok')
