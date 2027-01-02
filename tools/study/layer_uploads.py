"""layer_uploads.py: how the game sends its foreground layers to video memory. The texture dump is on (dump_state.toml copied to the build's
mods/state.toml); the game goes from power-on to the first street and George walks, so that every kind of upload is written out."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'run'))
from steps import *
def step(n):
    while n > 0:
        k = min(n, 200); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
step(2000)
for keys, wait in (('START', 200), ('CROSS', 200), ('START', 200), ('CROSS', 2250)):
    put(1, keys); step(20); put(1); step(wait)
win = window_size()
for x, y in ((530, 330), (230, 300), (470, 320)):
    call('host_mouse', x=x * win[0] // 640, y=y * win[1] // 480); step(300)
say('done')
