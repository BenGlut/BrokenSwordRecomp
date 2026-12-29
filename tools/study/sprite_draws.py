#!/usr/bin/env python3
"""sprite_draws.py <out.json> <pack folder>: every textured drawing of one frame that is not a background tile, with the picture it reads.
The game is running and stands in the street, in the recording build (tools/run/kit.sh probe): a player's build keeps no list of drawings.
For each drawing: the texels it asks for, the uploads that cover its first texel, and whether the HD pack has a sprite picture for them."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'run'))
from dbg import call
def ok(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): sys.exit(f'FAILED: {cmd}: {r}')
    return r
time.sleep(2)
counters = call('mod_counters'); print('counters:', json.dumps(counters)[:600])
stats = ok('gpu_ring_stats'); print('ring:', json.dumps(stats)[:400])
now = ok('frame')['frame']
entries = []
for f in range(now - 2, now - 12, -1):
    entries = ok('gpu_frame_dump', frame=f, count=8192)['entries']
    if len(entries) > 50: break
print('frame', f, 'has', len(entries), 'commands')
page = 0; draws = []
s11 = lambda v: (v & 0x7FF) - 0x800 if v & 0x400 else v & 0x7FF
for e in entries:
    w = [int(x, 16) for x in e['w']]; op = w[0] >> 24
    if op == 0xE1: page = w[0] & 0x1FF; continue
    if 0x20 <= op < 0x40 and op & 4:                                  # textured triangle or quad
        n = 4 if op & 8 else 3; step = 3 if op & 16 else 2
        xy = [(s11(w[1 + i * step]), s11(w[1 + i * step] >> 16)) for i in range(n)]
        uv = [(w[2 + i * step] & 255, w[2 + i * step] >> 8 & 255) for i in range(n)]
        clut = w[2] >> 16; page = (page & ~0x1FF) | (w[2 + step] >> 16 & 0x1FF)
    elif 0x60 <= op < 0x80 and op & 4:                                # textured rectangle
        x, y = s11(w[1]), s11(w[1] >> 16); u, v = w[2] & 255, w[2] >> 8 & 255; clut = w[2] >> 16
        size = op >> 3 & 3; rw, rh = (w[3] & 0xFFFF, w[3] >> 16) if size == 0 else ((1, 1), (8, 8), (16, 16))[size - 1]
        xy = [(x, y), (x + rw, y + rh)]; uv = [(u, v), (u + rw, v + rh)]
    else: continue
    us, vs = [p[0] for p in uv], [p[1] for p in uv]; xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    draws.append(dict(op=f'{op:02X}', page=page, clut=clut, depth=page >> 7 & 3, u=(min(us), max(us)), v=(min(vs), max(vs)),
                      screen=(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)), xy=xy, uv=uv))
kinds = {}
for d in draws: kinds.setdefault((d['op'], d['depth'], d['u'][1] - d['u'][0], d['v'][1] - d['v'][0]), []).append(d)
print('textured drawings by (command, depth, texels wide, texels high): count')
for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1]))[:30]: print(' ', k, len(v))
pack = os.path.join(sys.argv[2], 'replacements'); names = set(os.listdir(pack)) if os.path.isdir(pack) else set()
print('pack:', len(names), 'files', sum(n.endswith('-index.png') for n in names), 'sprite pictures')
shown = []
for k, v in kinds.items():
    if len(v) > 12: continue                                          # tiles of the background and its planes come by the hundred
    for d in v:
        per = 4 >> min(d['depth'], 2); px, py = (d['page'] & 15) * 64, (d['page'] >> 4 & 1) * 256
        at = (px + d['u'][0] // per, py + d['v'][0]); ups = ok('hd_uploads', x=at[0], y=at[1])['uploads']
        for u in ups: u['file'] = '%s-index.png' % u['hash'] in names
        d['first_texel_at'] = at; d['wanted_words'] = (at[0], at[1], (d['u'][1] + per - 1) // per - d['u'][0] // per, d['v'][1] - d['v'][0]); d['uploads'] = ups
        shown.append(d)
for d in sorted(shown, key=lambda d: d['screen'])[:60]:
    print(d['op'], 'depth', d['depth'], 'screen', d['screen'], 'u', d['u'], 'v', d['v'], 'clut', (d['clut'] & 63) * 16, d['clut'] >> 6,
          'reads', d['wanted_words'], 'uploads', [(u['rect'], u['w'], u['h'], u['hash'], u['in_pack'], u['file']) for u in d['uploads']])
call('present_shot', path=os.path.abspath(os.path.splitext(sys.argv[1])[0] + '.png'))
json.dump(dict(draws=draws, shown=shown), open(sys.argv[1], 'w'))
