#!/usr/bin/env python3
"""explore.py step...: walk through the running game by hand and keep a picture and the engine's figures at each place.
  w12 wait 12 s    pSTART press, held 20 pictures (pSTART@2: second port)    s:name picture    f:name a picture every 2 s for 20 s    a sound figures    g video mode
  v:name the video memory's picture    x:name the picture at the internal resolution (IR=4x)    m:x,y put the game's cursor there    r:addr,words read the memory    n:name count the HD draws since the last n:    d:command[,key=value] ask the debug server    h:x,y the computer's mouse goes there (window units) and left clicks (o:x,y moves without clicking; H: and O: take screen units; R: right clicks there, screen units)"""
import json, struct, sys, time
from steps import *
window = None
counts, last = {}, [0, 0]                      # n:name: the textured draws since the last n:, [in HD, all] (docs/hd-coverage.json)
def to_window(x, y):                                                        # the screen's numbers to window units
    global window
    if not window: window = window_size()
    return x * window[0] // 640, y * window[1] // 480
def sound():
    s = call('audio_stats'); v = call('spu_voices'); say('audio', json.dumps(s)[:900]); say('voices', json.dumps(v)[:900])
for step in sys.argv[1:]:
    if step[0] == 'w': time.sleep(float(step[1:]))
    elif step[0] == 'p':
        k, _, port = step[1:].partition('@'); press(k, port=int(port or 1), hold=20)
    elif step.startswith('s:'):
        try: say('shot', shot(step[2:]))
        except SystemExit as e:                                         # the game shows nothing new: say whether it runs, keep its video memory
            a = frame(); time.sleep(2); say(e, 'frames in 2 s:', frame() - a, call('screenshot_file', path=f'{OUT}/v-{step[2:]}.png'))
    elif step.startswith('f:'):
        for i in range(10):
            shot(f'{step[2:]}-{i}'); say(step[2:], i, json.dumps(call('fmv_state'))[:300]); time.sleep(2)
    elif step == 'a': sound()
    elif step.startswith('x:'): say('hires', json.dumps(call('screenshot_hires', path=f'{OUT}/x-{step[2:]}.png')))       # the picture as drawn inside
    elif step.startswith('v:'): say('vram', json.dumps(call('screenshot_file', path=f'{OUT}/v-{step[2:]}.png')))
    elif step.startswith('m:'):
        for a, value in zip((0x800670C8, 0x800670CA), map(int, step[2:].split(','))):      # the screen's numbers
            for i in range(2): call('write_ram', addr=hex(a + i), val=hex(value >> 8 * i & 255))
        frames(4); say('cursor', u32(0x80067454), u32(0x8006745C))
    elif step.startswith('h:'):
        x, y = map(int, step[2:].split(',')); say('mouse', call('host_mouse', x=x, y=y)); frames(8); say('pointer', u32(0x80067454 + 4), u32(0x8006745C + 4))
    elif step.startswith('o:'):                                             # the computer's mouse moves there without a click (a wheel step)
        x, y = map(int, step[2:].split(',')); say('hover', call('host_mouse', x=x, y=y, wheel=1)); frames(8); say('pointer', u32(0x80067454 + 4), u32(0x8006745C + 4))
    elif step[0] in 'HO' and step[1:2] == ':':                              # h: and o: in the screen's numbers (640x480), whatever the window's size
        x, y = to_window(*map(int, step[2:].split(','))); say('hover' if step[0] == 'O' else 'mouse', call('host_mouse', x=x, y=y, wheel=int(step[0] == 'O'))); frames(8)
        say('pointer', u32(0x80067454 + 4), u32(0x8006745C + 4))
    elif step.startswith('R:'):
        x, y = to_window(*map(int, step[2:].split(','))); say('right click', call('host_mouse', x=x, y=y, right=1)); frames(8); say('pointer', u32(0x80067454 + 4), u32(0x8006745C + 4))
    elif step.startswith('r:'):
        a, n = step[2:].split(','); say(a, [hex(u32(int(a, 16) + 4 * i)) for i in range(int(n))])
    elif step.startswith('d:'):                                             # any debug command: d:name,key=value
        name, *args = step[2:].split(','); say(name, json.dumps(call(name, **{k: int(v, 0) if v[:1].isdigit() else v for k, v in (a.split('=') for a in args)}))[:4000])
    elif step == 'g': say(json.dumps(call('gpu_state'))[:900])
    elif step.startswith('n:'):
        h = call('hd_textures'); now = [h.get('applied_draws', 0), h.get('draw_queries', 0)]; counts[step[2:]] = [now[0] - last[0], now[1] - last[1]]; last = now
        say('count', step[2:], counts[step[2:]]); open(f'{OUT}/counts.json', 'w').write(json.dumps(counts, indent=1))
    else: sys.exit(f'unknown step {step}')
say('done', call('dispatch_stats'))
