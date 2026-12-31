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
# text colour itself -> black (MTEXT with inline font codes is drawn with its own colour)
d = ezdxf.readfile(sys.argv[2])
for C in list(d.layouts) + list(d.blocks):
    for e in C.query('MTEXT TEXT ATTRIB ATTDEF'):
        e.dxf.color = 7
        if e.dxf.hasattr('true_color'): e.dxf.discard('true_color')
d.saveas(sys.argv[2])
