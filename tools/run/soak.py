#!/usr/bin/env python3
"""soak.py <minutes>: play the running game for <minutes> from the first street, at normal speed and without a pause: the computer's mouse clicks
places of the screen (walk, look), the pad's Circle gives the right button's click (use, talk), and both are tried on a talk's icons. The panel (SELECT) is never
opened, so nothing is saved or erased. Every 30 seconds: VBlanks a second (50 on this disc), sound underruns, the sound heard, unknown code, memory,
and every two minutes a picture. Ends FAILED on a slow half minute, a sound underrun, unknown code, or a picture that no longer changes.
Start it through tools/run/kit.sh soak <set up kit folder> <minutes>."""
import random, subprocess, sys, time
from steps import *

if len(sys.argv) < 2: sys.exit(__doc__)
MINUTES = float(sys.argv[1]); random.seed(1996)
with open(shot('window'), 'rb') as f: head = f.read(24)
WINDOW = int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')

def mouse(x, y, click):
    """x, y in the screen's numbers (640x480); without a click the mouse only moves (a wheel step)."""
    r = call('host_mouse', x=x * WINDOW[0] // 640, y=y * WINDOW[1] // 480, wheel=0 if click else 1)
    if not r.get('ok'): fail(f'mouse: {r}')
def sound():
    a = call('audio_stats'); o = a.get('out', {})
    return o.get('underruns', 0), o.get('overflow_drops', 0), a['taps'][2]['audible']
def host():                                  # what the sound device has read so far (rule C46)
    a = call('audio_stats'); h = a['taps'][2]
    return a['out']['active'], a['out']['mode'], h['frames'] / h['rate']
def made(): return call('audio_stats')['taps'][0]['audible']      # what the game makes, before the player's volume: the test runs at volume 0
pid = subprocess.check_output(['lsof', '-t', '-iTCP:4388', '-sTCP:LISTEN'], text=True).split()[0]
def of_game(field): return subprocess.check_output(['ps', '-o', field + '=', '-p', pid], text=True).strip()
def memory(): return int(of_game('rss')) // 1024
def cpu(): return sum(float(v) * 60 ** i for i, v in enumerate(reversed(of_game('time').split(':'))))

print('video:', call('vblank_rate'))
hd0 = call('hd_textures')
h0 = host(); c0 = cpu(); t0 = last = time.time(); f1 = frame(); s0 = s1 = sound(); m0 = m1 = made(); bad = []; n = 0; slowest = 99; old = None; same_looks = 0; peak = 0
tried = {'left': [0, 0], 'right': [0, 0]}                                        # clicks in the bar of a talk's icons: [made, then words heard]
while time.time() - t0 < MINUTES * 60:
    if random.random() < 0.25:                                              # the icons of a talk, at the bottom: without them a talk never ends
        x, button = random.choice((40, 80, 120, 160, 200)), random.choice(('left', 'right'))
        mouse(x, 456, False); time.sleep(1); m = made()
        if button == 'left': mouse(x, 456, True)
        else: press('CIRCLE', hold=12, after=20)                            # the pad's Circle: the same as the mouse's right button for the game
        time.sleep(5); words = (made() - m) / 44100; tried[button][0] += 1; tried[button][1] += words > 1
        if words > 1: print(f'        icon at {x}, {button} button: {words:.1f} s of sound in the 5 s after', flush=True)
    else:
        x, y = random.randint(20, 620), random.randint(60, 420)
        mouse(x, y, False); time.sleep(0.4); mouse(x, y, True); time.sleep(random.uniform(1.5, 4))
        if random.random() < 0.3: press('CIRCLE', hold=8, after=20); time.sleep(2)      # use and talk
    now = time.time()
    if now - last < 30: continue
    f, snd, mk, d = frame(), sound(), made(), call('dispatch_stats'); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1; m = memory(); peak = max(peak, m)
    print(f'{now - t0:6.0f} s  {v:5.2f} a second  underruns {snd[0] - s1[0]}  dropped {snd[1] - s1[1]}  made {(mk - m1) / 44100:5.1f} s of sound  '
          f'unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  {m} MB', flush=True)
    if v < 49: bad.append(f'{v:.1f} VBlanks a second at {now - t0:.0f} s')
    if snd[0] != s1[0]: bad.append(f'{snd[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 4 == 0:
        new = pixels(shot(f'soak-{n // 4:02d}')); same_looks = same_looks + 1 if same(old, new, 0.01) else 0; old = new
        if same_looks >= 2: bad.append(f'the same picture for six minutes at {now - t0:.0f} s')
    last, f1, s1, m1 = time.time(), f, snd, mk
    if n == 2 and (host()[2] - h0[2]) / (last - t0) < 0.5: fail('the sound device reads nothing: no count of gaps is possible')      # rule C46: stop at once
d = time.time() - t0; h1 = host(); read = h1[2] - h0[2]; hd1 = call('hd_textures')
print(f'{d / 60:.1f} minutes, slowest half minute {slowest:.2f} VBlanks a second, {100 * (cpu() - c0) / d:.0f} % of a core, memory {peak} MB at most')
print(f'host: active {h1[0]}, mode {h1[1]}, {read:.0f} s of sound read in {d:.0f} s ({read / d:.3f}), sound underruns {sound()[0] - s0[0]}, the game made {(made() - m0) / 44100:.0f} s of sound')
q = hd1.get('draw_queries', 0) - hd0.get('draw_queries', 0)
if q: print(f'HD: {100 * (hd1["applied_draws"] - hd0["applied_draws"]) / q:.1f} % of the textured draws ({q})')
if h1[0] != 1 or h1[1] != 'bridge-pull' or read / d < 0.97: bad.append('the sound device did not read the sound: the underrun count says nothing')
print('bar of the icons, clicks followed by sound: ' + ', '.join(f'{k} {v[1]} of {v[0]}' for k, v in tried.items()))
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
