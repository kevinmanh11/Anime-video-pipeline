"""Merge Sculta costume GLB meshes into BoneDry swordswoman GLB."""
from pygltflib import GLTF2, Node
import copy

base = GLTF2().load('out/swordswoman.glb')
cost = GLTF2().load('out/costume.glb')
base_bin = base.binary_blob()
cost_bin = cost.binary_blob()
pad = (4 - len(base_bin) % 4) % 4
offset = len(base_bin) + pad

bv0 = len(base.bufferViews); acc0 = len(base.accessors)
mat0 = len(base.materials or []); mesh0 = len(base.meshes); node0 = len(base.nodes)

for bv in cost.bufferViews:
    nbv = copy.deepcopy(bv); nbv.byteOffset = (nbv.byteOffset or 0) + offset
    base.bufferViews.append(nbv)
for acc in cost.accessors:
    na = copy.deepcopy(acc)
    if na.bufferView is not None: na.bufferView += bv0
    base.accessors.append(na)
base.materials = (base.materials or []) + copy.deepcopy(cost.materials or [])
for m in cost.meshes:
    nm = copy.deepcopy(m)
    for p in nm.primitives:
        for attr in ('POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0','JOINTS_0','WEIGHTS_0'):
            v = getattr(p.attributes, attr, None)
            if v is not None: setattr(p.attributes, attr, v + acc0)
        if p.indices is not None: p.indices += acc0
        if p.material is not None: p.material += mat0
    base.meshes.append(nm)
for n in cost.nodes:
    nn = copy.deepcopy(n)
    if nn.mesh is not None: nn.mesh += mesh0
    base.nodes.append(nn)
    base.nodes[0].children.append(len(base.nodes) - 1)

base.set_binary_blob(base_bin + b'\x00' * pad + cost_bin)
base.buffers[0].byteLength = len(base_bin) + pad + len(cost_bin)
base.save('out/swordswoman_costume.glb')
print('merged nodes', len(base.nodes), 'meshes', len(base.meshes))
