"""brokensword_disc.py: the rooms' background and parallax tiles of Broken Sword (SCES-00347), read from the player's own disc. Python 3, standard library only.

SWORDRES.RIF indexes the *.CLU resource files; SCES_003.47 holds the room table (52 bytes a room: layers, width, height, grid width, then 4 layer,
3 grid, 2 palette and 2 parallax resource ids). A PlayStation background is 16x16 tiles of 8-bit indices at half height, each tile compressed.
Format facts as documented by ScummVM's Sword1 engine (GPL; no code of it is here)."""
import os, re, struct

ROOMS, FIRST_ROOM, LAST_ROOM = 0x8004FE40, 1, 99                             # address and number of the first entry, and the last one tried

class Disc:
    """the files of a disc image: a .cue or a raw .bin (2352 bytes a sector)"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'^\s*FILE\s+"?(.+?)"?\s+BINARY', f.read(), re.M | re.I)
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a raw disc image (2352 bytes a sector): ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * 2352); s = self.f.read(2352); return s[16:2064] if s[15:16] == b'\x01' else s[24:2072]
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                if name not in (b'\x00', b'\x01'):
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 8: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path, offset=0, length=None):
        lba, size = self.files[path]; length = size - offset if length is None else length; first = offset // 2048
        data = b''.join(self.sector(lba + n) for n in range(first, (offset + length + 2047) // 2048))
        return data[offset - first * 2048:offset - first * 2048 + length]

class Game:
    """the resources and rooms of a disc"""
    def __init__(self, source):
        self.disc = Disc(source)
        if 'SCES_003.47' not in self.disc.files: raise ValueError('not the French disc of Broken Sword (SCES-00347)')
        self.exe = self.disc.read('SCES_003.47'); self.found = index(self.disc.read('SWORDRES.RIF'))
    def resource(self, res):
        name, offset, length = self.found[res]
        return self.disc.read(name.upper() + '.CLU', offset, length)
    def room(self, n):
        at = ROOMS + 52 * (n - FIRST_ROOM) - 0x80010000 + 0x800
        layers, width, height, grid = struct.unpack_from('<4H', self.exe, at)
        ids = struct.unpack_from('<11I', self.exe, at + 8)
        return dict(layers=layers, width=width, height=height, layer=ids[:4], grid=ids[4:7], palette=ids[7:9], parallax=ids[9:11])
    def background(self, n):
        """(columns, rows, [256-byte tile], 256 video memory words) of a room, or None when it has none or its form is not read yet"""
        r = self.room(n)
        if not r['layers'] or r['layer'][0] not in self.found or any(p not in self.found for p in r['palette']): return None
        try: cols, rows, ts = tiles(self.resource(r['layer'][0]), r['width'], r['height'])
        except (IndexError, struct.error): return None                     # half width and tall rooms
        return cols, rows, ts, clut(*(self.resource(p) for p in r['palette']))

    def foregrounds(self, n):
        """[(columns, rows, {(column, row): 64-byte tile}, {(column, row): 128 bytes sent for it})] of a room's foreground layers"""
        r = self.room(n); out = []
        for res, grid in zip(r['layer'][1:r['layers']], r['grid']):
            if res in self.found and grid in self.found:
                try: out.append(layer(self.resource(res), self.resource(grid), r['width'], r['height']))
                except (IndexError, struct.error): pass                     # a form that is not read yet
        return out

    def pictures(self, n):
        """[(columns, rows, {(column, row): tile})] of a room, the background first and then its parallax planes, and the room's 256 words"""
        found = self.background(n)
        if not found: return [], None
        cols, rows, ts, words = found
        out = [(cols, rows, {(i % cols, i // cols): t for i, t in enumerate(ts)})]
        for res in self.room(n)['parallax']:
            if res in self.found:
                try: out.append(parallax(self.resource(res)))
                except (IndexError, struct.error): pass                     # a form that is not read yet
        return out, words

def layer(data, grid, width, height):
    """(columns, rows, {(column, row): tile}, {(column, row): the tile and the 64 bytes after it}) of a foreground layer, the things that stand in front of the characters: a "Layer" resource is tiles of
    16x4 stored dots (16x8 on the screen) behind a header of 20 bytes, and its grid, behind 28 bytes, names one (from 1, 0 for none) for each such
    place of the room and of a margin around it: 8 places at the left and right, 16 above and below"""
    wide, tall = width // 16 + 16, height // 8 + 32
    if data[:5] != b'Layer' or len(grid) < 28 + 2 * wide * tall: raise IndexError('not a foreground layer')
    cells, followed = {}, {}
    for i, n in enumerate(struct.unpack_from(f'<{wide * tall}H', grid, 28)):
        tile = data[20 + 64 * (n - 1):20 + 64 * n] if n else b''
        if len(tile) == 64:
            cells[i % wide, i // wide] = tile
            followed[i % wide, i // wide] = data[20 + 64 * (n - 1):20 + 64 * n + 64].ljust(128, b'\0')
    return wide, tall, cells, followed

def index(d):
    """resource id (cluster+1, group, number) -> (cluster name, offset, length), from SWORDRES.RIF"""
    at = 0
    def u32():
        nonlocal at
        v = struct.unpack_from('<I', d, at)[0]; at += 4; return v
    def flags(): return [u32() for _ in range(u32())]
    found = {}
    for c, here in enumerate(flags()):
        if not here: continue
        name = d[at:at + 32].split(b'\0')[0].decode('ascii'); at += 32
        for g, group in enumerate(flags()):
            if not group: continue
            for r, res in enumerate(flags()):
                if res: found[(c + 1) << 24 | g << 16 | r] = (name, u32(), u32())
    return found

def hif(d, at):
    """one compressed tile: a flag byte for 8 items, high bit first; 0 a byte, 1 a big-endian word (length-3 : distance-1), FFFF ends"""
    out = bytearray()
    while True:
        flags = d[at]; at += 1
        for bit in range(7, -1, -1):
            if not flags >> bit & 1: out.append(d[at]); at += 1; continue
            word = d[at] << 8 | d[at + 1]; at += 2
            if word == 0xFFFF: return bytes(out)
            for _ in range((word >> 12) + 3): out.append(out[-(word & 0xFFF) - 1])

def tiles(data, width, height):
    """(columns, rows, [256-byte tile]) of a background resource"""
    cols, rows = width // 16, (height // 2 + 15) // 16
    offsets = struct.unpack_from(f'<{cols * rows}I', data, 4)
    out = [hif(data, o) if data[:4] == b'PMOC' else data[o:o + 256] for o in offsets]
    if any(len(t) != 256 for t in out): raise IndexError('not a background of tiles')
    return cols, rows, out

def parallax(d):
    """(columns, rows, {(column, row): tile}) of a parallax plane: "PARA", the size, then columns, rows and tile count at 10, a column and a row
    byte for each tile, an offset for each, and the compressed tiles (offsets from their start); only the cells that show something have a tile,
    and a tile may stand outside the grid (99, 99)"""
    if d[:4] != b'PARA': raise IndexError('not a parallax plane')
    cols, rows, n = struct.unpack_from('<3H', d, 10)
    offsets = struct.unpack_from(f'<{n}I', d, 16 + 2 * n)
    cells = {(d[16 + 2 * i], d[17 + 2 * i]): hif(d, 16 + 6 * n + o) for i, o in enumerate(offsets)}
    if any(len(t) != 256 for t in cells.values()): raise IndexError('not a parallax plane')
    return cols, rows, cells

def frames(data):
    """(width, lines, bytes) of each picture of a sprite resource (characters, objects, the game's buttons), as the game sends it to the video
    memory: one byte a dot, every other line of the screen. On this disc every form's name ("JIM ", "RLE7", "RLE0", "NONE") stands before the
    same compression as the tiles. A wide one may be stored at half its width. A picture that does not unpack to its size is not read."""
    if data[:6] != b'Sprite': return
    for i in range(struct.unpack_from('<I', data, 20)[0]):
        at = struct.unpack_from('<I', data, 24 + 4 * i)[0]
        form, _, w, h = struct.unpack_from('<4sIHH', data, at)
        if form not in (b'JIM ', b'RLE7', b'RLE0', b'NONE'): continue
        try: dots = hif(data, at + 16)
        except IndexError: continue
        if w < 2 or h < 2: continue
        if len(dots) < (h // 2 - 4) * w:                                  # less than the height says: half the width, or a form that is not read
            if w % 4 or abs(len(dots) - w // 2 * (h // 2)) > w: continue
            w //= 2
        lines = len(dots) // w
        if lines and not w % 2: yield w, lines, dots[:lines * w]

def pointers(data):
    """(width, lines, bytes) of each picture of a pointer resource (cluster 4, group 1: the mouse's arrow and what it turns into over things):
    the number of pictures, their width and height, 58 bytes of header in all, then one byte a dot, not compressed"""
    if len(data) < 58: return
    n, w, h = struct.unpack_from('<3H', data)
    if not (0 < n <= 64 and 0 < w <= 128 and not w % 2 and 0 < h <= 128 and 0 <= len(data) - 58 - n * w * h < 4): return
    for i in range(n): yield w, h, data[58 + i * w * h:58 + (i + 1) * w * h]

def clut(a, b):
    """the 256 video memory words the game writes for a room's palettes, at full light: the first 184 colours from one resource, the rest from
    the second; each 6-bit part is (v - 3) / 2, and a black colour other than colour 0 becomes 1 so that it is not transparent"""
    raw = bytearray(768); raw[:552] = a[:552]; raw[552:552 + min(216, len(b))] = b[:216]
    words = [sum(max(raw[i * 3 + k] - 3, 0) >> 1 << 5 * k for k in range(3)) or 1 for i in range(256)]
    words[0] = 0
    return words
