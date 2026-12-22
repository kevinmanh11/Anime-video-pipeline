#!/usr/bin/env python3
"""Anime 2.5D rigging fight: characters cut from generated parts-sheet images,
animated purely by code (FK joint rig), fixed snowy-sky background image,
camera zoom/pan near-far. 720x1280, 60fps."""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
W, H, FPS, DUR = 720, 1280, 60, 12.0
BG_FILE = "media-generation-vertical-anime-background-art-0-e08a1e87-b42e-4b72-80d2-d3be52aa33ae.webp"
A_FILE = "media-generation-anime-2d-rigging-character-par-0-b526debb-d687-4bb9-bf44-9d413f8f7c82.webp"  # ice girl, faces right
B_FILE = "media-generation-anime-2d-rigging-character-par-0-2f196921-2c21-4731-88f0-f26fae5e66e6.webp"  # flame boy, faces left
A3_FILE = "media-generation-anime-2d-rigging-character-par-0-e49c8c48-4f04-4460-bc40-1297a0a22bde.webp"  # ice girl, 3/4 front
B3_FILE = "media-generation-anime-2d-rigging-character-par-0-e11f7517-a16e-4a81-9328-e7c9056e997a.webp"  # flame boy, 3/4 front
PART_NAMES = ["head","torso","upperarm","forearm","thigh","shin","scarf","weapon","coat"]

# ---------- asset extraction: chroma-key the 3x3 parts sheet ----------
def chroma_key(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[...,0], a[...,1], a[...,2]
    excess = g - np.maximum(r, b)              # how much greener than other channels
    alpha = np.clip(255 - (excess - 18) * 6, 0, 255).astype(np.uint8)
    a[...,1] = np.minimum(g, np.maximum(r, b) + 24)   # despill
    out = np.dstack([a.astype(np.uint8), alpha])
    return Image.fromarray(out, "RGBA")

def extract_parts(fname):
    sheet = chroma_key(Image.open(os.path.join(ASSETS, fname)))
    cw, ch = sheet.width // 3, sheet.height // 3
    parts = {}
    for i, name in enumerate(PART_NAMES):
        cell = sheet.crop(((i % 3) * cw, (i // 3) * ch, (i % 3 + 1) * cw, (i // 3 + 1) * ch))
        from scipy import ndimage
        arr = np.asarray(cell).copy()
        lab, n = ndimage.label(arr[..., 3] > 12)
        if n > 1:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
            main = int(np.argmax(sizes)) + 1
            keep = lab == main
            # keep small attached details (tassels, charms) near the main part
            ys, xs = np.where(keep)
            for j in range(1, n + 1):
                if j == main or sizes[j-1] < 0.012 * sizes[main-1]:
                    continue
                yy, xx = np.where(lab == j)
                if xs.min()-36 <= xx.mean() <= xs.max()+36 and ys.min()-36 <= yy.mean() <= ys.max()+36:
                    keep |= lab == j
            arr[~keep, 3] = 0
            cell = Image.fromarray(arr, "RGBA")
        bbox = cell.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
        parts[name] = cell.crop(bbox)
    return parts

def variant(img, flip=False, dark=1.0):
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if dark != 1.0:
        img = ImageEnhance.Brightness(img).enhance(dark)
    return img

class Character:
    # pivot fractions (x,y) inside each part image; target height in local units
    CONF = {
        "A": dict(f0=1, color=(120, 210, 255), aura=(90, 190, 255),
                  pivot=dict(head=(.64,.40), torso=(.47,.97), upperarm=(.50,.05), forearm=(.50,.04),
                             thigh=(.52,.07), shin=(.40,.04), scarf=(.93,.55), weapon=(.80,.19), coat=(.86,.06)),
                  size=dict(head=198, torso=192, upperarm=118, forearm=128, thigh=150, shin=160,
                            scarf=178, weapon=255, coat=165),
                  weapon_tip=(.04,.99), mirror_scarf=False, mirror_coat=False),
        "B": dict(f0=-1, color=(255, 90, 70), aura=(255, 70, 45),
                  pivot=dict(head=(.40,.96), torso=(.50,.97), upperarm=(.50,.05), forearm=(.50,.04),
                             thigh=(.50,.05), shin=(.58,.04), scarf=(.07,.55), weapon=(.84,.13), coat=(.14,.06)),
                  size=dict(head=134, torso=194, upperarm=124, forearm=134, thigh=154, shin=164,
                            scarf=172, weapon=172, coat=170),
                  weapon_tip=(.03,.97), mirror_scarf=True, mirror_coat=True),
    }
    def __init__(self, key, fname, conf_override=None):
        self.key = key
        import copy
        self.conf = copy.deepcopy(self.CONF[key])
        if conf_override:
            for k, v in conf_override.items():
                if isinstance(v, dict): self.conf[k].update(v)
                else: self.conf[k] = v
        raw = extract_parts(fname)
        for name in self.conf.get("mirror_parts", []):
            raw[name] = variant(raw[name], flip=True)
        if self.conf["mirror_scarf"]:
            raw["scarf"] = variant(raw["scarf"], flip=True)
        if self.conf["mirror_coat"]:
            raw["coat"] = variant(raw["coat"], flip=True)
        self.sets = {}
        for flipped in (False, True):
            s = {}
            for name, img in raw.items():
                s[name] = variant(img, flip=flipped)
                s[name + "_far"] = variant(img, flip=flipped, dark=self.conf.get("far_dark", 0.68))
            self.sets[flipped] = s
        # weapon blade direction in image, theta from straight-down, + toward facing
        px, py = self.conf["pivot"]["weapon"]; tx, ty = self.conf["weapon_tip"]
        self.weapon_img_theta = math.degrees(math.atan2(self.conf["f0"] * (tx - px), (ty - py)))
        self._cache = {}

    def part(self, name, flipped, scale, alpha=1.0, tint=None, wave=None):
        scale = round(scale / 0.004) * 0.004
        size = self.conf["size"][name.replace("_far", "")]
        base = self.sets[flipped][name]
        ws = dict(thigh=.76, upperarm=.8, shin=.85, torso=.94, head=.94, forearm=.88).get(name.replace("_far",""), 1.0)
        if name == "scarf":
            w = max(2, int(size * scale)); h = max(2, int(w * base.height / base.width))
        else:
            h = max(2, int(size * scale)); w = max(2, int(h * base.width / base.height * ws))
        wkey = None if wave is None else (round(wave[0]/0.18), round(wave[1]))
        key = (name, flipped, w, h, round(alpha, 2), tint, wkey)
        if key not in self._cache:
            img = base.resize((w, h), Image.BILINEAR)
            if wave is not None:
                img = self._warp(img, name.replace("_far", ""), flipped,
                                 round(wave[0]/0.18)*0.18, wave[1])
            if tint is not None:
                solid = Image.new("RGBA", (w, h), tint + (255,))
                solid.putalpha(img.getchannel("A"))
                img = solid
            if alpha < 1.0:
                a = img.getchannel("A").point(lambda v: int(v * alpha))
                img.putalpha(a)
            self._cache[key] = img
        return self._cache[key]

    def _warp(self, img, base_name, flipped, phase, amp):
        """Bend cloth/hair with a travelling wave, anchored at the pivot end."""
        if amp < 0.5:
            return img
        arr = np.asarray(img).astype(np.int16)
        h, w = arr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        pf = self.conf["pivot"][base_name]
        pfx = 1 - pf[0] if flipped else pf[0]
        if base_name == "scarf":
            factor = np.abs(xx / max(1, w) - pfx)
            shift = amp * np.sin(phase - factor * 4.5) * factor
            sy = np.clip(np.round(yy - shift), 0, h - 1).astype(int)
            out = np.take_along_axis(arr, sy[..., None], axis=0)
        elif base_name == "coat":
            factor = yy / max(1, h)
            shift = amp * np.sin(phase - factor * 4.0) * factor
            sx = np.clip(np.round(xx - shift), 0, w - 1).astype(int)
            out = np.take_along_axis(arr, sx[..., None], axis=1)
        elif base_name == "head" and self.key == "A":
            factor = (yy / max(1, h)) ** 2
            shift = amp * 0.75 * np.sin(phase - 1.1) * factor
            sx = np.clip(np.round(xx - shift), 0, w - 1).astype(int)
            out = np.take_along_axis(arr, sx[..., None], axis=1)
        else:
            return img
        return Image.fromarray(out.astype(np.uint8), "RGBA")

# ---------- pose / keyframe system ----------
# angles: degrees from straight-down, + = toward facing direction (limbs).
# lean/head: degrees from upright, + = toward facing. rot: whole-body visual clockwise deg.
BASE = dict(lean=8, head=0, ua_n=35, fa_n=82, ua_f=-30, fa_f=38,
            th_n=11, sh_n=-5, th_f=-13, sh_f=5, weap=95, rot=0, squash=1.0)
def P(t, x, y, f, ease="smooth", **kw):
    d = dict(BASE); d.update(kw); d.update(t=t, x=x, y=y, f=f, ease=ease)
    return d

# A: ice swordswoman (starts left, faces right). B: flame fighter (starts right, faces left)
KEYS_A = [
    P(0.00, -90, 700, 1, "out", lean=28, ua_n=-55, fa_n=-20, th_n=55, sh_n=-45, th_f=-50, sh_f=40, weap=40),
    P(0.55, 205, 845, 1, "out", lean=16, th_n=42, sh_n=-30, th_f=-42, sh_f=26, squash=.9),          # land
    P(0.85, 188, 792, 1, "smooth", ua_n=30, fa_n=72, weap=100),                                                                  # stance
    P(1.30, 195, 812, 1, "in", lean=-6, ua_n=165, fa_n=195, weap=10, th_n=14, sh_n=-6, th_f=-20, sh_f=8),  # raise sword
    P(1.58, 330, 828, 1, "snap", lean=34, ua_n=55, fa_n=18, weap=-15, th_n=52, sh_n=-18, th_f=-58, sh_f=34),# overhead slash dash
    P(1.85, 345, 838, 1, "in", lean=-4, ua_n=-72, fa_n=-118, weap=20, th_n=24, sh_n=-10),            # wind back
    P(2.08, 405, 832, 1, "snap", lean=26, ua_n=78, fa_n=96, weap=-5, th_n=48, sh_n=-20, th_f=-52, sh_f=30), # horizontal slash
    P(2.30, 420, 760, 1, "smooth", lean=10, rot=-120, ua_n=150, fa_n=170, th_n=70, sh_n=-60, th_f=-30, sh_f=50, weap=0),  # spin flip
    P(2.62, 395, 640, 1, "smooth", rot=-260, ua_n=60, fa_n=30, th_n=85, sh_n=-70, th_f=20, sh_f=-40, weap=-20),
    P(2.95, 360, 845, 1, "out", rot=-360, squash=.88, th_n=44, sh_n=-32, th_f=-44, sh_f=28),          # land
    P(3.25, 350, 838, 1, "smooth", lean=14, ua_n=62, fa_n=148, weap=35, ua_f=30, fa_f=95, th_n=34, sh_n=-24, th_f=-40, sh_f=26),            # block
    P(3.60, 300, 842, 1, "smooth", lean=18, ua_n=58, fa_n=140, weap=30, th_n=36, sh_n=-22, th_f=-48, sh_f=34),  # pushed back
    P(3.95, 315, 895, 1, "in", lean=30, ua_n=-40, fa_n=20, th_n=88, sh_n=70, th_f=-70, sh_f=55, squash=.82, weap=60),  # low sweep crouch
    P(4.20, 380, 880, 1, "snap", lean=38, rot=25, th_n=105, sh_n=95, th_f=-85, sh_f=60, ua_n=-80, fa_n=-40, weap=30),  # sweep!
    P(4.55, 330, 620, 1, "smooth", lean=18, rot=0, ua_n=140, fa_n=175, th_n=55, sh_n=-50, th_f=-40, sh_f=45, weap=0),   # leap up
    P(4.95, 395, 520, 1, "snap", lean=30, ua_n=70, fa_n=40, weap=-25, th_n=40, sh_n=-25, th_f=-55, sh_f=30),  # aerial slash
    P(5.30, 470, 560, 1, "smooth", rot=-150, ua_n=120, fa_n=90, th_n=80, sh_n=-65, th_f=10, sh_f=-35, weap=10),  # flip over
    P(5.70, 522, 845, -1, "out", rot=-360, squash=.88, th_n=44, sh_n=-32, th_f=-44, sh_f=28),          # land right side, now faces left
    P(6.15, 518, 798, -1, "smooth", lean=-4, ua_n=172, fa_n=185, weap=5, ua_f=40, fa_f=110),           # charge sword up
    P(6.75, 522, 800, -1, "in", lean=-10, ua_n=178, fa_n=192, weap=0, squash=.94),
    P(7.05, 500, 830, -1, "snap", lean=36, ua_n=62, fa_n=25, weap=-20, th_n=54, sh_n=-18, th_f=-60, sh_f=36),  # ice wave slash
    P(7.55, 555, 845, -1, "out", lean=-16, ua_n=90, fa_n=130, th_n=40, sh_n=-35, th_f=-30, sh_f=20, weap=70),  # blown back
    P(7.95, 300, 700, -1, "snap", lean=30, ua_n=75, fa_n=45, weap=-30, th_n=60, sh_n=-40, th_f=-45, sh_f=40),   # teleport strike
    P(8.35, 462, 655, -1, "snap", rot=140, ua_n=130, fa_n=160, th_n=95, sh_n=90, th_f=-30, sh_f=20, weap=0),   # flip kick-ish spin
    P(8.75, 288, 760, -1, "snap", lean=28, ua_n=85, fa_n=92, weap=-8, th_n=45, sh_n=-15, th_f=-70, sh_f=45),    # thrust
    P(9.20, 210, 845, 1, "out", squash=.9, th_n=44, sh_n=-32, th_f=-44, sh_f=28),                      # back left, faces right
    P(9.85, 200, 800, 1, "in", lean=-8, ua_n=170, fa_n=200, weap=15, ua_f=-50, fa_f=60, th_n=12, sh_n=-4, th_f=-18, sh_f=6),  # final charge
    P(10.35, 345, 700, 1, "snap", lean=40, ua_n=68, fa_n=30, weap=-25, th_n=58, sh_n=-30, th_f=-62, sh_f=42),   # final clash dash
    P(10.75, 150, 790, 1, "out", lean=-22, rot=-35, ua_n=120, fa_n=150, th_n=65, sh_n=-55, th_f=-20, sh_f=35, weap=50),  # blown back
    P(11.25, 195, 845, 1, "out", squash=.9, th_n=44, sh_n=-32, th_f=-44, sh_f=28),
    P(12.00, 192, 792, 1, "smooth", lean=10, ua_n=36, fa_n=76, weap=96),
]
KEYS_B = [
    P(0.00, 810, 690, -1, "out", lean=30, ua_n=-60, fa_n=-10, th_n=58, sh_n=-48, th_f=-52, sh_f=42, weap=30),
    P(0.55, 520, 845, -1, "out", lean=18, th_n=44, sh_n=-32, th_f=-44, sh_f=28, squash=.9),
    P(0.85, 538, 792, -1, "smooth", ua_n=18, fa_n=52, weap=8),
    P(1.30, 530, 812, -1, "smooth", lean=12, ua_n=38, fa_n=105, weap=60, ua_f=-25, fa_f=80),
    P(1.58, 545, 832, -1, "snap", lean=6, ua_n=72, fa_n=150, weap=25, ua_f=45, fa_f=120, th_n=36, sh_n=-24),  # dagger block
    P(1.90, 560, 855, -1, "smooth", lean=34, ua_n=-20, fa_n=60, th_n=55, sh_n=-45, th_f=-25, sh_f=18, weap=80), # duck
    P(2.12, 585, 760, -1, "smooth", rot=130, ua_n=90, fa_n=40, th_n=85, sh_n=-70, th_f=15, sh_f=-40, weap=20),  # backflip evade
    P(2.55, 600, 640, -1, "smooth", rot=270, th_n=95, sh_n=-80, th_f=40, sh_f=-55, ua_n=140, fa_n=120),
    P(2.95, 575, 845, -1, "out", rot=360, squash=.88, th_n=44, sh_n=-32, th_f=-44, sh_f=28),
    P(3.18, 565, 838, -1, "in", lean=-12, ua_n=-55, fa_n=25, ua_f=50, fa_f=110, th_n=16, sh_n=-6, th_f=-50, sh_f=34, weap=90),  # wind punch
    P(3.45, 430, 830, -1, "snap", lean=32, ua_n=92, fa_n=94, ua_f=-45, fa_f=30, th_n=54, sh_n=-18, th_f=-62, sh_f=38, weap=95),  # dash punch!
    P(3.75, 445, 835, -1, "in", lean=-6, ua_f=-60, fa_f=20, ua_n=20, fa_n=70),
    P(4.00, 420, 828, -1, "snap", lean=28, ua_f=90, fa_f=92, ua_n=-40, fa_n=35, th_n=50, sh_n=-16, th_f=-58, sh_f=36),  # second punch
    P(4.28, 470, 640, -1, "smooth", lean=14, th_n=75, sh_n=-60, th_f=-35, sh_f=50, ua_n=60, fa_n=120, weap=60),  # jump over sweep
    P(4.70, 420, 530, -1, "snap", lean=20, th_n=112, sh_n=118, th_f=-40, sh_f=25, ua_n=-50, fa_n=40, weap=80),   # aerial high kick
    P(5.05, 345, 545, -1, "snap", lean=30, ua_n=80, fa_n=55, weap=-15, th_n=45, sh_n=-30, th_f=-50, sh_f=35),    # dagger slash
    P(5.40, 265, 600, -1, "smooth", rot=160, th_n=88, sh_n=-68, th_f=5, sh_f=-38, ua_n=125, fa_n=95),
    P(5.70, 202, 845, 1, "out", rot=360, squash=.88, th_n=44, sh_n=-32, th_f=-44, sh_f=28),            # land left, faces right
    P(6.15, 206, 798, 1, "smooth", lean=-6, ua_n=-58, fa_n=18, ua_f=55, fa_f=125, th_n=12, sh_n=-4, th_f=-18, sh_f=6, weap=95),  # charge fist
    P(6.75, 202, 800, 1, "in", lean=-12, ua_n=-70, fa_n=8, squash=.93, weap=100),
    P(7.05, 235, 830, 1, "snap", lean=38, ua_n=94, fa_n=96, ua_f=-50, fa_f=25, th_n=56, sh_n=-18, th_f=-64, sh_f=40, weap=95),  # flame blast punch
    P(7.55, 165, 845, 1, "out", lean=-18, ua_n=85, fa_n=125, th_n=42, sh_n=-36, th_f=-28, sh_f=18, weap=65),
    P(7.95, 430, 690, 1, "snap", lean=32, ua_n=93, fa_n=95, th_n=62, sh_n=-42, th_f=-48, sh_f=42, weap=90),    # teleport punch
    P(8.35, 262, 660, 1, "snap", rot=-150, th_n=110, sh_n=112, th_f=-35, sh_f=30, ua_n=-45, fa_n=50),          # spin kick
    P(8.75, 448, 750, 1, "snap", lean=26, ua_n=70, fa_n=150, weap=20, ua_f=40, fa_f=115, th_n=48, sh_n=-20),   # block thrust
    P(9.20, 520, 845, -1, "out", squash=.9, th_n=44, sh_n=-32, th_f=-44, sh_f=28),
    P(9.85, 530, 800, -1, "in", lean=-10, ua_n=-62, fa_n=12, ua_f=58, fa_f=128, th_n=12, sh_n=-4, th_f=-18, sh_f=6, weap=100),
    P(10.35, 380, 700, -1, "snap", lean=42, ua_n=94, fa_n=96, ua_f=-55, fa_f=20, th_n=60, sh_n=-32, th_f=-64, sh_f=44, weap=95),
    P(10.75, 575, 790, -1, "out", lean=-24, rot=38, ua_n=115, fa_n=145, th_n=68, sh_n=-58, th_f=-18, sh_f=32, weap=55),
    P(11.25, 525, 845, -1, "out", squash=.9, th_n=44, sh_n=-32, th_f=-44, sh_f=28),
    P(12.00, 532, 792, -1, "smooth", lean=12, ua_n=20, fa_n=55, weap=10),
]
# camera: t, center_x, center_y, zoom  (same bg image, crop = near/far angles)
CAM = [(0,360,765,0.92),(0.85,360,770,1.0),(1.35,365,755,1.18),(1.75,425,740,1.5),
       (2.3,450,715,1.35),(2.95,460,755,1.22),(3.45,400,735,1.58),(4.1,385,780,1.28),
       (4.7,400,585,1.25),(5.4,370,625,1.12),(5.85,360,770,1.0),(6.6,360,755,1.08),
       (7.15,365,725,1.42),(7.7,360,745,1.1),(8.1,368,705,1.42),(8.6,362,712,1.32),
       (9.2,360,765,1.02),(9.6,240,705,1.55),(10.0,495,705,1.55),(10.4,365,690,1.35),
       (10.9,360,755,1.0),(12,360,770,0.95)]
# hits: t, x, y, color, power
HITS = [(0.58,205,1052,(255,255,255),.7),(0.58,520,1052,(255,255,255),.7),
        (1.60,470,690,(170,230,255),1.0),(2.10,520,720,(170,230,255),.8),
        (2.98,360,1052,(255,255,255),.6),(2.98,575,1052,(255,255,255),.6),
        (3.47,375,700,(255,170,90),1.1),(4.02,360,715,(255,170,90),.8),
        (4.22,470,930,(200,235,255),.9),(4.72,405,585,(255,190,110),.9),
        (5.07,400,560,(255,120,90),1.0),(5.72,545,1052,(255,255,255),.6),
        (5.72,180,1052,(255,255,255),.6),(7.28,365,680,(255,255,255),1.6),
        (7.97,368,665,(255,200,130),1.0),(8.37,360,640,(170,230,255),1.0),
        (8.77,372,700,(255,220,160),1.0),(10.40,363,645,(255,255,255),2.0),
        (11.28,195,1052,(255,255,255),.5),(11.28,525,1052,(255,255,255),.5)]
SLASHES = [  # t0,t1, cx,cy, radius, a0,a1 (screen deg), color, width
    (1.50,1.78, 400,700, 190, -120, 55, (150,220,255), 16),
    (2.00,2.26, 430,720, 185, 160, -15, (150,220,255), 14),
    (2.42,2.85, 400,650, 175, -160, 140, (170,230,255), 13),
    (4.90,5.16, 410,545, 170, -110, 60, (150,220,255), 14),
    (5.00,5.24, 360,560, 150, 130, -40, (255,110,80), 12),
    (6.98,7.30, 455,690, 200, -130, 45, (140,215,255), 20),
    (7.88,8.10, 330,690, 165, 150, -30, (150,220,255), 13),
    (10.28,10.55, 360,665, 215, -125, 60, (170,230,255), 22),
]

def ease_fn(name, u):
    if name == "snap": return 1 - (1 - u) ** 3
    if name == "in": return u * u * u
    if name == "out": return 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)

def _cr(p0, p1, p2, p3, u):
    u2, u3 = u*u, u*u*u
    return 0.5*((2*p1) + (-p0+p2)*u + (2*p0-5*p1+4*p2-p3)*u2 + (-p0+3*p1-3*p2+p3)*u3)

def sample(keys, t):
    if t <= keys[0]["t"]: return dict(keys[0])
    if t >= keys[-1]["t"]: return dict(keys[-1])
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i+1]
        if a["t"] <= t < b["t"]:
            p0 = keys[i-1] if i > 0 else a
            p3 = keys[i+2] if i + 2 < len(keys) else b
            u = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
            # soften segment easing; spline supplies continuity/overshoot
            if a["ease"] == "snap": u = 1 - (1-u)**2
            elif a["ease"] == "in": u = u**1.5
            elif a["ease"] == "out": u = 1 - (1-u)**1.6
            out = {}
            for k in a:
                if k in ("t", "ease"): continue
                if k == "f": out[k] = a[k]
                else: out[k] = _cr(p0[k], a[k], b[k], p3[k], u)
            out["squash"] = min(1.15, max(0.72, out["squash"]))
            # keep spline overshoot of the root within sane bounds
            out["x"] = min(max(a["x"], b["x"]) + 30, max(min(a["x"], b["x"]) - 30, out["x"]))
            out["y"] = min(max(a["y"], b["y"]) + 20, max(min(a["y"], b["y"]) - 26, out["y"]))
            # hang-time arc on leaps/flips
            if min(a["y"], b["y"]) < 700 and b["t"] - a["t"] > 0.22:
                out["y"] -= math.sin(math.pi * u) * 30
            out["t"] = t
            return out
    return dict(keys[-1])

def sample_cam(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    if t >= CAM[-1][0]: return CAM[-1][1:]
    for i in range(len(CAM) - 1):
        a, b = CAM[i], CAM[i+1]
        if a[0] <= t < b[0]:
            p0 = CAM[i-1] if i > 0 else a
            p3 = CAM[i+2] if i + 2 < len(CAM) else b
            u = (t - a[0]) / (b[0] - a[0])
            vals = [_cr(p0[j], a[j], b[j], p3[j], u) for j in (1, 2, 3)]
            vals[2] = min(1.7, max(0.85, vals[2]))
            return tuple(vals)

# ---------- rig drawing ----------
SEG = dict(ua=108, fa=118, th=132, sh=142)
BASE_SCALE = 0.92

def rot2(dx, dy, deg_cw):
    r = math.radians(deg_cw); c, s = math.cos(r), math.sin(r)
    return dx * c - dy * s, dx * s + dy * c

def draw_part(canvas, img, pivot_frac, target, pil_angle):
    """Paste img so its pivot lands on target, rotated pil_angle (PIL CCW+)."""
    px, py = pivot_frac[0] * img.width, pivot_frac[1] * img.height
    if abs(pil_angle) <= 0.01:
        canvas.alpha_composite(img, (int(target[0] - px), int(target[1] - py))); return
    rot = img.rotate(pil_angle, resample=Image.BILINEAR, expand=True)
    th = math.radians(pil_angle); c, sn = math.cos(th), math.sin(th)
    vx, vy = px - (img.width - 1) / 2, py - (img.height - 1) / 2
    npx = (rot.width - 1) / 2 + vx * c + vy * sn
    npy = (rot.height - 1) / 2 - vx * sn + vy * c
    canvas.alpha_composite(rot, (int(target[0] - npx), int(target[1] - npy)))

def draw_character(canvas, char, pose, cam, t, alpha=1.0, tint=None, vel=(0.0, 0.0), only_arm=False, scale_mul=1.0, shadow=True, ground_gy=None):
    cx, cy, zoom = cam
    f = pose["f"]
    flipped = (f != char.conf["f0"])
    s = BASE_SCALE * zoom * scale_mul * pose.get("squash", 1.0) ** 0.35
    # root in screen space
    rx = (pose["x"] - cx) * zoom + W/2
    ry = (pose["y"] - cy) * zoom + H/2
    breathe = math.sin(t * 3.1 + (0 if char.key == "A" else 1.7)) * 2.2
    vx, vy = vel
    stretch_y = 1 + min(0.09, max(-0.06, vy * 0.00035))
    stretch_x = 1 - (stretch_y - 1) * 0.6
    if abs(vx) < 60 and abs(vy) < 60 and not only_arm:
        ry += math.sin(t * 2.6 + (0 if char.key == "A" else 1.7)) * 2.6 * zoom
    lag = min(18.0, max(-18.0, -vx * 0.02))          # cloth/head lag behind motion
    phase0 = 0.0 if char.key == "A" else 2.4
    body_rot = pose["rot"]
    lean = pose["lean"]
    def local(fwd, up, apply_lean=False):
        dx, dy = f * fwd * s * stretch_x, (-up + (breathe if up > 60 else 0)) * s * stretch_y
        if apply_lean:
            dx, dy = rot2(dx, dy, f * lean)
        dx, dy = rot2(dx, dy, body_rot)
        return rx + dx, ry + dy
    def limb_dir(theta):
        dx, dy = f * math.sin(math.radians(theta)) * s * stretch_x, math.cos(math.radians(theta)) * s * stretch_y
        return rot2(dx, dy, body_rot)
    def joint(base, theta, length):
        dx, dy = limb_dir(theta)
        return base[0] + dx * length, base[1] + dy * length
    def part(name, target, pil_angle, far=False, wave=None, alpha_mul=1.0):
        img = char.part(name + ("_far" if far else ""), flipped, s, alpha * alpha_mul, tint, wave=wave)
        pf = char.conf["pivot"][name]
        if flipped: pf = (1 - pf[0], pf[1])
        draw_part(canvas, img, pf, target, pil_angle)
    flutter = math.sin(t * 7.3 + (0 if char.key == "A" else 2.4)) * 7
    # anchors
    neck = local(20, 180, True); sh_n = local(16, 160, True); sh_f = local(-2, 156, True)
    hip_n = local(10, -4); hip_f = local(-12, -2)
    el_n = joint(sh_n, pose["ua_n"], SEG["ua"]); hand_n = joint(el_n, pose["fa_n"], SEG["fa"])
    el_f = joint(sh_f, pose["ua_f"], SEG["ua"]); hand_f = joint(el_f, pose["fa_f"], SEG["fa"])
    knee_n = joint(hip_n, pose["th_n"], SEG["th"]); ank_n = joint(knee_n, pose["sh_n"], SEG["sh"])
    knee_f = joint(hip_f, pose["th_f"], SEG["th"]); ank_f = joint(knee_f, pose["sh_f"], SEG["sh"])
    # shadow on ice (only when near ground)
    if shadow and tint is None and not only_arm:
        gy = ground_gy if ground_gy is not None else ry + 242 * zoom * scale_mul
        hgt = max(0.0, 1055 - (pose["y"] + 210))
        sh_alpha = int(max(24, 135 - hgt * 0.22))
        sh_w = int((118 - min(55, hgt * 0.1)) * zoom); sh_h = max(6, int(15*zoom))
        shadow = Image.new("RGBA", (sh_w*2+24, sh_h*2+24), (0,0,0,0))
        ImageDraw.Draw(shadow).ellipse([12, 12, sh_w*2+12, sh_h*2+12], fill=(25,55,105,sh_alpha))
        rot_shadow = shadow.filter(ImageFilter.GaussianBlur(7)).rotate(-17, resample=Image.BILINEAR, expand=True)
        canvas.alpha_composite(rot_shadow, (int(rx - rot_shadow.width / 2), int(gy - rot_shadow.height / 2)))
    wave_amp = (6.5 + min(9.0, abs(vx) * 0.012)) * zoom
    if not only_arm:
        # back cloth: travelling-wave bend + lag behind root motion
        part("coat", local(-8, 34), -f * (6 + flutter * 0.4) - body_rot + lag * 0.35,
             wave=(t * 5.6 + phase0, wave_amp))
        part("scarf", local(2, 172, True), f * (flutter + lean * 0.35) - body_rot + lag * 0.8,
             wave=(t * 6.8 + phase0, wave_amp * 1.15))
    def back(pt, theta, amt=16):
        dx, dy = limb_dir(theta); return pt[0] - dx * amt, pt[1] - dy * amt
    if not only_arm:
        # far limbs (slight lag)
        far_alpha = char.conf.get("far_arm_alpha", 0.6)
        part("upperarm", back(sh_f, pose["ua_f"], 6), f * pose["ua_f"] - body_rot + lag * 0.25, far=True, alpha_mul=far_alpha)
        part("forearm", back(el_f, pose["fa_f"], 6), f * pose["fa_f"] - body_rot + lag * 0.35, far=True, alpha_mul=far_alpha)
        part("thigh", back(hip_f, pose["th_f"], 20), f * pose["th_f"] - body_rot, far=True)
        part("shin", back(knee_f, pose["sh_f"]), f * pose["sh_f"] - body_rot, far=True)
        # torso + head (hair wave + head lag)
        part("torso", (rx, ry), -f * lean - body_rot)
        part("head", neck, -f * (pose["head"] + lean * 0.45 + math.sin(t*3.1)*1.5) - body_rot + lag * 0.3,
             wave=(t * 5.2 + phase0, wave_amp * 0.8))
        # near leg
        part("thigh", back(hip_n, pose["th_n"], 20), f * pose["th_n"] - body_rot)
        part("shin", back(knee_n, pose["sh_n"]), f * pose["sh_n"] - body_rot)
    # near arm + weapon (weapon under forearm so hand covers grip)
    part("upperarm", back(sh_n, pose["ua_n"]), f * pose["ua_n"] - body_rot)
    weap_theta = pose["fa_n"] + pose["weap"] + min(9.0, max(-9.0, -vx * 0.01))
    # anchor weapon grip on the fist as drawn in the forearm part image,
    # not on the IK hand point (fist is offset from the forearm axis)
    grip = hand_n
    hf = char.conf.get("hand_frac")
    if hf is not None:
        base = char.sets[flipped]["forearm"]
        fh = char.conf["size"]["forearm"] * s
        fw = fh * base.width / base.height * 0.88
        pf = char.conf["pivot"]["forearm"]
        hfx, pfx = (1 - hf[0], 1 - pf[0]) if flipped else (hf[0], pf[0])
        vx_, vy_ = (hfx - pfx) * fw, (hf[1] - pf[1]) * fh
        th = math.radians(f * pose["fa_n"] - body_rot)
        c_, sn_ = math.cos(th), math.sin(th)
        tgt = back(el_n, pose["fa_n"])
        grip = (tgt[0] + vx_ * c_ + vy_ * sn_, tgt[1] - vx_ * sn_ + vy_ * c_)
    part("weapon", grip, f * (weap_theta - char.weapon_img_theta) - body_rot)
    part("forearm", back(el_n, pose["fa_n"]), f * pose["fa_n"] - body_rot)
    return dict(hand=hand_n, neck=neck, root=(rx, ry))

# ---------- effects ----------
rng = random.Random(42)
SNOW = [(rng.random(), rng.random(), rng.uniform(.35, 1.7), rng.uniform(.6, 1.6)) for _ in range(240)]
BURSTS = {}
for hi, (ht, hx, hy, col, pw) in enumerate(HITS):
    r = random.Random(1000 + hi)
    BURSTS[hi] = [(r.uniform(0, 2*math.pi), r.uniform(90, 420) * pw, r.uniform(1.5, 4.5)) for _ in range(30)]

def w2s(x, y, cam):
    cx, cy, zoom = cam
    dx = x - 360
    x, y = 360 + dx * 0.88, y + dx * 0.30
    return (x - cx) * zoom + W/2, (y - cy) * zoom + H/2

def draw_effects(canvas, t, cam, poses):
    cx, cy, zoom = cam
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    # slash arcs
    for t0, t1, sx, sy, rad, a0, a1, col, wid in SLASHES:
        if t0 <= t <= t1 + 0.12:
            u = min(1.0, (t - t0) / (t1 - t0))
            fade = 1.0 if t <= t1 else 1 - (t - t1) / 0.12
            px, py = w2s(sx, sy, cam); r = rad * zoom
            a0, a1 = a0 + 17, a1 + 17
            cur = a0 + (a1 - a0) * (1 - (1-u)**2)
            for rr, ww, al in [(r, wid*1.25*zoom, 105), (r*0.93, wid*0.65*zoom, 195), (r*1.05, wid*0.35*zoom, 145)]:
                d.arc([px-rr, py-rr, px+rr, py+rr], min(a0, cur), max(a0, cur),
                      fill=col + (int(al * fade),), width=max(2, int(ww)))
    # projectiles: ice wave (A, right->left) vs flame blast (B, left->right), 7.05-7.28
    if 7.05 <= t <= 7.30:
        u = (t - 7.05) / 0.23
        for x0, x1, col in [(455, 372, (140,215,255)), (275, 358, (255,105,60))]:
            x = x0 + (x1 - x0) * u; px, py = w2s(x, 678, cam)
            for k in range(7):
                rr = (34 - k*4) * zoom
                d.ellipse([px-rr-k*16*zoom*(1 if x1<x0 else -1), py-rr*0.62, px+rr-k*16*zoom*(1 if x1<x0 else -1), py+rr*0.62],
                          fill=col + (int(150*(1-k/7)),))
    # auras while charging
    for (t0, t1, who) in [(5.85, 7.05, 0), (5.85, 7.05, 1), (9.35, 10.35, 0), (9.35, 10.35, 1)]:
        if t0 <= t <= t1:
            pose, col = poses[who]
            px, py = w2s(pose["x"], pose["y"] - 90, cam)
            grow = min(1.0, (t - t0) / 0.5)
            for k in range(9):
                ang = k / 9 * 2 * math.pi + t * 2.2
                fl = (120 + 55 * math.sin(t * 17 + k * 2.4)) * zoom * grow
                x2, y2 = px + math.cos(ang) * 62 * zoom, py + math.sin(ang) * 105 * zoom
                tipx, tipy = px + math.cos(ang) * (62 + fl*0.45) * zoom, py + math.sin(ang) * 105 * zoom - fl
                d.polygon([(x2-16*zoom, y2), (x2+16*zoom, y2), (tipx, tipy)], fill=col + (34,))
    # hit bursts + shockwave rings
    for hi, (ht, hx, hy, col, pw) in enumerate(HITS):
        age = t - ht
        if 0 <= age <= 0.55:
            px, py = w2s(hx, hy, cam)
            ring_r = (30 + age * 560 * pw) * zoom
            d.ellipse([px-ring_r, py-ring_r*0.42, px+ring_r, py+ring_r*0.42],
                      outline=(255,255,255,int(120*(1-age/0.55))), width=max(2, int(5*zoom)))
            for ang, spd, sz in BURSTS[hi]:
                dist = spd * age; gx = px + math.cos(ang)*dist*zoom
                gy = py + (math.sin(ang)*dist + 320*age*age)*zoom
                a = int(235 * (1 - age/0.55))
                d.ellipse([gx-sz*zoom, gy-sz*zoom, gx+sz*zoom, gy+sz*zoom], fill=col + (a,))
            if age < 0.09:  # impact star
                for k in range(8):
                    ang = k * math.pi/4 + hi
                    L = 72 * pw * zoom * (1 - age/0.09*0.4)
                    d.line([px, py, px+math.cos(ang)*L, py+math.sin(ang)*L], fill=(255,255,255,220), width=max(2,int(4*zoom)))
    canvas.alpha_composite(ov.resize((W//2, H//2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6)).resize((W, H), Image.BILINEAR))
    canvas.alpha_composite(ov)

def draw_snow(canvas, t, cam, foreground=False):
    cx, cy, zoom = cam
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    wind = 26 + 60 * max(0, math.sin(t * 0.7))
    for i, (sx, sy, z, ph) in enumerate(SNOW):
        if foreground != (z > 1.15): continue
        par = z * (0.55 + 0.45 * zoom)
        x = ((sx * (W+160) + t * wind * z - cx * 0.22 * z) % (W + 160)) - 80
        y = ((sy * (H+160) + t * (58 + 46*z) * ph - cy * 0.12 * z) % (H + 160)) - 80
        x += math.sin(t * 1.7 * ph + i) * 9 * z
        r = (0.8 + 1.7 * z) * (1.25 if foreground else 1.0)
        a = int(60 + 105 * min(1, z))
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255,255,255,a))
    canvas.alpha_composite(ov)

# ---------- diagonal 2.5D projection ----------
def diag_project(pose, lane=0.0):
    """Fight axis runs diagonally: left = back/up/smaller, right = front/down/bigger.
    lane: -1 back lane, +1 front lane (depth separation)."""
    p = dict(pose)
    dx = pose["x"] - 360
    p["x"] = 360 + dx * 0.88
    scale_mul = (0.92 + (pose["x"] / 720) * 0.16) * (1 + lane * 0.06)
    # anchor to the diagonal ground plane: depth scale also scales height above ground
    ground_y = 1055 + dx * 0.30 + lane * 26
    p["y"] = ground_y - (1055 - pose["y"]) * scale_mul
    return p, scale_mul

def lane_of(t, who):
    def sig(u): return 1 / (1 + math.exp(-u))
    lane_a = -0.7 + 1.4 * sig((t - 5.0) / 0.22) - 1.4 * sig((t - 8.35) / 0.18)
    return lane_a if who == 0 else -lane_a

ANGLE_KEYS = [(0,1),(1.30,1),(1.44,0),(2.88,0),(3.02,1),(4.12,1),(4.26,0),(5.62,0),
              (5.78,1),(7.85,1),(7.99,0),(9.12,0),(9.28,1),(10.26,1),(10.40,0),
              (11.18,0),(11.34,1),(12,1)]  # weight of 3/4 set
def angle_mix(t):
    if t <= ANGLE_KEYS[0][0]: return ANGLE_KEYS[0][1]
    for i in range(len(ANGLE_KEYS)-1):
        a, b = ANGLE_KEYS[i], ANGLE_KEYS[i+1]
        if a[0] <= t < b[0]:
            u = (t - a[0]) / (b[0] - a[0]); u = u*u*(3-2*u)
            return a[1] + (b[1] - a[1]) * u
    return ANGLE_KEYS[-1][1]

# ---------- frame ----------
BG = Image.open(os.path.join(ASSETS, BG_FILE)).convert("RGB").resize((1152, 2048), Image.LANCZOS)
_BG_CACHE = {}
CHAR_A = Character("A", A_FILE)
CHAR_B = Character("B", B_FILE)
CHAR_A3 = Character("A", A3_FILE, dict(
    mirror_parts=["shin", "coat"], weapon_tip=(.96, .97),
    pivot=dict(head=(.58, .70), torso=(.50, .97), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.52, .10), shin=(.45, .04), scarf=(.82, .12), weapon=(.22, .22), coat=(.88, .08)),
    size=dict(head=178, torso=188, upperarm=116, forearm=124, thigh=138, shin=156,
              scarf=185, weapon=255, coat=175)))
CHAR_B3 = Character("B", B3_FILE, dict(
    mirror_scarf=False, mirror_coat=False, weapon_tip=(.04, .96),
    pivot=dict(head=(.42, .92), torso=(.50, .95), upperarm=(.50, .05), forearm=(.50, .04),
               thigh=(.50, .06), shin=(.55, .04), scarf=(.72, .16), weapon=(.72, .25), coat=(.18, .08)),
    size=dict(head=148, torso=192, upperarm=122, forearm=130, thigh=150, shin=160,
              scarf=190, weapon=185, coat=185)))

def render_frame(t):
    # hitstop: brief local slow-down around strong impacts, then catch up
    te = t
    for ht, hx, hy, col, pw in HITS:
        if pw >= 1.0:
            age = t - ht
            if -0.02 < age < 0.07:
                te -= 0.022 * math.sin(math.pi * (age + 0.02) / 0.09)
    cam = list(sample_cam(te))
    # camera shake from recent hits
    shake = 0.0
    for ht, hx, hy, col, pw in HITS:
        age = te - ht
        if 0 <= age < 0.28:
            shake = max(shake, pw * 13 * (1 - age / 0.28))
    if shake > 0.2:
        cam[0] += math.sin(te * 211) * shake; cam[1] += math.cos(te * 179) * shake * 0.7
    cam = tuple(cam)
    cx, cy, zoom = cam
    # fixed background image, parallax crop for near/far camera (2.5D)
    bg_cx = 360 + (cx - 360) * 0.42; bg_cy = 640 + (cy - 640) * 0.42
    bw, bh = 720 / (0.72 + 0.28 * zoom), 1280 / (0.72 + 0.28 * zoom)   # bg zooms less than fg
    scale_bg = 1152 / 720
    box = [max(0, (bg_cx - bw/2) * scale_bg), max(0, (bg_cy - bh/2) * scale_bg),
           min(1152, (bg_cx + bw/2) * scale_bg), min(2048, (bg_cy + bh/2) * scale_bg)]
    qbox = tuple(int(round(v / 4) * 4) for v in box)
    if qbox not in _BG_CACHE:
        if len(_BG_CACHE) > 240: _BG_CACHE.clear()
        big = BG.crop(qbox).resize((820, 1458), Image.BILINEAR).convert("RGBA")
        big = big.rotate(-4.5, resample=Image.BILINEAR, expand=False)
        _BG_CACHE[qbox] = big.crop((50, 89, 50 + W, 89 + H))
    frame = _BG_CACHE[qbox].copy()
    # diagonal ice streaks on the ground plane (foreground parallax)
    streak = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(streak)
    for i in range(9):
        yy = 985 + i * 34 + ((te * 14 + i * 47) % 30)
        sd.line([-60, yy - 90, W + 60, yy + 130], fill=(255, 255, 255, 12), width=2)
    frame.alpha_composite(streak)
    draw_snow(frame, t, cam, foreground=False)
    pose_a, pose_b = sample(KEYS_A, te), sample(KEYS_B, te)
    fighters = []
    for who, (keys, raw, char_side, char_3q, tintc) in enumerate([
            (KEYS_A, pose_a, CHAR_A, CHAR_A3, (110, 200, 255)),
            (KEYS_B, pose_b, CHAR_B, CHAR_B3, (255, 100, 75))]):
        prev_raw = sample(keys, max(0, te - 0.05))
        vx = (raw["x"] - prev_raw["x"]) / 0.05; vy = (raw["y"] - prev_raw["y"]) / 0.05
        lane = lane_of(te, who)
        proj, scale_mul = diag_project(raw, lane)
        ground_gy = ((1055 + (raw["x"] - 360) * 0.30 + lane * 26) - cam[1]) * cam[2] + H / 2
        fighters.append(dict(keys=keys, raw=raw, proj=proj, scale_mul=scale_mul, lane=lane,
                             char_side=char_side, char_3q=char_3q, tint=tintc,
                             vel=(vx * 0.88, vy + vx * 0.30), ground_gy=ground_gy))
    mix = angle_mix(te)
    def pick(fg): return fg["char_3q"] if mix >= 0.5 else fg["char_side"]
    ghost_windows = [(0.1,0.6),(1.42,1.62),(3.25,3.5),(7.8,9.0),(10.15,10.45)]
    if any(a <= te <= b for a, b in ghost_windows):
        for dt, al in [(0.045, 0.16), (0.09, 0.09)]:
            if te - dt > 0:
                for fg in fighters:
                    gp, gsm = diag_project(sample(fg["keys"], te - dt), fg["lane"])
                    draw_character(frame, pick(fg), gp, cam, te - dt, alpha=al, tint=fg["tint"],
                                   vel=fg["vel"], scale_mul=gsm, shadow=False)
    # arm/weapon smear when swinging fast
    for fg in fighters:
        prev = sample(fg["keys"], max(0, te - 0.033))
        if abs(fg["raw"]["fa_n"] - prev["fa_n"]) + abs(fg["raw"]["ua_n"] - prev["ua_n"]) > 13:
            pp, psm = diag_project(prev, fg["lane"])
            draw_character(frame, pick(fg), pp, cam, te - 0.033, alpha=0.17, tint=fg["tint"],
                           vel=fg["vel"], only_arm=True, scale_mul=psm, shadow=False)
    # main draw: back lane first; crossfade side <-> 3/4 rig
    for fg in sorted(fighters, key=lambda d: d["lane"]):
        if mix >= 0.98:
            draw_character(frame, fg["char_3q"], fg["proj"], cam, te, vel=fg["vel"],
                           scale_mul=fg["scale_mul"], ground_gy=fg["ground_gy"])
        elif mix <= 0.02:
            draw_character(frame, fg["char_side"], fg["proj"], cam, te, vel=fg["vel"],
                           scale_mul=fg["scale_mul"], ground_gy=fg["ground_gy"])
        else:
            pop = 1 + 0.035 * math.sin(math.pi * mix)
            draw_character(frame, fg["char_side"], fg["proj"], cam, te, alpha=1 - mix, vel=fg["vel"],
                           scale_mul=fg["scale_mul"] * pop, ground_gy=fg["ground_gy"])
            draw_character(frame, fg["char_3q"], fg["proj"], cam, te, alpha=mix, vel=fg["vel"],
                           scale_mul=fg["scale_mul"] * pop, shadow=False, ground_gy=fg["ground_gy"])
    draw_effects(frame, te, cam, [(pose_a, CHAR_A.conf["aura"]), (pose_b, CHAR_B.conf["aura"])])
    draw_snow(frame, t, cam, foreground=True)
    # impact flash
    flash = 0.0
    for ht, hx, hy, col, pw in HITS:
        age = te - ht
        if 0 <= age < 0.14 and pw >= 1.0:
            flash = max(flash, (pw - 0.55) * 0.26 * (1 - age / 0.14))
    if flash > 0.02:
        frame.alpha_composite(Image.new("RGBA", (W, H), (255,255,255,int(255*min(.75, flash)))))
    # vignette
    return frame.convert("RGB")

# ---------- audio synth ----------
def synth_audio(path):
    sr = 44100; n = int(sr * DUR); out = np.zeros(n)
    tt = np.arange(n) / sr
    # driving drums 150bpm + bass line (D minor)
    beat = 60 / 150
    notes = [73.42, 73.42, 87.31, 98.0, 73.42, 73.42, 110.0, 98.0]
    for i in range(int(DUR / (beat/2))):
        t0 = i * beat / 2; s0 = int(t0 * sr)
        if i % 2 == 0:  # kick
            L = min(int(0.16*sr), n-s0); env = np.exp(-np.arange(L)/sr*22)
            out[s0:s0+L] += np.sin(2*np.pi*(120*np.exp(-np.arange(L)/sr*9)+42)*np.arange(L)/sr) * env * .85
        else:           # hat
            L = min(int(0.05*sr), n-s0); rngn = np.random.default_rng(i)
            out[s0:s0+L] += np.diff(np.concatenate([[0], rngn.standard_normal(L)])) * np.exp(-np.arange(L)/sr*70) * .12
        if i % 2 == 0:
            L = min(int(beat*0.95*sr), n-s0); f = notes[(i//2) % len(notes)]
            seg = np.arange(L)/sr
            out[s0:s0+L] += (np.sin(2*np.pi*f*seg) + .4*np.sin(2*np.pi*f*2*seg)) * np.exp(-seg*3.2) * .30
    # slash whooshes + impacts
    for j, (t0, t1, *_rest) in enumerate(SLASHES):
        s0 = int(t0*sr); L = min(int(0.28*sr), n-s0); rngn = np.random.default_rng(50+j)
        noise = rngn.standard_normal(L)
        k = np.ones(24)/24; noise = np.convolve(noise, k, mode="same")
        env = np.sin(np.pi*np.arange(L)/L)**1.5
        out[s0:s0+L] += noise * env * 1.5
    for j, (ht, hx, hy, col, pw) in enumerate(HITS):
        if pw < 0.75: continue
        s0 = int(ht*sr); L = min(int(0.4*sr), n-s0); seg = np.arange(L)/sr
        rngn = np.random.default_rng(200+j)
        out[s0:s0+L] += (np.sin(2*np.pi*(160*np.exp(-seg*7)+38)*seg) * np.exp(-seg*11) * .8
                         + rngn.standard_normal(L) * np.exp(-seg*26) * .35) * min(1.4, pw)
    # charge riser + final boom handled by hits; normalize
    out = out / max(1e-6, np.max(np.abs(out))) * 0.88
    fade = int(0.4*sr); out[-fade:] *= np.linspace(1, 0, fade)
    pcm = (out * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

def _frame_bytes(i):
    return render_frame(i / FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        times = [0.85, 1.60, 2.55, 3.47, 4.95, 6.45, 7.28, 8.35, 10.40, 11.60]
        thumbs = []
        for t in times:
            im = render_frame(t); im.save(os.path.join(ROOT, "preview", f"frame_{t:.2f}.png"))
            thumbs.append(im.resize((288, 512)))
            print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*5, 512*2), (20,20,20))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % 5)*288, (i//5)*512))
        sheet.save(os.path.join(ROOT, "preview", "contact_sheet.png"))
        seq = [render_frame(1.28 + i * 0.05).resize((216, 384)) for i in range(13)]
        strip = Image.new("RGB", (216 * 13, 384), (20, 20, 20))
        for i, im in enumerate(seq): strip.paste(im, (i * 216, 0))
        strip.save(os.path.join(ROOT, "preview", "seq_slash_strip.png"))
        seq2 = [render_frame(0.55 + i * 0.07).resize((216, 384)) for i in range(10)]
        strip2 = Image.new("RGB", (216 * 10, 384), (20, 20, 20))
        for i, im in enumerate(seq2): strip2.paste(im, (i * 216, 0))
        strip2.save(os.path.join(ROOT, "preview", "seq_stance_strip.png"))
        print("preview done")
    elif mode == "render":
        wav = os.path.join(ROOT, "audio.wav"); synth_audio(wav)
        out = os.path.join(ROOT, "anime_chien_dau_troi_tuyet_25d_cheo_60fps.mp4")
        cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-i", wav,
               "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
               "-g", "10000", "-keyint_min", "10000", "-sc_threshold", "0",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        total = int(FPS * DUR)
        from multiprocessing import Pool
        with Pool(4) as pool:
            for i, raw in enumerate(pool.imap(_frame_bytes, range(total), chunksize=2)):
                proc.stdin.write(raw)
                if i % 60 == 0: print(f"{i}/{total}", flush=True)
        proc.stdin.close(); proc.wait()
        print("rendered", out, proc.returncode)
        render_frame(10.40).save(os.path.join(ROOT, "preview", "poster.png"))

if __name__ == "__main__":
    main()
