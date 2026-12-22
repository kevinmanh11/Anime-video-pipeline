#!/usr/bin/env python3
"""Render 3 stills (25/50/75%) for the 31 unused Kinemiq animations,
retargeted onto the VRM swordswoman, into 2 labeled contact sheets."""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/workspace/anime_fight_rig/assets/animations_cc0')
sys.path.insert(0, SRC)
import retarget_render_v22 as R

USED = {'Sword_slash', 'Idle_with_a_sword', 'Block_with_the_sword', 'Dodge_roll'}
LABELS = {
 'Action_dance':'Nhảy múa','Action_interact':'Tương tác','Action_pick_up_from_a_table':'Nhặt đồ trên bàn',
 'Action_sit_down':'Ngồi xuống','Action_stand_up_from_sitting':'Đứng lên từ ghế',
 'Death_fall_backwards':'Ngã chết ngửa ra sau','Hit_knockback':'Bị đánh văng','Hit_to_the_chest':'Trúng đòn ngực',
 'Hit_to_the_head':'Trúng đòn đầu','Idle_arms_folded_waiting':'Đứng khoanh tay chờ','Idle_crouching':'Ngồi xổm chờ',
 'Idle_relaxed':'Đứng thư giãn','Idle_sitting':'Ngồi chờ','Idle_talking':'Đứng nói chuyện','Idle_zombie':'Đứng zombie',
 'Jump_in_the_air':'Nhảy giữa không trung','Jump_landing':'Tiếp đất','Jump_take_off':'Bật nhảy',
 'Move_climb_up_1_m':'Leo lên 1m','Move_get_up_from_the_ground':'Đứng dậy từ mặt đất',
 'Punch_cross_right_2':'Đấm chéo phải','Punch_hook_right_2':'Đấm móc phải','Punch_jab_left_2':'Đấm thẳng trái',
 'Run_jog_forwards':'Chạy bộ','Run_sprint':'Chạy nước rút','Strike_zombie_scratch':'Cào zombie',
 'Walk_carrying':'Đi bê đồ','Walk_crouched_forwards':'Đi khom người','Walk_formal':'Đi trang trọng',
 'Walk_forwards':'Đi bộ','Walk_zombie_forwards':'Đi zombie',
}
SHEET1 = ['Action_sit_down','Action_stand_up_from_sitting','Idle_sitting','Action_pick_up_from_a_table',
 'Action_interact','Idle_talking','Idle_relaxed','Idle_arms_folded_waiting','Idle_crouching',
 'Walk_forwards','Walk_formal','Walk_carrying','Walk_crouched_forwards','Run_jog_forwards','Run_sprint','Action_dance']
SHEET2 = ['Jump_take_off','Jump_in_the_air','Jump_landing','Move_climb_up_1_m','Move_get_up_from_the_ground',
 'Punch_jab_left_2','Punch_cross_right_2','Punch_hook_right_2','Hit_to_the_chest','Hit_to_the_head',
 'Hit_knockback','Death_fall_backwards','Idle_zombie','Walk_zombie_forwards','Strike_zombie_scratch']
assert len(SHEET1)+len(SHEET2) == 31 and not (set(SHEET1+SHEET2) & USED)

def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def main():
    rt = R.Retargeter(); mesh = R.MeshData(rt.tgt)
    static_bin = os.path.join(SRC, 'v22_static.bin')
    if not os.path.exists(static_bin): mesh.write_static(static_bin)
    raster_bin = os.path.join(SRC, 'raster')
    if not os.path.exists(raster_bin):
        subprocess.run(['gcc','-O3','-o',raster_bin,os.path.join(SRC,'raster.c'),'-lm'], check=True)
    proc = subprocess.Popen([raster_bin, static_bin], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    tiles = {}
    for name in SHEET1 + SHEET2:
        clip = R.Clip(os.path.join(HERE, 'kinemiq_glb', 'GLB', name + '.glb'))
        _, hips0 = rt.pose(clip, 0.0)
        frames = []
        for f in (0.25, 0.50, 0.75):
            t = clip.duration * f
            q, hips_t = rt.pose(clip, t)
            hips_t = hips_t.copy(); hips_t[0] = hips0[0]; hips_t[2] = hips0[2]  # in-place stills
            G = rt.tgt.globals(q, hips_t)
            pos, nor = mesh.skin(G)
            cam, right, up, fwd, focal, look = R.camera(0.5, 1.0, (hips_t[0], hips_t[2]))
            hdr = np.array([*cam,*right,*up,*fwd,focal,R.W/2], np.float32)
            proc.stdin.write(hdr.tobytes()); proc.stdin.write(pos.tobytes()); proc.stdin.write(nor.tobytes())
            proc.stdin.flush()
            raw = proc.stdout.read(R.W*R.H*4)
            rgba = np.frombuffer(raw, np.uint8).reshape(R.H,R.W,4).astype(np.float32)/255.0
            bg = R.background(cam, right, up, fwd, focal, (hips_t[0], hips_t[2]))
            img = rgba[...,:3] + bg*(1-rgba[...,3:4])
            frames.append(Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).crop((90,170,630,1130)).resize((180,320)))
        tiles[name] = (clip.duration, frames)
        print(name, f'{clip.duration:.2f}s', flush=True)
    proc.stdin.close(); proc.wait()
    for si, names in enumerate([SHEET1, SHEET2], 1):
        cols = 3; rows = (len(names)+cols-1)//cols
        tw, th, lab = 180*3, 320, 34
        sheet = Image.new('RGB', (cols*tw, rows*(th+lab)), (24,28,38))
        dr = ImageDraw.Draw(sheet); fnt = font(19)
        for i, name in enumerate(names):
            dur, frames = tiles[name]
            x, y = (i%cols)*tw, (i//cols)*(th+lab)
            for k, fr in enumerate(frames): sheet.paste(fr, (x+k*180, y+lab))
            dr.rectangle([x, y, x+tw-1, y+lab-1], fill=(10,12,20))
            dr.text((x+8, y+6), f'{LABELS[name]}  ·  {dur:.1f}s', font=fnt, fill=(255,230,120))
        out = os.path.join(HERE, f'kinemiq_31_sheet{si}.png')
        sheet.save(out); print(out, sheet.size)

if __name__ == '__main__':
    main()
