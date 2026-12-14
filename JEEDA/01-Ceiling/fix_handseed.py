import sys, re
p = sys.argv[1]
lines = open(p, encoding='utf-8', errors='surrogateescape').read().split('\n')
mx = 0
for i in range(0, len(lines) - 1):
    if lines[i].strip() in ('5', '105'):
        v = lines[i + 1].strip()
        if re.fullmatch(r'[0-9A-Fa-f]{1,16}', v):
            mx = max(mx, int(v, 16))
k = [i for i, l in enumerate(lines) if l.strip() == '$HANDSEED'][0]
old = lines[k + 2].strip(); new = '%X' % (mx + 1)
lines[k + 2] = new
open(p, 'w', encoding='utf-8', errors='surrogateescape').write('\n'.join(lines))
print('HANDSEED', old, '->', new, '(max handle %X)' % mx)
