#!/usr/bin/env python3
"""check_tiles.py <disc files folder> <dumps folder> <room>: do the tiles rebuilt from the disc carry the names the engine gave them in the game?
The dumps come from a run with tools/study/dump_state.toml that stayed in that room at full light."""
import os, re, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
from clusters import index, read
from screens import room, tiles, clut
from xxh3 import xxh3

folder, dumps, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
seen = {}
for name in os.listdir(dumps):
    m = re.match(r'texupload-P8-([0-9A-F]{16})-([0-9A-F]{16})-8x16-0-0-16x16-P(\d+)-(\d+)\.png', name)
    if m: seen.setdefault(int(m[1], 16), set()).add((int(m[2], 16), int(m[3]), int(m[4])))
exe = open(os.path.join(folder, 'SCES_003.47'), 'rb').read(); found, _, _ = index(folder); r = room(exe, n)
words = clut(*(read(folder, found, p) for p in r['palette']))
_, _, all_tiles = tiles(read(folder, found, r['layer'][0]), r['width'], r['height'])
pictures, palettes, places = 0, 0, 0
for t in all_tiles:
    known = seen.get(xxh3(t))
    if not known: continue
    low, high = min(t), max(t)
    mine = (xxh3(struct.pack(f'<{high - low + 1}H', *words[:high - low + 1])), low, high)       # the engine hashes as many words as the range has
    pictures += 1; palettes += mine in known
print(f'room {n}: {len(all_tiles)} tiles, {pictures} seen in the game, {palettes} of them with the same palette name')
sys.exit(0 if pictures and pictures == palettes else 1)
