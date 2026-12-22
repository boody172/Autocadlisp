# GF landings (+1.98, +2.83): 32 cm grooved nosing strip + marble 30x60 centred, lines clipped around texts/circles
import sys, ezdxf
from ezdxf import bbox
SRC, OUT = sys.argv[1:3]
d = ezdxf.readfile(SRC); m = d.modelspace()
LAY = 'A-FLOR-PATT'
WALLX, NOSE1, Y1A, Y1B = -123.45, -122.30, -114.715, -113.52        # landing 1 (+1.98): nose at riser 9
NOSE2, WALLY = -112.36, -111.22                                       # landing 2 (+2.83): nose at riser 14, x WALLX..NOSE1
S, G = 0.32, (0.03, 0.06, 0.09)
# obstacles: texts, level marks, step-number circles, dimension texts
obs = []
def add(b, pad=0.02):
    if b.has_data: obs.append((b.extmin.x - pad, b.extmin.y - pad, b.extmax.x + pad, b.extmax.y + pad))
for e in m:
    t = e.dxftype()
    if t in ('TEXT', 'MTEXT', 'INSERT') or (t == 'CIRCLE' and e.dxf.layer == 'A-DETL-GENF'):
        try: add(bbox.extents([e], fast=True))
        except Exception: pass
    elif t == 'DIMENSION':
        try:
            for v in e.virtual_entities():
                if v.dxftype() in ('TEXT', 'MTEXT'): add(bbox.extents([v], fast=True))
        except Exception: pass
def seg(p, q):
    """axis-aligned segment minus obstacle boxes"""
    (x0, y0), (x1, y1) = p, q
    hor = abs(y1 - y0) < 1e-9
    a, b = (min(x0, x1), max(x0, x1)) if hor else (min(y0, y1), max(y0, y1))
    c = y0 if hor else x0
    cuts = []
    for (bx0, by0, bx1, by1) in obs:
        if hor and by0 < c < by1: cuts.append((bx0, bx1))
        if not hor and bx0 < c < bx1: cuts.append((by0, by1))
    parts = [(a, b)]
    for (u, v) in cuts:
        nxt = []
        for (s, t) in parts:
            if v <= s or u >= t: nxt.append((s, t)); continue
            if u > s: nxt.append((s, u))
            if v < t: nxt.append((v, t))
        parts = nxt
    n = 0
    for (s, t) in parts:
        if t - s < 0.02: continue
        if hor: m.add_line((s, c), (t, c), dxfattribs={'layer': LAY})
        else: m.add_line((c, s), (c, t), dxfattribs={'layer': LAY})
        n += 1
    return n
cnt = 0
# ---- landing 1: nose vertical at x = NOSE1, strip x NOSE1-S..NOSE1; tiles 60 along y (edge), 30 along x
cnt += seg((NOSE1 - S, Y1A), (NOSE1 - S, Y1B))
for g in G: cnt += seg((NOSE1 - g, Y1A), (NOSE1 - g, Y1B))
cy = (Y1A + Y1B) / 2;            cnt += seg((WALLX, cy), (NOSE1 - S, cy))          # joint on centre line (2 x 0.5975)
cx = (WALLX + NOSE1 - S) / 2                                                      # tile on centre (0.265 | 0.30 | 0.265)
for x in (cx - 0.15, cx + 0.15): cnt += seg((x, Y1A), (x, Y1B))
# ---- landing 2: nose horizontal at y = NOSE2, strip y NOSE2..NOSE2+S; tiles 60 along x (edge), 30 along y
cnt += seg((WALLX, NOSE2 + S), (NOSE1, NOSE2 + S))
for g in G: cnt += seg((WALLX, NOSE2 + g), (NOSE1, NOSE2 + g))
cx2 = (WALLX + NOSE1) / 2;       cnt += seg((cx2, NOSE2 + S), (cx2, WALLY))        # joint on centre line (2 x 0.575)
cy2 = (NOSE2 + S + WALLY) / 2                                                     # tile on centre (0.26 | 0.30 | 0.26)
for y in (cy2 - 0.15, cy2 + 0.15): cnt += seg((WALLX, y), (NOSE1, y))
print('lines', cnt, 'L1 tile rows x', round(cx - 0.15 - WALLX, 3), 'L2 rows y', round(cy2 - 0.15 - (NOSE2 + S), 3))
d.saveas(OUT)
