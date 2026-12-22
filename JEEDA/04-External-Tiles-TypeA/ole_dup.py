# duplicate paper-space OLE2FRAMEs (by handle) into another paper block (by block-record handle), new handles, fix $HANDSEED
import sys
src, dst, owner = sys.argv[1], sys.argv[2], sys.argv[3]
hs = sys.argv[4].split(',')
L = open(src, encoding='utf-8', errors='surrogateescape').read().split('\n')
if L[-1] == '': L = L[:-1]
def ent_span(i):
    j = i + 2
    while L[j].strip() != '0': j += 2
    return j
seed_i = [i for i in range(len(L)) if L[i].strip() == '$HANDSEED'][0] + 2
seed = int(L[seed_i].strip(), 16)
copies = []
for i in range(0, len(L) - 1, 1):
    if L[i].strip() == '0' and L[i + 1].strip() == 'OLE2FRAME':
        j = ent_span(i)
        tags = L[i:j]
        h = [tags[k + 1].strip() for k in range(2, len(tags), 2) if tags[k].strip() == '5'][0]
        if h in hs:
            new = list(tags)
            for k in range(2, len(new), 2):
                c = new[k].strip()
                if c == '5': new[k + 1] = '%X' % seed
                elif c == '330': new[k + 1] = owner
                elif c == '102': raise SystemExit('reactor group found, stop')
            print('copy', h, '->', '%X' % seed); seed += 1
            copies.append(new)
assert len(copies) == len(hs), copies
# find BLOCK with 330 == owner, then its ENDBLK
ins = None
for i in range(len(L) - 1):
    if L[i].strip() == '0' and L[i + 1].strip() == 'BLOCK':
        j = ent_span(i)
        if any(L[k].strip() == '330' and L[k + 1].strip() == owner for k in range(i + 2, j, 2)):
            k = j
            while not (L[k].strip() == '0' and L[k + 1].strip() == 'ENDBLK'): k = ent_span(k)
            ins = k; break
if ins is None:   # owner is the active *Paper_Space: entities in ENTITIES section
    raise SystemExit('block not found')
out = L[:ins] + [x for c in copies for x in c] + L[ins:]
out[seed_i + sum(len(c) for c in copies) * (seed_i > ins)] = '%X' % seed
open(dst, 'w', encoding='utf-8', errors='surrogateescape', newline='\r\n' if '\r' in open(src,'rb').read(2000).decode('latin1') else '\n').write('\n'.join(out) + '\n')
print('inserted at line', ins, 'new seed %X' % seed)
