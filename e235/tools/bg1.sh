#!/bin/bash
S=/tmp/claude-0/s/278336192835/scratchpad; rm -f $S/bg.log; $S/bp.sh "$@" > $S/bg.out 2>&1; mv $S/bg.out $S/bg.log
