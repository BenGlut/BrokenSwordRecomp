#!/bin/bash
# launcher_hd.sh look | onplay <set up kit folder>: the switch "DualPass HD" of the launcher's Mods page, pressed as a player does, in that folder,
# with a hidden window (rule C33). Taken from Spyro's tools/run/launcher_hd.sh (correct a fault there too).
#   look    pictures of the Mods page: they give the place of the switch for CLICK=x,y.
#   onplay  turn it on, wait for the pack, then PLAY in the same launcher; walk to the first street and read the engine's HD counters there.
# ESRGAN=<folder>: a Real-ESRGAN already on this computer, put where the launcher looks for it (nothing is downloaded then). KIT_PATH: as kit.sh.
source "$(dirname "$0")/env.sh"; MODE="$1"; K="$(cd "${2:?a set up kit folder}" && pwd)" || exit 2; B="$K/build-release"; L="$W/logs/hd-launcher"
CUE="$W/$(ls ISO/*.cue | head -1)"; PACK="$B/mods/texture-packs/SCES-00347-dualpass"; mkdir -p "$L"; PORT=4388
[ -x "$B/Broken_Sword" ] || { echo "no built game in $B"; exit 1; }
busy() { lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; }
busy && { echo "port $PORT is in use: another game of this project runs"; exit 1; }
command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ >/dev/null 2>&1 & }   # a sleeping screen gets no click
R=""; D=""; stop() { [ -n "$D" ] && kill $D 2>/dev/null; [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; pkill -f "$B/Broken_Sword" 2>/dev/null; R=""; D=""; }; trap stop EXIT
launch() {                          # launch <name> <launcher script>: the kit's program as a player opens it
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" PSX_VSYNC=0 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 \
      LNG_FORCE_USABLE_BOUNDS=1920x1080 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_INTERNAL_RESOLUTION=4x LNG_SCRIPT="$2" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Broken_Sword "$@"' kit "${KIT_PATH:-}" --debug-port $PORT --disc "$CUE" ) > "$L/$1.log" 2>&1 & R=$!
}
case "$MODE" in
look)
  launch look "wait:120;view:mods;wait:60;shot:$L/look1.png;mod-select:1;wait:60;shot:$L/look2.png;mod-select:2;wait:60;shot:$L/look3.png;quit"; wait $R; R=""; ls "$L" ;;
onplay)
  : "${CLICK:?the place of the switch, from 'look'}"
  [ -n "${ESRGAN:-}" ] && { c="$B/mods/cache/brokensword-hd/realesrgan-ncnn-vulkan-20220424"; mkdir -p "$c" && cp -R "$ESRGAN/." "$c/"; }
  ( m=0; while :; do s=$(du -sk "$B/mods" 2>/dev/null | cut -f1); [ "${s:-0}" -gt $m ] && { m=$s; echo $m > "$L/peak"; }; sleep 2; done ) & D=$!; t=$(date +%s)
  launch onplay "wait:120;view:mods;wait:60;mod-select:${MOD:-1};wait:60;click:$CLICK;wait:900;shot:$L/on1.png;wait-ready;wait:60;shot:$L/on2.png;play"
  for _ in $(seq 3600); do busy && break; kill -0 $R 2>/dev/null || break; sleep 1; done
  busy || { echo "FAILED: the game did not start after PLAY"; grep -i "changed after loading\|refused\|hdpack\|prepar" "$L/onplay.log" | tail -8 | cut -c1-250; exit 1; }
  echo "the game runs $(( $(date +%s) - t )) s after opening"; kill $D 2>/dev/null; D=""
  [ -s "$PACK/made.txt" ] || { echo "FAILED: no HD pack"; exit 1; }; head -3 "$PACK/made.txt"
  echo "pictures: $(ls "$PACK/replacements" | wc -l | tr -d ' '), pack $(du -sk "$PACK" | cut -f1) KB, mods/ at most $(cat "$L/peak" 2>/dev/null) KB"
  rm -rf logs/shots; mkdir -p logs/shots; "$PY" tools/run/explore.py w40 n:intro-film pSTART w4 pCROSS w4 pSTART w4 pCROSS w45 n:new-game w6 n:street x:street \
    O:366,320 H:366,320 w8 n:walk-and-talk x:talk pSELECT w6 n:panel x:panel O:155,241 H:155,241 w3 O:230,245 H:230,245 w30 n:save-slots x:slots d:hd_textures > "$L/count.log" 2>&1; rc=$?
  rm -rf "$L/shots"; cp -R logs/shots "$L/shots"; grep -E "count |hd_textures|FAILED" "$L/count.log" | cut -c1-900; exit $rc ;;
*) sed -n 2,6p "$0"; exit 2 ;;
esac
