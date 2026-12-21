import sys, ezdxf, math
from ezdxf import bbox
src,out=sys.argv[1],sys.argv[2]
d=ezdxf.readfile(src); msp=d.modelspace()
def inplan(e):
    try: b=bbox.extents([e],fast=True)
    except Exception: return False
    return b.has_data and -30.2<b.center.x<-16.6 and 11.9<b.center.y<41
# 1) electrical clutter -> hidden in tiles viewport (not deleted)
if 'E-ELEC-REF' not in d.layers: d.layers.add('E-ELEC-REF',color=8)
moved=0
for e in list(msp.query('TEXT MTEXT')):
    if e.dxf.layer=='TEXT' and inplan(e):
        s=(e.dxf.text if e.dxftype()=='TEXT' else e.plain_text()).strip()
        if s in ('a','b','c'): e.dxf.layer='E-ELEC-REF'; moved+=1
for h in ('41F9','421E','41FA','41FC'):
    d.entitydb[h].dxf.layer='E-ELEC-REF'; moved+=1
L1=d.layouts.get('EX-01 PLAN')
vp=d.entitydb['318']
vp.frozen_layers=['E-LTG','M-LEADER','E01-LOW CURRENT DEVICES','E-ELEC-REF']
# 2) widen viewport to the right (MARBLE label was cut), shift right-hand paper content
DX_VP=12.0; k=vp.dxf.view_height/vp.dxf.height
for e in list(L1):
    if e.dxftype()=='VIEWPORT': continue
    try: b=bbox.extents([e],fast=True)
    except Exception: continue
    if b.has_data and b.extmin.x>=140 and b.extmax.x<=320:
        e.translate(16,0,0)
c=vp.dxf.center; vp.dxf.center=(c.x+DX_VP/2,c.y,0); vp.dxf.width=vp.dxf.width+DX_VP
v=vp.dxf.view_center_point; vp.dxf.view_center_point=(v.x+DX_VP/2*k,v.y,0)
# 3) legend swatches distinguishable in B/W
h=d.entitydb['31E']; h.set_pattern_fill('NET',scale=0.8,color=256); h.dxf.color=7
L1.delete_entity(d.entitydb['330'])   # VILLA inside = blank like the plan
# 4) sheet-2 dimension texts that sat on top of each other -> above the section
from ezdxf.entities import Dimension
def relocate(hd,x,y,txt=None):
    dm=d.entitydb[hd]
    ov=dm.override(); ov.set_location((x,y),leader=False,relative=False)
    if txt: ov.set_text(txt)
    ov.render()
relocate('1E3',39.961,0.04)
relocate('23B',43.961,0.045)
relocate('29D',50.49,0.53)
# 5) sheet-2 detail 3 riser label: leader no longer crosses the 0.15 dim / its own text
t=d.entitydb['2C0']; t.dxf.insert=(49.22,0.395)
if t.dxf.hasattr('align_point'): t.dxf.align_point=(49.22,0.395)
ln=d.entitydb['2C1']; ln.dxf.start=(50.297,0.375); ln.dxf.end=(49.975,0.415)
cc=d.entitydb['2C2']; cc.dxf.center=(50.297,0.375)
for th,lh in (('2BD','2BE'),('2C3','2C4'),('2C6','2C7')):
    t=d.entitydb[th]; l=d.entitydb[lh]
    l.dxf.end=(t.dxf.insert.x-0.02,t.dxf.insert.y+0.02)
# 6) layers frozen globally too (so every viewer/plotter hides them; entities kept)
for ln in ('E-LTG','E-TAG','M-LEADER','E01-LOW CURRENT DEVICES','E-ELEC-REF'):
    if ln in d.layers: d.layers.get(ln).freeze()
if 'X-OFF-SHEET' not in d.layers: d.layers.add('X-OFF-SHEET',color=8)
d.entitydb['48AE'].dxf.layer='X-OFF-SHEET'; d.layers.get('X-OFF-SHEET').freeze()
vp.frozen_layers=['E-LTG','E-TAG','M-LEADER','E01-LOW CURRENT DEVICES','E-ELEC-REF','X-OFF-SHEET']
# 7) plan: texts sitting on walls / on other text
for hh in ('40A6','40BF','40C0'): d.entitydb[hh].translate(0,-0.45,0)
relocate('49C8',-22.98,37.5,'0.30')
relocate('49A6',-19.66,29.46,'0.27')
d.entitydb['49E9'].dxf.text_rotation=0
relocate('49E9',-23.86,38.18,'0.30')
relocate('4932',-19.83,20.85,'0.30')
relocate('48AF',-19.115,16.17,'0.35')
# 8) MULTILEADER does not exist in AutoCAD 2000 -> explode to plain lines/text (same look)
for ml in list(msp.query('MULTILEADER')):
    lay=ml.dxf.layer
    for v in ml.virtual_entities():
        v.dxf.layer=lay if v.dxf.layer in ('0',None) else v.dxf.layer
        msp.add_entity(v)
    msp.delete_entity(ml)
d.saveas(out); print('moved',moved)
