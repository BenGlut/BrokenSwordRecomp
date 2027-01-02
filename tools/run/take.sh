#!/bin/bash
# take.sh kit <kit.zip> <new folder>  |  pack <folder>  |  run <folder> probe|probe2|title|stills|take-hd|take-orig|sound|explore: the site's film take (rule C24), jobs under 45 minutes.
# kit: the kit set up as a player does it (kit.sh first), then the same sources built again with the debug tools (the sound dump needs them).
# pack: the HD pack made by the tool the launcher runs, in that folder (both passes; run again if a job was cut). run: take.py on that program.
# The pictures go to hero/take-<version>/; only the logs come back.
source "$(dirname "$0")/env.sh"; MODE="$1"; CUE="$W/$(ls ISO/*.cue | head -1)"
case "$MODE" in
kit)
  tools/run/kit.sh first "$2" "$3" || exit 1
  K="$(cd "$3" && pwd)"; cd "$K" && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-take --exe-basename Broken_Sword \
    --no-pgo --cmake-extra=-DPSX_BUILD_MODE=quick --cmake-extra=-DPSX_DEBUG_TOOLS=ON > "$W/logs/take-build.log" 2>&1 || { tail -30 "$W/logs/take-build.log"; exit 1; }
  [ -x build-take/Broken_Sword ] && echo "TAKE KIT OK" ;;
pack)
  K="$(cd "$2" && pwd)"; P="$K/build-release/mods/texture-packs/SCES-00347-dualpass"; cd "$K" || exit 1
  "$PY" -I -B tools/assets/brokensword_hdpack.py "$CUE" --out "$P" --jobs 8 --ai "$W/work/esrgan" > "$W/logs/take-pack.log" 2>&1; rc=$?
  tail -5 "$W/logs/take-pack.log" | cut -c1-200; head -3 "$P/made.txt"; echo "pictures: $(ls "$P/replacements" | wc -l | tr -d ' ')"; exit $rc ;;
run)
  K="$(cd "$2" && pwd)"; T="$W/hero/take-$(cat "$K/VERSION")"; B="$K/build-take"; mkdir -p "$T" "$B/mods/texture-packs"
  case "$3" in probe*) rm -rf "$T/probe";; title) rm -rf "$T/title";; take-hd) rm -rf "$T/hd";; take-orig) rm -rf "$T/original";; explore) rm -rf "$T/explore";; stills) rm -rf "$T/stills";; esac
  grep -q "version=$(sed -n 's/^VERSION = \([0-9]*\).*/\1/p' tools/assets/brokensword_hdpack.py) passes=2" "$K/build-release/mods/texture-packs/SCES-00347-dualpass/made.txt" || { echo "FAILED: no HD pack in $K"; exit 1; }
  for f in "$K"/build-release/mods/*; do [ "$(basename "$f")" = texture-packs ] || { rm -rf "$B/mods/$(basename "$f")"; cp -R "$f" "$B/mods/"; }; done
  ln -sfn "$K/build-release/mods/texture-packs/SCES-00347-dualpass" "$B/mods/texture-packs/SCES-00347-dualpass"
  cp "$K/build-release/game.toml" "$B/"; "$PY" - "$B/mods/state.toml" <<'PY'
import os, re, sys
p = sys.argv[1]; s = open(p).read() if os.path.exists(p) else 'format_version = 2\n\n[[package]]\nid = "broken-sword.hd-textures"\nversion = "1.0.0"\n'
block = '[[feature]]\npackage_id = "broken-sword.hd-textures"\nid = "hd-textures"\n'
if block in s: s = re.sub(re.escape(block) + r'enabled = (true|false)', block + 'enabled = true', s)
else: s += '\n' + block + 'enabled = true\n'
open(p, 'w').write(s)
PY
  IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh "$B" tools/run/take.py "$T" "$3" > "$W/logs/take-$3.log" 2>&1; rc=$?
  grep -E "TAKE|PROBE|FAIL|frame [0-9]+ |texture pack|hd_textures|broken-sword\." "$W/logs/take-$3.log" | grep -v "loaded cd" | cut -c1-220 | tail -40
  cp "$W/logs/take-$3.log" "$T/"; du -sh "$T"; exit $rc ;;
*) sed -n 2,5p "$0"; exit 2 ;;
esac
