#!/usr/bin/env python3
"""sprites.py <out.json> [pictures]: where the game puts its larger pictures in video memory and how it draws them.
The game is running, stands in the street and was started with PSX_X_DEBUG_PAUSE=1 by a build with the diagnostic recorders (tools/run/kit.sh probe).
For every picture: the uploads (GP0 A0) and the textured draws, from the engine's GP0 recorder."""
import collections, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'run'))
from dbg import call, window_size
out, pictures = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150
def ok(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): sys.exit(f'FAILED: {cmd}: {r}')
    return r
WINDOW = window_size(); ok('pause')
def point(x, y, wheel): ok('host_mouse', x=x * WINDOW[0] // 640, y=y * WINDOW[1] // 480, wheel=wheel)
def pad(bit): ok('set_input', port=1, buttons=hex(0xFFFF & ~(1 << bit)), connected=1); ok('step', frames=10, wait=True); ok('set_input', port=1, buttons='0xffff', connected=1)
def watch(name, pictures):
    """the uploads and textured draws of the next pictures"""
    uploads, draws, ops = collections.Counter(), collections.Counter(), collections.Counter(); e1 = 0
    for i in range(pictures):
        ok('step', frames=2, wait=True)
        span = ok('gpu_ring_stats'); newest = span['newest_frame']
        if not i: print(name, 'GP0 ring', span)
        for e in ok('gpu_frame_dump', frame=newest - 1, count=8192)['entries'] + ok('gpu_frame_dump', frame=newest - 2, count=8192)['entries']:
            op = int(e['op'], 16); w = [int(v, 16) for v in e['w']]; ops[e['op']] += 1
            if op == 0xA0: uploads[(w[1] & 0xFFFF, w[1] >> 16, w[2] & 0xFFFF, w[2] >> 16)] += 1
            elif op == 0xE1: e1 = w[0] & 0xFFFFFF
            elif 0x20 <= op < 0x40 and op & 4:
                step = 3 if op & 0x10 else 2; n = 4 if op & 8 else 3
                uv = [w[2 + step * k] for k in range(n)]
                u = [v & 255 for v in uv]; v = [t >> 8 & 255 for t in uv]; page = uv[1] >> 16
                draws[(e['op'], page & 0x1FF, uv[0] >> 16, min(u), min(v), max(u) - min(u), max(v) - min(v))] += 1
            elif 0x60 <= op < 0x80 and op & 4:
                size = (op >> 3) & 3
                wh = (w[3] & 0xFFFF, w[3] >> 16) if size == 0 else (1, 1) if size == 1 else (8, 8) if size == 2 else (16, 16)
                draws[(e['op'], e1 & 0x1FF, w[2] >> 16, w[2] & 255, w[2] >> 8 & 255, *wh)] += 1
    big = [k for k in uploads if not (k[2] == 8 and k[3] == 16)]
    print(name, 'opcodes', dict(ops))
    print(name, len(uploads), 'upload rectangles,', len(big), 'that are not tiles, at', len({k[:2] for k in big}), 'places')
    for k in sorted(big)[:25]: print(name, 'upload x=%d y=%d w=%d h=%d' % k, uploads[k])
    phases[name] = dict(uploads=[list(k) + [n] for k, n in uploads.items()], draws=[list(k) + [n] for k, n in draws.items()], ops=ops)
    json.dump(phases, open(out, 'w'))
phases = {}
point(366, 320, 1); ok('step', frames=30, wait=True); point(366, 320, 0)          # George walks
watch('walk', pictures)
point(470, 240, 1); ok('step', frames=30, wait=True); pad(13); watch('look', pictures // 2)    # the second click: George speaks, with words on screen
pad(0); ok('step', frames=100, wait=True); watch('panel', 20)                                  # SELECT: the game's panel
