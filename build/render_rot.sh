#!/bin/sh
cd "$(dirname "$0")/.."; export STUDIO_LOCAL_OK=1
mkdir -p out/r4
nice -n 10 blender -b -P build/rotunda.py -- out/r4/A_rotunda_wide.png wide 96 1600 900 > out/r4/l_wide.txt 2>&1
nice -n 10 blender -b -P build/rotunda.py -- out/r4/A_vit_creature.png vit:7 96 1600 900 > out/r4/l_v7.txt 2>&1
nice -n 10 blender -b -P build/rotunda.py -- out/r4/A_vit_superfly.png vit:8 96 1600 900 > out/r4/l_v8.txt 2>&1
for p in "0,-5,1.7:rot1" "5,3,1.7:rot2" "-5,3,1.7:rot3"; do
 nice -n 10 blender -b -P build/rotunda.py -- out/r4/pano_${p#*:}.png "pano:${p%:*}" 64 3072 1536 > out/r4/l_${p#*:}.txt 2>&1
done
touch out/r4/ALLDONE
