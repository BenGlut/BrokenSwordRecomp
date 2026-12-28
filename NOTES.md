# Broken Sword (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 511,237,776 bytes, MD5 1050469711087cea46de676a3c9314f6, SHA-1 bb6318d1f1e8c20d8789e69d80523bbcf28cee83, CRC-32 f2dded33.
- Serial SCES-00347, volume . Program SCES_003.47: load 0x80010000, entry 0x800331EC, size 0x57800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80067800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4388. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh brokensword-gen tools/run/generate.sh
tools/heavy_lock.sh brokensword-build tools/run/build.sh
tools/heavy_lock.sh brokensword-first tools/run/run.sh build-release tools/run/first_run.py
```
