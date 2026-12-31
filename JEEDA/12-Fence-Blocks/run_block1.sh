#!/bin/bash
# Block 1: the user's CAD file (total1.dxf, converted from the DWG) -> 21 sheets as in SHOP_DRAWING - BLOCK_01.pdf
set -e
F=/home/user/Autocadlisp/JEEDA/12-Fence-Blocks; T=/tmp/claude-0/s/057695587239/scratchpad/tools; OUT=$F/BLOCK-01
L=$(seq -f "B1-%02g" 1 21 | paste -sd,)
mkdir -p $OUT pdfw
[ -f b1L.dxf ] || python3 $F/block1_layouts.py total1.dxf b1L.dxf logos.json
python3 $T/clean_all.py b1L.dxf b1c.dxf $L
python3 $F/fix_r2000.py b1c.dxf
python3 $F/add_images.py b1c.dxf logos.json $OUT/FENCE-BLOCK-01.dxf
python3 $T/fix_handseed.py $OUT/FENCE-BLOCK-01.dxf
python3 $T/dxf_check.py $OUT/FENCE-BLOCK-01.dxf | tail -1
python3 $T/space_check.py $OUT/FENCE-BLOCK-01.dxf
cp /home/user/Autocadlisp/JEEDA/00-Title-Block/LOGO_*.png $OUT/
python3 -c "
from PIL import Image; import glob,os
for f in glob.glob('/home/user/Autocadlisp/JEEDA/00-Title-Block/LOGO_*.png'): Image.open(f).convert('LA').save('pdfw/'+os.path.basename(f))"
python3 $T/mono_prep.py $OUT/FENCE-BLOCK-01.dxf pdfw/b1m.dxf
cd pdfw && python3 $T/lay_b1.py b1m.dxf $OUT/FENCE-BLOCK-01.pdf ../S 60 ${L//,/ }
