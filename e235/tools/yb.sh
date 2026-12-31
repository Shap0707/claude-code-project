#!/bin/bash
# yb.sh [names...] : shade the named station parts (all when none given) in four groups, then pack
S=/tmp/claude-0/s/278336192835/scratchpad; P=$S/v/bin/python; cd /home/user/e235/src
N=("$@"); [ $# = 0 ] && N=($($P -c "import yard;print(*yard.PARTS)" 2>/dev/null | tail -1))
for g in 0 1 2 3; do L=(); for i in "${!N[@]}"; do [ $((i%4)) = $g ] && L+=(${N[$i]}); done; [ ${#L[@]} -gt 0 ] && $P yard_mesh.py ${L[@]} > $S/yb$g.log 2>&1 & done; wait; tail -qn1 $S/yb?.log
$P kit_pack.py yard /home/user/e235/web/yard.json $S/npm/node_modules 2>&1 | tail -3; cp ../tex/yard_col.jpg ../tex/yard_nrm.jpg ../web/; ls -la ../web/yard.json
