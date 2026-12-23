#!/usr/bin/env python3
"""Inspect a GLB: meshes, skins/joints, morph targets, animations, materials, images."""
import json, struct, sys, os
from collections import Counter

path = sys.argv[1]
data = open(path, 'rb').read()
assert data[:4] == b'glTF', 'not a GLB'
length = struct.unpack('<I', data[8:12])[0]
off = 12
gltf = None
bin_len = 0
while off < length:
    clen, ctype = struct.unpack('<I4s', data[off:off+8])
    chunk = data[off+8:off+8+clen]
    if ctype == b'JSON':
        gltf = json.loads(chunk)
    elif ctype == b'BIN\x00':
        bin_len = clen
    off += 8 + clen

print(f"file: {path}  size: {os.path.getsize(path)/1e6:.2f} MB  bin chunk: {bin_len/1e6:.2f} MB")
print("generator:", gltf.get('asset', {}).get('generator'))
print("extensionsUsed:", gltf.get('extensionsUsed'))
nodes = gltf.get('nodes', [])
meshes = gltf.get('meshes', [])
skins = gltf.get('skins', [])
print(f"nodes: {len(nodes)}  meshes: {len(meshes)}  skins: {len(skins)}  materials: {len(gltf.get('materials',[]))}  images: {len(gltf.get('images',[]))}  textures: {len(gltf.get('textures',[]))}")

total_tris = 0
for i, m in enumerate(meshes):
    tris = 0
    morphs = 0
    for p in m['primitives']:
        idx = p.get('indices')
        if idx is not None:
            tris += gltf['accessors'][idx]['count'] // 3
        morphs = max(morphs, len(p.get('targets', [])))
    total_tris += tris
    names = m.get('extras', {}).get('targetNames') or []
    print(f"  mesh[{i}] {m.get('name','?')}: {tris} tris, {len(m['primitives'])} prims, {morphs} morphs"
          + (f", morph names sample: {names[:8]}" if names else ""))
print(f"total triangles: {total_tris}")

for i, s in enumerate(skins):
    joints = s.get('joints', [])
    jnames = [nodes[j].get('name', '?') for j in joints]
    print(f"  skin[{i}] {s.get('name','?')}: {len(joints)} joints")
    print("    joints:", ", ".join(jnames[:80]))

anims = gltf.get('animations', [])
print(f"animations: {len(anims)}")
for a in anims:
    paths = Counter(ch['target']['path'] for ch in a['channels'])
    times = [gltf['accessors'][s['input']].get('max', [0])[0] for s in a['samplers']]
    print(f"  {a.get('name','?')}: {len(a['channels'])} channels {dict(paths)}, duration ~{max(times) if times else 0:.2f}s")

for i, mat in enumerate(gltf.get('materials', [])):
    pbr = mat.get('pbrMetallicRoughness', {})
    print(f"  material[{i}] {mat.get('name','?')}: alpha={mat.get('alphaMode','OPAQUE')} "
          f"baseColorTex={'baseColorTexture' in pbr} normalTex={'normalTexture' in mat} "
          f"rough={pbr.get('roughnessFactor')} ext={list(mat.get('extensions',{}).keys())}")

imgs = gltf.get('images', [])
if imgs:
    print("images:", Counter(im.get('mimeType', '?') for im in imgs))
