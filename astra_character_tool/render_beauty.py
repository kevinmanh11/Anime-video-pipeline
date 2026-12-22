"""Beauty-shot renderer: toon shading + rim + specular per-vertex (numpy),
C barycentric rasterizer, outline from depth edges, bloom, procedural bg.
Usage: python3 render_beauty.py kaguya|vespers|kaguya_face"""
import sys, io, os, subprocess, struct
sys.path.insert(0, '/home/hatch/workspace/astra_character_tool')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from render_preview import load, acc, world_mats

TMP = '/tmp/beauty'; os.makedirs(TMP, exist_ok=True)

def collect(path):
    g, buf = load(path); W = world_mats(g); parts = []; skins = []
    for sk in g.get('skins', []):
        ibm = acc(g, buf, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        skins.append([W[j] @ ibm[k] for k, j in enumerate(sk['joints'])])
    tex = None
    if g.get('images'):
        bv = g['bufferViews'][g['images'][0]['bufferView']]
        raw = buf[bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']]
        tex = np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA'))
    for ni, n in enumerate(g['nodes']):
        if 'mesh' not in n: continue
        for p in g['meshes'][n['mesh']]['primitives']:
            pos = acc(g, buf, p['attributes']['POSITION']).astype(np.float32)
            idx = acc(g, buf, p['indices']).reshape(-1, 3).astype(np.int64)
            nrm = acc(g, buf, p['attributes']['NORMAL']).astype(np.float32) if 'NORMAL' in p['attributes'] else None
            col = None
            if 'COLOR_0' in p['attributes']:
                col = acc(g, buf, p['attributes']['COLOR_0']).astype(np.float32)[:, :3]
                if col.max() > 1.5: col /= 255.0
            uv = acc(g, buf, p['attributes']['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in p['attributes'] else None
            if 'skin' in n and 'JOINTS_0' in p['attributes']:
                J = acc(g, buf, p['attributes']['JOINTS_0']).astype(int)
                Wt = acc(g, buf, p['attributes']['WEIGHTS_0']).astype(np.float32)
                mats = np.array(skins[n['skin']], dtype=np.float32)
                out = np.zeros_like(pos); nout = np.zeros_like(pos) if nrm is not None else None
                for s0 in range(0, len(pos), 20000):
                    s1 = min(s0+20000, len(pos))
                    ph = np.concatenate([pos[s0:s1], np.ones((s1-s0, 1), np.float32)], 1)
                    for k in range(4):
                        Mk = mats[J[s0:s1, k]]
                        out[s0:s1] += Wt[s0:s1, k:k+1] * np.einsum('nij,nj->ni', Mk, ph)[:, :3]
                        if nrm is not None:
                            nout[s0:s1] += Wt[s0:s1, k:k+1] * np.einsum('nij,nj->ni', Mk[:, :3, :3], nrm[s0:s1])
                pos, nrm = out, nout
            else:
                M = W[ni].astype(np.float32)
                pos = (M[:3, :3] @ pos.T).T + M[:3, 3]
                if nrm is not None: nrm = (M[:3, :3] @ nrm.T).T
            if nrm is None: nrm = np.tile([0, 0, 1], (len(pos), 1)).astype(np.float32)
            matname = g['materials'][p['material']].get('name','') if 'material' in p else ''
            if any(k in matname for k in ('suit','outfit','hair','skin')):
                a,b,c = pos[idx[:,0]],pos[idx[:,1]],pos[idx[:,2]]
                fn = np.cross(b-a, c-a).astype(np.float32)
                sn = np.zeros_like(pos)
                for k in range(3): np.add.at(sn, idx[:,k], fn)
                # orient toward original normals on average
                if float(np.sum(sn*nrm)) < 0: sn = -sn
                nrm = sn
            ln = np.linalg.norm(nrm, axis=1, keepdims=True); ln[ln == 0] = 1; nrm = nrm / ln
            mat = g['materials'][p['material']] if 'material' in p else {}
            base = np.array(mat.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3], np.float32)
            parts.append(dict(name=n.get('name'), mat=mat.get('name', ''), pos=pos, idx=idx,
                              nrm=nrm, col=col, uv=uv, base=base,
                              emis=np.array(mat.get('emissiveFactor', [0, 0, 0]), np.float32)))
    return parts, tex

def shade(parts, cfg):
    s = cfg['flip']  # +1 faces +Z (Kaguya), -1 faces -Z (Vespers)
    L = np.array([-0.42, 0.62, 0.78], np.float32); L /= np.linalg.norm(L)
    Hv = L + np.array([0, 0, 1], np.float32); Hv /= np.linalg.norm(Hv)
    rim_col = np.array(cfg['rim'], np.float32)
    for p in parts:
        nv = p['nrm'].copy(); nv[:, 0] *= s; nv[:, 2] *= s
        # face the camera for double-sided-ish shading
        back = nv[:, 2] < -0.15
        nv[back] *= -1
        d = np.clip(nv @ L, 0, 1)
        # toon: 3 soft bands
        band = 0.60 + 0.20/(1+np.exp(-(d-0.28)*7)) + 0.26/(1+np.exp(-(d-0.68)*7))
        base = (p['col'] * p['base']) if p['col'] is not None else np.tile(p['base'], (len(p['pos']), 1))
        rgb = base * band[:, None]
        # warm shadow tint for skin, cool for cloth
        if 'skin' in p['mat']:
            sh = (1-d)[:, None]
            rgb = (rgb * (1 - sh*0.10) + np.array([0.98, 0.62, 0.58], np.float32) * sh * 0.10) * np.array([0.97, 0.90, 0.88], np.float32)
        # rim light
        rim = np.clip(1-np.clip(nv[:, 2], 0, 1), 0, 1)**3
        rgb += rim_col * rim[:, None] * cfg['rim_k']
        # specular by material
        spec_k, shin = cfg['spec'].get(p['mat'], (0.12, 24))
        if 'armor' in p['mat']: spec_k, shin = 0.85, 55
        sp = np.clip(nv @ Hv, 0, 1)**shin * spec_k
        rgb += sp[:, None] * np.array(cfg['spec_col'], np.float32)
        # hair highlight band
        if 'hair' in p['mat']:
            hb = np.exp(-((nv[:, 1]-0.42)**2)/0.045) * np.clip(nv[:, 2], 0, 1)
            rgb += np.array([0.55, 0.42, 0.95], np.float32) * hb[:, None] * 0.20
        # mantle: deepen red + faint gold damask pattern
        if p['name'] == 'Mantle':
            pat = np.sin(p['pos'][:, 0]*46) * np.sin(p['pos'][:, 1]*46)
            gold = np.clip((pat-0.72)*3.2, 0, 1)
            rgb = rgb*np.array([1.30, 0.72, 0.70], np.float32) + np.array([0.85, 0.62, 0.25], np.float32) * gold[:, None] * 0.16
        # emissive blade: bright violet core toward camera
        mode = 0
        if p['emis'].max() > 0.2:
            mode = 2
            core = np.clip(nv[:, 2], 0, 1)**1.5
            rgb = np.tile(np.array([0.62, 0.36, 1.0], np.float32), (len(rgb), 1)) * (0.75+0.55*core[:, None])
            rgb += np.array([0.45, 0.30, 0.65], np.float32) * core[:, None]
        if p['name'] == 'face-decal': mode = 1
        elif any(k in p['mat'] for k in ('suit','skin')): mode = 3
        p['rgb'] = np.clip(rgb, 0, 1.6).astype(np.float32); p['mode'] = mode
    return parts

def rasterize(parts, tex, cfg, Wpx, Hpx, bounds):
    s = cfg['flip']; lo, hi = bounds
    scale = min(Wpx/(hi[0]-lo[0]), Hpx/(hi[1]-lo[1]))
    cx, cy = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2
    chunks = []
    for p in parts:
        pos = p['pos']
        sx = (s*(pos[:, 0]-cx))*scale + Wpx/2
        sy = Hpx/2 - (pos[:, 1]-cy)*scale
        dep = s*pos[:, 2]
        uv = p['uv'] if p['uv'] is not None else np.zeros((len(pos), 2), np.float32)
        vert = np.stack([sx, sy, dep, p['rgb'][:, 0], p['rgb'][:, 1], p['rgb'][:, 2],
                         uv[:, 0], uv[:, 1], np.full(len(pos), p['mode'], np.float32)], 1)
        idx = p['idx']
        if cfg.get('filter_edge') and any(k in p['mat'] for k in ('suit','outfit','hair','skin')):
            e = np.maximum(np.linalg.norm(pos[idx[:,0]]-pos[idx[:,1]],axis=1),
                  np.maximum(np.linalg.norm(pos[idx[:,1]]-pos[idx[:,2]],axis=1),
                             np.linalg.norm(pos[idx[:,2]]-pos[idx[:,0]],axis=1)))
            idx = idx[e < cfg['filter_edge']]
        chunks.append(vert[idx].reshape(-1, 9))
    tris = np.concatenate(chunks).astype(np.float32)
    with open(f'{TMP}/tris.bin', 'wb') as f:
        f.write(struct.pack('<I', len(tris)//3)); tris.tofile(f)
    del tris, chunks
    texarg = '-'
    if tex is not None:
        with open(f'{TMP}/tex.raw', 'wb') as f:
            f.write(struct.pack('<II', tex.shape[1], tex.shape[0])); tex.tofile(f)
        texarg = f'{TMP}/tex.raw'
    subprocess.run(['/home/hatch/workspace/astra_character_tool/raster', str(Wpx), str(Hpx),
                    f'{TMP}/tris.bin', texarg], cwd=TMP, check=True)
    col = np.fromfile(f'{TMP}/color.raw', np.float32).reshape(Hpx, Wpx, 3)
    dep = np.fromfile(f'{TMP}/depth.raw', np.float32).reshape(Hpx, Wpx)
    mask = np.fromfile(f'{TMP}/mask.raw', np.uint8).reshape(Hpx, Wpx)
    return col, dep, mask

def outline_alpha(dep, thresh=0.10, silhouette_only=False):
    fg = dep > -1e20
    d = np.where(fg, dep, np.nan)
    gx = np.zeros_like(dep); gy = np.zeros_like(dep)
    gx[:, 1:-1] = np.abs(np.nan_to_num(d[:, 2:]) - np.nan_to_num(d[:, :-2]))
    gy[1:-1, :] = np.abs(np.nan_to_num(d[2:, :]) - np.nan_to_num(d[:-2, :]))
    sil = fg & (~np.roll(fg, 1, 0) | ~np.roll(fg, -1, 0) | ~np.roll(fg, 1, 1) | ~np.roll(fg, -1, 1))
    edge = sil if silhouette_only else (sil | (np.maximum(gx, gy) > thresh))
    a = Image.fromarray((edge*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    return np.asarray(a).astype(np.float32)/255

def bg_kaguya(W, H):
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([24, 16, 58.]); mid = np.array([74, 44, 128.]); hor = np.array([196, 110, 168.])
    img = np.where(y < .62, top+(mid-top)*(y/.62), mid+(hor-mid)*((y-.62)/.38))
    img = np.tile(img[:, None, :], (1, W, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); dr = ImageDraw.Draw(im, 'RGBA')
    rng = np.random.default_rng(7)
    for _ in range(260):  # stars
        x, yy = rng.uniform(0, W), rng.uniform(0, H*0.55); r = rng.uniform(0.6, 2.0)
        dr.ellipse([x-r, yy-r, x+r, yy+r], fill=(255, 240, 255, int(rng.uniform(60, 200))))
    # eclipse upper-left with corona
    ex, ey, er = W*0.20, H*0.16, W*0.115
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([ex-er*1.5, ey-er*1.5, ex+er*1.5, ey+er*1.5], fill=(190, 200, 255, 90))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))
    dr = ImageDraw.Draw(im, 'RGBA')
    dr.ellipse([ex-er*1.035, ey-er*1.035, ex+er*1.035, ey+er*1.035], fill=(225, 232, 255, 205))
    dr.ellipse([ex-er, ey-er, ex+er, ey+er], fill=(16, 12, 40, 255))
    # distant lanterns / city bokeh
    bok = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bok)
    for _ in range(46):
        x = rng.uniform(0, W); yy = rng.uniform(H*0.52, H*0.78); r = rng.uniform(4, 17)
        c = [(255, 170, 90), (255, 140, 190), (160, 140, 255)][rng.integers(3)]
        bd.ellipse([x-r, yy-r, x+r, yy+r], fill=c+(int(rng.uniform(50, 130)),))
    im.alpha_composite(bok.filter(ImageFilter.GaussianBlur(9)))
    # water bottom
    dr = ImageDraw.Draw(im, 'RGBA')
    dr.rectangle([0, H*0.86, W, H], fill=(52, 34, 96, 165))
    for _ in range(90):
        yy = rng.uniform(H*0.865, H*0.995); x = rng.uniform(0, W); ln = rng.uniform(14, 90)
        dr.line([x, yy, x+ln, yy], fill=(230, 180, 235, int(rng.uniform(35, 110))), width=2)
    # sakura branches top corners + petals
    pet = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pet)
    for corner in (0, 1):
        bx = W*0.02 if corner == 0 else W*0.98
        for i in range(9):
            x2 = bx + (1 if corner == 0 else -1)*rng.uniform(W*0.05, W*0.30)
            y2 = rng.uniform(0, H*0.16)
            pd.line([bx, -10, x2, y2], fill=(30, 18, 34, 235), width=int(rng.uniform(4, 11)))
            for _ in range(26):
                t = rng.uniform(0.25, 1); px = bx+(x2-bx)*t+rng.normal(0, 26); py = y2*t+rng.normal(0, 20)
                r = rng.uniform(7, 20)
                pd.ellipse([px-r, py-r*0.7, px+r, py+r*0.7],
                           fill=(255, int(rng.uniform(150, 195)), int(rng.uniform(195, 225)), int(rng.uniform(120, 215))))
    for _ in range(70):  # falling petals
        x, yy = rng.uniform(0, W), rng.uniform(0, H*0.8); r = rng.uniform(2.5, 6)
        pd.ellipse([x-r, yy-r*0.6, x+r, yy+r*0.6], fill=(255, 185, 215, int(rng.uniform(90, 190))))
    im.alpha_composite(pet.filter(ImageFilter.GaussianBlur(2.2)))
    return im.convert('RGB')

def bg_vespers(W, H):
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([16, 13, 18.]); mid = np.array([44, 32, 30.]); bot = np.array([24, 17, 15.])
    img = np.where(y < .6, top+(mid-top)*(y/.6), mid+(bot-mid)*((y-.6)/.4))
    img = np.tile(img[:, None, :], (1, W, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); dr = ImageDraw.Draw(im, 'RGBA')
    # cathedral arches
    for i in range(5):
        cx = W*(0.08+0.21*i); aw = W*0.085
        dr.rounded_rectangle([cx-aw, H*0.10, cx+aw, H*0.88], radius=aw, fill=(14, 12, 15, 80))
        dr.rounded_rectangle([cx-aw*0.8, H*0.13, cx+aw*0.8, H*0.88], radius=aw*0.8, fill=(34, 27, 27, 55))
    # stained window glow centre behind knight
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([W*0.44, H*0.05, W*0.80, H*0.52], fill=(255, 196, 110, 120))
    gd.ellipse([W*0.53, H*0.10, W*0.71, H*0.42], fill=(150, 190, 255, 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(46)))
    dr = ImageDraw.Draw(im, 'RGBA')
    cx, cy, r = W*0.62, H*0.235, W*0.075
    dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(255, 205, 130, 110), width=3)
    for a in range(0, 360, 30):
        dr.line([cx, cy, cx+r*np.cos(np.radians(a)), cy+r*np.sin(np.radians(a))], fill=(255, 205, 130, 38), width=2)
    # candle/fire glows at sides
    fire = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fire)
    rng = np.random.default_rng(3)
    for fx in (0.10, 0.20, 0.84, 0.93):
        for _ in range(7):
            x = W*fx+rng.normal(0, 12); yy = H*rng.uniform(0.55, 0.80); rr = rng.uniform(9, 30)
            fd.ellipse([x-rr, yy-rr*1.5, x+rr, yy+rr*1.5], fill=(255, 150, 60, 90))
    im.alpha_composite(fire.filter(ImageFilter.GaussianBlur(16)))
    dr = ImageDraw.Draw(im, 'RGBA')
    dr.rectangle([0, H*0.88, W, H], fill=(18, 13, 12, 200))
    for _ in range(60):
        yy = rng.uniform(H*0.885, H*0.99); x = rng.uniform(0, W); ln = rng.uniform(16, 80)
        dr.line([x, yy, x+ln, yy], fill=(255, 175, 95, int(rng.uniform(25, 80))), width=2)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1-0.42*np.clip(((xx-W/2)/(W*0.62))**2+((yy-H/2)/(H*0.62))**2, 0, 1)
    arr = np.asarray(im).astype(np.float32)*v[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

CFG = {
 'kaguya': dict(path='/home/hatch/workspace/your_files/eclipse_kaguya_v4.glb', flip=1,
   rim=(0.85, 0.55, 1.0), rim_k=0.50, spec_col=(1.0, 0.95, 1.0),
   spec={'gold-accessory': (0.85, 48), 'sword-metal': (0.7, 42), 'hair-vertex': (0.20, 30), 'suit-vertex': (0.03, 30), 'outfit-vertex': (0.03, 30), 'skin': (0.02, 18), 'hands-skin': (0.02, 18)},
   bg=bg_kaguya, out='/home/hatch/workspace/your_files/kaguya_beauty.png',
   bounds=([-0.90, -0.015], [0.54, 1.76]), outline=(38, 20, 66), outline_k=0.75, silhouette_only=True, bloom=(0.62, 0.36, 1.0), bloom_k=1.15, filter_edge=0.045),
 'vespers': dict(path='/home/hatch/workspace/your_files/vespers_knight_v2.glb', flip=-1,
   rim=(1.0, 0.62, 0.34), rim_k=0.55, spec_col=(1.0, 0.88, 0.72),
   spec={}, bg=bg_vespers, out='/home/hatch/workspace/your_files/vespers_beauty.png',
   bounds=([-0.62, -0.03], [1.08, 2.02]), outline=(16, 10, 12), bloom=(1.0, 0.6, 0.3), bloom_k=0.0),
 'kaguya_face': dict(path='/home/hatch/workspace/your_files/eclipse_kaguya_v4.glb', flip=1,
   rim=(0.85, 0.55, 1.0), rim_k=0.45, spec_col=(1.0, 0.95, 1.0),
   spec={'gold-accessory': (0.85, 48), 'hair-vertex': (0.20, 30), 'suit-vertex': (0.03, 30), 'skin': (0.02, 18), 'hands-skin': (0.02, 18)},
   bg=bg_kaguya, out='/home/hatch/workspace/your_files/kaguya_beauty_face.png',
   bounds=([-0.30, 1.24], [0.30, 1.82]), outline=(38, 20, 66), outline_k=0.75, silhouette_only=True, bloom=(0.62, 0.36, 1.0), bloom_k=0.6, filter_edge=0.045),
}

def main(which):
    cfg = CFG[which]
    parts, tex = collect(cfg['path'])
    shade(parts, cfg)
    if cfg['bounds'] is None:
        allpos = np.concatenate([p['pos'] for p in parts])
        lo = np.percentile(allpos, 0.02, axis=0); hi = np.percentile(allpos, 99.98, axis=0)
        # screen x = flip*x
        bounds = ([lo[0]-0.05, lo[1]-0.04], [hi[0]+0.05, hi[1]+0.06])
        print('auto bounds', bounds)
    else:
        bounds = cfg['bounds']
    SS = 2; Wf, Hf = 1050, 1500
    if which == 'kaguya_face': Wf, Hf = 1000, 1000
    col, dep, mask = rasterize(parts, tex, cfg, Wf*SS, Hf*SS, bounds)
    fg = (dep > -1e20).astype(np.float32)
    # close small mesh holes so outline/composite don't show dark quads
    fgim = Image.fromarray((fg*255).astype(np.uint8))
    closed = np.asarray(fgim.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17))).astype(np.float32)/255
    holes = (closed > 0.5) & (fg < 0.5)
    if holes.any():
        cimg0 = Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8))
        med0 = np.asarray(cimg0.filter(ImageFilter.MedianFilter(15))).astype(np.float32)/255
        col = np.where(holes[..., None], med0, col)
        dep = np.where(holes, np.median(dep[fg > 0.5]), dep)
        fg = np.maximum(fg, closed)
    oa = outline_alpha(dep, silhouette_only=cfg.get('silhouette_only', False))
    # compose at supersample res
    bg = cfg['bg'](Wf*SS, Hf*SS).convert('RGB')
    img = np.asarray(bg).astype(np.float32)/255
    # ground shadow
    sh = Image.new('L', (Wf*SS, Hf*SS), 0)
    ImageDraw.Draw(sh).ellipse([Wf*SS*0.24, Hf*SS*0.925, Wf*SS*0.80, Hf*SS*0.972], fill=150)
    sha = np.asarray(sh.filter(ImageFilter.GaussianBlur(26))).astype(np.float32)/255
    img *= (1-sha[..., None]*0.55)
    # despeckle: mesh holes show as dark quads; replace with local median
    cimg = Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8))
    med = np.asarray(cimg.filter(ImageFilter.MedianFilter(9))).astype(np.float32)/255
    lum = col.mean(2); mlum = med.mean(2)
    spk = ((mlum-lum) > 0.07) & (fg > 0)
    col = np.where(spk[..., None], med, col)
    img = img*(1-fg[..., None]) + np.clip(col, 0, 1)*fg[..., None]
    oc = np.array(cfg['outline'], np.float32)/255
    ok = cfg.get('outline_k', 0.82)
    img = img*(1-oa[..., None]*ok) + oc*oa[..., None]*ok
    out = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
    # bloom from emissive mask
    if cfg['bloom_k'] > 0 and mask.max() > 0:
        bm = Image.fromarray(mask).filter(ImageFilter.GaussianBlur(14*SS))
        bm2 = Image.fromarray(mask).filter(ImageFilter.GaussianBlur(44*SS))
        barr = (np.asarray(bm).astype(np.float32)*0.75 + np.asarray(bm2).astype(np.float32)*0.65)/255
        arr = np.asarray(out).astype(np.float32)/255
        arr += np.array(cfg['bloom'], np.float32) * barr[..., None] * cfg['bloom_k'] * 0.55
        out = Image.fromarray((np.clip(arr, 0, 1)*255).astype(np.uint8))
    out = out.resize((Wf, Hf), Image.LANCZOS)
    out.save(cfg['out']); print('saved', cfg['out'], out.size)

if __name__ == '__main__':
    main(sys.argv[1])
