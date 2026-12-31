"""copy of a DXF for mono printing: inline MTEXT colour codes removed (text prints black)."""
import sys, re, ezdxf
d = ezdxf.readfile(sys.argv[1])
pat = re.compile(r'\\[Cc]\d+;')
def fix(container):
    for e in container.query('MTEXT'):
        if pat.search(e.text): e.text = pat.sub('', e.text)
for L in d.layouts: fix(L)
for b in d.blocks: fix(b)
d.saveas(sys.argv[2])
