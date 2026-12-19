#!/bin/sh
cd "$(dirname "$0")/.."; export STUDIO_LOCAL_OK=1
for p in "0,-5,1.7:rot1" "5,3,1.7:rot2"; do
 nice -n 10 blender -b -P build/rotunda.py -- out/r4/pano_${p#*:}.png "pano:${p%:*}" 64 3072 1536 > out/r4/l_${p#*:}.txt 2>&1
done
touch out/r4/PANODONE
