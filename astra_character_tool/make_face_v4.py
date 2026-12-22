"""Redraw Kaguya face decal texture at 2048, softer anime style.
Same layout as v3 (eye centres x .225/.775, y .44 from top; mouth y .775)
so it drops into the existing decal mesh UVs."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 2048
img = Image.new('RGBA', (S, S), (0, 0, 0, 0))

def layer():
    return Image.new('RGBA', (S, S), (0, 0, 0, 0))

def soft_ellipse(cx, cy, rx, ry, color, blur):
    l = layer(); d = ImageDraw.Draw(l)
    d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=color)
    return l.filter(ImageFilter.GaussianBlur(blur))

# --- blush: soft pink gradients, no hard oval edge ---
for sgn in (-1, 1):
    cx = S*0.5 + sgn*S*0.315; cy = S*0.615
    img.alpha_composite(soft_ellipse(cx, cy, S*0.105, S*0.038, (255, 145, 160, 150), 55))
    img.alpha_composite(soft_ellipse(cx, cy, S*0.06, S*0.022, (255, 125, 150, 130), 35))

def draw_eye(cx, cy, flip):
    """Almond anime eye: white, gradient violet iris, pupil, highlights, lashes."""
    ew, eh = S*0.105, S*0.082          # half width / half height of eye white
    eye = layer(); d = ImageDraw.Draw(eye)
    # eye white (almond via two arcs approximated by ellipse clipped top)
    d.ellipse([cx-ew, cy-eh, cx+ew, cy+eh], fill=(252, 250, 255, 255))
    # soft shadow at top of white
    sh = layer(); sd = ImageDraw.Draw(sh)
    sd.ellipse([cx-ew, cy-eh*1.25, cx+ew, cy-eh*0.1], fill=(190, 175, 220, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    # iris with vertical gradient, built as numpy disc
    ir = S*0.062
    yy, xx = np.mgrid[0:S, 0:S]
    # only compute in bbox to save RAM
    x0, x1 = int(cx-ir-4), int(cx+ir+4); y0, y1 = int(cy-ir*1.18-4), int(cy+ir*1.18+4)
    sub_y, sub_x = np.mgrid[y0:y1, x0:x1]
    dist = ((sub_x-cx)/ir)**2 + ((sub_y-cy)/(ir*1.18))**2
    t = np.clip((sub_y-(cy-ir*1.18))/(2*ir*1.18), 0, 1)   # 0 top -> 1 bottom
    top = np.array([46, 22, 110.]); mid = np.array([124, 58, 237.]); bot = np.array([216, 164, 255.])
    col = np.where((t < .55)[..., None],
                   top + (mid-top)*(t/.55)[..., None],
                   mid + (bot-mid)*((t-.55)/.45)[..., None])
    # pink lower glow like game palette
    glow = np.clip(1-np.abs(t-.82)/.25, 0, 1)**2
    col = col*(1-glow[..., None]*.45) + np.array([255, 170, 210.])*glow[..., None]*.45
    alpha = np.clip((1-dist)*14, 0, 1)*255
    iris = np.dstack([col, alpha]).astype(np.uint8)
    eye.alpha_composite(Image.fromarray(iris, 'RGBA'), (x0, y0))
    d = ImageDraw.Draw(eye)
    # dark rim around iris
    d.ellipse([cx-ir, cy-ir*1.18, cx+ir, cy+ir*1.18], outline=(38, 18, 80, 200), width=7)
    # pupil
    pr = ir*0.42
    d.ellipse([cx-pr, cy-pr*1.25, cx+pr, cy+pr*1.25], fill=(16, 8, 38, 255))
    # highlights: big soft top-left, small cyan bottom-right, tiny sparkle
    eye.alpha_composite(soft_ellipse(cx-ir*0.34, cy-ir*0.52, ir*0.30, ir*0.30, (255, 255, 255, 245), 6))
    eye.alpha_composite(soft_ellipse(cx+ir*0.42, cy+ir*0.55, ir*0.17, ir*0.17, (170, 235, 255, 230), 5))
    eye.alpha_composite(soft_ellipse(cx+ir*0.18, cy-ir*0.78, ir*0.10, ir*0.10, (255, 255, 255, 200), 4))
    # clip eye contents to almond shape
    mask = layer(); md = ImageDraw.Draw(mask)
    md.ellipse([cx-ew, cy-eh, cx+ew, cy+eh], fill=(255, 255, 255, 255))
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    eye.putalpha(Image.fromarray(np.minimum(np.asarray(eye)[:, :, 3], np.asarray(mask)[:, :, 3])))
    img.alpha_composite(sh)
    img.alpha_composite(eye)
    d = ImageDraw.Draw(img)
    # upper lash line: thick arc tapering to outer wing
    pts = []
    for a in np.linspace(np.pi*1.02, np.pi*1.98, 60):
        pts.append((cx+np.cos(a)*ew*1.0, cy+np.sin(a)*eh*1.02))
    d.line(pts, fill=(30, 16, 52, 255), width=int(S*0.011), joint='curve')
    # outer wing flick
    ox = cx + flip*ew*0.98; oy = cy - eh*0.18
    d.line([ox, oy, ox+flip*S*0.028, oy-S*0.020], fill=(30, 16, 52, 255), width=int(S*0.008))
    # lower lash hint
    pts = [(cx+np.cos(a)*ew*0.92, cy+np.sin(a)*eh*0.98) for a in np.linspace(np.pi*0.18, np.pi*0.82, 40)]
    d.line(pts, fill=(120, 80, 130, 150), width=int(S*0.004), joint='curve')
    # double-eyelid crease
    pts = [(cx+np.cos(a)*ew*0.94, cy-eh*0.28+np.sin(a)*eh*0.72) for a in np.linspace(np.pi*1.15, np.pi*1.85, 40)]
    d.line(pts, fill=(170, 130, 150, 120), width=int(S*0.0035), joint='curve')

draw_eye(S*0.228, S*0.442, -1)
draw_eye(S*0.772, S*0.442, +1)

d = ImageDraw.Draw(img)
# brows: soft arcs
for sgn in (-1, 1):
    cx = S*0.5 + sgn*S*0.272; cy = S*0.318
    pts = [(cx+np.cos(a)*S*0.088, cy+np.sin(a)*S*0.030) for a in np.linspace(np.pi*1.08, np.pi*1.92, 50)]
    brow = layer(); ImageDraw.Draw(brow).line(pts, fill=(74, 52, 96, 215), width=int(S*0.0075), joint='curve')
    img.alpha_composite(brow.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(img)
# nose: tiny soft shadow tick
img.alpha_composite(soft_ellipse(S*0.508, S*0.665, S*0.006, S*0.016, (214, 150, 140, 120), 6))
# mouth: small smile, pink lips
mx, my = S*0.5, S*0.752
img.alpha_composite(soft_ellipse(mx, my+S*0.005, S*0.034, S*0.017, (240, 128, 148, 250), 5))
d = ImageDraw.Draw(img)
pts = [(mx+np.cos(a)*S*0.035, my-S*0.010+np.sin(a)*S*0.019) for a in np.linspace(np.pi*0.12, np.pi*0.88, 40)]
d.line(pts, fill=(168, 72, 92, 255), width=int(S*0.0058), joint='curve')
img.alpha_composite(soft_ellipse(mx, my+S*0.008, S*0.010, S*0.004, (255, 190, 200, 160), 4))

img.save('/tmp/face_v4.png')
print('saved', img.size)
