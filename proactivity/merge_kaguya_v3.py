import json, struct, hashlib

SRC = "/home/hatch/workspace/your_files/eclipse_kaguya_v2.glb"      # delivered, pretty
FIX = "/home/hatch/workspace/proactivity/eclipse_kaguya_v2.glb"    # restored indices
OUT = "/home/hatch/workspace/proactivity/eclipse_kaguya_v3.glb"

def load(p):
    d = open(p,'rb').read()
    magic, ver, length = struct.unpack('<III', d[:12])
    assert magic == 0x46546C67 and ver == 2 and length == len(d), (hex(magic), ver, length, len(d))
    clen, ctype = struct.unpack('<II', d[12:20]); assert ctype == 0x4E4F534A
    js = json.loads(d[20:20+clen])
    off = 20+clen
    blen, btype = struct.unpack('<II', d[off:off+8]); assert btype == 0x004E4942
    return js, d[off+8:off+8+blen]

def acc_bytes(js, buf, ai):
    a = js['accessors'][ai]; bv = js['bufferViews'][a['bufferView']]
    assert 'byteStride' not in bv or bv.get('byteStride') is None
    start = bv.get('byteOffset',0) + a.get('byteOffset',0)
    comp = {5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a['componentType']]
    ncomp = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return buf[start:start + a['count']*comp*ncomp]

js, buf = load(SRC)
fjs, fbuf = load(FIX)

# frame-body = mesh 22 in both (81472 verts); verify attribute identity before swapping
sp = js['meshes'][22]['primitives'][0]; fp = fjs['meshes'][22]['primitives'][0]
assert js['accessors'][sp['attributes']['POSITION']]['count'] == 81472
assert fjs['accessors'][fp['attributes']['POSITION']]['count'] == 81472
for attr in ('POSITION','JOINTS_0','WEIGHTS_0'):
    h1 = hashlib.sha256(acc_bytes(js, buf, sp['attributes'][attr])).hexdigest()
    h2 = hashlib.sha256(acc_bytes(fjs, fbuf, fp['attributes'][attr])).hexdigest()
    print(attr, h1[:16], h2[:16], h1 == h2)
    assert h1 == h2, attr

idx = acc_bytes(fjs, fbuf, fp['indices'])
facc = fjs['accessors'][fp['indices']]
assert facc['componentType'] == 5125 and facc['count'] == 488832 and len(idx) == 488832*4
print('old tris', js['accessors'][sp['indices']]['count']//3, 'new tris', facc['count']//3)

# append indices to binary (4-byte aligned), new bufferView + accessor, repoint primitive
pad = (-len(buf)) % 4
new_buf = buf + b'\x00'*pad + idx
bv_idx = len(js['bufferViews'])
js['bufferViews'].append({'buffer':0, 'byteOffset':len(buf)+pad, 'byteLength':len(idx), 'target':34963})
acc_idx = len(js['accessors'])
vals = struct.unpack('<%dI' % facc['count'], idx)
js['accessors'].append({'bufferView':bv_idx, 'byteOffset':0, 'componentType':5125,
                        'count':facc['count'], 'type':'SCALAR',
                        'min':[min(vals)], 'max':[max(vals)]})
del vals
sp['indices'] = acc_idx
js['buffers'][0]['byteLength'] = len(new_buf)

jb = json.dumps(js, separators=(',',':')).encode()
jb += b' ' * ((-len(jb)) % 4)
bb = new_buf + b'\x00' * ((-len(new_buf)) % 4)
total = 12 + 8 + len(jb) + 8 + len(bb)
with open(OUT,'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, total))
    f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
print(OUT, total)
