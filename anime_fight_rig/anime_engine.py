#!/usr/bin/env python3
"""Reusable anime engine (from v04_ik_test).

Layers:
  Character  - parts-sheet rigs from rig_fight (swap sheet = swap character)
  Motion     - parameterized primitives, IK hands/feet, foot planting,
               COM gravity arcs, anticipation/strike/recovery timing
  Scene      - choreography as data: [(start, primitive, params), ...]
  Stage      - diagonal 2.5D projection, parallax snow bg, camera, effects
Render: 720x1280 60fps. New clip = new SCENE script, engine unchanged.
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw
import rig_fight as R

W, H, FPS, DUR = 720, 1280, 60, 12.0
ROOT = R.ROOT

# ---------------- IK (from v04) ----------------
def solve_ik(S, T, L1, L2, kind):
    vf, vu = T[0]-S[0], T[1]-S[1]
    d = min(L1+L2-2, max(24.0, math.hypot(vf, vu)))
    theta_t = math.degrees(math.atan2(vf, -vu))
    a1 = math.degrees(math.acos(max(-1, min(1, (L1*L1+d*d-L2*L2)/(2*L1*d)))))
    best = None
    for sgn in (1, -1):
        th1 = theta_t + sgn*a1
        ef = S[0] + L1*math.sin(math.radians(th1))
        eu = S[1] - L1*math.cos(math.radians(th1))
        th2 = math.degrees(math.atan2(T[0]-ef, -(T[1]-eu)))
        score = (eu - 0.35*ef) if kind == "arm" else (-ef + 0.15*abs(eu-T[1]))
        if best is None or score < best[0]:
            best = (score, th1, th2)
    return best[1], best[2]

def build_pose(st):
    f = st["f"]
    pose = dict(R.BASE)
    pose.update(x=st["x"], y=st["y"], f=f, lean=st["lean"], rot=st["rot"],
                squash=st["squash"], head=st["lean"]*0.3)
    ua, fa = solve_ik((16,160), (st["hnf"], st["hnu"]), R.SEG["ua"], R.SEG["fa"], "arm")
    uaf, faf = solve_ik((-10,154), (st["hff"], st["hfu"]), R.SEG["ua"], R.SEG["fa"], "arm")
    fn = (f*(st["fnx"]-st["x"]), st["y"]-st["fny"])
    ff = (f*(st["ffx"]-st["x"]), st["y"]-st["ffy"])
    th, sh = solve_ik((10,-4), fn, R.SEG["th"], R.SEG["sh"], "leg")
    thf, shf = solve_ik((-12,-2), ff, R.SEG["th"], R.SEG["sh"], "leg")
    pose.update(ua_n=ua, fa_n=fa, ua_f=uaf, fa_f=faf, th_n=th, sh_n=sh,
                th_f=thf, sh_f=shf, weap=st["wth"]-fa)
    return pose

# ---------------- motion primitives ----------------
# Keyframe fields relative to primitive start, forward = facing direction:
# dt, ease, dx (root travel fwd), y (hip), lean, hand near/far (fwd,up),
# foot near/far (fwd offset from start root, world y), wth, squash, rot
GUARD = dict(dx=0, y=792, lean=8, hnf=72, hnu=122, hff=28, hfu=68,
             fnf=50, fny=1055, fff=-46, ffy=1055, wth=160, squash=1.0, rot=0)
def pk(dt, ease="smooth", **kw):
    d = dict(GUARD); d.update(kw); d.update(dt=dt, ease=ease); return d

# each primitive: (duration, [keys], end_dx)
PRIMITIVES = {
 "idle": (0.7, [pk(0), pk(0.35, y=796, lean=6, hnf=66, hnu=118), pk(0.7)], 0),
 "dash_slash": (0.85, [
    pk(0), pk(0.32, "in", dx=-14, y=840, lean=-9, hnf=-58, hnu=188, hff=72, hfu=58,
       fff=-58, wth=208, squash=0.92),
    pk(0.58, "snap", dx=150, y=804, lean=34, hnf=142, hnu=96, hff=-72, hfu=38,
       fnf=212, fff=108, ffy=1012, wth=24),
    pk(0.72, "out", dx=164, y=820, lean=27, hnf=136, hnu=52, hff=-50, hfu=30,
       fnf=212, fff=118, wth=-6, squash=0.94),
    pk(0.85, dx=150, y=800, lean=12, hnf=82, hnu=120, fnf=200, fff=104, wth=118)], 150),
 "block": (0.8, [
    pk(0), pk(0.22, "in", dx=-8, y=806, lean=4, hnf=58, hnu=146, hff=70, hfu=126, wth=150),
    pk(0.40, "snap", dx=-26, y=824, lean=-6, hnf=72, hnu=148, hff=80, hfu=134,
       fnf=42, fff=-62, wth=164, squash=0.93),
    pk(0.8, dx=-20, y=798, lean=8, fnf=44, fff=-56)], -20),
 "punch": (0.8, [
    pk(0), pk(0.34, "in", dx=-16, y=848, lean=22, hnf=-50, hnu=74, hff=72, hfu=122,
       wth=96, squash=0.91),
    pk(0.60, "snap", dx=72, y=804, lean=35, hnf=154, hnu=130, hff=-78, hfu=42,
       fnf=118, fff=28, ffy=1014, wth=82),
    pk(0.8, dx=58, y=800, lean=14, hnf=92, hnu=118, fnf=106, fff=14, wth=90)], 58),
 "spin_kick": (0.95, [
    pk(0), pk(0.34, "in", dx=-6, y=796, lean=-7, hnf=-42, hnu=92, hff=62, hfu=112,
       fnf=-18, fny=902, fff=-52, wth=92),
    pk(0.62, "snap", dx=20, y=788, lean=-19, hnf=-84, hnu=68, hff=84, hfu=124,
       fnf=172, fny=700, fff=-48, wth=68),
    pk(0.80, "out", dx=6, y=800, lean=-4, hnf=-20, hnu=96, hff=50, hfu=100,
       fnf=40, fny=948, fff=-46, wth=90),
    pk(0.95, dx=0, y=798, lean=8)], 0),
 "sweep": (1.05, [
    pk(0), pk(0.36, "in", dx=-4, y=856, lean=28, hnf=-60, hnu=44, hff=60, hfu=90,
       wth=60, squash=0.90),
    pk(0.66, "snap", dx=34, y=864, lean=38, hnf=-88, hnu=30, hff=84, hfu=70,
       fnf=168, fny=1042, fff=-58, wth=40),
    pk(0.88, "out", dx=16, y=850, lean=26, hnf=-40, hnu=52, fnf=140, fny=1048, fff=-52, wth=56),
    pk(1.05, dx=4, y=800, lean=10)], 4),
 "jump_over": (1.1, [
    pk(0), pk(0.30, "in", dx=-8, y=844, lean=17, hnf=42, hnu=82, wth=108, squash=0.90),
    pk(0.62, "out", dx=-58, y=596, lean=21, rot=-16, hnf=92, hnu=152, hff=-40, hfu=70,
       fnf=8, fny=818, fff=-84, ffy=862, wth=142),
    pk(0.90, dx=-84, y=724, lean=14, hnf=80, hnu=122, fnf=-24, fny=982, fff=-116, ffy=1012, wth=124),
    pk(1.02, "snap", dx=-92, y=850, lean=18, hnf=58, hnu=90, fnf=-38, fff=-142, wth=108, squash=0.85),
    pk(1.1, dx=-92, y=800, lean=10, fnf=-42, fff=-138, wth=150)], -92),
 "charge": (1.3, [
    pk(0), pk(0.45, "in", dx=-10, y=830, lean=18, hnf=-30, hnu=66, hff=-24, hfu=60,
       fnf=58, fff=-60, wth=120, squash=0.93),
    pk(0.95, dx=-6, y=818, lean=14, hnf=-46, hnu=96, hff=-38, hfu=88,
       fnf=58, fff=-60, wth=150, squash=0.95),
    pk(1.3, dx=0, y=806, lean=10, hnf=30, hnu=110, hff=20, hfu=96, wth=170)], 0),
 "blast": (0.65, [
    pk(0, y=806, lean=10, hnf=30, hnu=110, hff=20, hfu=96, wth=170),
    pk(0.22, "snap", dx=26, y=800, lean=30, hnf=150, hnu=128, hff=128, hfu=112,
       fnf=76, fff=-40, wth=86),
    pk(0.65, dx=10, y=798, lean=12, hnf=84, hnu=118, fnf=62, fff=-44, wth=120)], 10),
 "teleport_strike": (0.8, [
    pk(0), pk(0.20, "in", dx=-6, y=820, lean=20, hnf=-40, hnu=150, wth=190, squash=0.92),
    pk(0.34, "snap", dx=176, y=792, lean=26, hnf=120, hnu=168, hff=-60, hfu=60,
       fnf=226, fff=132, ffy=1006, wth=96),
    pk(0.52, "snap", dx=196, y=812, lean=32, hnf=146, hnu=84, hff=-70, hfu=36,
       fnf=246, fff=150, wth=18),
    pk(0.8, dx=186, y=800, lean=12, hnf=84, hnu=118, fnf=236, fff=140, wth=112)], 186),
 "knockback": (0.8, [
    pk(0), pk(0.26, "snap", dx=-86, y=760, lean=-24, rot=-12, hnf=-70, hnu=150, hff=-50, hfu=110,
       fnf=-30, fny=960, fff=-110, ffy=990, wth=170),
    pk(0.52, dx=-122, y=848, lean=16, hnf=52, hnu=88, fnf=-70, fff=-168, wth=104, squash=0.86),
    pk(0.8, dx=-118, y=798, lean=10, fnf=-66, fff=-162, wth=150)], -118),
 "settle": (0.9, [pk(0, y=806, lean=12), pk(0.45, "out", y=792, lean=9), pk(0.9, y=794, lean=8)], 0),
}

def compose(events, start_x, f, wth_guard):
    """events: [(start, primitive_name)] -> keyframe list for R.sample."""
    keys = []
    cur_x = start_x
    for ev in events:
        start, name = ev[0], ev[1]
        dx_scale = ev[2] if len(ev) > 2 else 1.0
        dur, pkeys, end_dx = PRIMITIVES[name]
        end_dx = end_dx * dx_scale
        for k in pkeys:
            st = dict(f=f, t=start+k["dt"], ease=k["ease"],
                      x=cur_x + f*k["dx"]*dx_scale, y=k["y"], lean=k["lean"], rot=k["rot"],
                      squash=k["squash"], hnf=k["hnf"], hnu=k["hnu"],
                      hff=k["hff"], hfu=k["hfu"],
                      fnx=cur_x + f*k["fnf"]*dx_scale, fny=k["fny"],
                      ffx=cur_x + f*k["fff"]*dx_scale, ffy=k["ffy"],
                      wth=k["wth"] if name not in ("idle", "settle") else wth_guard)
            if keys and abs(st["t"]-keys[-1]["t"]) < 1e-6:
                keys[-1] = st
            else:
                keys.append(st)
        cur_x += f*end_dx
    return keys

# ---------------- scene script (data, not code) ----------------
SCENE_A = [(0.0,"idle"), (0.7,"dash_slash",0.85), (1.55,"block"), (2.35,"spin_kick"),
           (3.3,"jump_over"), (4.4,"charge"), (5.7,"blast"), (6.35,"teleport_strike",0.55),
           (7.15,"block"), (7.95,"dash_slash",0.7), (8.8,"knockback",1.15), (9.6,"charge"),
           (10.9,"dash_slash",0.55), (11.75,"settle")]
SCENE_B = [(0.0,"idle"), (0.7,"block"), (1.55,"punch",0.8), (2.35,"block"),
           (3.3,"sweep"), (4.4,"charge"), (5.7,"blast"), (6.35,"block"),
           (7.15,"punch",0.8), (7.95,"block"), (8.8,"spin_kick"), (9.6,"charge"),
           (10.9,"dash_slash",0.55), (11.75,"settle")]
KEYS_A = compose(SCENE_A, 188, 1, 172)
KEYS_B = compose(SCENE_B, 538, -1, 38)
CAM = [(0,360,765,0.95),(0.8,360,758,1.05),(1.4,405,732,1.28),(2.4,400,728,1.3),
       (3.4,410,720,1.3),(4.6,380,730,1.18),(5.9,365,735,1.3),(6.9,420,725,1.36),
       (8.4,405,730,1.3),(9.6,375,745,1.15),(11.0,390,725,1.38),(12,365,765,1.02)]
R.HITS = [(1.30,478,650,(170,230,255),1.0),(2.17,368,668,(255,190,110),1.0),
          (2.99,492,716,(200,235,255),0.95),(3.98,330,1002,(255,255,255),0.7),
          (6.02,366,664,(190,225,255),1.05),(6.89,500,650,(170,230,255),1.0),
          (7.77,372,668,(255,190,110),1.0),(8.55,486,650,(170,230,255),1.0),
          (9.44,300,720,(255,170,120),0.95),(11.50,392,648,(220,240,255),1.1)]
R.SLASHES = [(1.10,1.42,420,648,200,-122,56,(150,220,255),17),
             (2.62,2.98,392,742,186,150,-24,(150,220,255),14),
             (3.72,4.05,420,982,176,168,18,(255,120,85),13),
             (6.62,6.94,448,648,205,-118,60,(150,220,255),17),
             (8.30,8.62,432,648,200,-122,56,(150,220,255),16),
             (11.28,11.62,392,646,215,-124,58,(190,230,255),18)]
ANGLE_KEYS = [(0,1),(0.6,1),(0.75,0),(4.3,0),(4.5,1),(5.6,1),(5.8,0),
              (9.5,0),(9.7,1),(10.8,1),(11.0,0),(11.7,0),(11.9,1),(12,1)]

def sample_cam(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    if t >= CAM[-1][0]: return CAM[-1][1:]
    for i in range(len(CAM)-1):
        a, b = CAM[i], CAM[i+1]
        if a[0] <= t < b[0]:
            p0 = CAM[i-1] if i > 0 else a
            p3 = CAM[i+2] if i+2 < len(CAM) else b
            u = (t-a[0])/(b[0]-a[0])
            vals = [R._cr(p0[j], a[j], b[j], p3[j], u) for j in (1,2,3)]
            vals[2] = min(1.55, max(0.88, vals[2]))
            return tuple(vals)

def angle_mix(t):
    for i in range(len(ANGLE_KEYS)-1):
        a, b = ANGLE_KEYS[i], ANGLE_KEYS[i+1]
        if a[0] <= t < b[0]:
            u = (t-a[0])/(b[0]-a[0]); u = u*u*(3-2*u)
            return a[1]+(b[1]-a[1])*u
    return ANGLE_KEYS[-1][1]

def lane_of(t, who):
    sig = 1/(1+math.exp(-(t-6.7)/0.18))
    lane_a = -0.7 + 1.4*sig
    return lane_a if who == 0 else -lane_a

def render_frame(t):
    te = t
    for ht, hx, hy, col, pw in R.HITS:
        age = t-ht
        if pw >= 0.95 and -0.02 < age < 0.07:
            te -= 0.022*math.sin(math.pi*(age+0.02)/0.09)
    cam = list(sample_cam(te))
    shake = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te-ht
        if 0 <= age < 0.28:
            shake = max(shake, pw*12*(1-age/0.28))
    if shake > 0.2:
        cam[0] += math.sin(te*211)*shake; cam[1] += math.cos(te*179)*shake*0.7
    cam = tuple(cam); cx, cy, zoom = cam
    bg_cx = 360+(cx-360)*0.42; bg_cy = 640+(cy-640)*0.42
    bw, bh = 720/(0.72+0.28*zoom), 1280/(0.72+0.28*zoom)
    sb = 1152/720
    box = [max(0,(bg_cx-bw/2)*sb), max(0,(bg_cy-bh/2)*sb),
           min(1152,(bg_cx+bw/2)*sb), min(2048,(bg_cy+bh/2)*sb)]
    qbox = tuple(int(round(v/4)*4) for v in box)
    if qbox not in R._BG_CACHE:
        if len(R._BG_CACHE) > 240: R._BG_CACHE.clear()
        big = R.BG.crop(qbox).resize((820,1458), Image.BILINEAR).convert("RGBA")
        big = big.rotate(-4.5, resample=Image.BILINEAR, expand=False)
        R._BG_CACHE[qbox] = big.crop((50,89,50+W,89+H))
    frame = R._BG_CACHE[qbox].copy()
    streak = Image.new("RGBA", (W,H), (0,0,0,0)); sd = ImageDraw.Draw(streak)
    for i in range(9):
        yy = 985+i*34+((te*14+i*47) % 30)
        sd.line([-60, yy-90, W+60, yy+130], fill=(255,255,255,12), width=2)
    frame.alpha_composite(streak)
    R.draw_snow(frame, t, cam, foreground=False)
    fighters = []
    for who, (keys, char_side, char_3q, tintc) in enumerate([
            (KEYS_A, R.CHAR_A, R.CHAR_A3, R.CHAR_A.conf["color"]),
            (KEYS_B, R.CHAR_B, R.CHAR_B3, R.CHAR_B.conf["color"])]):
        st = R.sample(keys, te)
        prev = R.sample(keys, max(0, te-0.05))
        vx = (st["x"]-prev["x"])/0.05; vy = (st["y"]-prev["y"])/0.05
        lane = lane_of(te, who)
        pose = build_pose(st)
        proj, scale_mul = R.diag_project(pose, lane)
        ground_gy = ((1055+(st["x"]-360)*0.30+lane*26)-cy)*zoom+H/2
        fighters.append(dict(keys=keys, st=st, pose=pose, proj=proj, scale_mul=scale_mul,
                             lane=lane, char_side=char_side, char_3q=char_3q, tint=tintc,
                             vel=(vx*0.88, vy+vx*0.30), ground_gy=ground_gy))
    mix = angle_mix(te)
    def pick(fg): return fg["char_3q"] if mix >= 0.5 else fg["char_side"]
    if any(a <= te <= b for a, b in [(1.05,1.36),(1.9,2.2),(6.55,6.95),(8.3,8.6),(11.25,11.55)]):
        for dt, al in [(0.045,0.16),(0.09,0.09)]:
            if te-dt > 0:
                for fg in fighters:
                    gp, gsm = R.diag_project(build_pose(R.sample(fg["keys"], te-dt)), fg["lane"])
                    R.draw_character(frame, pick(fg), gp, cam, te-dt, alpha=al, tint=fg["tint"],
                                     vel=fg["vel"], scale_mul=gsm, shadow=False)
    for fg in fighters:
        prev_pose = build_pose(R.sample(fg["keys"], max(0, te-0.033)))
        if abs(fg["pose"]["fa_n"]-prev_pose["fa_n"])+abs(fg["pose"]["ua_n"]-prev_pose["ua_n"]) > 13:
            pp, psm = R.diag_project(prev_pose, fg["lane"])
            R.draw_character(frame, pick(fg), pp, cam, te-0.033, alpha=0.17, tint=fg["tint"],
                             vel=fg["vel"], only_arm=True, scale_mul=psm, shadow=False)
    for fg in sorted(fighters, key=lambda d: d["lane"]):
        if mix >= 0.98:
            R.draw_character(frame, fg["char_3q"], fg["proj"], cam, te, vel=fg["vel"],
                             scale_mul=fg["scale_mul"], ground_gy=fg["ground_gy"])
        elif mix <= 0.02:
            R.draw_character(frame, fg["char_side"], fg["proj"], cam, te, vel=fg["vel"],
                             scale_mul=fg["scale_mul"], ground_gy=fg["ground_gy"])
        else:
            pop = 1+0.035*math.sin(math.pi*mix)
            R.draw_character(frame, fg["char_side"], fg["proj"], cam, te, alpha=1-mix, vel=fg["vel"],
                             scale_mul=fg["scale_mul"]*pop, ground_gy=fg["ground_gy"])
            R.draw_character(frame, fg["char_3q"], fg["proj"], cam, te, alpha=mix, vel=fg["vel"],
                             scale_mul=fg["scale_mul"]*pop, shadow=False, ground_gy=fg["ground_gy"])
    # charge aura glow (engine effect)
    if 4.4 <= te <= 6.1 or 9.6 <= te <= 10.9:
        glow = Image.new("RGBA", (W,H), (0,0,0,0)); gd = ImageDraw.Draw(glow)
        for fg, col in [(fighters[0], R.CHAR_A.conf["aura"]), (fighters[1], R.CHAR_B.conf["aura"])]:
            px, py = R.w2s(fg["st"]["x"], fg["st"]["y"]-90, cam)
            r = (95+18*math.sin(te*11))*zoom
            gd.ellipse([px-r, py-r*1.25, px+r, py+r*1.25], fill=col+(30,))
        frame.alpha_composite(glow)
    R.draw_effects(frame, te, cam, [(fighters[0]["pose"], R.CHAR_A.conf["aura"]),
                                    (fighters[1]["pose"], R.CHAR_B.conf["aura"])])
    R.draw_snow(frame, t, cam, foreground=True)
    flash = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te-ht
        if 0 <= age < 0.14 and pw >= 0.95:
            flash = max(flash, (pw-0.55)*0.26*(1-age/0.14))
    if flash > 0.02:
        frame.alpha_composite(Image.new("RGBA", (W,H), (255,255,255,int(255*min(.6,flash)))))
    return frame.convert("RGB")

def _frame_bytes(i):
    return render_frame(i/FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        times = [0.4, 1.3, 2.17, 2.99, 3.9, 5.2, 6.02, 6.89, 8.55, 9.44, 10.4, 11.5]
        thumbs = []
        for t in times:
            im = render_frame(t); im.save(os.path.join(ROOT, "preview", f"engine_{t:.2f}.png"))
            thumbs.append(im.resize((288,512))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*4, 512*3), (20,20,20))
        for i, th in enumerate(thumbs): sheet.paste(th, ((i%4)*288, (i//4)*512))
        sheet.save(os.path.join(ROOT, "preview", "engine_contact.png"))
        print("preview done")
    elif mode == "render":
        R.DUR = DUR
        wav = os.path.join(ROOT, "audio_engine.wav"); R.synth_audio(wav)
        out = os.path.join(ROOT, "clips", "v07_engine_full.mp4")
        cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
               "-r",str(FPS),"-i","-","-i",wav,
               "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",
               "-g","10000","-keyint_min","10000","-sc_threshold","0",
               "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        from multiprocessing import Pool
        total = int(FPS*DUR)
        with Pool(4) as pool:
            for i, raw in enumerate(pool.imap(_frame_bytes, range(total), chunksize=2)):
                proc.stdin.write(raw)
                if i % 60 == 0: print(f"{i}/{total}", flush=True)
        proc.stdin.close(); proc.wait()
        print("rendered", out, proc.returncode)

if __name__ == "__main__":
    main()
