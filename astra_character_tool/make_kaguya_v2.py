#!/usr/bin/env python3
"""Kaguya GLB v2: repair uint16 index overflow on frame-body, bake material
colors, paint torso top + face via COLOR_0 (bind-pose coordinates).
Does not overwrite the original. Lightweight: numpy, one mesh at a time."""
import json, struct, sys
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/astra_character_tool')
from render_preview import load, acc, world_mats

SRC = '/home/hatch/workspace/your_files/eclipse_kaguya.glb'
DST = '/home/hatch/workspace/proactivity/eclipse_kaguya_v2.glb'

SKIN = (0.98, 0.80, 0.68)
HAIR = (0.23, 0.16, 0.30)
GOLD = (0.85, 0.65, 0.25)
VIOLET = (0.35, 0.20, 0.55)
OUTFIT = (0.30, 0.22, 0.62)
SILVER = (0.78, 0.80, 0.86)
TOP = (0.28, 0.20, 0.66)      # torso top, close to outfit indigo-violet
HIP = (0.20, 0.15, 0.48)      # belt/hip band under skirt

# node -> (name, baseColor or None=white because COLOR_0 carries the color)
NODE_INFO = {
    8: ('head-mesh', None), 9: ('hair', HAIR),
    11: ('hair-accessory-gold', GOLD), 12: ('hair-accessory-gold-2', GOLD),
    13: ('hair-accessory-drop', GOLD),
    14: ('earring-gem', VIOLET), 15: ('earring-left', VIOLET), 16: ('earring-right', VIOLET),
    23: ('hand-left', SKIN), 28: ('hand-right', SKIN),
    52: ('frame-body', None), 53: ('yoi-settings-2', OUTFIT),
    42: ('sword-blade', None), 43: ('sword-blade-glow', None),  # keep real purple
}
for ni in range(30, 41):
    NODE_INFO[ni] = (f'sword-part-{ni-29}', SILVER)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def maxedge(pos, ii):
    a, b, c = pos[ii[:, 0]], pos[ii[:, 1]], pos[ii[:, 2]]
    return np.maximum(np.maximum(np.linalg.norm(a - b, axis=1),
                                  np.linalg.norm(b - c, axis=1)),
                      np.linalg.norm(c - a, axis=1))

def repair_indices(pos, idx):
    """uint16 overflow: true index is wrapped or wrapped+65536.
    Pick per-triangle the combination with the shortest max edge (bind pose)."""
    best = idx.copy(); beste = maxedge(pos, idx)
    limit = len(pos) - 65536
    for mask in range(1, 8):
        ii = idx.copy(); ok = np.ones(len(idx), bool)
        for k in range(3):
            if mask >> k & 1:
                ok &= idx[:, k] < limit
                ii[:, k] += 65536
        ii = np.clip(ii, 0, len(pos) - 1)
        e = np.where(ok, maxedge(pos, ii), 9e9)
        upd = e < beste
        best[upd] = ii[upd]; beste[upd] = e[upd]
    return best, beste

def skinned_pos(g, buf, node_i, pos):
    W = world_mats(g)
    sk = g['skins'][g['nodes'][node_i]['skin']]
    ibm = acc(g, buf, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    mats = np.array([W[j] @ ibm[k] for k, j in enumerate(sk['joints'])])
    prim = g['meshes'][g['nodes'][node_i]['mesh']]['primitives'][0]
    J = acc(g, buf, prim['attributes']['JOINTS_0']).astype(int)
    Wt = acc(g, buf, prim['attributes']['WEIGHTS_0']).astype(np.float64)
    ph = np.concatenate([pos.astype(np.float64), np.ones((len(pos), 1))], axis=1)
    out = np.zeros((len(pos), 3))
    for k in range(4):
        out += Wt[:, k:k+1] * np.einsum('nij,nj->ni', mats[J[:, k]], ph)[:, :3]
    return out

def paint_body(pos):
    """COLOR_0 for frame-body from bind-pose coords, following the game
    shader (suitStyle 2) torso zones: crop top y~1.205..yoke, straps above,
    belly skin, belt/hip band below y~1.06. Arms/legs stay skin."""
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    ax = np.abs(x)
    col = np.tile(np.array(SKIN, dtype=np.float64), (len(pos), 1))
    torso_w = 0.102 + 0.083 * smoothstep(1.11, 0.92, y) + 0.037 * smoothstep(1.14, 1.31, y)
    torso = ax <= np.minimum(torso_w + 0.015, 0.150)
    # yoke line (top edge of the top), from shader yokeY()
    fr = 1.392 - 0.046 * np.exp(-(ax / 0.032) ** 2) - 0.012 * smoothstep(0.09, 0.13, ax)
    bk = 1.352 + 0.014 * smoothstep(0.03, 0.10, ax)
    yoke = bk + (fr - bk) * smoothstep(-0.03, 0.01, z)
    top = torso & (y >= 1.205) & (y <= yoke)
    strap = (z > 0.0) & (y > yoke) & (y < 1.462) & \
            (np.abs(ax - 0.064 + 0.48 * (y - 1.393)) < 0.010)
    hip = torso & (y >= 0.90) & (y <= 1.060)
    col[top | strap] = TOP
    col[hip] = HIP
    return col, int(top.sum()), int(strap.sum()), int(hip.sum())

def paint_head(pos):
    """COLOR_0 face: eyes/brows/mouth/blush. Eye centres (+-0.0365, 1.612),
    mouth y 1.565 from the game face shader constants."""
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    ax = np.abs(x)
    col = np.tile(np.array(SKIN, dtype=np.float64), (len(pos), 1))
    front = z > 0.050
    # blush (soft)
    d = ((ax - 0.048) / 0.020) ** 2 + ((y - 1.590) / 0.010) ** 2
    a = np.where(front & (z > 0.040), 0.38 * np.exp(-d), 0.0)
    col = col * (1 - a[:, None]) + np.array([0.98, 0.60, 0.60]) * a[:, None]
    # sclera, iris, pupil
    def ellipse(cx, cy, rx, ry):
        return front & ((((ax - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) < 1.0)
    col[ellipse(0.0365, 1.612, 0.0165, 0.0115)] = (0.97, 0.96, 0.98)
    col[ellipse(0.0365, 1.612, 0.0110, 0.0140)] = (0.36, 0.20, 0.68)
    col[ellipse(0.0365, 1.612, 0.0050, 0.0070)] = (0.10, 0.05, 0.18)
    # upper lash line + outer wing
    dd = np.sqrt(((ax - 0.0365) / 0.0165) ** 2 + ((y - 1.612) / 0.0135) ** 2)
    lash = front & (dd > 0.92) & (dd < 1.30) & (y > 1.614)
    wing = front & (ax > 0.050) & (ax < 0.060) & (np.abs(y - 1.620 - (ax - 0.050) * 0.5) < 0.0028)
    col[lash | wing] = (0.16, 0.10, 0.20)
    # brows
    brow_y = 1.644 + 0.004 * (1 - ((ax - 0.037) / 0.019) ** 2)
    brow = front & (ax > 0.017) & (ax < 0.057) & (np.abs(y - brow_y) < 0.0026)
    col[brow] = col[brow] * 0.3 + np.array(HAIR) * 0.7
    # mouth
    col[ellipse(0.0, 1.565, 0.0090, 0.0034)] = (0.86, 0.46, 0.50)
    col[ellipse(0.0, 1.565, 0.0080, 0.0013)] = (0.62, 0.28, 0.34)
    stats = dict(iris=int(ellipse(0.0365, 1.612, 0.0110, 0.0140).sum()),
                 lash=int((lash | wing).sum()), brow=int(brow.sum()),
                 mouth=int(ellipse(0.0, 1.565, 0.0090, 0.0034).sum()))
    return col, stats

def main():
    g, buf = load(SRC)
    buf = bytearray(buf)
    stats = {}

    # --- frame-body index repair + skinned long-edge filter (node 52) ---
    prim52 = g['meshes'][g['nodes'][52]['mesh']]['primitives'][0]
    pos52 = acc(g, buf, prim52['attributes']['POSITION']).astype(np.float32)
    idx = acc(g, bytes(buf), prim52['indices']).reshape(-1, 3).astype(np.int64)
    stats['tris_total'] = len(idx)
    stats['bind_long_before'] = int((maxedge(pos52, idx) > 0.06).sum())
    idx_new, beste = repair_indices(pos52, idx)
    stats['tris_index_changed'] = int((idx_new != idx).any(1).sum())
    idx = idx_new
    stats['bind_long_after'] = int((beste > 0.06).sum())
    spos = skinned_pos(g, bytes(buf), 52, pos52).astype(np.float32)
    se = maxedge(spos, idx)
    keep = se <= 0.06
    stats['skinned_long_dropped'] = int((~keep).sum())
    idx = idx[keep]
    stats['tris_final'] = len(idx)
    del spos, se, beste

    # --- COLOR_0 paints ---
    col52, n_top, n_strap, n_hip = paint_body(pos52.astype(np.float64))
    stats.update(top_verts=n_top, strap_verts=n_strap, hip_verts=n_hip)
    prim8 = g['meshes'][g['nodes'][8]['mesh']]['primitives'][0]
    pos8 = acc(g, bytes(buf), prim8['attributes']['POSITION']).astype(np.float64)
    col8, face_stats = paint_head(pos8)
    stats['face'] = face_stats

    # --- append new binary data: uint32 indices, COLOR_0 x2 ---
    def append(data_bytes, target=None):
        while len(buf) % 4:
            buf.append(0)
        off = len(buf)
        buf.extend(data_bytes)
        bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data_bytes)}
        if target:
            bv['target'] = target
        g['bufferViews'].append(bv)
        return len(g['bufferViews']) - 1

    idx_bytes = idx.astype(np.uint32).tobytes()
    bv = append(idx_bytes, 34963)
    acc_idx = g['accessors'][prim52['indices']]
    acc_idx.update(bufferView=bv, componentType=5125, count=int(idx.size))
    acc_idx.pop('byteOffset', None)

    for prim, col in [(prim52, col52), (prim8, col8)]:
        cbytes = np.clip(np.round(col * 255), 0, 255).astype(np.uint8).tobytes()
        bv = append(cbytes, 34962)
        g['accessors'].append({'bufferView': bv, 'componentType': 5121,
                                'count': len(col), 'type': 'VEC3', 'normalized': True})
        prim['attributes']['COLOR_0'] = len(g['accessors']) - 1

    # --- node names + material colors ---
    for ni, (name, color) in NODE_INFO.items():
        node = g['nodes'][ni]
        node['name'] = name
        if 'mesh' not in node:
            continue
        mesh = g['meshes'][node['mesh']]
        mesh['name'] = name
        mat = g['materials'][mesh['primitives'][0]['material']]
        mat['name'] = name
        pbr = mat.setdefault('pbrMetallicRoughness', {})
        if color is not None:
            pbr['baseColorFactor'] = [color[0], color[1], color[2], 1.0]
        elif ni in (8, 52):
            pbr['baseColorFactor'] = [1.0, 1.0, 1.0, 1.0]  # COLOR_0 carries color
        # sword blade keeps its real purple baseColorFactor untouched

    # compact: drop unreferenced bufferViews (old uint16 indices)
    used = sorted({a['bufferView'] for a in g['accessors'] if 'bufferView' in a})
    newbuf = bytearray(); remap = {}
    for old in used:
        bv = g['bufferViews'][old]
        while len(newbuf) % 4:
            newbuf.append(0)
        remap[old] = len(remap)
        seg = buf[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        bv['byteOffset'] = len(newbuf)
        newbuf.extend(seg)
    g['bufferViews'] = [g['bufferViews'][o] for o in used]
    for a in g['accessors']:
        if 'bufferView' in a:
            a['bufferView'] = remap[a['bufferView']]
    buf = newbuf
    stats['buffer_compacted_bytes'] = len(buf)
    g['buffers'][0]['byteLength'] = len(buf)
    js = json.dumps(g, separators=(',', ':')).encode()
    while len(js) % 4:
        js += b' '
    binchunk = bytes(buf)
    while len(binchunk) % 4:
        binchunk += b'\x00'
    total = 12 + 8 + len(js) + 8 + len(binchunk)
    with open(DST, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binchunk), 0x004E4942)); f.write(binchunk)
    stats['out_bytes'] = total
    print(json.dumps(stats, indent=1))

if __name__ == '__main__':
    main()
