<h1 align="center">Broken Sword Recompiled</h1>

<p align="center">
  <img src="docs/logo.svg" width="420" alt="Our logo: a broken blade, and the name">
</p>

<p align="center">
  <b>The PlayStation point-and-click adventure, running as a native program on your computer.</b><br>
  Your mouse moves the pointer. No BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/broken-sword/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/broken-sword/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/broken-sword/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/broken-sword/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/BrokenSwordRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/BrokenSwordRecomp?label=version&color=a874f0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/BrokenSwordRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/BrokenSwordRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="George Stobbart walks across a Paris street, kneels by a fallen parasol and thinks aloud" width="760">
</p>

<p align="center"><sub>Recorded from this port: internal resolution 4x, DualPass HD on.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Played with your mouse** | **French** |

</div>

**Languages in the game:** 🇫🇷 French (speech and text)

**The disc you need:** *Les Chevaliers de Baphomet*, the French PlayStation version of *Broken Sword: The Shadow of the Templars*, reference
SCES-00347. The reference is printed on the disc and on its box.

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/broken-sword/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/broken-sword/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/broken-sword/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/broken-sword/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/broken-sword/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/broken-sword/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/broken-sword/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/broken-sword/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/broken-sword/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/broken-sword/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [HD textures](#hd-textures)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/street.jpg" alt="The first street of Paris, after the film"> | <img src="docs/screenshots/speech.jpg" alt="George kneels by the parasol and thinks aloud, his words under him"> | <img src="docs/screenshots/look.jpg" alt="George looks at the bistro that the blast wrecked"> |
| <img src="docs/screenshots/cafe.jpg" alt="Inside the wrecked café, where an inspector breaks in"> | <img src="docs/screenshots/panel.jpg" alt="The game's panel: save, load, volume and text"> | <img src="docs/screenshots/save.jpg" alt="The slots of the memory card, the first one holding a saved game"> |

<p align="center"><sub>Pictures from this port, with DualPass HD on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **The game** | The intro film and the first scene in Paris, with its speech. The rest of the story is not tested yet |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Mouse** | The game's pointer follows your mouse; a click walks, looks and presses the round buttons of the menus |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game was saved, and loaded again after a restart |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed and sound** | 20 minutes from the first street on a Mac mini (M4): full speed, no gap in the sound (measured, not judged by ear) |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | French only: the disc supported is the French one |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD textures** | Off until you turn them on: [made on your computer from your own disc](#hd-textures) |

This is an **early version**. A script played it on macOS (Apple Silicon); **no person has played it yet**, and a real controller
is not tested. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.3.0 kit and played up to the first scene, in front of the café (speed and sound were not measured there). On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed,
sound and a graphics card were not tested there. [ROADMAP.md](ROADMAP.md) lists every check and what comes next. Tell us how far you get:
[open an issue](https://github.com/BenGlut/BrokenSwordRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | First minutes played by a script | Starts on Ubuntu 24.04, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/BrokenSwordRecomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/BrokenSword`.

### 2. Have your disc image ready

You need the **French PlayStation disc, SCES-00347**, as a `.cue` file with its `.bin` file beside it. To make an image from your own
disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Broken_Sword`** (`Broken_Sword.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild** and wait while the game is built: **about 2 minutes** on a Mac mini (M4).
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

A long black screen at the start of the intro film is normal: the disc's first pictures are black.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/BrokenSword
> ```

## Controls

**Mouse:** move to point, click to walk, look, use or talk; the right button is the second click.

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Move the pointer |
| Square | `Z` | Click |
| Circle | `S` | Second click |
| Triangle | `A` | Send the pointer to the top of the screen |
| Cross | `X` | Send the pointer to the bottom of the screen |
| Select | Right `Shift` | The panel: save, load, restart, delete, volume, text |

Every key can be changed in the launcher's **Controller** page.

## HD textures

**DualPass HD (textures from your disc)** makes the backgrounds of the game's screens, the planes that scroll behind them, what stands in front of
the characters, George and the others, the objects, the mouse pointer and the inventory's icons 4 times larger, on your computer, from your own disc. No artwork is downloaded
or included. In the launcher, open **Mods**, turn the switch on, press **▶ PLAY** and wait for the progress bar. The pack is made once: it takes
about 50 minutes on a Mac mini (M4) and about 750 MB (2 GB or more while it is made). You can cancel: the second pass goes on where it stopped.

The first pass cleans up and rounds the outlines, the second is an AI (Real-ESRGAN, about 50 MB downloaded once). It needs the OpenGL
renderer and, for the second pass, a graphics card with Vulkan or Metal; without one you get the first pass alone. The game's panel, the save and load
screens, the words, films and seven screens of half width or unusual height stay as on the disc.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the French PlayStation version, SCES-00347, is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder,
with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>The screen stays black at the start</b></summary>

Wait: the first pictures of the intro film are black on the disc.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/BrokenSwordRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/BrokenSwordRecomp
```

```bash
cd BrokenSwordRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Broken_Sword
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the game is made and how it was tested.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `mods/` | Configuration of the game, list of its functions, the mouse and HD mods |
| `tools/` | Checks, the scripts that play the game, the HD pack maker |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/`, `site/` | The pictures of this page, the facts for the players' site |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`ROADMAP.md`](ROADMAP.md) | How the game works; what was tested and what comes next |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[ScummVM](https://github.com/scummvm/scummvm/tree/master/engines/sword1)** (GPL): its Broken Sword engine told us how the game's files are
  laid out. Read for facts only; none of its code is here.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** by xinntao (BSD-3-Clause): the second HD pass, downloaded on your computer.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/BrokenSwordRecomp). The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Revolution Software or the publishers of the game. Names and pictures
belong to their owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
