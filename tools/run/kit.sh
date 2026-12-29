#!/bin/bash
# kit.sh first <kit.zip> <new folder>   the macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
#                                       "Confirm BIOS and Disc", PLAY; skip to the street, save on the memory card, quit, open again, PLAY, load.
# kit.sh soak <set up kit folder> [20]    the 20 minutes of a release on that kit: tools/run/soak.py.
# kit.sh film <set up kit folder> <take folder>   a take of the first street at 4x: tools/run/film.py.
# kit.sh probe <set up kit folder> <script.py>   a script of tools/study on the game in the first street.
# kit.sh pictures <set up kit folder>   the stills of the README, at 4x.
# kit.sh study <set up kit folder> <script.py>   the player's own build in the first street at 4x, then a script of tools/study.
# kit.sh update <public kit.zip> <new kit.zip> <new folder>   rule C83: the public version installed, saved, DualPass HD on; the new zip over it,
#                                       "Generate & rebuild" in its window, the saves loaded, the HD pack made again and counted, and the program
#                                       compared by "same". FROM=pack <same arguments>: go on from a folder already updated (a job stops at 45 minutes).
# kit.sh same <new kit.zip> <updated folder>   a new install of that zip in <updated folder>-new (by "first"): the same program in both?
# Taken from Spyro's tools/run/kit.sh (correct a fault there too). The disc is given with --disc at the first opening: the system's file window cannot
# be scripted. Window hidden (SHOW=1: shown). Pictures in logs/kit. Heavy: through the queue (shared/pool.py).
source "$(dirname "$0")/env.sh"; MODE="$1"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"; mkdir -p "$L" logs/shots
PORT=4388; busy() { lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; }
free_port() {                       # a compile that the game started can outlive it and keeps the debug port open: wait for it
  local n=0
  while busy && [ $n -lt 300 ]; do sleep 2; n=$((n + 1)); done
  busy && { echo "FAILED: port $PORT stays taken"; exit 1; }; return 0
}
R=""; stop() { [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; pkill -f "$K/build-release/Broken_Sword" 2>/dev/null; R=""; }; trap stop EXIT
HIDE="LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1"; [ -n "${SHOW:-}" ] && HIDE=""
open_kit() {                       # open_kit <name> <seconds to wait> <launcher script> [arguments]: what a player's double click does
  local name="$1" limit="$2" script="$3" t; shift 3; free_port; t=$(date +%s); rm -f "$L/$name"-*.png
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" PSX_VSYNC=0 $HIDE \
      LNG_FORCE_USABLE_BOUNDS=1920x1080 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 ${SOUND_ENV-SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy} ${KIT_ENV:-} LNG_SCRIPT="$script" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Broken_Sword "$@"' kit "${KIT_PATH:-}" "$@" ) > "$L/$name.log" 2>&1 & R=$!
  while [ $(( $(date +%s) - t )) -lt "$limit" ]; do
    sleep 2
    busy && { echo "$name: the game runs $(( $(date +%s) - t )) s after opening"; return 0; }
    kill -0 $R 2>/dev/null || break
  done
  echo "FAILED: $name: the game did not start"; grep -v audiodiag "$L/$name.log" | tail -15 | cut -c1-200; exit 1
}
play() { echo "wait:120;shot:$L/$1-1.png;click:969,820;wait:54000"; }           # the PLAY button of the launcher
setup_script() { echo "wait:120;shot:$L/$1-1.png;click:374,783;wait:600;shot:$L/$1-2.png;click:483,759;wait:600;shot:$L/$1-3.png;click:969,820;wait:54000"; }
own_port() {                       # the setup starts the game again without our arguments: the tested copy's game.toml names the project's port
  local f
  for f in "$K/game.toml" "$K/build-release/game.toml"; do [ -f "$f" ] && "$PY" - "$f" $PORT <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
if not re.search(r'(?m)^debug_port\s*=', s):
    s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = %s' % sys.argv[2], s, count=1)
    if not n: sys.exit('no [runtime] in ' + p)
    open(p, 'w').write(s)
PY
  done; return 0
}
route() {                          # route <name> <explore.py step>...: drive the running game; its pictures go to logs/kit/<name>
  local name="$1" rc; shift; rm -rf logs/shots; mkdir -p logs/shots
  "$PY" tools/run/explore.py "$@" > "$L/route-$name.log" 2>&1; rc=$?; rm -rf "$L/$name"; cp -R logs/shots "$L/$name"
  grep -E "frame [0-9]+ |FAILED" "$L/route-$name.log" | grep -v static_hits | cut -c1-200 | tail -8; [ $rc = 0 ] || exit $rc
}
TO_STREET="w40 pSTART w4 pCROSS w4 pSTART w4 pCROSS w45 s:street"
case "$MODE" in
first)
  Z="$2"; K="$3"; [ -e "$K" ] && { echo "$K exists"; exit 2; }; rm -rf "$L"/open* "$L"/again*
  mkdir -p "$K" && unzip -q "$Z" -d "$K" && own_port || exit 1; K="$(cd "$K" && pwd)"
  open_kit open 1800 "$(setup_script open)" --disc "$CUE"
  # walk, then SELECT and the computer's mouse (point with O:, then click with H:): "Sauvegarder", memory card 1, the first slot, "Sauvegarder",
  # "OK" (a card is read in about 20 s)
  route new $TO_STREET a O:520,330 H:520,330 w8 s:walked a pSELECT w4 s:panel O:155,241 H:155,241 w3 O:230,245 H:230,245 w30 s:slots \
    O:240,98 H:240,98 w3 O:134,382 H:134,382 w3 s:ask O:270,246 H:270,246 w30 s:saved a d:dispatch_stats; stop; sleep 3
  C=""; for f in $(find "$K" -name card1.mcd); do head -c 8192 "$f" | grep -q BESCES-00347 && C="$f"; done
  [ -n "$C" ] || { echo "FAILED: no save on the card"; exit 1; }; echo "the save is in ${C#$K/}"
  open_kit again 120 "$(play again)"                            # no --disc: the choice must have been kept
  route load $TO_STREET pSELECT w4 O:155,275 H:155,275 w3 O:230,245 H:230,245 w30 s:slots O:240,98 H:240,98 w3 O:134,382 H:134,382 w3 \
    s:ask O:270,246 H:270,246 w30 s:loaded a d:dispatch_stats; stop
  echo "KIT FIRST DONE: look at the pictures of logs/kit" ;;
soak)                                           # soak <set up kit folder> <minutes>: PLAY in the launcher, a new game to the first street, then soak.py
  K="$(cd "$2" && pwd)" && own_port || exit 1
  # the real sound device, muted (rule C46: the test device of the minis reads too slowly): nothing comes out of the computer
  [ -f "$K/build-release/settings.toml" ] || : > "$K/build-release/settings.toml"
  for f in $(find "$K" -name settings.toml); do "$PY" tools/run/volume.py "$f" 0; echo "volume 0 in ${f#$K/}"; done
  SOUND_ENV="SDL_AUDIO_DRIVER=coreaudio SDL_AUDIODRIVER=coreaudio"; open_kit soak 120 "$(play soak)"
  route soak $TO_STREET; rm -rf logs/shots; mkdir -p logs/shots
  "$PY" tools/run/soak.py "${3:-20}" > "$L/soak-run.log" 2>&1; rc=$?; rm -rf "$L/soak-shots"; cp -R logs/shots "$L/soak-shots"; stop
  tail -20 "$L/soak-run.log" | cut -c1-250; exit $rc ;;
film|probe)                                     # film <set up kit folder> <take folder>: PLAY, a new game to the first street, tools/run/film.py
                                                # probe <set up kit folder> <script.py> [arguments]: the same, then your script (the recording build;
                                                # DEBUG_TOOLS=1: a build that also keeps the list of drawings, as tools/study/sprite_draws.py needs)
  K="$(cd "$2" && pwd)" && own_port || exit 1
  # a player's build refuses to record its sound (rule C50): the take is made with a second build of the same installed kit, in the mode "quick"
  if [ ! -x "$K/build-film/Broken_Sword" ]; then
    ( cd "$K" && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-film --exe-basename Broken_Sword \
        --no-pgo --cmake-extra=-DPSX_BUILD_MODE=quick ${DEBUG_TOOLS:+--cmake-extra=-DPSX_DEBUG_TOOLS=ON} ) > "$L/film-build.log" 2>&1 || { echo "FAILED: the film build"; tail -15 "$L/film-build.log" | cut -c1-200; exit 1; }
  fi
  for f in mods saves settings.toml input.ini keybinds.ini; do [ -e "$K/build-release/$f" ] && { rm -rf "$K/build-film/$f"; cp -R "$K/build-release/$f" "$K/build-film/"; }; done
  [ -f "$K/build-film/game.toml" ] || cp "$K/build-release/game.toml" "$K/build-film/"
  K="$K/build-film"; own_port || exit 1
  KIT_ENV="PSX_X_DEBUG_PAUSE=1 PSX_INTERNAL_RESOLUTION=4x"; open_kit film 120 "wait:120;shot:$L/film-1.png;click:483,759;wait:600;shot:$L/film-2.png;click:969,820;wait:54000" --disc "$CUE"
  SCRIPT=tools/run/film.py; ARGS=("$3"); [ "$MODE" = probe ] && { SCRIPT="$3"; ARGS=("${@:4}"); }
  route $MODE $TO_STREET; "$PY" "$SCRIPT" "${ARGS[@]}" > "$L/$MODE-run.log" 2>&1; rc=$?; stop; tail -70 "$L/$MODE-run.log" | cut -c1-250; exit $rc ;;
pictures)                                       # pictures <set up kit folder>: the stills of the README, at 4x, to logs/kit/pictures
  K="$(cd "$2" && pwd)" && own_port || exit 1
  KIT_ENV="PSX_INTERNAL_RESOLUTION=4x"; open_kit pictures 120 "$(play pictures)"
  route pictures w30 x:film w10 pSTART w3 x:after-film pCROSS w4 pSTART w4 pCROSS w45 n:new-game x:street w4 n:street O:366,320 H:366,320 w3 x:walk w6 x:talk w25 \
    n:walk-and-talk pSELECT w6 x:panel n:to-panel w4 n:panel O:155,241 H:155,241 w3 O:230,245 H:230,245 w30 x:slots n:to-slots w4 n:save-slots d:hd_textures d:dispatch_stats
  stop ;;
update)                                         # update <public kit.zip> <new kit.zip> <new folder>
  Z1="$2"; Z2="$3"; K="$4"; NEW="$(unzip -p "$Z2" VERSION | tr -d '[:space:]')"
  if [ "${FROM:-}" = pack ]; then
    K="$(cd "$K" && pwd)" && own_port || exit 1
    # the launcher starts making an old pack by itself when it opens, and does not start the game after: PLAY once it is ready
    open_kit upd 3000 "wait:120;shot:$L/upd-1.png;wait-ready;wait:60;shot:$L/upd-2.png;play;wait:54000"
  else
  [ -e "$K" ] && { echo "$K exists"; exit 2; }; rm -rf "$L"/upd* "$L"/old*; mkdir -p "$K" && unzip -q "$Z1" -d "$K" && own_port || exit 1; K="$(cd "$K" && pwd)"
  echo "public version $(cat "$K/VERSION"), new version $NEW"
  open_kit old 1800 "$(setup_script old)" --disc "$CUE"
  route old $TO_STREET pSELECT w4 O:155,241 H:155,241 w3 O:230,245 H:230,245 w30 O:240,98 H:240,98 w3 O:134,382 H:134,382 w3 \
    O:270,246 H:270,246 w30 s:saved d:savestate,op=save,slot=1 w5 d:savestate_status; stop; sleep 3
  CLICK=64,567 ESRGAN="$W/work/esrgan" KIT_PATH="${KIT_PATH:-$PATH}" bash tools/run/launcher_hd.sh onplay "$K" || exit 1; free_port
  unzip -q -o "$Z2" -d "$K" && own_port || exit 1
  # the setup window of an update has a line more: the button is some 20 points lower, the second click catches it there
  open_kit upd 3600 "wait:120;shot:$L/upd-1.png;click:374,783;wait:60;click:374,803;wait:600;shot:$L/upd-2.png;click:483,759;wait:600;shot:$L/upd-3.png;click:969,820;wait:400000"
  fi
  grep -h "codegen_setup:" "$L/upd.log" | head -2
  [ "$(tr -d '[:space:]' < "$K/build-release/psx_game_version.txt")" = "$NEW" ] || { echo "FAILED: the build is not $NEW"; exit 1; }
  route upd $TO_STREET pSELECT w4 O:155,275 H:155,275 w3 O:230,245 H:230,245 w30 O:240,98 H:240,98 w3 O:134,382 H:134,382 w3 \
    O:270,246 H:270,246 w30 s:card-loaded d:savestate,op=load,slot=1 w8 d:savestate_status s:state-loaded d:hd_textures
  stop; sleep 3
  P="$K/build-release/mods/texture-packs/SCES-00347-dualpass"; head -3 "$P/made.txt"; echo "pictures: $(ls "$P/replacements" | wc -l | tr -d ' '), $(du -sk "$P" | cut -f1) KB"
  grep -q "version=$(sed -n 's/^VERSION = \([0-9]*\).*/\1/p' tools/assets/brokensword_hdpack.py) passes=2" "$P/made.txt" || { echo "FAILED: the HD pack was not made again, both passes"; exit 1; }
  KIT_ENV="PSX_INTERNAL_RESOLUTION=4x"; open_kit count 120 "$(play upd-count)"
  route count w40 n:intro-film pSTART w4 pCROSS w4 pSTART w4 pCROSS w45 n:new-game w6 n:street x:street O:366,320 H:366,320 w8 n:walk-and-talk x:talk \
    R:250,250 w8 n:right-click x:right-click pSELECT w6 n:panel x:panel O:155,241 H:155,241 w3 O:230,245 H:230,245 w30 n:save-slots x:slots d:hd_textures
  cp "$L/count/counts.json" "$L/upd-counts.json"; grep -E "count " "$L/route-count.log" | cut -c1-200; stop
  echo "KIT UPDATE DONE: look at the pictures of logs/kit" ;;
same)                                           # same <new kit.zip> <updated folder>: rule C53
  Z2="$2"; K="$(cd "$3" && pwd)"
  bash tools/run/kit.sh first "$Z2" "$K-new" || exit 1
  one() { size -m "$1/build-release/Broken_Sword" | grep -m1 "Section __text"; nm -j "$1/build-release/Broken_Sword" | sort | shasum | cut -c1-16
    t=$(find "$1" -name psxrecomp-game -path "*overlay_toolchain*" | head -1); [ -n "$t" ] && "$t" --codegen-hash 2>/dev/null | tail -1; }
  echo "updated: $(one "$K" | tr '\n' ' ')"; echo "new:     $(one "$K-new" | tr '\n' ' ')"
  [ "$(one "$K")" = "$(one "$K-new")" ] || { echo "FAILED: the updated program is not the one of a new install"; exit 1; }
  echo "SAME PROGRAM" ;;
study)                                          # study <set up kit folder> <script.py> [arguments]: PLAY at 4x, the first street, then the script
  K="$(cd "$2" && pwd)" && own_port || exit 1
  KIT_ENV="PSX_INTERNAL_RESOLUTION=4x"; open_kit study 120 "$(play study)"
  route study w40 pSTART w4 pCROSS w4 pSTART w4 pCROSS w45 w6 s:street
  "$PY" "$3" "${@:4}" > "$L/study-run.log" 2>&1; rc=$?; stop; tail -70 "$L/study-run.log" | cut -c1-250; exit $rc ;;
click)                                          # click <set up kit folder>: does a click of the mouse reach the game started by the launcher?
  K="$(cd "$2" && pwd)" && own_port || exit 1
  open_kit click 120 "$(play click)" --disc "$CUE"
  route click $TO_STREET pSELECT w4 d:menu_host H:155,275 w10 s:clicked d:menu_host; stop; grep -E "menu_host" "$L/route-click.log" | cut -c1-400 ;;
*) sed -n 2,9p "$0"; exit 2 ;;
esac
