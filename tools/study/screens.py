#!/usr/bin/env python3
"""screens.py <disc files folder> <output folder> [room ...]: rebuild the rooms' backgrounds from the disc, one PNG a room.
The room table is in SCES_003.47: 52 bytes a room (layers, width, height, grid width; 4 layer, 3 grid, 2 palette and 2 parallax resource ids).
A PlayStation background is 16x16 tiles of 8-bit indices at half height, each tile compressed (format facts: ScummVM's Sword1 engine)."""
import os, struct, sys, zlib
from clusters import index, read

ROOMS, FIRST_ROOM = 0x8004FE40, 1                                            # address and number of the first entry found (Paris, the cafe)

def room(exe, n):
    at = ROOMS + 52 * (n - FIRST_ROOM) - 0x80010000 + 0x800
    layers, width, height, grid = struct.unpack_from('<4H', exe, at)
    ids = struct.unpack_from('<11I', exe, at + 8)
    return dict(layers=layers, width=width, height=height, layer=ids[:4], grid=ids[4:7], palette=ids[7:9], parallax=ids[9:11])

def hif(d, at):
    """One compressed tile: a flag byte for 8 items, high bit first; 0 a byte, 1 a big-endian word (length-3 : distance-1), FFFF ends."""
    out = bytearray()
    while True:
        flags = d[at]; at += 1
        for bit in range(7, -1, -1):
            if not flags >> bit & 1: out.append(d[at]); at += 1; continue
            word = d[at] << 8 | d[at + 1]; at += 2
            if word == 0xFFFF: return bytes(out)
            for _ in range((word >> 12) + 3): out.append(out[-(word & 0xFFF) - 1])

def tiles(data, width, height):
    """(columns, rows, [256-byte tile]) of a background resource."""
    cols, half = width // 16, height // 2
    rows = (half + 15) // 16
    packed = data[:4] == b'PMOC'
    offsets = struct.unpack_from(f'<{cols * rows}I', data, 4)
    return cols, rows, [hif(data, o) if packed else data[o:o + 256] for o in offsets]

def palette(a, b):
    """256 RGB colours: the room's first 184 from one resource, the rest from the second; 6 bits a part, colour 0 black."""
    pal = bytearray(768)
    pal[:552] = a[:552]; pal[552:552 + min(216, len(b))] = b[:216]
    pal[:3] = bytes(3)
    return bytes(min(v << 2, 255) for v in pal)

def clut(a, b):
    """The 256 video-memory words the game writes for a room's palettes, at full light: each 6-bit part is (v - 3) / 2, a black colour
    other than colour 0 becomes 1 so that it is not transparent. Checked against the engine's palette hashes (check_tiles.py)."""
    raw = bytearray(768); raw[:552] = a[:552]; raw[552:552 + min(216, len(b))] = b[:216]
    words = [sum(max(raw[i * 3 + k] - 3, 0) >> 1 << 5 * k for k in range(3)) or 1 for i in range(256)]
    words[0] = 0
    return words

def png(path, width, height, rgb):
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    lines = b''.join(b'\0' + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(lines, 6)) + chunk(b'IEND', b''))

def background(folder, found, r):
    """(width, rows of pixels, palette indices) of a room's background at its stored half height."""
    cols, rows, ts = tiles(read(folder, found, r['layer'][0]), r['width'], r['height'])
    width, height = cols * 16, rows * 16
    pix = bytearray(width * height)
    for i, t in enumerate(ts):
        y, x = divmod(i, cols)
        for line in range(16): pix[(y * 16 + line) * width + x * 16:(y * 16 + line) * width + x * 16 + 16] = t[line * 16:line * 16 + 16]
    return width, height, bytes(pix), [len(t) for t in ts]

if __name__ == '__main__':
    folder, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    exe = open(os.path.join(folder, 'SCES_003.47'), 'rb').read(); found, _, _ = index(folder)
    for n in [int(a) for a in sys.argv[3:]] or range(1, 100):
        r = room(exe, n)
        if not r['layers'] or r['layer'][0] not in found: print(n, 'no background', r['width'], r['height']); continue
        try:
            width, height, pix, sizes = background(folder, found, r)
            pal = palette(read(folder, found, r['palette'][0]), read(folder, found, r['palette'][1]))
        except (IndexError, KeyError, struct.error) as e:
            print(n, 'not read:', type(e).__name__, e, r['width'], r['height']); continue
        rgb = b''.join(pal[p * 3:p * 3 + 3] for p in pix)
        png(os.path.join(out, f'room-{n:02}.png'), width, height, rgb)
        print(n, r['width'], r['height'], 'layers', r['layers'], 'tiles', len(sizes), 'sizes', sorted(set(sizes)))
