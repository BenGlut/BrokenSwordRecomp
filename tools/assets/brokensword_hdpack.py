#!/usr/bin/env python3
"""brokensword_hdpack.py - make an HD texture pack for Broken Sword: The Shadow of the Templars (SCES-00347) from your own disc.
Python 3, standard library only.

  brokensword_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N] [--rooms 1,2]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
The rooms' backgrounds and parallax planes are made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool contains no
game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brokensword_disc as disc
import dualpass as d
from xxh3 import xxh3
VERSION = 1      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
# The game writes its tiles one by one into texture pages that are already in use: without this the engine forgets the page's other tiles.
CONFIG = 'MaxVRAMWriteSplits: 1024\n'
M = d.PAD        # the neighbours that the passes see around a tile

def plane_tiles(words, cols, rows, cells, seen, arts, names):
    """one Art for each tile of a plane not met yet, with what lies around it on the screen; its name is the one the engine gives it in the game"""
    W, H = cols * 16, rows * 16; picture = [0] * (W * H)
    for (x, y), t in cells.items():
        for line in range(16): at = (y * 16 + line) * W + x * 16; picture[at:at + 16] = [words[i] for i in t[line * 16:line * 16 + 16]]
    for (tx, ty), t in sorted(cells.items(), key=lambda c: (c[0][1], c[0][0])):
        low, high = min(t), max(t)
        if high == 0: continue                                              # nothing to see
        name = 'texupload-P8-%016X-%016X-8x16-0-0-16x16-P%d-%d.png' % (xxh3(t), xxh3(struct.pack('<%dH' % (high - low + 1), *words[:high - low + 1])), low, high)
        if name in seen: continue
        seen.add(name)
        around = [picture[min(max(ty * 16 + y, 0), H - 1) * W + min(max(tx * 16 + x, 0), W - 1)] for y in range(-M, 16 + M) for x in range(-M, 16 + M)]
        around = [v or 0x8000 for v in d.filled(around, 16 + 2 * M, 16 + 2 * M)]    # the empty dots take a neighbour's colour for the AI
        pal = sorted({words[i] for i in t}); at = {c: i for i, c in enumerate(pal)}
        art = d.Art(16, 16, tuple(at[words[i]] for i in t), pal, around, M, flat=False, line=d.solid, more=(False, False))
        names.append((name, len(arts), None, False)); arts.append(art)

def reader(wanted):
    def read(source, only, say):
        game = disc.Game(source); arts = []; names = []; seen = set()
        rooms = [int(r) for r in only.split(',')] if only else list(wanted)
        for i, n in enumerate(rooms):
            say(.1 * i / len(rooms), 'Reading the disc: room %d of %d' % (i + 1, len(rooms)))
            planes, words = game.pictures(n)
            for cols, rows, cells in planes: plane_tiles(words, cols, rows, cells, seen, arts, names)
        return arts, names
    return read

if __name__ == '__main__':
    d.run(d.Tool('Broken Sword', 'brokensword_hdpack.py', VERSION, 'replacements', reader(range(disc.FIRST_ROOM, disc.LAST_ROOM + 1)), __doc__,
                 only=('--rooms', 'only these rooms, for a test'), config=CONFIG))
