"""Step 4: copy the paper-space OLE2FRAME logos of each layout from the original DXF into the same layout of the
AC1015 output, same coordinates (title block logos). Usage: ole_inject_ps.py src.dxf in.dxf out.dxf "Layout1;Layout2" """
import sys, ezdxf
src, inp, out, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(';')
def lines(p):
    t = open(p, encoding='utf-8', errors='surrogateescape').read().split('\n')
    return t[:-1] if t[-1] == '' else t
S, L = lines(src), lines(inp)
ds, dt = ezdxf.readfile(src), ezdxf.readfile(inp)
own_s = {ds.layouts.get(n).layout_key: n for n in names}
own_t = {n: dt.layouts.get(n).layout_key for n in names}
active = {n: dt.layouts.get(n).block_record.dxf.name.upper() == '*PAPER_SPACE' for n in names}
del ds, dt
frames = {n: [] for n in names}
i = 0
while i < len(S) - 1:
    if S[i].strip() == '0' and S[i + 1].strip() == 'OLE2FRAME':
        j = i + 2
        while S[j].strip() != '0': j += 2
        t = S[i:j]
        own = [t[k + 1].strip() for k in range(0, len(t), 2) if t[k].strip() == '330']
        if own and own[0] in own_s: frames[own_s[own[0]]].append(t)
        i = j
    else: i += 1
seed_i = [k for k in range(len(L)) if L[k].strip() == '$HANDSEED'][0] + 2
seed = int(L[seed_i].strip(), 16)
for n in names:
    owner = own_t[n]; new = []
    for t in frames[n]:
        o = []; k = 0
        while k < len(t):
            c, v = t[k].strip(), t[k + 1]
            if c == '420': k += 2; continue
            if c == '102': raise SystemExit('reactors')
            if c == '5': v = '%X' % seed
            elif c == '330': v = owner
            o += [t[k], v]; k += 2
        seed += 1; new += o
    # non-active paper space: before the ENDBLK owned by this block record; active: end of ENTITIES
    pos = None
    for k in (range(len(L) - 1) if not active[n] else ()):
        if L[k].strip() == '0' and L[k + 1].strip() == 'ENDBLK':
            m = k + 2
            while L[m].strip() != '0':
                if L[m].strip() == '330' and L[m + 1].strip() == owner: pos = k
                m += 2
            if pos is not None: break
    if pos is None:
        ent = [k for k in range(len(L) - 1) if L[k].strip() == '2' and L[k + 1].strip() == 'ENTITIES'][0]
        pos = ent
        while not (L[pos].strip() == '0' and L[pos + 1].strip() == 'ENDSEC'): pos += 2
    L = L[:pos] + new + L[pos:]
    print(n, 'logos', len(frames[n]))
seed_i = [k for k in range(len(L)) if L[k].strip() == '$HANDSEED'][0] + 2
L[seed_i] = '%X' % (seed + 1)
open(out, 'w', encoding='utf-8', errors='surrogateescape').write('\n'.join(L) + '\n')
d = ezdxf.readfile(out)
for n in names: print('check', n, len(d.layouts.get(n).query('OLE2FRAME')))
