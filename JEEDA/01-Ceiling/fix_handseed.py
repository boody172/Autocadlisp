# Post-save repair of the raw DXF so AutoCAD can COPY / SAVE:
#  - pointers to deleted objects: layer plot-style (390) -> Normal placeholder; other soft/hard pointers dropped
#  - header variables pointing to deleted objects removed
#  - $HANDSEED set above the highest handle
import sys, re
p = sys.argv[1]
L = open(p, encoding='utf-8', errors='surrogateescape').read().split('\n')
pairs = [[L[i], L[i + 1]] for i in range(0, len(L) - 1, 2)]
tail = L[len(pairs) * 2:]
handles = set(v.strip() for c, v in pairs if c.strip() in ('5', '105'))
ph = None
for i, (c, v) in enumerate(pairs):
    if c.strip() == '0' and v.strip() == 'ACDBPLACEHOLDER':
        ph = pairs[i + 1][1].strip(); break
PTR = {'340', '347', '348', '350', '360', '390', '331', '332', '333', '334', '335', '341', '342', '343', '344', '345', '346', '349', '361'}
out = []; fixed = dropped = 0
for i, (c, v) in enumerate(pairs):
    cs, vs = c.strip(), v.strip()
    if cs in PTR and re.fullmatch(r'[0-9A-Fa-f]+', vs) and vs != '0' and vs not in handles:
        if cs == '390' and ph:
            out.append([c, ph]); fixed += 1; continue
        if out and out[-1][0].strip() == '9':          # header variable -> drop whole variable
            out.pop()
        dropped += 1; continue
    out.append([c, v])
mx = max(int(h, 16) for h in handles if re.fullmatch(r'[0-9A-Fa-f]+', h))
for i, (c, v) in enumerate(out):
    if c.strip() == '9' and v.strip() == '$HANDSEED':
        out[i + 1][1] = '%X' % (mx + 1)
L2 = [x for pr in out for x in pr] + tail
open(p, 'w', encoding='utf-8', errors='surrogateescape').write('\n'.join(L2))
print(f'pointers repointed {fixed}, dropped {dropped}, HANDSEED -> {mx + 1:X}')
