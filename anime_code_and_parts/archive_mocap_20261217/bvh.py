"""Minimal BVH parser + forward kinematics -> world joint positions."""
import math
import numpy as np

def parse_bvh(path):
    text = open(path).read().split()
    # token stream parse of hierarchy
    joints = []          # dict name, offset, channels, parent
    stack = []
    i = 0
    motion_start = None
    frames = frame_time = None
    # simpler: line based hierarchy, then numeric motion block
    lines = open(path).read().splitlines()
    li = 0
    while li < len(lines):
        line = lines[li].strip(); li += 1
        if line.startswith(("ROOT", "JOINT")):
            name = line.split()[1]
            joints.append(dict(name=name, offset=np.zeros(3), channels=[],
                               parent=stack[-1] if stack else -1, end=False))
            stack.append(len(joints)-1)
        elif line.startswith("End Site"):
            joints.append(dict(name=stack and joints[stack[-1]]["name"]+"_end",
                               offset=np.zeros(3), channels=[],
                               parent=stack[-1] if stack else -1, end=True))
            stack.append(len(joints)-1)
        elif line.startswith("OFFSET"):
            joints[stack[-1]]["offset"] = np.array([float(v) for v in line.split()[1:4]])
        elif line.startswith("CHANNELS"):
            parts = line.split()
            joints[stack[-1]]["channels"] = parts[2:2+int(parts[1])]
        elif line == "}":
            stack.pop()
        elif line.startswith("MOTION"):
            break
    while li < len(lines):
        line = lines[li].strip(); li += 1
        if line.startswith("Frames:"):
            frames = int(line.split()[1])
        elif line.startswith("Frame Time:"):
            frame_time = float(line.split()[2])
            break
    data = np.loadtxt(lines[li:li+frames])
    if data.ndim == 1:
        data = data[None, :]
    # channel index per joint
    idx = 0
    for j in joints:
        j["chan_idx"] = idx
        idx += len(j["channels"])
    return joints, data, frame_time

def _rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == "X":
        return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    if axis == "Y":
        return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def fk(joints, data):
    """Return dict name -> (frames,3) world positions."""
    n = len(data)
    world_R = [None]*len(joints)
    world_p = [None]*len(joints)
    out = {}
    for ji, j in enumerate(joints):
        ci = j["chan_idx"]; ch = j["channels"]
        pos = np.tile(j["offset"], (n, 1)).astype(float)
        for k, cname in enumerate(ch):
            if cname == "Xposition": pos[:, 0] = data[:, ci+k]
            elif cname == "Yposition": pos[:, 1] = data[:, ci+k]
            elif cname == "Zposition": pos[:, 2] = data[:, ci+k]
        # rotation matrix per frame (vectorized build)
        R = np.tile(np.eye(3), (n, 1, 1))
        for k, cname in enumerate(ch):
            if cname.endswith("rotation"):
                axis = cname[0]
                ang = np.radians(data[:, ci+k])
                c, s = np.cos(ang), np.sin(ang)
                M = np.tile(np.eye(3), (n, 1, 1))
                if axis == "X":
                    M[:,1,1]=c; M[:,1,2]=-s; M[:,2,1]=s; M[:,2,2]=c
                elif axis == "Y":
                    M[:,0,0]=c; M[:,0,2]=s; M[:,2,0]=-s; M[:,2,2]=c
                else:
                    M[:,0,0]=c; M[:,0,1]=-s; M[:,1,0]=s; M[:,1,1]=c
                R = R @ M
        if j["parent"] >= 0:
            pR, pp = world_R[j["parent"]], world_p[j["parent"]]
            wp = pp + np.einsum("nij,nj->ni", pR, pos)
            wR = pR @ R
        else:
            wp, wR = pos, R
        world_R[ji], world_p[ji] = wR, wp
        out[j["name"]] = wp
    return out

def load(path):
    joints, data, ft = parse_bvh(path)
    return fk(joints, data), ft
