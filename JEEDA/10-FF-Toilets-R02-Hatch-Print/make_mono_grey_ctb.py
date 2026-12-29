"""mono-grey.ctb = monochrome.ctb behaviour (every colour prints black) except ACI 254 (the tile hatch
background colour) which prints black screened to 25% = light grey."""
import sys
from ezdxf.addons import acadctb
ctb = acadctb.new_ctb()
ctb.description = 'Monochrome, colour 254 light grey (tile hatch background)'
for i in range(1, 256):
    s = ctb[i]
    s.color = (0, 0, 0)          # black, like monochrome.ctb
    s.screen = 100
ctb[254].screen = 25
# own writer: ezdxf packs the 3 header ints as native 8-byte longs on Linux; AutoCAD needs 4-byte little-endian
import io, zlib, struct
t = io.StringIO(); ctb.write_content(t); body = (t.getvalue() + '\0').encode()
comp = zlib.compress(body)
with open(sys.argv[1], 'wb') as f:
    f.write(b"PIAFILEVERSION_2.0,CTBVER1,compress\r\npmzlibcodec")
    f.write(struct.pack('<III', zlib.adler32(comp), len(body), len(comp)))
    f.write(comp)
print('saved', sys.argv[1])
