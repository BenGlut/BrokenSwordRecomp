#!/usr/bin/env python3
"""clusters.py <folder with SWORDRES.RIF and *.CLU>: the game's resource index.
A resource id is cluster+1 (8 bits), group (8 bits), number (16 bits). Format facts as documented by ScummVM's Sword1 engine."""
import os, struct, sys

def index(folder):
    d = open(os.path.join(folder, 'SWORDRES.RIF'), 'rb').read(); at = 0
    def u32():
        nonlocal at
        v = struct.unpack_from('<I', d, at)[0]; at += 4; return v
    def flags(): return [u32() for _ in range(u32())]
    clusters = flags(); found = {}
    for c, here in enumerate(clusters):
        if not here: continue
        name = d[at:at + 32].split(b'\0')[0].decode('ascii'); at += 32
        for g, group in enumerate(flags()):
            if not group: continue
            for r, res in enumerate(flags()):
                if res: found[(c + 1) << 24 | g << 16 | r] = (name, u32(), u32())
    return found, at, len(d)

def read(folder, found, res):
    name, offset, length = found[res]
    with open(os.path.join(folder, name.upper() + '.CLU'), 'rb') as f:
        f.seek(offset); return f.read(length)

if __name__ == '__main__':
    found, used, size = index(sys.argv[1])
    print(f'{len(found)} resources, index read to {used} of {size} bytes')
    per = {}
    for name, offset, length in found.values():
        n, b, end = per.get(name, (0, 0, 0)); per[name] = (n + 1, b + length, max(end, offset + length))
    for name, (n, b, end) in per.items():
        path = os.path.join(sys.argv[1], name.upper() + '.CLU')
        print(f'{name}: {n} resources, {b} bytes, file {os.path.getsize(path) if os.path.exists(path) else "absent"}, last byte {end}')
