#!/usr/bin/env python3
"""Motion reference v5: CMU mocap (swordplay + punching/kicking) retargeted
onto the anime rig. Real human timing/weight, code-only rig rendering.
Data: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu),
BVH conversion mirror github.com/una-dinosauria/cmu-mocap."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import median_filter, gaussian_filter1d
import rig_fight as R
from bvh import load

W, H, FPS = 720, 1280, 60
SPEED = 1.12            # slight anime time compression
SEG_DUR = 6.0
DUR = SEG_DUR / SPEED
ROOT = R.ROOT

CLIPS = {
    # who: file, start, proj_deg, mirror, near_side, base_x, weapon_offset
    "A": dict(file="02_08", t0=3.9, proj=85, mirror=1, near="Left", base_x=212, woff=-48),
    "B": dict(file="143_24", t0=2.0, proj=165, mirror=-1, near="Left", base_x=512, woff=-30),
}

def prep_clip(cfg):
    pos, ft = load(os.path.join(ROOT, "mocap", cfg["file"] + ".bvh"))
    i0 = int(cfg["t0"]/ft); i1 = i0 + int(SEG_DUR/ft)
    a = math.radians(cfg["proj"])
    leg = (np.linalg.norm(pos["LeftUpLeg"][0]-pos["LeftLeg"][0]) +
           np.linalg.norm(pos["LeftLeg"][0]-pos["LeftFoot"][0]))
    px = 252.0 / leg                       # scene px per mocap unit
    joints = {}
    for name, arr in pos.items():
        seg = arr[i0:i1].astype(float)
        seg = median_filter(seg, size=(5, 1), mode="nearest")      # despike pops
        seg = gaussian_filter1d(seg, sigma=1.1, axis=0, mode="nearest")
        u = (seg[:, 0]*math.cos(a) + seg[:, 2]*math.sin(a)) * cfg["mirror"]
        joints[name] = np.stack([u, seg[:, 1]], axis=1)            # (fwd-ish u, up y)
    hips_u = joints["Hips"][:, 0]
    ground_y = np.percentile(np.minimum(joints["LeftFoot"][:, 1],
                                        joints["RightFoot"][:, 1]), 2)
    return dict(joints=joints, ft=ft, px=px, hips_u0=np.median(hips_u),
                ground_y=ground_y, cfg=cfg)

PREPPED = {k: prep_clip(v) for k, v in CLIPS.items()}

def _seg_theta(p_from, p_to, f):
    """Angle from straight-down, + toward facing.
    Joints u is screen-space (already mirrored for display); facing-relative
    component is du*f. (Bug fix: previously du was used raw, so the mirrored
    character's limbs bent backwards -- broken-bone look.)"""
    du = (p_to[0]-p_from[0]) * f
    dv_up = (p_to[1]-p_from[1])
    return math.degrees(math.atan2(du, -dv_up))

def pose_at(who, t):
    """t in clip seconds (already speed-scaled by caller)."""
    P = PREPPED[who]; cfg = P["cfg"]; J = P["joints"]
    fi = min(len(J["Hips"])-1, max(0, int(t/P["ft"])))
    def j(name): return J[name][fi]
    near, far = cfg["near"], ("Right" if cfg["near"] == "Left" else "Left")
    f = 1 if who == "A" else -1
    hips = j("Hips")
    x = cfg["base_x"] + (hips[0]-P["hips_u0"]) * P["px"] * 0.62
    y = 1055 - (hips[1]-P["ground_y"]) * P["px"]
    y = min(880, max(560, y))
    neck, spine = j("Neck"), j("Spine1")
    lean = math.degrees(math.atan2((neck[0]-hips[0])*f, neck[1]-hips[1]))
    lean = min(42, max(-30, lean*1.15))
    pose = dict(R.BASE)
    pose.update(x=x, y=y, f=f, lean=lean, rot=0, squash=1.0, head=lean*0.35)
    pose["ua_n"] = _seg_theta(j(near+"Arm"), j(near+"ForeArm"), f)
    pose["fa_n"] = _seg_theta(j(near+"ForeArm"), j(near+"Hand"), f)
    pose["ua_f"] = _seg_theta(j(far+"Arm"), j(far+"ForeArm"), f)
    pose["fa_f"] = _seg_theta(j(far+"ForeArm"), j(far+"Hand"), f)
    pose["th_n"] = _seg_theta(j(near+"UpLeg"), j(near+"Leg"), f)
    pose["sh_n"] = _seg_theta(j(near+"Leg"), j(near+"Foot"), f)
    pose["th_f"] = _seg_theta(j(far+"UpLeg"), j(far+"Leg"), f)
    pose["sh_f"] = _seg_theta(j(far+"Leg"), j(far+"Foot"), f)
    def clamp_bend(parent, child, lo, hi):
        d = (child-parent+180) % 360 - 180
        return parent + min(hi, max(lo, d))
    pose["fa_n"] = clamp_bend(pose["ua_n"], pose["fa_n"], -8, 155)   # elbow
    pose["fa_f"] = clamp_bend(pose["ua_f"], pose["fa_f"], -8, 155)
    pose["sh_n"] = clamp_bend(pose["th_n"], pose["sh_n"], -155, 8)   # knee
    pose["sh_f"] = clamp_bend(pose["th_f"], pose["sh_f"], -155, 8)
    pose["weap"] = cfg["woff"]     # blade theta = fa_n + weap in draw_character
    return pose

# --- detect strike moments from near-hand speed for effects/audio ---
def strike_times(who):
    P = PREPPED[who]; cfg = P["cfg"]
    hand = P["joints"][cfg["near"]+"Hand"]
    v = np.linalg.norm(np.diff(hand, axis=0), axis=1) / P["ft"] * P["px"]  # px/s
    v = gaussian_filter1d(v, 3)
    times = []
    for i in range(10, len(v)-10):
        if v[i] > 360 and v[i] == v[i-10:i+11].max():
            tc = i*P["ft"]/SPEED
            if not times or tc-times[-1] > 0.45:
                times.append(tc)
    return times

HITS = []
SLASHES = []
for tc in strike_times("A"):
    HITS.append((tc, 372, 652, (170, 230, 255), 1.0))
    SLASHES.append((max(0, tc-0.16), tc+0.10, 330, 652, 205, -118, 58, (150, 220, 255), 16))
for tc in strike_times("B"):
    HITS.append((tc, 356, 668, (255, 190, 110), 0.95))
R.HITS = sorted(HITS)
R.SLASHES = SLASHES

def render_frame(t):
    te = t
    for ht, hx, hy, col, pw in R.HITS:
        age = t-ht
        if -0.02 < age < 0.07:
            te -= 0.02*math.sin(math.pi*(age+0.02)/0.09)
    zoom = 1.02 + 0.20*min(1, te/1.2) - 0.10*max(0, (te-4.4)/1.0)
    cam = [362, 748, zoom]
    shake = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te-ht
        if 0 <= age < 0.26:
            shake = max(shake, pw*11*(1-age/0.26))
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
    for who, char, tintc, lane in [("A", R.CHAR_A, (110,200,255), -0.7),
                                   ("B", R.CHAR_B, (255,100,75), 0.7)]:
        pose = pose_at(who, te*SPEED)
        prev = pose_at(who, max(0, te-0.05)*SPEED)
        vel = ((pose["x"]-prev["x"])/0.05*0.88, (pose["y"]-prev["y"])/0.05)
        proj, scale_mul = R.diag_project(pose, lane)
        ground_gy = ((1055+(pose["x"]-360)*0.30+lane*26)-cy)*zoom+H/2
        fighters.append(dict(who=who, char=char, pose=pose, proj=proj, scale_mul=scale_mul,
                             lane=lane, tint=tintc, vel=vel, ground_gy=ground_gy))
    for fg in fighters:  # smear on fast arm
        prev_pose = pose_at(fg["who"], max(0, te-0.033)*SPEED)
        if abs(fg["pose"]["fa_n"]-prev_pose["fa_n"])+abs(fg["pose"]["ua_n"]-prev_pose["ua_n"]) > 12:
            pp, psm = R.diag_project(prev_pose, fg["lane"])
            R.draw_character(frame, fg["char"], pp, cam, te-0.033, alpha=0.17, tint=fg["tint"],
                             vel=fg["vel"], only_arm=True, scale_mul=psm, shadow=False)
    for fg in sorted(fighters, key=lambda d: d["lane"]):
        R.draw_character(frame, fg["char"], fg["proj"], cam, te, vel=fg["vel"],
                         scale_mul=fg["scale_mul"], ground_gy=fg["ground_gy"])
    R.draw_effects(frame, te, cam, [(fighters[0]["pose"], R.CHAR_A.conf["aura"]),
                                    (fighters[1]["pose"], R.CHAR_B.conf["aura"])])
    R.draw_snow(frame, t, cam, foreground=True)
    flash = 0.0
    for ht, hx, hy, col, pw in R.HITS:
        age = te-ht
        if 0 <= age < 0.14:
            flash = max(flash, (pw-0.55)*0.24*(1-age/0.14))
    if flash > 0.02:
        frame.alpha_composite(Image.new("RGBA", (W,H), (255,255,255,int(255*min(.6,flash)))))
    return frame.convert("RGB")

def _frame_bytes(i):
    return render_frame(i/FPS).tobytes()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    print("hits A/B:", [round(h[0],2) for h in R.HITS])
    if mode == "preview":
        times = [0.3, 1.0, 1.7, 2.4, 3.1, 3.8, 4.5, 5.1]
        thumbs = []
        for t in times:
            im = render_frame(t); im.save(os.path.join(ROOT, "preview", f"mocaprig_{t:.1f}.png"))
            thumbs.append(im.resize((288,512))); print("frame", t, flush=True)
        sheet = Image.new("RGB", (288*4, 512*2), (20,20,20))
        for i, th in enumerate(thumbs): sheet.paste(th, ((i%4)*288, (i//4)*512))
        sheet.save(os.path.join(ROOT, "preview", "mocaprig_contact.png"))
        seq = [render_frame(0.6+i*0.09).resize((216,384)) for i in range(13)]
        strip = Image.new("RGB", (216*13, 384), (20,20,20))
        for i, im in enumerate(seq): strip.paste(im, (i*216, 0))
        strip.save(os.path.join(ROOT, "preview", "mocaprig_seq.png"))
        print("preview done")
    elif mode == "render":
        R.DUR = DUR
        wav = os.path.join(ROOT, "audio_mocap_test.wav"); R.synth_audio(wav)
        out = os.path.join(ROOT, "motion_reference_mocap_60fps.mp4")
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
