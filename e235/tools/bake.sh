#!/bin/bash
S=/tmp/claude-0/s/278336192835/scratchpad; cd /home/user/e235/src; rm -f $S/bake.log
for n in yaki soba saka bar kissa chuka kaisen curry eki toori kura ko; do nice -n 5 $S/v/bin/python shops.py $n >> $S/bake.log 2>&1; done
$S/v/bin/python shops_pack.py ../web/shops.json $S/npm/node_modules >> $S/bake.log 2>&1; echo "bake done" >> $S/bake.log
