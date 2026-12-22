#!/usr/bin/env python3
import os, sys, math, json, hashlib, subprocess, random, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.expanduser('~/workspace/hybrid_pilot')
sys.path.insert(0, BASE)
from beats import BEATS
W, H, FPS, SR = 1280, 720, 24, 48000
ASSETS = os.path.join(BASE, 'assets')
FONT_B = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
NAME_COLORS = {'Linh': (45, 212, 191), 'Hạnh': (251, 191, 36), 'Minh': (147, 197, 253)}

def find_asset(key):
    for f in sorted(os.listdir(ASSETS)):
        if key in f and f.rsplit('.',1)[-1].lower() in ('webp','png','jpg','jpeg'):
            return os.path.join(ASSETS, f)
    raise FileNotFoundError(key)

# ---------- character cutouts ----------
def load_characters():
    img = Image.open(find_asset('character-reference')).convert('RGB')
    a = np.asarray(img).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    diff = g - np.maximum(r, b)
    alpha = np.clip((90 - diff) / 65.0, 0, 1) * 255
    # despill green fringe
    spill = alpha < 255
    g2 = g.copy(); g2[spill] = np.minimum(g2[spill], np.maximum(r, b)[spill] + 25)
    rgba = np.dstack([r, g2, b, alpha]).astype(np.uint8)
    full = Image.fromarray(rgba, 'RGBA')
    col = (alpha > 128).sum(axis=0)
    segs, start = [], None
    for x in range(len(col)):
        if col[x] > 20 and start is None: start = x
        if col[x] <= 20 and start is not None:
            if x - start > 80: segs.append((start, x))
            start = None
    print('character segments', segs, flush=True)
    assert len(segs) == 3, segs
    names = ['Linh', 'Minh', 'Hạnh']
    chars = {}
    for name, (x0, x1) in zip(names, segs):
        crop = full.crop((max(0, x0 - 5), 0, x1 + 5, full.height))
        bbox = crop.getbbox()
        chars[name] = crop.crop(bbox)
        chars[name].save(os.path.join(BASE, 'frames', f'char_{name}.png'))
    return chars

CHARS = load_characters()
_char_cache = {}
def char_img(name, height, dim=False, pose=0):
    key = (name, height, dim, pose)
    if key not in _char_cache:
        im = POSES[name][pose]['img']
        w = int(im.width * height / im.height)
        out = im.resize((w, height), Image.LANCZOS)
        if dim:
            rgb = ImageEnhance.Brightness(out.convert('RGB')).enhance(0.72)
            rgb = ImageEnhance.Color(rgb).enhance(0.75)
            out = rgb.convert('RGBA'); out.putalpha(im.resize((w, height), Image.LANCZOS).split()[3])
        _char_cache[key] = out
    return _char_cache[key]

def load_bg(key, blur=0, dark=1.0):
    im = Image.open(find_asset(key)).convert('RGB').resize((1408, 792), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if dark != 1.0: im = ImageEnhance.Brightness(im).enhance(dark)
    return im


# ---------- pose sheets + face anchors ----------
ANCHORS = {
 'Linh': [((237,223),[(252,195),(225,188)]), ((509,235),[(523,208),(500,193)]), ((760,227),[(768,190),(741,201)])],
 'Minh': [((214,162),[(199,133),(223,126)]), ((496,160),[(478,140),(503,131)]), ((775,155),[(766,119),(792,126)])],
 'Hạnh': [((223,233),[(241,204),(216,196)]), ((494,228),[(503,188),(477,200)]), ((766,230),[(776,196),(748,203)])],
}
def chroma_segments(path):
    img = Image.open(path).convert('RGB')
    a = np.asarray(img).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    diff = g - np.maximum(r, b)
    alpha = np.clip((90 - diff) / 65.0, 0, 1) * 255
    spill = alpha < 255
    g2 = g.copy(); g2[spill] = np.minimum(g2[spill], np.maximum(r, b)[spill] + 25)
    full = Image.fromarray(np.dstack([r, g2, b, alpha]).astype(np.uint8), 'RGBA')
    col = (alpha > 128).sum(axis=0)
    segs, start = [], None
    for x in range(len(col)):
        if col[x] > 20 and start is None: start = x
        if col[x] <= 20 and start is not None:
            if x - start > 80: segs.append((start, x))
            start = None
    assert len(segs) == 3, (path, segs)
    out = []
    for (x0, x1) in segs:
        crop = full.crop((max(0, x0 - 5), 0, x1 + 5, full.height))
        bbox = crop.getbbox()
        out.append((crop.crop(bbox), max(0, x0 - 5) + bbox[0], bbox[1]))
    return out, full.width, full.height

POSES = {}
for _name, _file in [('Linh','pose_linh.webp'), ('Minh','pose_minh.webp'), ('Hạnh','pose_hanh.webp')]:
    _segs, _sw, _sh = chroma_segments(os.path.join(ASSETS, _file))
    _list = [dict(img=CHARS[_name], mouth=(0.52, 0.135), eyes=[(0.44,0.105),(0.60,0.105)])]
    for (_im, _ox, _oy), (_mouth, _eyes) in zip(_segs, ANCHORS[_name]):
        _list.append(dict(
            img=_im,
            mouth=((_mouth[0]/1000*_sw - _ox)/_im.width, (_mouth[1]/1000*_sh - _oy)/_im.height),
            eyes=[((e[0]/1000*_sw - _ox)/_im.width, (e[1]/1000*_sh - _oy)/_im.height) for e in _eyes]))
    POSES[_name] = _list
    print('poses', _name, [tuple(round(v,3) for v in q['mouth']) for q in _list], flush=True)

def choose_pose(name, beat, local, speaker):
    text = beat.get('text') or ''
    if not speaker:
        return 1 if name == 'Linh' else 0
    if name == 'Linh':
        base = 1 if any(k in text for k in ['trà','Uống','chén']) else (2 if any(k in text for k in ['không giữ','sợ','hoàn hảo','ai cũng']) else 3)
        alt = 3 if base != 3 else 2
    elif name == 'Minh':
        base = 3 if beat['shot'] == 'phone' else (2 if any(k in text for k in ['ngủ','suy nghĩ','thành công','xấu']) else 1)
        alt = 0 if base != 0 else 2
    else:
        base = 1 if any(k in text for k in ['chụp','Camera','bằng chứng']) else (3 if any(k in text for k in ['kiểm chứng','khoa học','công ty','vé tàu của người kia']) else 2)
        alt = 3 if base != 3 else 2
    return alt if local > 2.2 else base

BG = {
    'interior': load_bg('empty-cozy'),
    'interior_blur': load_bg('empty-cozy', blur=7, dark=0.75),
    'exterior': load_bg('cinematic-anime'),
    'hero': load_bg('use-the-first-image'),
}

def bg_frame(bg, progress, zoom=0.05):
    cw = int(1408 / (1 + zoom * progress)); ch = int(cw * 9 / 16)
    x = int((1408 - cw) * (0.25 + 0.5 * progress)); y = int((792 - ch) * 0.45)
    return bg.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS)

def paste_char(frame, name, cx, height, baseline, speaker, t, beat=None, amp=0.0, global_t=0.0):
    pose = choose_pose(name, beat or {}, t, speaker)
    bob = int(math.sin(t * 7) * 3) if speaker else int(math.sin(t * 1.6 + cx) * 1.5)
    im = char_img(name, height, dim=not speaker, pose=pose)
    x, y = int(cx - im.width / 2), int(baseline - height + bob)
    sh = Image.new('RGBA', (im.width, 36), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([10, 6, im.width - 10, 32], fill=(0, 0, 0, 110))
    frame.alpha_composite(sh, (x, baseline - 20))
    frame.alpha_composite(im, (x, y))
    meta = POSES[name][pose]
    d = ImageDraw.Draw(frame, 'RGBA')
    # chớp mắt
    offset = {'Linh': 0.0, 'Minh': 1.3, 'Hạnh': 2.4}[name]
    if (global_t + offset) % 3.7 < 0.13:
        for (ex, ey) in meta['eyes']:
            px, py = x + ex * im.width, y + ey * im.height
            ew, eh = max(5, height * 0.011), max(4, height * 0.008)
            d.ellipse([px - ew, py - eh, px + ew, py + eh], fill=(255, 226, 198, 255))
            d.arc([px - ew, py - eh, px + ew, py + eh * 1.6], 15, 165, fill=(90, 60, 55, 255), width=max(2, height // 500))
    # mấp máy môi theo biên độ giọng
    if speaker and amp > 0.03:
        mx, my = x + meta['mouth'][0] * im.width, y + meta['mouth'][1] * im.height
        mw = max(4, height * 0.011)
        mh = max(1.5, height * 0.0062 * min(1.0, amp ** 0.5))
        d.ellipse([mx - mw, my - mh, mx + mw, my + mh], fill=(140, 62, 70, 255), outline=(165, 95, 95, 255), width=1)

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        trial = (cur + ' ' + wd).strip()
        if draw.textlength(trial, font=font) <= maxw: cur = trial
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def draw_subtitle(frame, speaker, text):
    if not text: return
    d = ImageDraw.Draw(frame, 'RGBA')
    font = ImageFont.truetype(FONT_B, 29)
    lines = wrap(d, text, font, 1020)[:3]
    bh = 34 + len(lines) * 38
    d.rounded_rectangle([70, H - bh - 18, W - 70, H - 18], 18, fill=(8, 12, 20, 205))
    color = NAME_COLORS.get(speaker, (255, 255, 255))
    nf = ImageFont.truetype(FONT_B, 25)
    d.rounded_rectangle([92, H - bh - 4, 92 + d.textlength(speaker, font=nf) + 26, H - bh + 38], 10, fill=color + (255,))
    d.text((105, H - bh + 2), speaker, font=nf, fill=(10, 15, 25, 255))
    for i, ln in enumerate(lines):
        d.text((250, H - bh + 2 + i * 38), ln, font=font, fill=(255, 255, 255, 255),
               stroke_width=1, stroke_fill=(0, 0, 0, 255))

def draw_title(frame, title, local, dur):
    a = min(1.0, local / 0.8, max(0.0, (dur - local) / 0.8))
    if a <= 0: return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    font = ImageFont.truetype(FONT_B, 62)
    tw = d.textlength(title, font=font)
    d.text(((W - tw) / 2, 92), title, font=font, fill=(255, 236, 200, int(255 * a)),
           stroke_width=3, stroke_fill=(20, 15, 5, int(255 * a)))
    frame.alpha_composite(ov)

def rain(frame, seed, n=140):
    rng = random.Random(seed); d = ImageDraw.Draw(frame, 'RGBA')
    for _ in range(n):
        x, y = rng.randint(0, W), rng.randint(0, H); ln = rng.randint(14, 34)
        d.line([x, y, x - 4, y + ln], fill=(190, 220, 255, rng.randint(50, 130)), width=2)

def ticket_card(name_on_ticket):
    card = Image.new('RGBA', (760, 400), (250, 244, 224, 255)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([4, 4, 756, 396], 24, outline=(150, 110, 60, 255), width=5)
    d.line([560, 20, 560, 380], fill=(180, 150, 100, 255), width=3)
    f1 = ImageFont.truetype(FONT_B, 54); f2 = ImageFont.truetype(FONT_B, 40); f3 = ImageFont.truetype(FONT_R, 32)
    d.text((48, 36), 'VÉ TÀU', font=f1, fill=(90, 55, 25, 255))
    d.text((48, 118), 'HÀ NỘI  -  QUÊ NHÀ', font=f2, fill=(40, 60, 80, 255))
    d.text((48, 196), 'Ngày đi:  NGÀY MAI', font=f2, fill=(180, 40, 40, 255))
    d.text((48, 272), f'Hành khách: {name_on_ticket}', font=f3, fill=(60, 60, 60, 255))
    d.text((592, 120), '00:00', font=f2, fill=(90, 55, 25, 255))
    d.text((592, 200), 'TOA 7', font=f3, fill=(60, 60, 60, 255))
    return card.rotate(3, expand=True, resample=Image.BICUBIC)

def compose(beat, local, dur, frame_idx, memory_frames, amp=0.0, global_t=0.0):
    shot, speaker = beat['shot'], beat.get('speaker')
    prog = min(1.0, local / max(dur, 0.01)); t = local
    if shot == 'memory':
        idx = min(len(memory_frames) - 1, int(local * FPS))
        frame = Image.open(memory_frames[idx]).convert('RGBA')
        d = ImageDraw.Draw(frame, 'RGBA')
        d.rectangle([0, 0, W - 1, H - 1], outline=(251, 191, 36, 200), width=6)
        font = ImageFont.truetype(FONT_B, 30)
        d.rounded_rectangle([36, 30, 470, 82], 12, fill=(8, 12, 20, 190))
        d.text((54, 40), 'KÝ ỨC (ĐÃ PHÓNG ĐẠI)', font=font, fill=(255, 236, 200, 255))
        return frame
    if shot == 'exterior':
        frame = bg_frame(BG['exterior'], prog, 0.07).convert('RGBA'); rain(frame, frame_idx)
    elif shot == 'hero_tea':
        frame = bg_frame(BG['hero'], prog, 0.08).convert('RGBA')
        d = ImageDraw.Draw(frame, 'RGBA'); rng = random.Random(7)
        for i in range(36):
            px = 700 + rng.randint(-160, 220); py = int((rng.randint(0, 500) - local * 55) % 560) + 40
            r = rng.randint(2, 6)
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 220, 150, 150))
    elif shot in ('ticket', 'ticket_hanh'):
        frame = bg_frame(BG['interior_blur'], prog, 0.04).convert('RGBA')
        card = ticket_card('HẠNH' if shot == 'ticket_hanh' else 'MINH')
        scale = 0.92 + 0.10 * prog
        card = card.resize((int(card.width * scale), int(card.height * scale)), Image.LANCZOS)
        frame.alpha_composite(card, ((W - card.width) // 2, 120))
    elif shot == 'camera':
        frame = bg_frame(BG['interior_blur'], prog, 0.03).convert('RGBA')
        inner = bg_frame(BG['interior'], 0.5, 0.02).resize((880, 495), Image.LANCZOS).convert('RGBA')
        paste_char(inner, 'Minh', 440, 430, 500, True, t, beat, amp, global_t)
        photo = Image.new('RGBA', (940, 600), (250, 250, 248, 255))
        photo.alpha_composite(inner, (30, 28))
        d = ImageDraw.Draw(photo); font = ImageFont.truetype(FONT_B, 30)
        d.text((34, 540), '00:00  •  QUÁN TRÀ  •  BẰNG CHỨNG SỐ 7', font=font, fill=(70, 70, 70, 255))
        photo = photo.rotate(-2, expand=True, resample=Image.BICUBIC)
        frame.alpha_composite(photo, ((W - photo.width) // 2, 40))
        if local < 0.18:
            frame.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - local / 0.18)))))
    elif shot == 'clock':
        frame = bg_frame(BG['interior_blur'], prog, 0.03).convert('RGBA')
        d = ImageDraw.Draw(frame, 'RGBA'); cx, cy, rr = W // 2, 300, 190
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(250, 246, 235, 255), outline=(120, 80, 40, 255), width=12)
        for k in range(12):
            ang = k * math.pi / 6
            d.line([cx + math.sin(ang) * (rr - 28), cy - math.cos(ang) * (rr - 28),
                    cx + math.sin(ang) * (rr - 12), cy - math.cos(ang) * (rr - 12)], fill=(60, 50, 40, 255), width=5)
        d.line([cx, cy, cx, cy - 105], fill=(40, 40, 40, 255), width=11)          # giờ 12
        ma = math.radians(6)                                                        # phút 01
        d.line([cx, cy, cx + math.sin(ma) * 145, cy - math.cos(ma) * 145], fill=(180, 40, 40, 255), width=7)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(40, 40, 40, 255))
    elif shot == 'phone':
        frame = bg_frame(BG['interior_blur'], prog, 0.04).convert('RGBA')
        paste_char(frame, 'Minh', 430, 760, 790, speaker == 'Minh', t, beat, amp, global_t)
        d = ImageDraw.Draw(frame, 'RGBA')
        d.rounded_rectangle([800, 90, 1080, 560], 36, fill=(15, 23, 42, 255), outline=(120, 140, 170, 255), width=4)
        f1 = ImageFont.truetype(FONT_B, 38); f2 = ImageFont.truetype(FONT_R, 30)
        d.ellipse([880, 150, 1000, 270], fill=(251, 191, 36, 255))
        d.text((862, 300), 'Bà ngoại', font=f1, fill=(255, 255, 255, 255))
        d.text((852, 362), 'đang gọi...', font=f2, fill=(170, 200, 230, 255))
        d.ellipse([830, 450, 910, 530], fill=(220, 60, 60, 255)); d.ellipse([970, 450, 1050, 530], fill=(50, 200, 110, 255))
    elif shot.startswith('close_'):
        name = {'close_linh': 'Linh', 'close_minh': 'Minh', 'close_hanh': 'Hạnh'}[shot]
        frame = bg_frame(BG['interior_blur'], prog, 0.05).convert('RGBA')
        paste_char(frame, name, 640, int(1460 + 180 * prog), int(1540 + 190 * prog), True, t, beat, amp, global_t)
    elif shot == 'wide':
        frame = bg_frame(BG['interior'], prog, 0.045).convert('RGBA')
        paste_char(frame, 'Linh', 300, 590, 725, speaker == 'Linh', t, beat, amp, global_t)
        paste_char(frame, 'Minh', 650, 615, 725, speaker == 'Minh', t, beat, amp, global_t)
        paste_char(frame, 'Hạnh', 990, 565, 725, speaker == 'Hạnh', t, beat, amp, global_t)
    elif shot in ('two_linh_minh', 'two_hanh_minh'):
        frame = bg_frame(BG['interior'], prog, 0.05).convert('RGBA')
        left = 'Linh' if shot == 'two_linh_minh' else 'Hạnh'
        paste_char(frame, left, 370, 740, 790, speaker == left, t, beat, amp, global_t)
        paste_char(frame, 'Minh', 900, 760, 790, speaker == 'Minh', t, beat, amp, global_t)
    else:
        frame = bg_frame(BG['interior'], prog, 0.04).convert('RGBA')
    # vignette nhẹ
    vig = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -180, W + 260, H + 180], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    black = Image.new('RGBA', (W, H), (0, 0, 0, 120))
    frame = Image.composite(frame, Image.alpha_composite(frame, black), vig)
    if beat.get('title'): draw_title(frame, beat['title'], local, dur)
    draw_subtitle(frame, speaker, beat.get('text'))
    return frame

# ---------- audio ----------
def decode_tts(beat):
    h = hashlib.md5(beat['text'].encode()).hexdigest()[:10]
    path = os.path.join(BASE, 'audio', f'tts_{h}.mp3')
    filt = 'aresample=48000,asetrate=48000*1.13,aresample=48000,atempo=0.885' if beat['speaker'] == 'Hạnh' else 'aresample=48000'
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-af', filt,
                                   '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

def build_timeline():
    timeline, cur = [], 0.0
    for beat in BEATS:
        pre = beat.get('pre', 0.0)
        audio = decode_tts(beat) if beat.get('text') else None
        speech = len(audio) / SR if audio is not None else beat.get('dur', 0.0)
        dur = pre + speech + beat.get('pause', 0.0)
        timeline.append(dict(beat=beat, start=cur, dur=dur, pre=pre, audio=audio))
        cur += dur
    return timeline, cur

def synth_audio(timeline, total):
    n = int(total * SR); mix = np.zeros((n, 2), dtype=np.float32); tt = np.arange(n) / SR
    # nhạc nền: hợp âm pad Am-F-C-G + pluck pentatonic thưa
    chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 261.6, 329.6], [196, 246.9, 293.7]]
    for ci in range(int(total // 8) + 1):
        s0, s1 = int(ci * 8 * SR), min(n, int((ci + 1) * 8 * SR))
        seg = tt[s0:s1] - ci * 8; env = np.minimum(1, seg / 1.5) * np.minimum(1, (8 - seg) / 1.5)
        for f in chords[ci % 4]:
            tone = (np.sin(2 * np.pi * f * seg) + 0.4 * np.sin(2 * np.pi * f * 2 * seg)) * env * 0.016
            mix[s0:s1, 0] += tone; mix[s0:s1, 1] += tone * 0.92
    rng = np.random.default_rng(3); notes = [440, 523.3, 587.3, 659.3, 784]
    for k in range(int(total // 2)):
        s0 = int((k * 2 + rng.uniform(0, 0.7)) * SR); ln = int(1.1 * SR)
        if s0 + ln > n: break
        seg = np.arange(ln) / SR; f = notes[rng.integers(len(notes))]
        tone = np.sin(2 * np.pi * f * seg) * np.exp(-seg * 3.2) * 0.028
        mix[s0:s0 + ln, 0] += tone; mix[s0:s0 + ln, 1] += tone
    # mưa nền
    noise = rng.standard_normal(n).astype(np.float32)
    rain_sig = np.convolve(noise, np.ones(240, dtype=np.float32) / 240, mode='same') * 0.55
    mix[:, 0] += rain_sig * 0.020; mix[:, 1] += rain_sig * 0.018
    def add(sig, at, vol=1.0):
        s0 = int(at * SR); s1 = min(n, s0 + len(sig))
        if s0 < n: mix[s0:s1, 0] += sig[:s1 - s0] * vol; mix[s0:s1, 1] += sig[:s1 - s0] * vol
    def bell(at, f=1568):
        seg = np.arange(int(1.4 * SR)) / SR
        add((np.sin(2 * np.pi * f * seg) + 0.5 * np.sin(2 * np.pi * f * 2.76 * seg)) * np.exp(-seg * 4) * 0.10, at)
    bell(0.6)
    for item in timeline:
        beat, start = item['beat'], item['start']
        if beat['shot'] == 'camera':
            seg = np.arange(int(0.09 * SR)) / SR
            add(rng.standard_normal(len(seg)).astype(np.float32) * np.exp(-seg * 60) * 0.16, start + item['pre'])
        if beat['shot'] in ('ticket', 'ticket_hanh'): bell(start + 0.15, 1046)
        if beat['shot'] == 'memory':
            seg = np.arange(int(2.2 * SR)) / SR
            add(np.convolve(rng.standard_normal(len(seg)).astype(np.float32),
                            np.ones(90, dtype=np.float32) / 90, mode='same') *
                np.sin(np.pi * seg / 2.2) ** 2 * 0.35, start)
            bell(start + 0.4, 880)
        if beat['shot'] == 'phone':
            for k in range(2):
                seg = np.arange(int(0.7 * SR)) / SR
                add(np.sin(2 * np.pi * 880 * seg) * (seg < 0.65) * 0.035, start + 0.25 + k * 0.95)
        if beat['shot'] == 'clock':
            for k in range(3): bell(start + 0.2 + k * 0.55, 2093)
        if item['audio'] is not None:
            add(item['audio'], start + item['pre'], 0.95)
    peak = np.max(np.abs(mix)) or 1.0
    mix = mix / peak * 0.89
    out = os.path.join(BASE, 'audio', 'mix.wav')
    with wave.open(out, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out

def main():
    timeline, total = build_timeline()
    print(f'total {total:.1f}s beats {len(timeline)}', flush=True)
    with open(os.path.join(BASE, 'timeline.json'), 'w') as f:
        json.dump([dict(shot=i['beat']['shot'], speaker=i['beat'].get('speaker'),
                        text=i['beat'].get('text'), start=round(i['start'], 2), dur=round(i['dur'], 2))
                   for i in timeline], f, ensure_ascii=False, indent=1)
    # khung ký ức pi-H3
    mem_dir = os.path.join(BASE, 'frames', 'memory'); os.makedirs(mem_dir, exist_ok=True)
    if not os.listdir(mem_dir):
        src = os.path.expanduser('~/workspace/model_alternatives_research/clips/pih3_4step_i2v_1344x768_seed31_spark.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf',
                        f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                        os.path.join(mem_dir, '%04d.jpg')], check=True)
    memory_frames = sorted(os.path.join(mem_dir, f) for f in os.listdir(mem_dir))
    audio = synth_audio(timeline, total)
    print('audio done', flush=True)
    out_dir = os.path.join(BASE, 'frames', 'render_v02'); os.makedirs(out_dir, exist_ok=True)
    total_frames = int(total * FPS); fi = 0
    for item in timeline:
        nfr = int(round(item['dur'] * FPS))
        for k in range(nfr):
            amp = 0.0
            if item['audio'] is not None:
                at = k / FPS - item['pre']
                if at >= 0:
                    s0 = int(at * SR); seg = item['audio'][s0:s0 + SR // FPS]
                    if len(seg): amp = float(np.sqrt(np.mean(seg ** 2)) * 4.5)
            frame = compose(item['beat'], k / FPS, item['dur'], fi, memory_frames, amp, fi / FPS)
            frame.convert('RGB').save(os.path.join(out_dir, f'f{fi:05d}.jpg'), quality=88)
            fi += 1
            if fi % 480 == 0: print(f'frame {fi}/{total_frames}', flush=True)
    print('frames done', fi, flush=True)
    out = os.path.join(BASE, 'clips', 'v02_pilot_hybrid_lipsync.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                    '-i', os.path.join(out_dir, 'f%05d.jpg'), '-i', audio,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
    print('VIDEO', out, flush=True)

if __name__ == '__main__':
    main()
