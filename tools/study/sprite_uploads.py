#!/usr/bin/env python3
"""sprite_uploads.py <out.json>: which pictures the game sends to video memory, and which pictures of the disc they are.
The game is running and stands in the street (tools/run/kit.sh study). Every upload that still covers video memory is listed by the engine
(hd_uploads); its words are read back and compared, row by row, with the pictures of the disc's sprite resources."""
import collections, glob, json, os, sys, zlib
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'run')); sys.path.insert(0, os.path.join(here, '..', 'assets'))
from dbg import call
import brokensword_disc as disc
def ok(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): sys.exit(f'FAILED: {cmd}: {r}')
    return r
uploads = {}
vram = bytearray(1024 * 512 * 2)                                    # the game stands still in the street: George and the pointer do not move
for y in range(0, 512, 128):
    for x in range(0, 1024, 128):
        r = ok('vram_peek', x=x, y=y, w=128, h=128)['hex']
        for row in range(128):
            for col in range(128):
                v = int(r[(row * 128 + col) * 4:(row * 128 + col) * 4 + 4], 16); at = ((y + row) * 1024 + x + col) * 2; vram[at], vram[at + 1] = v & 255, v >> 8
open(os.path.splitext(sys.argv[1])[0] + '.vram', 'wb').write(vram)
sizes = lambda us: collections.Counter((u['w'], u['h'], u['in_pack']) for u in us).most_common(40)
for y in range(0, 512, 4):
    for x in range(0, 1024, 4):
        for u in ok('hd_uploads', x=x, y=y)['uploads']: uploads[u['serial']] = u
def words(x, y, w, h):
    out = bytearray()
    for row in range(y, y + h, 128):
        tall = min(128, y + h - row); parts = []
        for col in range(x, x + w, 128):
            wide = min(128, x + w - col); r = ok('vram_peek', x=col, y=row, w=wide, h=tall)['hex']
            parts.append((wide, r))
        for line in range(tall):
            for wide, r in parts:
                for i in range(wide): v = int(r[(line * wide + i) * 4:(line * wide + i) * 4 + 4], 16); out += bytes((v & 255, v >> 8))
    return bytes(out)
wanted = [u for u in uploads.values() if not (u['w'] <= 8 and u['h'] <= 16)]
print('sizes (words, lines, in pack):', sizes(uploads.values()))
print(len(uploads), 'uploads cover video memory,', len(wanted), 'are larger than a tile,', sum(u['in_pack'] for u in wanted), 'of them are pictures of the pack')
game = disc.Game(sorted(glob.glob(os.path.join(here, '..', '..', 'ISO', '*.cue')))[0])
byrows = collections.defaultdict(list)          # first two rows of a picture -> pictures that start so
widths = set(); forms = collections.Counter()
for res in sorted(game.found):
    data = game.resource(res)
    if data[:6] != b'Sprite': continue
    for i in range(int.from_bytes(data[20:24], 'little')):
        at = int.from_bytes(data[24 + 4 * i:28 + 4 * i], 'little'); form, _, w, h = data[at:at + 4], 0, int.from_bytes(data[at + 8:at + 10], 'little'), int.from_bytes(data[at + 10:at + 12], 'little')
        forms[form] += 1
    for w, h, dots in disc.frames(data):
        widths.add(w); byrows[(w, dots[:2 * w])].append((res, h, dots))
print('picture forms on the disc:', forms.most_common(8))
report = []
for u in sorted(wanted, key=lambda u: u['serial'])[-200:]:
    rx, ry, rw, rh = u['rect']
    if (rw, rh) != (u['w'], u['h']): continue
    data = words(rx, ry, rw, rh); wb = rw * 2
    best = None
    for w in (wb, wb - 1, wb - 2, wb - 3):
        if w not in widths: continue
        rows = [data[i * wb:i * wb + w] for i in range(rh)]
        for res, h, dots in byrows.get((w, b''.join(rows[:2])), []):
            n = 0
            while n < min(h, rh) and dots[n * w:(n + 1) * w] == rows[n]: n += 1
            pad = {data[i * wb + w:(i + 1) * wb] for i in range(rh)}
            if best is None or n > best['same_rows']: best = dict(res=res, width=w, lines=h, same_rows=n, pad=[p.hex() for p in sorted(pad)][:4])
    report.append(dict(u, match=best, head=data[:32].hex()))
json.dump(dict(report=report, uploads=list(uploads.values())), open(sys.argv[1], 'w'))
for r in report[-60:]: print(r['rect'], 'in_pack', r['in_pack'], 'match', r['match'])
