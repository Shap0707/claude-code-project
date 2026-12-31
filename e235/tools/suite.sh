#!/bin/bash
S=/tmp/claude-0/s/278336192835/scratchpad; cd $S; export NODE_PATH=$(npm root -g) ROOT=/home/user/e235/web; mkdir -p t; rm -f t/*.log t/done
g(){ for c in "$@"; do n=$(echo "$c" | tr ' /' '__' | cut -c1-24); s=$(date +%s); timeout 280 node $c > t/$n.log 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> t/$n.log; done; }
g "uiv.js 640 420 t/uiv" "ui2.js 640 420 t/ui2" "up/meet.js" "up/spots.js" "roofchk.js" &
g "w2.js 640 420 t/w2" "uio1.js 640 420 t/uio1" "up/kgate.js" "gatechk.js" "up/pit.js" &
g "uio2.js 640 420 t/uio2" "ruu.js 390 700 t/ruu" "uisnd.js 390 700 t1" "up/uiod.js" "up/showt2.js" &
wait; echo ok > t/done
