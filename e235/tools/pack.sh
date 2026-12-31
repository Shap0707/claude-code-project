#!/bin/bash
# refresh the delivered folder: HTML, pictures, sources, ZIP
S=/tmp/claude-0/s/278336192835/scratchpad; E=/home/user/e235; R="$S/pack_v3/E235系_山手線"; export NODE_PATH=$(npm root -g)
cd $E; $S/v/bin/python src/single.py $S/npm/node_modules/esbuild/bin/esbuild "$E/完成品/E235系ビューアー.html" || exit 1
cp -u 完成品/*.png 完成品/はじめに.txt "完成品/E235系ビューアー.html" "$R/"
for d in web src tex; do (cd $E/$d; find . -type f -not -path '*/__pycache__/*' | while read f; do case "$d/$f" in src/./fetch*|src/./ortho.py|src/./yamanote_photos.py) continue;; esac; if ! cmp -s "$f" "$R/作成プログラム/$d/$f"; then mkdir -p "$R/作成プログラム/$d/$(dirname "$f")"; cp "$f" "$R/作成プログラム/$d/$f"; echo "$d/$f"; fi; done); done
$S/v/bin/python $S/up/mkzip.py; echo packed
