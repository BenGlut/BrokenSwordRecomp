# Broken Sword (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 511,237,776 bytes, MD5 1050469711087cea46de676a3c9314f6, SHA-1 bb6318d1f1e8c20d8789e69d80523bbcf28cee83, CRC-32 f2dded33.
- Serial SCES-00347, volume . Program SCES_003.47: load 0x80010000, entry 0x800331EC, size 0x57800.

The French disc: interface and speech in French. `TEXT.CLU` also holds the lines in English, German, Italian, Spanish and Czech (seen in the file;
the program is not known to read them). `SPEECH.DAT` holds one language.

50 files (`python3 -I tools/study/ls_disc.py <cue> work/files`):

| Files | What | Read by the game |
|---|---|---|
| `SCES_003.47` (360 KB) | the only program | |
| `*.CLU`, `SWORDRES.RIF` | resource clusters of the engine ("Revolution Game Engine V2.1"): backgrounds, sprites, grids, scripts, text | on demand |
| `SPEECH.DAT` (166 MB), `.INF`, `.TAB`, `.LIS` | speech: SPU samples in Form 1 data sectors, not XA | CD data reads |
| `TUNES.DAT` (39 MB), `TUNES.TAB` | music, the same kind (269 table entries) | CD data reads |
| `SWORD.VB`, `.VH` | sound effect bank | at start |
| `STREAMS/*.STR` | 20 films, 640x200 or 640x240, about 12.5 pictures a second (2x drive, XA sound) | MDEC |

## Code (read)

- One program, no overlays: `tools/study/scan_code.py` finds code in `SCES_003.47` only (its one hit in `SPEECH.DAT` is sound). No `aot/overlays.json`.
- The program runs to 0x80067800; the zeroed data after it ends at 0x800BCA94.
- No read of the BIOS region letter (no `lui 0xBFC7`), so OpenBIOS cannot send it to the wrong branch.
- No read of a protection key was seen; LibCrypt is not known for this disc.

### Pad and PlayStation Mouse

The program reads both. `0x80031858`, each frame, for each of the two ports: id `0x41` (digital pad) sets the port's type to 1, id `0x12`
(PlayStation Mouse) to 2 (`gp+9296`, `gp+9300`). Neither on any port for a while: "Insert Controller or Mouse".

- Cursor: one position a port, x at `0x80067454 + 4*port`, y at `0x8006745C + 4*port`, in screen units times a factor (`gp+9228`, `gp+9232`);
  bounds set at start to 640 x 480 (`0x80030E78`).
- A mouse adds its two movement bytes and is clamped to the bounds (`0x80031BA0`); its two buttons are read from report byte 3 (`0x80031B74`).
- A pad moves the cursor by 4 or 6 a frame, 32 with a shoulder button (`0x80030F20`).

So `game.toml` offers the engine's native PlayStation Mouse (`special_devices = ["mouse"]`). That mouse is relative (the pointer is captured).
A pointer that follows the computer's mouse, without capture, would be a small mod that writes the two cursor words; to be done and tested.

### Memory card

Files `BESCES-00347<n>` on `bu00:` / `bu10:`, title "Broken Sword <n>"; the game has its own save, load, delete and format screens (French).

### Frame step

The main loop (`0x8001150C`) counts VBlanks and waits for a minimum before the next step. The step length is to be measured in the running game.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4388. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh brokensword-gen tools/run/generate.sh
tools/heavy_lock.sh brokensword-build tools/run/build.sh
tools/heavy_lock.sh brokensword-first tools/run/run.sh build-release tools/run/first_run.py
```
