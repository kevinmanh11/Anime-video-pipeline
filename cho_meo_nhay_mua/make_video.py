#!/usr/bin/env python3
"""Cho meo nhay mua - smooth 60fps articulated animation, no pose switching.
720x1280, 10s, 120 BPM. All motion is continuous sine-based so there is
no jitter/flicker between frames. Background is pre-rendered once.
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 720, 1280
SS = 1.5                      # supersample for antialiasing
SW, SH = int(W*SS), int(H*SS)
FPS, DUR = 60, 10.0
OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def s(v): return v*SS
def smooth(a, b, x):
    t = min(1.0, max(0.0, (x-a)/(b-a)))
    return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
def lerp2(p, q, t): return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))

# ---------- static background (rendered once -> zero flicker) ----------
def make_bg():
    img = Image.new("RGB", (SW, SH))
    px = np.zeros((SH, SW, 3), dtype=np.float32)
    top = np.array([43, 24, 84], dtype=np.float32)      # deep violet
    mid = np.array([112, 44, 128], dtype=np.float32)    # purple
    bot = np.array([238, 120, 92], dtype=np.float32)    # warm coral glow
    for y in range(SH):
        f = y/SH
        c = top+(mid-top)*(f/0.62) if f < 0.62 else mid+(bot-mid)*((f-0.62)/0.38)
        px[y, :, :] = c
    # radial glow behind dancers
    yy, xx = np.mgrid[0:SH, 0:SW]
    d = np.sqrt(((xx-SW/2)/(SW*0.62))**2 + ((yy-SH*0.55)/(SH*0.42))**2)
    glow = np.clip(1-d, 0, 1)**2 * 70
    px += glow[:, :, None]*np.array([1.0, 0.75, 0.45], dtype=np.float32)
    img = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img, "RGBA")
    # stars / dots
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = rng.uniform(0, SW), rng.uniform(0, SH*0.72)
        r = rng.uniform(1.2, 3.4)*SS
        dr.ellipse([x-r, y-r, x+r, y+r], fill=(255, 240, 200, int(rng.uniform(50, 170))))
    # bunting
    cols = [(255, 209, 102), (239, 71, 111), (6, 214, 160), (17, 138, 178), (255, 159, 67)]
    for row, (y0, sag) in enumerate([(150, 70), (215, 55)]):
        pts = []
        for i in range(61):
            f = i/60
            pts.append((f*W, y0 + sag*math.sin(math.pi*f)))
        dr.line([(s(x), s(y)) for x, y in pts], fill=(255, 255, 255, 150), width=int(s(3)))
        for i in range(12):
            f = (i+0.5)/12
            x = f*W; y = y0 + sag*math.sin(math.pi*f)
            c = cols[(i+row*2) % len(cols)]
            dr.polygon([(s(x-24), s(y)), (s(x+24), s(y)), (s(x), s(y+52))], fill=c+(235,))
    # stage floor
    dr.rectangle([0, s(1075), SW, SH], fill=(58, 30, 88, 255))
    dr.ellipse([s(-90), s(955), s(W+90), s(1245)], fill=(58, 30, 88, 255))
    dr.ellipse([s(-40), s(975), s(W+40), s(1205)], fill=(86, 45, 120, 255))
    dr.ellipse([s(45), s(1000), s(W-45), s(1175)], fill=(112, 60, 148, 255))
    for i, c in enumerate(cols*3):
        x = 55 + i*46
        dr.ellipse([s(x-9), s(1148), s(x+9), s(1166)], fill=c+(255,))
    # title
    f1 = ImageFont.truetype(FONT, int(s(44)))
    txt = "CHÓ MÈO NHẢY MÚA"
    tw = dr.textlength(txt, font=f1)
    dr.text(((SW-tw)/2+3, s(38)+3), txt, font=f1, fill=(30, 10, 55, 200))
    dr.text(((SW-tw)/2, s(38)), txt, font=f1, fill=(255, 226, 140, 255))
    return img

BG = make_bg()

# ---------- character transform ----------
class Char:
    def __init__(self, cx, ground, bounce, lean, squash, sway):
        self.cx, self.ground = cx, ground
        self.bounce, self.lean, self.squash, self.sway = bounce, lean, squash, sway
    def p(self, x, y):
        x2 = x*0.92*(2.0-self.squash)          # width compensates squash
        y2 = y*0.92*self.squash
        c, sn = math.cos(self.lean), math.sin(self.lean)
        return (s(self.cx+self.sway + x2*c - y2*sn),
                s(self.ground-self.bounce + x2*sn + y2*c))
    def line(self, dr, pts, fill, width):
        dr.line([self.p(*q) for q in pts], fill=fill, width=int(s(width)), joint="curve")
        for q in pts:                      # round joints
            cx, cy = self.p(*q); r = s(width/2)
            dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=fill)
    def ellipse(self, dr, cx, cy, rx, ry, fill, rot=0.0):
        pts = []
        for i in range(48):
            a = i/48*2*math.pi
            ex, ey = rx*math.cos(a), ry*math.sin(a)
            pts.append(self.p(cx+ex*math.cos(rot)-ey*math.sin(rot),
                              cy+ex*math.sin(rot)+ey*math.cos(rot)))
        dr.polygon(pts, fill=fill)
    def poly(self, dr, pts, fill):
        dr.polygon([self.p(*q) for q in pts], fill=fill)

def paw_positions(t, beat, mirror):
    """Blend 4 dance routines with smoothstep weights (continuous)."""
    ph = 2*math.pi*beat
    m = -1 if mirror else 1
    # routine A: alternating wave
    A = {side: (side*140, -452 + 78*math.sin(ph + (0 if side < 0 else math.pi))) for side in (-1, 1)}
    # routine B: both paws up, clap inward on the beat
    clap = 104 - 42*(0.5+0.5*math.cos(ph))
    B = {side: (side*clap, -545 + 26*math.sin(ph)) for side in (-1, 1)}
    # routine C: disco point, swapping each beat (sin keeps it continuous)
    k = math.sin(math.pi*beat) * m
    C = {-1: (-136 - 20*k, -430 - 118*k), 1: (136 - 20*k, -430 + 118*k)}
    # routine D: both up, big celebration wave
    D = {side: (side*(124+26*math.sin(ph*0.5+side)), -552+34*math.cos(ph+side*1.2)) for side in (-1, 1)}
    wB = smooth(2.7, 3.3, t) - smooth(5.7, 6.3, t)
    wC = smooth(5.7, 6.3, t) - smooth(7.9, 8.5, t)
    wD = smooth(7.9, 8.5, t)
    out = {}
    for side in (-1, 1):
        p = A[side]
        p = lerp2(p, B[side], max(0.0, wB))
        p = lerp2(p, C[side], max(0.0, wC))
        p = lerp2(p, D[side], wD)
        out[side] = p
    return out

def draw_limbs(dr, ch, t, beat, mirror, fur, paw_c):
    ph = 2*math.pi*beat
    # legs: strong alternating steps
    for side in (-1, 1):
        lift = 62*((0.5+0.5*math.sin(ph + (0 if side < 0 else math.pi)))**1.4)
        spread = 60 + 20*math.sin(ph*0.5 + side*2.0)
        hip = (side*42, -168)
        foot = (side*spread, -14-lift)
        knee = ((hip[0]+foot[0])/2 + side*26, (hip[1]+foot[1])/2 - 6)
        ch.line(dr, [hip, knee, foot], fur, 46)
        ch.ellipse(dr, foot[0]+side*8, foot[1]+2, 39, 19, paw_c, rot=side*0.12)
    # arms
    paws = paw_positions(t, beat, mirror)
    for side in (-1, 1):
        sh = (side*70, -338)
        paw = paws[side]
        elbow = ((sh[0]+paw[0])/2 + side*34, (sh[1]+paw[1])/2 + 22)
        ch.line(dr, [sh, elbow, paw], fur, 36)
        ch.ellipse(dr, paw[0], paw[1], 27, 27, paw_c)

def blink(t, off):
    f = (t+off) % 3.1
    return 0.12+0.88*smooth(0.0, 0.07, min(f, 3.1-f+0.14)) if f < 0.2 else 1.0

def draw_cat(dr, t, beat):
    jump_env = 1.0 + 0.55*smooth(7.9, 8.6, t)
    air = abs(math.sin(math.pi*beat))
    ch = Char(178, 1058, 30*air*jump_env, 0.10*math.sin(math.pi*beat),
              0.93+0.09*air, 20*math.sin(math.pi*beat))
    fur, cream, dark = (245, 145, 55, 255), (255, 232, 200, 255), (120, 62, 25, 255)
    # tail (behind body), wagging wide
    wag = math.sin(2*math.pi*beat*1.0 + 0.6)
    tail = [(-62, -185), (-128, -215+18*wag), (-152, -300+42*wag), (-128+30*wag, -385+30*wag)]
    ch.line(dr, tail, fur, 30)
    ch.ellipse(dr, tail[-1][0], tail[-1][1], 17, 17, cream)
    draw_limbs(dr, ch, t, beat, False, fur, cream)
    # body + belly + stripes
    ch.ellipse(dr, 0, -262, 90, 128, fur)
    ch.ellipse(dr, 0, -228, 56, 88, cream)
    for i, yy in enumerate((-330, -300, -270)):
        ch.line(dr, [(-84, yy), (-58, yy+8)], dark, 9)
        ch.line(dr, [(84, yy), (58, yy+8)], dark, 9)
    # head
    hb = 10*math.sin(2*math.pi*beat+0.9)
    hx, hy = 12*math.sin(math.pi*beat), -468+hb
    ear_wig = 6*math.sin(2*math.pi*beat*2)
    for side in (-1, 1):
        ch.poly(dr, [(hx+side*78, hy-52), (hx+side*92, hy-138+ear_wig*side), (hx+side*22, hy-92)], fur)
        ch.poly(dr, [(hx+side*68, hy-66), (hx+side*78, hy-116+ear_wig*side), (hx+side*36, hy-88)], (255, 170, 185, 255))
    ch.ellipse(dr, hx, hy, 100, 92, fur)
    ch.ellipse(dr, hx, hy+34, 58, 42, cream)          # muzzle area
    for i, dx in enumerate((-34, 0, 34)):              # forehead stripes
        ch.line(dr, [(hx+dx, hy-88), (hx+dx*0.8, hy-62)], dark, 9)
    bl = blink(t, 0.4)
    for side in (-1, 1):
        ch.ellipse(dr, hx+side*40, hy-16, 13, 17*bl, (45, 30, 25, 255))
        if bl > 0.5:
            ch.ellipse(dr, hx+side*40-4, hy-23, 4.5, 4.5, (255, 255, 255, 255))
        ch.ellipse(dr, hx+side*68, hy+26, 17, 11, (255, 150, 150, 160))  # cheek
    ch.poly(dr, [(hx-11, hy+18), (hx+11, hy+18), (hx, hy+32)], (230, 90, 110, 255))  # nose
    pts = [(hx+26*math.cos(a), hy+30+15*math.sin(a)) for a in np.linspace(0.15*math.pi, 0.85*math.pi, 20)]
    dr.line([ch.p(*q) for q in pts], fill=(90, 45, 30, 255), width=int(s(6)))
    for side in (-1, 1):                               # whiskers
        for k, dy in enumerate((-4, 10, 24)):
            ch.line(dr, [(hx+side*52, hy+22+dy*0.4), (hx+side*122, hy+12+dy)], (255, 255, 255, 210), 4)
    return ch

def draw_dog(dr, t, beat):
    jump_env = 1.0 + 0.55*smooth(7.9, 8.6, t)
    air = abs(math.sin(math.pi*beat+0.35))
    ch = Char(542, 1058, 30*air*jump_env, -0.10*math.sin(math.pi*beat),
              0.93+0.09*air, -20*math.sin(math.pi*beat))
    fur, cream, brown = (250, 222, 178, 255), (255, 246, 230, 255), (146, 92, 52, 255)
    wag = math.sin(2*math.pi*beat*2.0)
    tail = [(62, -190), (126, -228+26*wag), (150+22*wag, -308+36*wag)]
    ch.line(dr, tail, brown, 30)
    ch.ellipse(dr, tail[-1][0], tail[-1][1], 17, 17, cream)
    draw_limbs(dr, ch, t, beat+0.5, True, fur, cream)   # half-beat offset steps
    ch.ellipse(dr, 0, -262, 90, 128, fur)
    ch.ellipse(dr, 0, -228, 56, 88, cream)
    ch.ellipse(dr, -46, -318, 30, 40, brown, rot=0.4)   # patch
    # collar
    pts = [(66*math.cos(a), -372+30*math.sin(a)) for a in np.linspace(0.05*math.pi, 0.95*math.pi, 24)]
    dr.line([ch.p(*q) for q in pts], fill=(225, 60, 80, 255), width=int(s(17)))
    ch.ellipse(dr, 0, -330, 14, 14, (255, 205, 70, 255))
    # head
    hb = 10*math.sin(2*math.pi*beat+2.2)
    hx, hy = -12*math.sin(math.pi*beat), -468+hb
    flop = 16*math.sin(2*math.pi*beat+1.4)
    for side in (-1, 1):                                # floppy ears
        ex, ey = hx+side*88, hy-6+flop*side*0.4
        ch.ellipse(dr, ex, ey, 34, 78, brown, rot=side*(0.42+0.14*math.sin(2*math.pi*beat)))
    ch.ellipse(dr, hx, hy, 100, 92, fur)
    ch.ellipse(dr, hx+44, hy-38, 36, 34, brown)         # eye patch
    ch.ellipse(dr, hx, hy+36, 60, 44, cream)            # snout
    bl = blink(t, 1.7)
    for side in (-1, 1):
        ch.ellipse(dr, hx+side*40, hy-16, 13, 17*bl, (45, 30, 25, 255))
        if bl > 0.5:
            ch.ellipse(dr, hx+side*40-4, hy-23, 4.5, 4.5, (255, 255, 255, 255))
        ch.ellipse(dr, hx+side*70, hy+28, 16, 11, (255, 150, 150, 150))
    ch.ellipse(dr, hx, hy+18, 21, 15, (60, 40, 40, 255))          # nose
    tongue = 16+9*(0.5+0.5*math.sin(2*math.pi*beat))
    ch.ellipse(dr, hx+16, hy+52+tongue*0.4, 17, tongue, (248, 130, 155, 255))
    pts = [(hx-34+30*math.cos(a), hy+34+14*math.sin(a)) for a in np.linspace(0.1*math.pi, 0.9*math.pi, 20)]
    dr.line([ch.p(*q) for q in pts], fill=(90, 55, 35, 255), width=int(s(6)))
    return ch

# ---------- floating notes & confetti (deterministic, continuous) ----------
NOTES = [(90, 420, 0.0, (255, 209, 102)), (640, 380, 1.3, (6, 214, 160)),
         (360, 300, 2.1, (255, 159, 196)), (150, 640, 3.0, (140, 200, 255)),
         (590, 620, 0.7, (255, 209, 102)), (360, 560, 4.2, (255, 255, 255))]
CONF = []
_rng = np.random.default_rng(11)
for _ in range(90):
    CONF.append((_rng.uniform(0, W), _rng.uniform(0, 1), _rng.uniform(55, 115),
                 _rng.uniform(0, 6.28), _rng.uniform(2.2, 4.5),
                 [(255, 209, 102), (239, 71, 111), (6, 214, 160), (90, 180, 255), (255, 159, 67)][int(_rng.integers(0, 5))]))

def draw_overlay(dr, t):
    # spotlights, slow sweep
    for i, (x0, col) in enumerate([(90, (255, 220, 150)), (630, (150, 220, 255))]):
        sway = 130*math.sin(2*math.pi*t/5 + i*math.pi)
        dr.polygon([(s(x0), s(255)), (s(360+sway-190), s(1060)), (s(360+sway+190), s(1060))],
                   fill=col+(26,))
    # disco ball
    cx, cy, r = 360, 262, 52
    dr.line([(s(cx), s(120)), (s(cx), s(cy-r))], fill=(255, 255, 255, 160), width=int(s(3)))
    dr.ellipse([s(cx-r), s(cy-r), s(cx+r), s(cy+r)], fill=(205, 215, 245, 255))
    for k in range(-2, 3):
        yy = cy + k*20
        half = math.sqrt(max(0, r*r-(k*20)**2))
        dr.line([(s(cx-half), s(yy)), (s(cx+half), s(yy))], fill=(140, 155, 205, 255), width=int(s(2.5)))
        off = (t*26 + k*17) % 34 - 17
        xx = cx + off
        half = math.sqrt(max(0, r*r-off*off))
        dr.line([(s(xx), s(cy-half)), (s(xx), s(cy+half))], fill=(140, 155, 205, 255), width=int(s(2.5)))
    for k in range(8):  # sparkles
        a = t*1.4 + k*math.pi/4
        x, y = cx+78*math.cos(a), cy+62*math.sin(a)
        rr = 5+3*math.sin(t*4+k)
        dr.line([(s(x-rr), s(y)), (s(x+rr), s(y))], fill=(255, 245, 190, 220), width=int(s(3)))
        dr.line([(s(x), s(y-rr)), (s(x), s(y+rr))], fill=(255, 245, 190, 220), width=int(s(3)))
    # musical notes drifting up
    fnt = ImageFont.truetype(FONT, int(s(52)))
    for x, y, off, col in NOTES:
        yy = y - ((t*38+off*90) % 260)
        xx = x + 16*math.sin(t*1.6+off)
        alpha = int(215*smooth(0, 60, y-yy)*smooth(260, 190, y-yy)) if y-yy < 260 else 0
        dr.text((s(xx), s(yy)), "♪", font=fnt, fill=col+(max(alpha, 0),), anchor="mm")
    # confetti, denser in the finale
    finale = smooth(7.9, 8.6, t)
    for x, f0, speed, ph, spin, col in CONF:
        yy = ((f0*H + t*speed) % (H+60)) - 30
        xx = x + 26*math.sin(t*spin+ph)
        a = t*spin*2+ph
        w2, h2 = 8*abs(math.cos(a))+2, 11
        alpha = int(85+150*finale)
        dr.polygon([(s(xx-w2), s(yy-h2)), (s(xx+w2), s(yy-h2*0.4)),
                    (s(xx+w2), s(yy+h2)), (s(xx-w2), s(yy+h2*0.4))], fill=col+(alpha,))

def render(t):
    img = BG.copy()
    dr = ImageDraw.Draw(img, "RGBA")
    beat = t*2.0                      # 120 BPM
    # shadows shrink as they jump
    for cx, off in [(178, 0.0), (542, 0.35)]:
        air = abs(math.sin(math.pi*beat+off))
        rx = 128-34*air
        dr.ellipse([s(cx-rx), s(1032), s(cx+rx), s(1072)], fill=(25, 8, 45, int(120-45*air)))
    draw_overlay(dr, t)
    draw_cat(dr, t, beat)
    draw_dog(dr, t, beat)
    # gentle fade in/out
    fade = min(smooth(0, 0.35, t), smooth(DUR, DUR-0.4, t))
    if fade < 1:
        img = Image.blend(Image.new("RGB", (SW, SH), (20, 10, 40)), img, fade)
    return img.resize((W, H), Image.LANCZOS)

# ---------- music: synthesized 120 BPM pop loop ----------
def make_music(path):
    sr = 44100
    n = int(sr*DUR)
    x = np.zeros(n, dtype=np.float64)
    tt = np.arange(n)/sr
    def add(start, dur, sig):
        i0, i1 = int(start*sr), min(n, int((start+dur)*sr))
        if i0 < n:
            x[i0:i1] += sig[:i1-i0]
    def tone(freq, dur, vol, kind="sine"):
        u = np.arange(int(dur*sr))/sr
        env = np.exp(-u*7)*(1-np.exp(-u*90))
        w = np.sin(2*np.pi*freq*u)
        if kind == "bright":
            w = w + 0.35*np.sin(4*np.pi*freq*u) + 0.12*np.sin(6*np.pi*freq*u)
        return vol*env*w
    rng = np.random.default_rng(3)
    chords = [(130.81, 261.63), (98.0, 246.94), (110.0, 261.63), (87.31, 220.0)]  # C G Am F
    melody = [523.25, 659.25, 783.99, 659.25, 587.33, 783.99, 880.0, 783.99,
              659.25, 523.25, 659.25, 783.99, 698.46, 659.25, 587.33, 523.25]
    for beat_i in range(20):                       # 20 beats = 10 s
        bt = beat_i*0.5
        u = np.arange(int(0.24*sr))/sr             # kick
        add(bt, 0.24, 0.85*np.sin(2*np.pi*(120*np.exp(-u*22)+45)*u)*np.exp(-u*13))
        if beat_i % 2 == 1:                        # clap
            add(bt, 0.16, 0.30*rng.standard_normal(int(0.16*sr))*np.exp(-np.arange(int(0.16*sr))/sr*28))
        root, third = chords[(beat_i//2) % 4]
        add(bt, 0.46, tone(root, 0.46, 0.42))      # bass
        add(bt+0.25, 0.22, tone(root*2, 0.22, 0.16))
        add(bt, 0.44, tone(melody[beat_i % 16], 0.44, 0.30, "bright"))
        add(bt+0.25, 0.05, 0.10*rng.standard_normal(int(0.05*sr))*np.exp(-np.arange(int(0.05*sr))/sr*70))  # hat
    x *= 0.9/max(1e-6, np.abs(x).max())
    x *= np.minimum(1, np.minimum(tt/0.25, (DUR-tt)/0.5))
    pcm = (np.clip(x, -1, 1)*32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())

def main():
    if "--preview" in sys.argv:
        frames = [render(t) for t in (0.25, 1.25, 3.75, 6.75, 9.0)]
        sheet = Image.new("RGB", (W*5//2, H//2), (20, 10, 40))
        for i, fr in enumerate(frames):
            sheet.paste(fr.resize((W//2, H//2)), (i*W//2, 0))
        sheet.save(os.path.join(OUT, "preview.jpg"), quality=90)
        frames[4].save(os.path.join(OUT, "preview_finale.jpg"), quality=92)
        print("preview done")
        return
    wav = os.path.join(OUT, "music.wav")
    make_music(wav)
    out = os.path.join(OUT, "cho_meo_nhay_mua_60fps.mp4")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-g", "9999", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest",
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(int(FPS*DUR)):
        proc.stdin.write(render(i/FPS).tobytes())
        if i % 120 == 0:
            print(f"frame {i}/{int(FPS*DUR)}", flush=True)
    proc.stdin.close(); proc.wait()
    print("done", out, proc.returncode)

if __name__ == "__main__":
    main()
