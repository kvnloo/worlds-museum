#!/bin/sh
cd "$(dirname "$0")/.."; export STUDIO_LOCAL_OK=1
mkdir -p out/r5
B="nice -n 10 blender -b -P build/rotunda.py --"
$B out/r5/A_dio_creature.png dio:7 96 1600 900 > out/r5/l_c.txt 2>&1
$B out/r5/A_dio_superfly.png dio:8 96 1600 900 > out/r5/l_s.txt 2>&1
$B out/r5/A_rotunda_wide.png wide 96 1600 900 > out/r5/l_w.txt 2>&1
for p in "0,-5,1.7:rot1" "5,3,1.7:rot2" "-5,3,1.7:rot3"; do
 $B out/r5/pano_${p#*:}.png "pano:${p%:*}" 64 3072 1536 > out/r5/l_${p#*:}.txt 2>&1
done
touch out/r5/ALLDONE
