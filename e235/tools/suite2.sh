#!/bin/bash
S=/tmp/claude-0/s/278336192835/scratchpad; cd $S; export NODE_PATH=$(npm root -g) ROOT=/home/user/e235/web; mkdir -p t2; rm -f t2/*
g(){ for n in "$@"; do s=$(date +%s); f=up/$n.js; [ -f $f ] || f=$n.js; timeout 250 node tk.js $f > t2/$n.log 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> t2/$n.log; done; }
g meet kgate cont g_k0 g_s0 g_t0 & g pit spots roofchk g_k1 g_s1 g_t1 & g showt2 g_p0 g_p1 & (timeout 200 node up/uiod.js 390 700 t2/uiod > t2/uiod.log 2>&1; echo "exit $?" >> t2/uiod.log; timeout 200 node gatechk.js > t2/gatechk.log 2>&1; echo "exit $?" >> t2/gatechk.log) & wait; echo ok > t2/done
