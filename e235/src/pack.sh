#!/bin/bash
# out/raw_web.glb -> compressed, base64 inside JSON (some hosts only serve text and pictures). usage: pack.sh SCRATCH WEBDIR
cd "$(dirname "$0")/.."; G=$1/npm/node_modules/.bin/gltf-transform; W=${2:-web}
$G optimize out/raw_web.glb out/E235_web.glb --compress meshopt --texture-compress false --flatten false --join false --instance false --palette false --simplify false --prune-attributes false 2>&1 | tail -3
python3 -c "import base64;open('$W/model.json','w').write('{\"glb\":\"'+base64.b64encode(open('out/E235_web.glb','rb').read()).decode()+'\"}')"; ls -la $W/model.json
