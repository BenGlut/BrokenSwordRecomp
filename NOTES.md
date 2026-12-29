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

So `game.toml` plugs the engine's native PlayStation Mouse into port 2 (`special_devices = ["mouse"]`, `p2_device = "mouse"`); the pad stays on port 1.
The mod `broken-sword.mouse` (on by default) makes the game's cursor follow the computer's pointer, without capturing it: at the entry of `0x80031A90`
it writes the port's two cursor words from `psx_mod_host_pointer()` (engine branch of `framework_pins.txt`). Seen in the running game (2026-12-28): the
cursor lands where the pointer is, a click in the street makes George walk, and the pad still moves the same cursor.

### Memory card

Files `BESCES-00347<n>` on `bu00:` / `bu10:`, title "Broken Sword <n>"; the game has its own save, load, delete and format screens (French).

### Frame step

The main loop (`0x8001150C`) counts VBlanks and waits for a minimum before the next step. The step length is to be measured in the running game.

## Tests of a kit

`tools/run/kit.sh`: `first` (zip to game, save, load), `soak` (20 minutes on the real sound device, muted), `pictures` (stills and HD counts),
`film` (a take: it builds `build-film` in the mode `quick`, since a player's build refuses to record its sound). `tools/run/launcher_hd.sh` turns HD on.

The scripts' mouse: `host_mouse` takes window points, and a picture of the window can be twice as big (a Retina screen, seen on BB8 on one day and not
the day before), so they ask `video_info` for the size. With doubled places every click landed under a talk's icons and the long test sat in the café.
The icons are at y = 456 of 640x480, the first at x = 42, then every 38; a left click and the pad's Circle were both followed by speech there.

## Commands

The disc is read from `ISO/`, which git ignores. Debug port 4388. Start one command only if the one before ended with 0.

```bash
tools/run/generate.sh
tools/run/build.sh
tools/run/run.sh build-release tools/run/first_run.py
tools/run/run.sh build-release tools/run/explore.py w40 pSTART w4 pCROSS w4 pSTART w4 pCROSS w45 s:scene
```

## Seen in the running game (2026-12-28)

- Start-up crash (SYSCALL with no handler at 0xC4) with OpenBIOS: the program takes 0x143400 bytes, then 540 small blocks, and ends under 3 KB below its
  stack. OpenBIOS's block headers are bigger than the retail kernel's one word, so the heap ran over the kernel. Fixed by `[runtime] bios_heap = "retail"`.
- The first 225 pictures of the intro film (STREAMS/E_INTRO1.STR) are black on the disc: a long black screen there is normal.
- Cursor: the game keeps it in screen units (640x480) at 0x800670C8 (x) and 0x800670CA (y); each port has half of it at 0x80067454/0x8006745C + 4*port.
  A test moves the cursor by writing the first two.
- Pad: Square clicks, Circle is the second click, Triangle sends the cursor to the top of the screen, Cross to the bottom.
- SELECT opens the panel (save, load, restart, delete, volume, text). Reading a memory card takes about 20 s: the slot list comes after it.
- Saving works: SELECT, "Sauvegarder", card 1, a slot, "Sauvegarder", "OK" writes `BESCES-003471` (one block). After a restart, "Recharger" brings George
  back to the same place (2026-12-28, engine with the retail heap, OpenBIOS).

## Pictures (for DualPass HD)

Format facts from ScummVM's Sword1 engine (GPL; read for the format, no code taken), then checked here.

- `SWORDRES.RIF`: 14 clusters, 4850 resources; `tools/assets/brokensword_disc.py` reads the disc.
- Room table in `SCES_003.47` at `0x8004FE40` (room 1), 52 bytes a room: layers, width, height, grid width, then 4 layer, 3 grid, 2 palette and
  2 parallax resource ids.
- A background (layer 0) is `PMOC` + one offset a tile + compressed 16x16 tiles of 8-bit indices, at half height. `tools/study/screens.py` draws 80
  rooms; rooms 53, 54 (tall or special) and 45, 55, 57, 63, 71 (half width) are not read yet.
- The game uploads those 256 bytes unchanged: the engine's texture hash is the disc tile's. Its palette is `brokensword_disc.clut()`: each 6-bit part is
  `(v - 3) / 2`, a black colour other than colour 0 is 1. Room 1: 637 tiles, 533 seen in the game, all 533 named the same from the disc
  (`tools/study/check_tiles.py`). So the pack of the backgrounds can be made from the disc: enlarge each room as one picture, cut it into its tiles.
- Fades make 16 darker palettes of every tile (17 names a tile in the dumps); what the pack does about them is open.
- A parallax plane (`PARA`) is read too (`brokensword_disc.parallax()`): in that street its 167 tiles are every other 16x16 picture drawn, named as
  the engine names them. What is left there are the sprites (characters and objects, larger pictures): not read yet.
- All rooms (backgrounds only, 2026-12-28): 42,869 pictures, both passes in 3 minutes on an M6, 406 MB.
- Draws of that street: textured 16x16 sprites (`0x65`), a few textured quads (`0x2D`).
- `tools/assets/brokensword_hdpack.py` makes the pack of the backgrounds with the shared `dualpass.py`: one picture a tile, its 8 neighbouring dots
  given to the passes. Room 1: 630 pictures, the 533 tiles seen in the game among them; both passes in 6 s on an M6.
- Seen in the game at internal resolution 4x (2026-12-28): the 533 tiles drawn are replaced, no joint seen between tiles. 2,186,366 of 3,121,670
  textured draws replaced over a whole run from the start (films, menu and fade included), not a count of one screen (C29 still to do).
- In the launcher: the mod `broken-sword.hd-textures` (off by default) runs the tool before the game and loads the pack. Tried from the 0.1.0 kit
  (2026-12-28, M4): switch on, progress bar, PLAY in the same launcher; 44,400 pictures, both passes, 417 MB, 2 GB of disk while it is made.
  Counted in that session: 92 to 94 % of the textured draws of the street are replaced (`docs/hd-coverage.json`); the game's panel and memory card
  screens are not in the pack.
- A screenshot at the internal resolution is 640x256 times the scale: the screen shows it as 4:3 (`tools/run/media.py` squares it). The opening films
  come out black in such a screenshot: take the window's picture for a film.

### Characters, objects and the pointer (0.2.0)

- `Sprite` resources: the 20-byte resource header, a frame count, an offset for each frame; a frame is a form's name (`JIM `, `RLE7`, `RLE0`, `NONE`),
  packed size, width, height, two offsets. On this disc all four forms are compressed like a tile and hold every other line (width x height/2 bytes).
  George standing in the first street is `0x4060080` frame 0, form `RLE7` (matched byte for byte with video memory).
- The pointer's resources (cluster 4, group 1) are apart: picture count, width, height, 58 bytes of header in all, then the pictures, not compressed.
- The game uploads a frame into a rectangle a few lines higher, with what was in memory before in those lines: `Hashes.ini` of the pack says
  `trailing_rows = 8`, and the engine then matches an upload on fewer lines.
- The game does not shrink George in the processor here: it sends the whole frame and draws it on a smaller quad (84x75 texels on 56x51 in the street).
  Two CPU shrink routines exist (`0x8002A84C`, `0x80031D24`) and did not run in that scene.
- A frame's picture holds palette entries (`<CRC-32>-index.png`), so one serves every room and fade. The passes see the colours of the cluster's most
  common palette, not always the one the game draws with: a dot of the HD picture only takes an entry of the texels around it (`close` in `dualpass.py`).
  Without that, the AI's dots took entries from all over the palette: noise (the panel and the save screens, 2026-12-29).
- The fonts (group `0x400`) and the panel (group `0x405`) have palettes of their own: left out of the pack.
- A player's build keeps no list of drawings: `tools/study/sprite_draws.py` needs `DEBUG_TOOLS=1 tools/run/kit.sh probe`.

The 20-minute run of 0.2.0 passed alone on a Mac mini M4 (slowest half minute 49.75 images a second, no sound gap, no unknown code, 1150 MB). The same run
queued beside other games' compiles fell to 39 a second in its first minute, with sound cuts: measure it alone.

### The console's dithering (rule C92, 2026-12-29)

`[video] dithering` stays `on`: it changes nothing here. The game draws its tiles and characters as raw textures (commands `0x65`, `0x2D`), which the
console never dithers. The street, the panel and the save slots were compared in the three modes (`tools/study/dithering.py`): the panel and the slots
are the same byte for byte, the street differs only as much as two pictures of one mode (its animation).

### The computer's mouse in the SELECT panel (SKYNET, 2026-12-28)

- A click on a round button works (seen: "Recharger" at 155,275 in 640x480 numbers opens the memory card choice). As with the PlayStation Mouse, the
  words beside a button do nothing: two earlier tries clicked above the button or on the words.
- A short click was lost more often than not, with the launcher or without (SKYNET, same day). The game reads the buttons in `0x80031A90`, once a
  game frame (twice in a row), from a report that changes at every VBlank, and the engine reports a click shorter than a VBlank once: it falls between
  two reads. `broken-sword.mouse` keeps a press seen at a VBlank, writes it into the report at the game's next read and takes it back at the next
  VBlank. The VBlank callback runs before the report is rewritten: the first try, which left the bit there, read its own press again and held the
  button down for ever. A test points first (`O:x,y`), then clicks (`H:x,y`).
