#!/bin/bash
# usage: run_pipeline.sh N   (block number) ; uses b<N>.dxf built by build_block.py
set -e
N=$1; B=$(printf "%02d" $N); OUT=/home/user/Autocadlisp/JEEDA/12-Fence-Blocks/BLOCK-$B; T=/tmp/claude-0/s/057695587239/scratchpad/tools
F=/home/user/Autocadlisp/JEEDA/12-Fence-Blocks
mkdir -p $OUT pdfw
python3 $F/declutter.py b$N.dxf b${N}d.dxf
python3 $F/make_sheets.py b${N}d.dxf b${N}_info.json b${N}s.dxf
L=$(python3 -c "import ezdxf;print(','.join(l.name for l in ezdxf.readfile('b${N}s.dxf').layouts if l.name!='Model'))")
KEEP_OLE=1 python3 $T/clean_all.py b${N}s.dxf b${N}c.dxf $L
python3 $T/add_logos.py b${N}c.dxf b${N}s.dxf $OUT/FENCE-BLOCK-$B.dxf
python3 $T/fix_handseed.py $OUT/FENCE-BLOCK-$B.dxf
python3 $T/dxf_check.py $OUT/FENCE-BLOCK-$B.dxf | tail -3
python3 $T/space_check.py $OUT/FENCE-BLOCK-$B.dxf
cp /home/user/Autocadlisp/JEEDA/00-Title-Block/LOGO_*.png $OUT/
python3 -c "
from PIL import Image; import glob,os
for f in glob.glob('/home/user/Autocadlisp/JEEDA/00-Title-Block/LOGO_*.png'): Image.open(f).convert('LA').save('pdfw/'+os.path.basename(f))"
python3 $T/mono_prep.py $OUT/FENCE-BLOCK-$B.dxf pdfw/b${N}m.dxf
cd pdfw && python3 $T/lay_pdf_gray.py b${N}m.dxf $OUT/FENCE-BLOCK-$B.pdf ${L//,/ }
python3 $T/lay_png_gray.py b${N}m.dxf ../S 90 ${L//,/ }
