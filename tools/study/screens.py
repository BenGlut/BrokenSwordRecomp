#!/usr/bin/env python3
"""screens.py <disc.cue> <output folder> [room ...]: the rooms' backgrounds rebuilt from the disc, one PNG a room, to look at (half height, as stored).
Never committed: they are the game's artwork."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import brokensword_disc as disc

def png(path, width, height, rgb):
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    lines = b''.join(b'\0' + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(lines, 6)) + chunk(b'IEND', b''))

if __name__ == '__main__':
    game, out = disc.Game(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
    for n in [int(a) for a in sys.argv[3:]] or range(disc.FIRST_ROOM, disc.LAST_ROOM + 1):
        found = game.background(n)
        if not found: print(n, 'no background read'); continue
        cols, rows, tiles, words = found; width, height = cols * 16, rows * 16
        colour = [bytes((w >> s & 31) * 255 // 31 for s in (0, 5, 10)) for w in words]
        pixels = [b''] * (width * height)
        for i, t in enumerate(tiles):
            y, x = divmod(i, cols)
            for line in range(16): at = (y * 16 + line) * width + x * 16; pixels[at:at + 16] = [colour[p] for p in t[line * 16:line * 16 + 16]]
        png(os.path.join(out, f'room-{n:02}.png'), width, height, b''.join(pixels))
        print(n, width, height * 2, len(tiles), 'tiles')
