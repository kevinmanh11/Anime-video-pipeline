#!/usr/bin/env python3
"""Motion system v4 prototype: IK end-effector choreography.
Hands/feet/root are keyframed as trajectories; joint angles are solved.
Foot planting, COM arcs, anticipation/strike/recovery timing."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw
import rig_fight as R

W, H, FPS, DUR = 720, 1280, 60, 5.0
ROOT = R.ROOT

# state: root x,y / lean / hand targets (fwd,up rel. hip) / foot targets (world x,y)
# wth = weapon blade angle from straight-down, + toward facing
def K(base, t, ease="smooth", **kw):
    d = dict(base); d.update(kw); d.update(t=t, ease=ease)
    return d

BASE_A = dict(f=1, x=188, y=792, lean=8, rot=0, squash=1.0,
              hnf=72, hnu=122, hff=28, hfu=68, fnx=238, fny=1055, ffx=142, ffy=1055, wth=172)
BASE_B = dict(f=-1, x=538, y=792, lean=8, rot=0, squash=1.0,
              hnf=78, hnu=108, hff=24, hfu=62, fnx=488, fny=1055, ffx=588, ffy=1055, wth=38)

KEYS_A = [
    K(BASE_A, 0.00),
    K(BASE_A, 0.70, x=182, y=796, lean=4, hnf=58, hnu=112, wth=148),
    K(BASE_A, 1.00, "in", x=184, y=840, lean=-9, hnf=-58, hnu=188, hff=72, hfu=58,
      ffx=130, wth=208, squash=0.92),                                            # anticipation crouch
    K(BASE_A, 1.28, "snap", x=338, y=804, lean=34, hnf=140, hnu=96, hff=-72, hfu=38,
      fnx=410, ffx=298, ffy=1012, wth=24),                                       # dash overhead slash
    K(BASE_A, 1.44, "out", x=366, y=820, lean=27, hnf=136, hnu=52, hff=-50, hfu=30,
      fnx=410, ffx=318, wth=-6, squash=0.94),                                    # follow-through
    K(BASE_A, 1.78, x=338, y=800, lean=12, hnf=82, hnu=120, fnx=392, ffx=290, wth=118),
    K(BASE_A, 2.00, "in", x=330, y=812, lean=6, hnf=54, hnu=150, fnx=380, ffx=280, wth=150),
    K(BASE_A, 2.18, "snap", x=316, y=822, lean=-5, hnf=70, hnu=146, hff=66, hfu=128,
      fnx=370, ffx=268, wth=166, squash=0.93),                                   # block punch
    K(BASE_A, 2.52, "in", x=322, y=796, lean=-7, hnf=-42, hnu=92, hff=62, hfu=112,
      fnx=302, fny=902, ffx=276, wth=92),                                        # kick chamber
    K(BASE_A, 2.82, "snap", x=348, y=788, lean=-19, hnf=-84, hnu=68, hff=84, hfu=124,
      fnx=500, fny=700, ffx=280, wth=68),                                        # spin kick extend
    K(BASE_A, 3.06, "out", x=330, y=800, lean=-4, hnf=-20, hnu=96, hff=50, hfu=100,
      fnx=362, fny=948, ffx=282, wth=90),                                        # retract
    K(BASE_A, 3.30, "in", x=320, y=844, lean=17, hnf=42, hnu=82, fnx=370, ffx=280,
      wth=108, squash=0.90),                                                     # jump anticipation
    K(BASE_A, 3.64, "out", x=284, y=598, lean=21, rot=-16, hnf=92, hnu=152, hff=-40, hfu=70,
      fnx=332, fny=818, ffx=238, ffy=862, wth=142),                              # jump apex over sweep
    K(BASE_A, 3.94, x=252, y=724, lean=14, rot=0, hnf=80, hnu=122, fnx=300, fny=982,
      ffx=206, ffy=1012, wth=124),                                               # fall
    K(BASE_A, 4.14, "snap", x=238, y=850, lean=18, hnf=58, hnu=90, fnx=292, ffx=188,
      wth=108, squash=0.85),                                                     # landing compression
    K(BASE_A, 4.48, "out", x=232, y=792, lean=9, fnx=286, ffx=184, wth=166),     # settle straight
    K(BASE_A, 5.00, x=230, y=794, lean=8, fnx=284, ffx=182, wth=170),
]
KEYS_B = [
    K(BASE_B, 0.00),
    K(BASE_B, 0.70, x=544, y=796, lean=10),
    K(BASE_B, 1.00, x=550, y=802, lean=12, hnf=72, hnu=118, wth=48),
    K(BASE_B, 1.28, "snap", x=560, y=812, lean=-3, hnf=98, hnu=156, hff=78, hfu=132,
      fnx=522, ffx=620, wth=152),                                                # dagger block
    K(BASE_B, 1.46, "out", x=586, y=826, lean=-11, hnf=86, hnu=140, fnx=534, ffx=632,
      wth=138, squash=0.93),                                                     # absorb impact
    K(BASE_B, 1.86, "in", x=558, y=850, lean=23, hnf=-48, hnu=74, hff=72, hfu=122,
      fnx=510, ffx=610, wth=96, squash=0.91),                                    # duck + wind punch
    K(BASE_B, 2.18, "snap", x=500, y=804, lean=35, hnf=152, hnu=130, hff=-78, hfu=42,
      fnx=452, ffx=560, ffy=1014, wth=82),                                       # dash punch
    K(BASE_B, 2.36, "out", x=512, y=816, lean=24, hnf=118, hnu=112, fnx=462, ffx=566, wth=70),
    K(BASE_B, 2.58, "in", x=522, y=800, lean=10, hnf=92, hnu=150, hff=88, hfu=146,
      fnx=472, ffx=570, wth=120),                                                # guard vs kick
    K(BASE_B, 2.84, "snap", x=538, y=814, lean=-13, hnf=96, hnu=146, hff=90, hfu=142,
      fnx=488, ffx=586, wth=128, squash=0.93),                                   # block kick, pushed
    K(BASE_B, 3.08, "in", x=532, y=856, lean=29, hnf=-62, hnu=42, hff=60, hfu=90,
      fnx=482, ffx=582, wth=60, squash=0.90),                                    # sweep anticipation
    K(BASE_B, 3.38, "snap", x=498, y=864, lean=38, hnf=-88, hnu=30, hff=84, hfu=70,
      fnx=358, fny=1042, ffx=562, wth=40),                                       # low sweep
    K(BASE_B, 3.66, "out", x=480, y=850, lean=26, hnf=-40, hnu=52, fnx=332, fny=1048,
      ffx=540, wth=56),                                                          # sweep follow
    K(BASE_B, 3.96, x=502, y=810, lean=14, hnf=66, hnu=104, fnx=454, ffx=552, wth=66),
    K(BASE_B, 4.20, x=520, y=796, lean=10, fnx=470, ffx=568),
    K(BASE_B, 4.52, "out", x=530, y=792, lean=8, fnx=480, ffx=580),
    K(BASE_B, 5.00, x=532, y=794, lean=8, fnx=482, ffx=582),
]
CAM = [(0,360,765,0.95),(0.8,360,758,1.05),(1.3,408,732,1.27),(2.2,402,728,1.32),
       (2.85,424,718,1.36),(3.6,382,698,1.2),(4.4,372,758,1.06),(5.0,366,765,1.0)]
R.HITS = [(1.30,492,648,(170,230,255),1.0),(2.20,362,668,(255,190,110),1.0),
          (2.86,500,752,(200,235,255),0.95),(3.40,400,1000,(255,255,255),0.7),
          (4.16,240,1052,(255,255,255),0.75)]
R.SLASHES = [(1.10,1.40,428,648,196,-122,56,(150,220,255),17),
             (2.58,2.92,384,762,182,150,-24,(150,220,255),14),
             (3.14,3.48,424,982,176,168,18,(255,120,85),13)]
ANGLE_KEYS = [(0,1),(0.86,1),(1.0,0),(3.42,0),(3.60,1),(5.0,1)]

def solve_ik(S, T, L1, L2, kind):
    """S,T in (fwd,up). Returns (theta1,theta2) degrees from straight-down."""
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
        if kind == "arm":   # elbow low and back
            score = eu - 0.35*ef
        else:               # knee forward
            score = -ef + 0.15*abs(eu - T[1])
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
    pose.update(ua_n=ua, fa_n=fa, ua_f=uaf, fa_f=faf, th_n=th, sh_n=sh, th_f=thf, sh_f=shf,
                weap=st["wth"]-fa)
    return pose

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
            return a[1] + (b[1]-a[1])*u
    return ANGLE_KEYS[-1][1]

def render_frame(t):
    te = t
    for ht, hx, hy, col, pw in R.HITS:
        if pw >= 0.95:
            age = t - ht
            if -0.02 < age < 0.07:
                te -= 0.022 * math.sin(math.pi*(age+0.02)/0.09)
    cam = list(sample_cam(te))
    shake = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te - ht
        if 0 <= age < 0.28:
            shake = max(shake, pw*12*(1-age/0.28))
    if shake > 0.2:
        cam[0] += math.sin(te*211)*shake; cam[1] += math.cos(te*179)*shake*0.7
    cam = tuple(cam); cx, cy, zoom = cam
    bg_cx = 360 + (cx-360)*0.42; bg_cy = 640 + (cy-640)*0.42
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
        yy = 985 + i*34 + ((te*14 + i*47) % 30)
        sd.line([-60, yy-90, W+60, yy+130], fill=(255,255,255,12), width=2)
    frame.alpha_composite(streak)
    R.draw_snow(frame, t, cam, foreground=False)
    fighters = []
    for who, (keys, char_side, char_3q, tintc) in enumerate([
            (KEYS_A, R.CHAR_A, R.CHAR_A3, (110,200,255)),
            (KEYS_B, R.CHAR_B, R.CHAR_B3, (255,100,75))]):
        st = R.sample(keys, te)
        prev = R.sample(keys, max(0, te-0.05))
        vx = (st["x"]-prev["x"])/0.05; vy = (st["y"]-prev["y"])/0.05
        lane = -0.7 if who == 0 else 0.7
        pose = build_pose(st)
        proj, scale_mul = R.diag_project(pose, lane)
        ground_gy = ((1055 + (st["x"]-360)*0.30 + lane*26) - cy)*zoom + H/2
        fighters.append(dict(keys=keys, st=st, pose=pose, proj=proj, scale_mul=scale_mul,
                             lane=lane, char_side=char_side, char_3q=char_3q, tint=tintc,
                             vel=(vx*0.88, vy+vx*0.30), ground_gy=ground_gy))
    mix = angle_mix(te)
    def pick(fg): return fg["char_3q"] if mix >= 0.5 else fg["char_side"]
    # afterimage during dash / punch / kick
    if any(a <= te <= b for a, b in [(1.05,1.34),(1.95,2.24),(2.6,2.9),(3.2,3.5)]):
        for dt, al in [(0.045,0.16),(0.09,0.09)]:
            if te-dt > 0:
                for fg in fighters:
                    gp, gsm = R.diag_project(build_pose(R.sample(fg["keys"], te-dt)), fg["lane"])
                    R.draw_character(frame, pick(fg), gp, cam, te-dt, alpha=al, tint=fg["tint"],
                                     vel=fg["vel"], scale_mul=gsm, shadow=False)
    for fg in fighters:  # arm smear
        prev_pose = build_pose(R.sample(fg["keys"], max(0, te-0.033)))
        if abs(fg["pose"]["fa_n"]-prev_pose["fa_n"]) + abs(fg["pose"]["ua_n"]-prev_pose["ua_n"]) > 13:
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
            pop = 1 + 0.035*math.sin(math.pi*mix)
            R.draw_character(frame, fg["char_side"], fg["proj"], cam, te, alpha=1-mix, vel=fg["vel"],
                             scale_mul=fg["scale_mul"]*pop, ground_gy=fg["ground_gy"])
            R.draw_character(frame, fg["char_3q"], fg["proj"], cam, te, alpha=mix, vel=fg["vel"],
                             scale_mul=fg["scale_mul"]*pop, shadow=False, ground_gy=fg["ground_gy"])
    raw_a = dict(fighters[0]["pose"]); raw_b = dict(fighters[1]["pose"])
    R.draw_effects(frame, te, cam, [(raw_a, R.CHAR_A.conf["aura"]), (raw_b, R.CHAR_B.conf["aura"])])
    R.draw_snow(frame, t, cam, foreground=True)
    flash = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te - ht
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
        times = [0.4, 1.0, 1.28, 1.86, 2.18, 2.82, 3.38, 3.64, 4.14, 4.7]
        thumbs = []
        for t in times:
            im = render_frame(t); im.save(os.path.join(ROOT, "preview", f"motion_{t:.2f}.png"))
            thumbs.append(im.resize((288,512))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*5, 512*2), (20,20,20))
        for i, th in enumerate(thumbs): sheet.paste(th, ((i%5)*288, (i//5)*512))
        sheet.save(os.path.join(ROOT, "preview", "motion_contact.png"))
        seq = [render_frame(0.82 + i*0.06).resize((216,384)) for i in range(13)]
        strip = Image.new("RGB", (216*13, 384), (20,20,20))
        for i, im in enumerate(seq): strip.paste(im, (i*216, 0))
        strip.save(os.path.join(ROOT, "preview", "motion_seq_slash.png"))
        seq2 = [render_frame(2.42 + i*0.07).resize((216,384)) for i in range(13)]
        strip2 = Image.new("RGB", (216*13, 384), (20,20,20))
        for i, im in enumerate(seq2): strip2.paste(im, (i*216, 0))
        strip2.save(os.path.join(ROOT, "preview", "motion_seq_kick.png"))
        print("preview done")
    elif mode == "render":
        R.DUR = DUR
        wav = os.path.join(ROOT, "audio_motion_test.wav"); R.synth_audio(wav)
        out = os.path.join(ROOT, "motion_test_ik_60fps.mp4")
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
