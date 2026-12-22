#!/usr/bin/env python3
import io, json, zipfile, pathlib, gc
from PIL import Image, ImageDraw, ImageFont
ROOT=pathlib.Path.home()/'workspace/motion_bank'
OUT=ROOT/'asset_2d_tier1/previews'; OUT.mkdir(parents=True,exist_ok=True)
try: FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
except: FONT=ImageFont.load_default()
def sheet(items,cols,path,cellw=300,cellh=400):
    rows=(len(items)+cols-1)//cols
    img=Image.new('RGB',(cols*cellw,rows*cellh),(245,245,248)); d=ImageDraw.Draw(img)
    for i,(label,im) in enumerate(items):
        x,y=(i%cols)*cellw,(i//cols)*cellh
        im=im.convert('RGBA'); im.thumbnail((cellw-16,cellh-48))
        bg=Image.new('RGBA',(cellw-16,cellh-48),(255,255,255,255))
        bg.alpha_composite(im,((bg.width-im.width)//2,(bg.height-im.height)//2))
        img.paste(bg.convert('RGB'),(x+8,y+8)); d.rectangle([x+8,y+8,x+cellw-8,y+cellh-40],outline=(200,200,210))
        d.text((x+12,y+cellh-34),label[:34],fill=(30,30,40),font=FONT)
        del im,bg
    img.save(path,quality=88); print(path,img.size,len(items)); del img; gc.collect()

# Arcalune: body normal + eye/mouth normal overlay
items=[]
for zp in sorted((ROOT/'asset_2d_tier1/arcalune').glob('*.zip')):
    name=zp.name.split('-01-')[0]
    z=zipfile.ZipFile(zp); names=z.namelist()
    body=[n for n in names if '/体/ふつう.png' in n]
    if not body: body=[n for n in names if '/体/' in n and n.endswith('.png')]
    im=Image.open(io.BytesIO(z.read(body[0]))).convert('RGBA')
    for pat in ['/目/開き.png','/口/ふつう.png']:
        m=[n for n in names if pat in n]
        if m:
            layer=Image.open(io.BytesIO(z.read(m[0]))).convert('RGBA')
            if layer.size==im.size: im.alpha_composite(layer)
            del layer
    items.append((name,im)); z.close()
sheet(items,4,OUT/'arcalune_21_contact.jpg')
for _,im in items: im.close()
del items; gc.collect()

# Broadside full-neutral
items=[]; z=zipfile.ZipFile(ROOT/'asset_2d_tier1/broadside/free-visual-novel-sprites-sprites.zip')
for n in sorted(x for x in z.namelist() if x.endswith('/full-neutral.png')):
    items.append((n.split('/')[1].replace('-Broadside',''),Image.open(io.BytesIO(z.read(n)))))
sheet(items,4,OUT/'broadside_16_contact.jpg')
for _,im in items: im.close()
del items; gc.collect()

# LivLiv cover/avatar
idx=json.loads((ROOT/'asset_2d_restricted/livliv-player/characters/index.json').read_text())
items=[]
for e in idx:
    p=ROOT/'asset_2d_restricted/livliv-player/characters'/e['id']/'cover.webp'
    if not p.exists(): p=p.with_name('avatar.webp')
    items.append((f"{e['name']} ({e['id']})",Image.open(p)))
sheet(items,4,OUT/'livliv_23_contact.jpg',cellh=360)
for _,im in items: im.close()
del items; gc.collect()

# Inkinesis previews
items=[]
for p in sorted((ROOT/'asset_2d_restricted/inkinesis/example-avatars/previews').glob('*.webp')):
    items.append((p.stem,Image.open(p)))
sheet(items,5,OUT/'inkinesis_30_contact.jpg',cellw=280,cellh=360)
for _,im in items: im.close()
print('done')
