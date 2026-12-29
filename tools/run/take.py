#!/usr/bin/env python3
"""take.py <folder> <mode>: the site's film take (rule C24), run by tools/run/take.sh on a build with the debug tools
(IR=4x PSX_X_DEBUG_PAUSE=1). The game starts from power-on; every input is given at a VBlank counted from there, so a run is the same twice.
take-hd, take-orig: the same 15 s in the first street, hd/ (HD textures) and original/ (pack off, the console's dithering), every picture, 1280x720
(the middle of the 4:3 picture as a screen shows it). Two starts, not a save state: a loaded state scrolls a few VBlanks apart and shows no HD.
sound: sound.wav, the 30 s with the most speech on the way through the road works and the café.
stills: HD pictures along that way; title: the start without a press, every two seconds (the title is in the intro film).
probe, probe2, explore: how the scenes were found (what each side leads to; which parts of an HD picture stay as on the disc)."""
import glob, os, shutil, struct, subprocess, sys, tempfile, zlib
from steps import *

T, MODE = os.path.abspath(sys.argv[1]), sys.argv[2]
RATE, SLOT = 50, 3
WIN = window_size()

def step(n):
    while n > 0:
        k = min(n, 200); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def tap_key(keys, hold=20, after=20): put(1, keys); step(hold); put(1); step(after)
def mouse(x, y, what='click'):
    """x, y in the screen's numbers (640x480): move there, or left click, or right click"""
    kw = dict(right=1) if what == 'right' else dict(wheel=int(what == 'move'))
    r = call('host_mouse', x=x * WIN[0] // 640, y=y * WIN[1] // 480, **kw)
    if not r.get('ok'): fail(f'mouse: {r}')

def hires(path):
    """the game's picture at the internal resolution; the engine writes its PNGs uncompressed: the same picture, deflated"""
    if os.path.exists(path): os.remove(path)
    if not call('screenshot_hires', path=path).get('ok'): return False
    d = open(path, 'rb').read(); i, chunks = 8, []
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); chunks.append((k, d[i + 8:i + 8 + n])); i += 12 + n
    z = zlib.compress(zlib.decompress(b''.join(c for k, c in chunks if k == b'IDAT')), 1)
    with open(path, 'wb') as f:
        f.write(d[:8])
        for k, c in [x for x in chunks if x[0] not in (b'IDAT', b'IEND')] + [(b'IDAT', z), (b'IEND', b'')]:
            f.write(struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c)))
    return True
def size(path):
    with open(path, 'rb') as f: return struct.unpack('>II', f.read(24)[16:24])
def sips(*args): subprocess.run(['sips', *args], check=True, capture_output=True)
def framed(files):
    """640x256 drawn dots at 4x, shown by a screen as 4:3: brought to 1280x960, then the middle 720 rows (16:9, inside the game's picture)"""
    files = [f for f in files if size(f) != (1280, 720)]
    if not files: return
    w, h = size(files[0])
    for i in range(0, len(files), 100):
        sips('-z', '960', '1280', *files[i:i + 100]); sips('-c', '720', '1280', *files[i:i + 100])
    say('framed', len(files), 'pictures from', f'{w}x{h}', 'to', '%dx%d' % size(files[0]))

def bmp(path, high=None, wide=None):
    d = tempfile.mkdtemp(); out = f'{d}/x.bmp'
    sips(*(['-z', str(high), str(wide)] if high else []), '-s', 'format', 'bmp', path, '--out', out)
    b = open(out, 'rb').read(); shutil.rmtree(d)
    off = struct.unpack_from('<I', b, 10)[0]; w, h = struct.unpack_from('<ii', b, 18); q = struct.unpack_from('<H', b, 28)[0] // 8
    row = (w * q + 3) // 4 * 4; rows = [b[off + i * row:off + i * row + w * q] for i in range(abs(h))]
    return rows[::-1] if h > 0 else rows, q
def as_on_disc(hd, original, out=None):
    """8x8 blocks of the 1280x720 pictures that are not flat and are the same in both: drawn from the disc's own pixels in the HD one.
    With `out`, the HD picture with those blocks painted red."""
    (a, q), (b, _) = bmp(hd), bmp(original); same_blocks, seen = [], 0
    for y in range(0, len(a), 8):
        for x in range(0, len(a[0]) // q, 8):
            one = [r[x * q:(x + 8) * q] for r in a[y:y + 8]]
            if len({r[i:i + q] for r in one for i in range(0, len(r), q)}) < 6: continue      # flat: black borders, plain sky
            seen += 1
            if one == [r[x * q:(x + 8) * q] for r in b[y:y + 8]]: same_blocks.append((x, y))
    if out:
        rows = [bytearray(r) for r in a]
        for x, y in same_blocks:
            for r in rows[y:y + 8]:
                for i in range(x * q, (x + 8) * q, q): r[i:i + 3] = b'\x00\x00\xff'
        w = len(rows[0]) // q; data = b''.join(bytes(r) + b'\0' * (-len(r) % 4) for r in reversed(rows))
        with open(out + '.bmp', 'wb') as f:
            f.write(b'BM' + struct.pack('<IHHI', 54 + len(data), 0, 0, 54) + struct.pack('<IiiHHIIiiII', 40, w, len(rows), 1, q * 8, 0, len(data), 0, 0, 0, 0) + data)
        sips('-s', 'format', 'png', out + '.bmp', '--out', out); os.remove(out + '.bmp')
    return len(same_blocks), seen

def hd(on):
    call('hd_textures', replacements=int(on)); call('dithering', mode=0 if on else 1)
def both(name):
    """one picture with the pack and one without, two VBlanks apart: what the pack leaves as on the disc"""
    hires(f'{T}/probe/{name}-hd.png'); hd(False); step(4); hires(f'{T}/probe/{name}-orig.png'); hd(True); step(4)
    framed([f'{T}/probe/{name}-hd.png', f'{T}/probe/{name}-orig.png'])
    say(name, 'blocks as on the disc: %d of %d' % as_on_disc(f'{T}/probe/{name}-hd.png', f'{T}/probe/{name}-orig.png', f'{T}/probe/{name}-mark.png'))

def state(op):
    r = call('savestate', op=op, slot=SLOT)
    if not r.get('ok'): fail(f'savestate {op}: {r}')
    for _ in range(100):
        step(2); s = call('savestate_status')
        if not s.get('pending'):
            if not s.get('last_ok'): fail(f'savestate {op}: {s}')
            return
    fail(f'savestate {op} never done')

def to_street(every=None):
    """from power-on to George in the first street; `every`: a picture each 100 VBlanks on the way, for the title"""
    n = [0]
    def wait(v):
        while v > 0:
            k = min(v, 100 - n[0] % 100) if every else v; step(k); v -= k; n[0] += k
            if every and n[0] % 100 == 0: hires(f'{every}/start-{n[0] // 100:02d}.png')
    wait(2000)
    for key, after in (('START', 200), ('CROSS', 200), ('START', 200), ('CROSS', 2250)): tap_key(key); n[0] += 40; wait(after)

def plan(scene):
    """(seconds of waiting, what, x, y) -> {VBlank: [calls]}; 'walk' left clicks, 'look' right clicks; the pointer takes 30 VBlanks to get there"""
    events, at, here = {}, 0, (320, 300)
    for wait, what, x, y in scene:
        at += int(wait * RATE)
        if what == 'wait': continue
        for i in range(1, 31):
            t = i / 30; t = t * t * (3 - 2 * t)
            events.setdefault(at + i, []).append((round(here[0] + (x - here[0]) * t), round(here[1] + (y - here[1]) * t), 'move'))
        at += 40; here = (x, y)
        events.setdefault(at, []).append((x, y, 'right' if what == 'look' else 'click'))
    return events
def play(events, first, last, pictures=None):
    """VBlanks first..last of the plan; with `pictures`, one picture for each in that folder, numbered from `first`"""
    marks = sorted(set(events) | {last})
    at = first
    while at < last:
        for x, y, what in events.get(at, []): mouse(x, y, what)
        if pictures:
            step(1)
            if not hires(f'{pictures}/f{at - first:04d}.png'): fail('no picture')
            at += 1
        else:
            nxt = min(m for m in marks + [last] if m > at); nxt = min(nxt, last); step(nxt - at); at = nxt

# The take and the sound, VBlanks from the street. (seconds of waiting, what, x, y)
SKIP, PICTURES = 100, 750
SCENE = [(0.2, 'walk', 530, 330), (6.0, 'walk', 230, 300), (6.0, 'walk', 470, 320)]
SOUND = 1500
TALK = [(0.2, 'look', 470, 240), (7.0, 'look', 100, 220), (7.0, 'walk', 366, 320), (3.0, 'look', 233, 280), (6.0, 'look', 440, 330)]

def one_pass(name, on):
    """from power-on, so that both passes are made the same way (a loaded state scrolls a few VBlanks apart, and shows no HD)"""
    os.makedirs(f'{T}/{name}', exist_ok=True)
    hd(on); to_street(); put(1)
    events = plan(SCENE); play(events, 0, SKIP); before = call('hd_textures').get('applied_draws', 0)
    play(events, SKIP, SKIP + PICTURES, f'{T}/{name}')
    draws = call('hd_textures').get('applied_draws', 0) - before
    say('take,', name, PICTURES, 'pictures, HD draws', draws)
    if bool(draws) != on: fail('the pack is not as asked')
    if call('dispatch_stats').get('miss_total'): fail('code was called that nobody translated')
    framed(sorted(glob.glob(f'{T}/{name}/*.png')))
    return draws
def take_hd():
    open(f'{T}/hd-draws', 'w').write(str(one_pass('hd', True))); print('TAKE OK')
def take_orig():
    one_pass('original', False)
    apart = []
    for k in range(0, PICTURES, 10):                           # the same play: the two pictures of a VBlank look alike when small
        (a, _), (b, _) = bmp(f'{T}/hd/f{k:04d}.png', 90, 160), bmp(f'{T}/original/f{k:04d}.png', 90, 160)
        apart.append((sum(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q)) / (90 * len(a[0])), k))
    say('two passes, mean difference at 160x90: %.1f at most (f%04d), %.1f on average' % (*max(apart), sum(x for x, _ in apart) / len(apart)))
    worst = max((as_on_disc(f'{T}/hd/f{k:04d}.png', f'{T}/original/f{k:04d}.png')[0], k) for k in range(0, PICTURES, 50))
    say('blocks as on the disc in an HD picture, at most %d (f%04d)' % worst)
    as_on_disc(f'{T}/hd/f{worst[1]:04d}.png', f'{T}/original/f{worst[1]:04d}.png', f'{T}/mark.png')
    open(f'{T}/take.txt', 'w').write(f'''Broken Sword (French disc, SCES-00347) 0.2.0, the macOS kit set up on this computer, built again with the debug tools
pictures: hd/ and original/ f0000.png to f{PICTURES - 1:04d}.png, 50 a second (every VBlank), 1280x720: the middle 16:9 of the game's 4:3 picture, 4x inside
hd: DualPass HD on ({open(f"{T}/hd-draws").read()} draws replaced), dithering off; original: pack off, the console's dithering
both from power-on, same inputs at the same VBlanks
sound: sound.wav, 44100 Hz stereo, 30 s on the way through the road works and the café, the game's speech
how it was played: by a script, not a person, with the computer's mouse
''')
    print('TAKE OK')

def sound():
    """the way to the café with its talks, all recorded; the 30 s with the most in them are kept"""
    import array, wave
    to_street()
    def total(): return call('audio_wav', path=f'{T}/one.wav', tap=0, start=-1, count=1)['tap_total']
    s0 = total(); play(plan(TO_CAFE), 0, int(sum(w for w, *_ in TO_CAFE) * RATE)); step(1500); count = total() - s0
    r = call('audio_wav', path=f'{T}/long.wav', tap=0, start=str(s0), count=str(count))
    if not r.get('ok'): fail(f'no sound: {r}')
    w = wave.open(f'{T}/long.wav'); rate, ch = w.getframerate(), w.getnchannels(); data = array.array('h', w.readframes(w.getnframes())); w.close()
    second = rate * ch; loud = [sum(v * v for v in data[i:i + second:8]) for i in range(0, len(data) - second + 1, second)]
    first = max(range(max(1, len(loud) - 29)), key=lambda i: sum(min(v, 4e10) > 2e9 for v in loud[i:i + 30]))
    out = wave.open(f'{T}/sound.wav', 'wb'); out.setnchannels(ch); out.setsampwidth(2); out.setframerate(rate)
    out.writeframes(data[first * second:(first + 30) * second].tobytes()); out.close()
    levels = [int((v / (second / 8)) ** .5) for v in loud[first:first + 30]]
    say('sound: 30 s from second', first, 'of', len(loud), '- seconds with a voice (level over 1000):', sum(l > 1000 for l in levels), levels)
    os.remove(f'{T}/one.wav'); os.remove(f'{T}/long.wav'); print('TAKE OK')

def explore():
    """play by chance from the first street (as soak.py does), as fast as the game runs, a picture every ten seconds: for the alley"""
    import random; random.seed(1996); os.makedirs(f'{T}/explore', exist_ok=True)
    hd(True); to_street(); call('turbo', enabled=1); n, nxt = 0, 0; at = 0
    while at < 60000:
        if random.random() < 0.25:
            x, what = random.choice((42, 80, 118, 156, 194)), random.choice(('click', 'right'))
            mouse(x, 456, 'move'); step(50); mouse(x, 456, what); step(250); at += 300
        else:
            x, y = random.randint(20, 620), random.randint(60, 420)
            mouse(x, y, 'move'); step(20); mouse(x, y); v = random.randint(75, 200); step(v); at += 20 + v
            if random.random() < 0.3: mouse(x, y, 'right'); step(100); at += 100
        if at >= nxt: n += 1; hires(f'{T}/explore/e{n:03d}.png'); nxt = at + 500
    framed(sorted(glob.glob(f'{T}/explore/*.png'))); print('TAKE OK')

def probe():
    os.makedirs(f'{T}/probe', exist_ok=True)
    to_street(every=f'{T}/probe'); hd(True); step(100)
    state('save'); both('street')
    for name, x, y in (('left', 25, 300), ('leftlow', 40, 400), ('right', 615, 300), ('door', 130, 270), ('arch', 560, 270), ('far', 300, 230)):
        state('load'); step(20); mouse(x, y, 'move'); step(30); hires(f'{T}/probe/{name}-over.png'); mouse(x, y); step(500)
        hires(f'{T}/probe/{name}.png'); say('probe', name, 'done')
    framed(sorted(glob.glob(f'{T}/probe/*.png')))
    print('PROBE OK')

def probe2():
    """the right of the street (towards the alley) played straight, then, from the state, into the café"""
    os.makedirs(f'{T}/probe', exist_ok=True)
    to_street(); hd(True); step(100); state('save')
    for n, (x, y) in enumerate(((615, 300), (630, 330), (625, 270), (620, 360))):
        mouse(x, y, 'move'); step(30); hires(f'{T}/probe/r{n}-over.png'); mouse(x, y); step(450); both(f'r{n}')
    state('load'); events = plan(TO_CAFE); play(events, 0, int(sum(w for w, *_ in TO_CAFE) * RATE))
    both('cafe'); step(600); both('cafe2')
    framed(sorted(glob.glob(f'{T}/probe/*.png')))
    print('PROBE OK')

def title():
    """the start without a press: the logos and the film, every two seconds, to choose the title"""
    os.makedirs(f'{T}/title', exist_ok=True)
    for k in range(1, 71): step(100); picture(f'{T}/title/t{k:02d}.png')
    print('PROBE OK')

def stills():
    """straight play in HD (no state): a picture every two seconds on the way through the café to the road works, then each side of it; the
    pictures at the internal resolution stay in stills/raw for the close views"""
    os.makedirs(f'{T}/stills/raw', exist_ok=True); n = [0]
    def shot(): n[0] += 1; hires(f'{T}/stills/s{n[0]:03d}.png')
    to_street(); hd(True); step(100); shot()
    events = plan(TO_CAFE); end = int(sum(w for w, *_ in TO_CAFE) * RATE)
    for at in range(0, end + 1200, 100): play(events, at, at + 100); shot()
    for x, y in ((15, 350), (625, 350), (20, 250), (600, 420)):
        mouse(x, y, 'move'); step(30); mouse(x, y)
        for _ in range(8): step(100); shot()
    for f in glob.glob(f'{T}/stills/s*.png'): shutil.copy(f, f'{T}/stills/raw/')
    framed(sorted(glob.glob(f'{T}/stills/s*.png'))); print('TAKE stills', n[0])

TO_CAFE = [(1.5, 'look', 470, 240), (6.0, 'walk', 366, 320), (6.0, 'look', 100, 220), (6.5, 'walk', 233, 280), (5.0, 'walk', 470, 300), (22.0, 'wait', 0, 0)]
{'stills': stills, 'take-hd': take_hd, 'take-orig': take_orig, 'sound': sound, 'explore': explore, 'probe': probe, 'probe2': probe2, 'title': title}[MODE]()
