#!/usr/bin/env python3
"""film.py <folder>: film a scene of the first street with the computer's mouse: every guest picture (frames/f0000.png and up), the game's sound
(sound.wav), take.txt. The game is running, stands in the first street and was started with PSX_X_DEBUG_PAUSE=1 (tools/run/kit.sh film).
The inputs are the SCENE below, so they are the same twice: a save state is taken, the scene is played picture by picture, the state is loaded again
and the scene is played at a stretch for the sound. PSX_INTERNAL_RESOLUTION=4x gives pictures at four times the console's size."""
import os, sys, time
from dbg import call, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/frames', exist_ok=True); CIRCLE = 0xFFFF & ~(1 << 13)
# (seconds of waiting, what, x, y): 'go' moves the pointer there and clicks (walk, use, talk), 'look' moves it there and gives the second click,
# 'wait' only waits. x, y in the screen's numbers (640x480).
SCENE = [(1.5, 'look', 470, 240), (6.0, 'go', 366, 320), (6.0, 'look', 100, 220), (6.5, 'go', 233, 280), (5.0, 'go', 470, 300), (22.0, 'wait', 0, 0)]      # the last: into the café
MOVE = 30                                     # pictures the pointer takes to reach its next place

def fail(why): sys.exit('FAILED: ' + why)
def step(n):
    while n > 0:
        k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def shot(path):
    if os.path.exists(path): os.remove(path)
    if not call('screenshot_hires', path=path).get('ok'): fail('no picture')
def state(op):
    r = call('savestate', op=op, slot=4)
    if not r.get('ok'): fail(f'savestate {op}: {r}')
    for _ in range(100):
        step(2); s = call('savestate_status')              # a state is written or read at a VBlank
        if not s.get('pending'):
            if not s.get('last_ok'): fail(f'savestate {op}: {s}')
            return
    fail(f'savestate {op} never done')

def plan():
    """picture number -> the calls made before it is played"""
    events, at, here = {}, 0, (320, 300)
    def add(i, cmd, **kw): events.setdefault(i, []).append((cmd, kw))
    for wait, what, x, y in SCENE:
        at += int(wait * 50)
        if what == 'wait': continue
        for i in range(1, MOVE + 1):
            t = i / MOVE; t = t * t * (3 - 2 * t)
            add(at + i, 'host_mouse', x=round(here[0] + (x - here[0]) * t) * WINDOW[0] // 640, y=round(here[1] + (y - here[1]) * t) * WINDOW[1] // 480, wheel=1)
        at += MOVE + 10; here = (x, y)
        if what == 'go': add(at, 'host_mouse', x=x * WINDOW[0] // 640, y=y * WINDOW[1] // 480, wheel=0)
        else: add(at, 'set_input', port=1, buttons=hex(CIRCLE), connected=1); add(at + 8, 'set_input', port=1, buttons='0xffff', connected=1)
    return events, at
def play(pictures):
    """The scene from its save state; returns the sound samples of its first and after its last picture."""
    state('load'); a = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    marks = sorted(set(events) | {total})
    at = 0
    while at < total:
        for cmd, kw in events.get(at, []):
            r = call(cmd, **kw)
            if not r.get('ok'): fail(f'{cmd}: {r}')
        if pictures: step(1); shot(f'{OUT}/frames/f{at:04d}.png'); at += 1
        else: nxt = next(m for m in marks if m > at); step(nxt - at); at = nxt
    b = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    return a, b

probe = f'{OUT}/window.png'; picture(probe); time.sleep(1)
with open(probe, 'rb') as f: head = f.read(24)
WINDOW = int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big'); os.remove(probe)
events, total = plan()
r = call('pause')
if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
state('save')
play(False)                                  # the first load of a run of the program does not replay the same (seen on Spyro)
play(True)
a, b = play(False)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
os.remove(f'{OUT}/one.wav')
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Broken Sword (French disc, SCES-00347), the macOS kit set up on this computer: the first street of Paris
pictures: frames/f0000.png to f{total - 1:04d}.png, {total}, every guest picture, 50 a second, internal resolution 4x of the console's lines, kept at 1280x960
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person, with the computer's mouse
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
print('FILM OK', total, 'pictures', (b - a) / 44100, 's of sound')
