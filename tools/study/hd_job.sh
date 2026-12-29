#!/bin/bash
# hd_job.sh <pack folder>: on a build machine: the engine's test of the numbered HD packs, then the whole DualPass HD pack from ISO/. Heavy.
source "$(dirname "$0")/../run/env.sh"; OUT="$1"; mkdir -p logs/hd
c++ -std=c++20 -O1 -I psxrecomp/runtime/include psxrecomp/runtime/tests/test_hd_texture_pack.cpp psxrecomp/runtime/src/hd_texture_pack.cpp -o work/test_hd -pthread || exit 1
work/test_hd > logs/hd/test.txt 2>&1; rc=$?; tail -5 logs/hd/test.txt; [ $rc = 0 ] || exit $rc
rm -rf "$OUT"; T=$(date +%s)
"$PY" tools/assets/brokensword_hdpack.py "$(ls ISO/*.cue | head -1)" --out "$OUT" --ai "$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424" > logs/hd/pack.txt 2>&1; rc=$?
tail -5 logs/hd/pack.txt
{ echo "seconds $(( $(date +%s) - T ))"; echo "backgrounds $(ls "$OUT/replacements" | grep -c '^texupload-')"; echo "sprites $(ls "$OUT/replacements" | grep -c -- '-index.png$')"; du -sh "$OUT/replacements"; cat "$OUT/status.txt"; } | tee logs/hd/summary.txt
[ $rc = 0 ] || exit $rc
# what the game sends for a character, a word and the panel (the build of work/kit1, when it is there)
[ -x work/kit1/build-release/Broken_Sword ] && bash tools/run/kit.sh probe work/kit1 tools/study/sprites.py logs/hd/sprites.json
exit 0
