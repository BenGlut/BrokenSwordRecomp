#!/usr/bin/env python3
"""brokensword_hdpack.py - make an HD texture pack for Broken Sword: The Shadow of the Templars (SCES-00347) from your own disc.
Python 3, standard library only.

  brokensword_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N] [--rooms 1,2]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
The rooms' backgrounds, parallax planes and foreground layers, the characters, the objects, the pointer and the inventory's icons are made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool contains no
game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import collections, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brokensword_disc as disc
import dualpass as d
from xxh3 import xxh3
VERSION = 5      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
# The game writes its tiles one by one into texture pages that are already in use: without this the engine forgets the page's other tiles.
CONFIG = 'MaxVRAMWriteSplits: 1024\n'
M = d.PAD        # the neighbours that the passes see around a tile
# A character is sent in a rectangle a few lines higher than its picture, with what was in memory before in those lines.
INI = 'trailing_rows = 8\n'
LARGEST = d.PAGE // 2 - 2 * d.PAD        # the widest and highest picture that a page of the AI holds

class Picture(d.Art):
    """an Art of a sprite picture: what the AI sees around it is worked out when a pass asks, in the pass's own process, not for 25,000 pictures at the start"""
    close = True      # the colours it is given are those of most rooms: the game may draw it in others
    @property
    def around(self):
        col = [self.pal[v] for v in self.px]; iy, ix = d.around(self.w, self.h, False, False); full = d.filled(col, self.w, self.h)
        return [full[y * self.w + x] or 0x8000 for y in iy for x in ix]
    @around.setter
    def around(self, value): pass

def plane_tiles(words, cols, rows, cells, seen, arts, names, tall=16, followed=None):
    """one Art for each tile of a plane not met yet, with what lies around it on the screen; its name is the one the engine gives it in the game.
    A foreground layer's tile is `tall` = 4 stored lines, and the game sends it in a rectangle of 8: the 64 bytes that follow it in its resource
    go along (`followed` = {(column, row): those 128 bytes}), though only the tile is drawn."""
    W, H = cols * 16, rows * tall; picture = [0] * (W * H)
    for (x, y), t in cells.items():
        for line in range(tall): at = (y * tall + line) * W + x * 16; picture[at:at + 16] = [words[i] for i in t[line * 16:line * 16 + 16]]
    for (tx, ty), t in sorted(cells.items(), key=lambda c: (c[0][1], c[0][0])):
        low, high = min(t), max(t)
        if high == 0: continue                                              # nothing to see
        sent, size = (followed[tx, ty], '8x8-0-0-16x4') if followed else (t, '8x16-0-0-16x16')
        name = 'texupload-P8-%016X-%016X-%s-P%d-%d.png' % (xxh3(sent), xxh3(struct.pack('<%dH' % (high - low + 1), *words[:high - low + 1])), size, low, high)
        if name in seen: continue
        seen.add(name)
        around = [picture[min(max(ty * tall + y, 0), H - 1) * W + min(max(tx * 16 + x, 0), W - 1)] for y in range(-M, tall + M) for x in range(-M, 16 + M)]
        around = [v or 0x8000 for v in d.filled(around, 16 + 2 * M, tall + 2 * M)]    # the empty dots take a neighbour's colour for the AI
        pal = sorted({words[i] for i in t}); at = {c: i for i, c in enumerate(pal)}
        art = d.Art(16, tall, tuple(at[words[i]] for i in t), pal, around, M, flat=False, line=d.solid, more=(False, False))
        names.append((name, len(arts), None, False)); arts.append(art)

def sprites(game, rooms, say, arts, names):
    """one Art for each picture of a sprite or pointer resource: the characters, the objects, the pointer and the inventory's icons. Its pack picture holds palette entries, so
    one picture serves every room and every fade. The colours that the two passes see are those of most rooms of the resource's cluster."""
    colours = collections.defaultdict(collections.Counter)
    for n in range(disc.FIRST_ROOM, disc.LAST_ROOM + 1):
        try: room = game.room(n)
        except (struct.error, IndexError): continue
        if room['layers'] and room['layer'][0] in game.found and all(p in game.found for p in room['palette']):
            words = tuple(disc.clut(*(game.resource(p) for p in room['palette'])))
            for cluster in (game.found[room['layer'][0]][0].lower(), None): colours[cluster][words] += 1
    clusters = {game.found[game.room(n)['layer'][0]][0].lower() for n in rooms if game.room(n)['layer'][0] in game.found} if len(rooms) < 5 else None
    seen = set(); found = sorted(game.found)
    for i, res in enumerate(found):
        if i % 200 == 0: say(.1 + .05 * i / len(found), 'Reading the disc: characters and objects')
        cluster = game.found[res][0].lower()
        if clusters is not None and cluster not in clusters | {'general'}: continue
        data = game.resource(res)
        if res >> 16 in (0x400, 0x405): continue      # the fonts and the game's panel have palettes of their own: left as on the disc
        pointer = res >> 16 in (0x401, 0x402)      # the pointer, and the inventory's icons, which are kept the same way
        if not pointer and data[:6] != b'Sprite': continue
        pal = (colours.get(cluster) or colours[None]).most_common(1)[0][0]
        for w, h, dots in (disc.pointers if pointer else disc.frames)(data):
            name = '%08x-index.png' % zlib.crc32(dots)
            if name in seen or max(dots) == 0 or w > LARGEST or h > LARGEST: continue
            seen.add(name)
            names.append((name, len(arts), d.INDEX, False))
            arts.append(Picture(w, h, dots, pal, m=M, line=d.solid, more=(False, False)))

def reader(wanted):
    def read(source, only, say):
        game = disc.Game(source); arts = []; names = []; seen = set()
        rooms = [int(r) for r in only.split(',')] if only else list(wanted)
        for i, n in enumerate(rooms):
            say(.1 * i / len(rooms), 'Reading the disc: room %d of %d' % (i + 1, len(rooms)))
            planes, words = game.pictures(n)
            for cols, rows, cells in planes: plane_tiles(words, cols, rows, cells, seen, arts, names)
            if planes:
                for cols, rows, cells, followed in game.foregrounds(rooms[i]): plane_tiles(words, cols, rows, cells, seen, arts, names, 4, followed)
        sprites(game, rooms, say, arts, names)
        return arts, names
    return read

if __name__ == '__main__':
    d.run(d.Tool('Broken Sword', 'brokensword_hdpack.py', VERSION, 'replacements', reader(range(disc.FIRST_ROOM, disc.LAST_ROOM + 1)), __doc__,
                 only=('--rooms', 'only these rooms, for a test'), config=CONFIG, ini=INI))
