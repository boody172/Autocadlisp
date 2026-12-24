"""Strict structural check of a DXF before handing it to AutoCAD."""
import sys, collections
L = [x.strip() for x in open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')]
if L[-1] == '': L = L[:-1]
assert len(L) % 2 == 0, 'odd number of lines'
T = [(L[i], L[i + 1]) for i in range(0, len(L), 2)]
problems = []
STD_ENT = {'IMAGE', 'LINE', 'LWPOLYLINE', 'POLYLINE', 'VERTEX', 'SEQEND', 'ARC', 'CIRCLE', 'ELLIPSE', 'SPLINE', 'TEXT', 'MTEXT', 'ATTDEF', 'ATTRIB',
           'INSERT', 'DIMENSION', 'LEADER', 'HATCH', 'SOLID', 'POINT', 'VIEWPORT', 'OLE2FRAME', 'BLOCK', 'ENDBLK'}
OBJ_OK = {'SORTENTSTABLE','DICTIONARY', 'LAYOUT', 'MATERIAL', 'MLINESTYLE', 'ACDBDICTIONARYWDFLT', 'ACDBPLACEHOLDER', 'DICTIONARYVAR', 'MLEADERSTYLE', 'IMAGEDEF', 'IMAGEDEF_REACTOR', 'RASTERVARIABLES'}
sec = None; handles = collections.Counter(); ptrs = []; types = collections.Counter(); appids = set(); xapps = set()
cur = None
for i, (c, v) in enumerate(T):
    try: ci = int(c)
    except ValueError: problems.append(f'line {2*i+1}: bad group code {c!r}'); continue
    if c == '0':
        if v == 'SECTION': sec = T[i + 1][1]; continue
        if v == 'ENDSEC': sec = None; continue
        cur = v; types[(sec, v)] += 1
        if sec == 'ENTITIES' or sec == 'BLOCKS':
            if v not in STD_ENT: problems.append(f'line {2*i+1}: non-standard entity {v}')
        if sec == 'OBJECTS' and v not in OBJ_OK: problems.append(f'line {2*i+1}: non-standard object {v}')
    if c in ('5', '105') and sec != 'HEADER': handles[v.upper()] += 1
    if ci in (330, 340, 350, 360, 331, 332, 390) and sec not in ('HEADER',): ptrs.append((2 * i + 1, cur, v.upper()))
    if cur == 'APPID' and c == '2': appids.add(v.upper())
    if c == '1001': xapps.add(v.upper())
dup = [h for h, n in handles.items() if n > 1]
if dup: problems.append(f'duplicate handles: {dup[:10]}')
bad = [(ln, t, h) for ln, t, h in ptrs if h not in ('0', '') and h not in handles]
for b in bad[:15]: problems.append(f'line {b[0]}: {b[1]} points to missing handle {b[2]}')
if len(bad) > 15: problems.append(f'... {len(bad)} dangling pointers')
for a in xapps - appids: problems.append(f'XDATA app {a} not registered')
# hatch structure
k = 0
while k < len(T):
    if T[k] == ('0', 'HATCH'):
        j = k + 1; H = []
        while T[j][0] != '0': H.append(T[j]); j += 1
        codes = [a for a, b in H]
        if '47' in codes: problems.append(f'line {2*k+1}: HATCH has code 47')
        if '98' not in codes: problems.append(f'line {2*k+1}: HATCH without 98')
        if '450' in codes and dict(H).get('70') != '1': problems.append(f'line {2*k+1}: gradient data on pattern hatch')
        if '78' in codes:
            p = codes.index('78'); n = int(H[p][1]); p += 1
            for _ in range(n):
                if codes[p:p + 6] != ['53', '43', '44', '45', '46', '79']: problems.append(f'line {2*k+1}: bad pattern line'); break
                nd = int(H[p + 5][1]); p += 6
                if codes[p:p + nd] != ['49'] * nd: problems.append(f'line {2*k+1}: bad dash list'); break
                p += nd
            if codes[p] != '98': problems.append(f'line {2*k+1}: {codes[p]} where 98 expected')
        k = j
    else: k += 1
print('types:', dict(collections.Counter(v for (s, v), n in types.items() for _ in range(n) if s in ('ENTITIES', 'OBJECTS'))))
print('PROBLEMS:', len(problems))
for p in problems[:40]: print(' -', p)
