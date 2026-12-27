"""copy model-space OLE2FRAME logos (by handle) from a source DXF into the model space of an AC1015 DXF;
extra copies shifted in x. Usage: ole_inject.py src.dxf in.dxf out.dxf H1,H2,H3 dx1,dx2"""
import sys, ezdxf
src, inp, out, hs, dxs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','), [float(v) for v in sys.argv[5].split(',')]
owner = ezdxf.readfile(inp).modelspace().block_record_handle if False else None
def lines(p):
    t = open(p, encoding='utf-8', errors='surrogateescape').read().split('\n')
    return t[:-1] if t[-1] == '' else t
S, L = lines(src), lines(inp)
def span(T, i):
    j = i + 2
    while T[j].strip() != '0': j += 2
    return j
frames = {}
for i in range(0, len(S) - 1):
    if S[i].strip() == '0' and S[i + 1].strip() == 'OLE2FRAME':
        j = span(S, i); tags = S[i:j]
        h = tags[3].strip()
        if h in hs: frames[h] = tags
assert len(frames) == len(hs), frames.keys()
# model space block record handle in target
d = ezdxf.readfile(inp); owner = d.modelspace().block_record_handle; del d
seed_i = [i for i in range(len(L)) if L[i].strip() == '$HANDSEED'][0] + 2
seed = int(L[seed_i].strip(), 16)
new = []
for dx in dxs:
    for h in hs:
        t = frames[h]; o = []
        k = 0
        while k < len(t):
            c, v = t[k].strip(), t[k + 1]
            if c == '420': k += 2; continue            # true colour: not in AC1015
            if c == '102': raise SystemExit('reactors')
            if c == '5': v = '%X' % seed
            elif c == '330': v = owner
            elif c in ('10', '11'): v = repr(float(v) + dx)
            o += [t[k], v]; k += 2
        print('OLE', h, 'dx', dx, '->', '%X' % seed); seed += 1; new += o
# insert at end of ENTITIES section
ent = [i for i in range(len(L) - 1) if L[i].strip() == '2' and L[i + 1].strip() == 'ENTITIES'][0]
k = ent
while not (L[k].strip() == '0' and L[k + 1].strip() == 'ENDSEC'): k += 2
L = L[:k] + new + L[k:]
L[seed_i] = '%X' % seed
open(out, 'w', encoding='utf-8', errors='surrogateescape').write('\n'.join(L) + '\n')
print('ok seed %X' % seed)
