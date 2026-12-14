import re, sys, ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment
src, out = sys.argv[1], sys.argv[2]
X0,Y0,X1,Y1 = 27.9,-106.0,43.80,-85.7
SX, SY = 16.1/1395.5, 20.3/1760
def P(px,py): return (X0+px*SX, -85.7-py*SY)
d = ezdxf.readfile(src); msp = d.modelspace()
# keep only the FF plan; drop dims, frame, sections, title block
dead=[]
for e in msp:
    if e.dxftype() in ('DIMENSION','VIEWPORT'): dead.append(e); continue
    try:
        b=bbox.extents([e], fast=True)
        ok = b.has_data and b.extmin.x>=X0-0.05 and b.extmax.x<=X1 and b.extmin.y>=Y0 and b.extmax.y<=-85.75
    except Exception: ok=False
    if not ok: dead.append(e)
for e in msp:
    t=e.dxftype()
    if t=='MTEXT' and 'GENERAL NOTES' in e.text.upper(): dead.append(e)
    if t=='LINE' and (e.dxf.end-e.dxf.start).magnitude>10: dead.append(e)
    if t=='LWPOLYLINE':
        b=bbox.extents([e],fast=True)
        if b.size.x>10: dead.append(e)
for e in dead: msp.delete_entity(e)
old=[l.name for l in d.layouts if l.name!='Model']
d.layouts.new('KEY PLAN')
for name in old: d.layouts.delete(name)
# grey background drawing
for L in d.layers:
    L.color=8; L.unlock(); L.on()
for e in msp:
    try: e.dxf.color=256
    except Exception: pass
def lay(n,c,lw=50):
    if n not in d.layers: d.layers.add(n,color=c,lineweight=lw)
lay('KP-1-SHADOW-GAP',3); lay('KP-2-CURTAIN-BOX',5); lay('KP-3-TOILET',30); lay('KP-4-LED',1)
lay('KP-TEXT',7,25); lay('KP-BUBBLE',7,35)
if 'DASHED' not in d.linetypes: d.linetypes.add('DASHED',pattern=[0.2,0.12,-0.08],description='Dashed __ __')
html=open('/tmp/claude-0/s/057695587239/scratchpad/guide2/where_en.html').read(); svg=html[html.find('<svg'):html.find('</svg>')]
def A(t,k): m=re.search(k+r'="([^"]+)"',t); return m.group(1) if m else None
cmap={'#1e9e4a':('KP-1-SHADOW-GAP',3),'#e65100':('KP-3-TOILET',30),'#0d47a1':('KP-2-CURTAIN-BOX',5),'#e53935':('KP-4-LED',1),'#1565c0':('KP-2-CURTAIN-BOX',5)}
for t in re.findall(r'<rect([^>]*)>',svg):
    x,y,w,h=(float(A(t,k)) for k in ('x','y','width','height'))
    col=A(t,'stroke') or A(t,'fill'); layer,_=cmap[col]
    pts=[P(x,y),P(x+w,y),P(x+w,y+h),P(x,y+h)]
    if A(t,'fill') and A(t,'fill')!='none':
        hb=msp.add_hatch(dxfattribs={'layer':layer,'color':256})
        hb.set_solid_fill(color=256); hb.paths.add_polyline_path(pts,is_closed=True)
        hb.transparency = 0.6 if layer!='KP-4-LED' else 0.1
    if A(t,'stroke'):
        a={'layer':layer,'const_width':0.03 if layer=='KP-1-SHADOW-GAP' else 0.02}
        if A(t,'stroke-dasharray'): a['linetype']='DASHED'
        msp.add_lwpolyline(pts,close=True,dxfattribs=a)
# number bubbles
cl={'#1e9e4a':'KP-1-SHADOW-GAP','#1565c0':'KP-2-CURTAIN-BOX','#e65100':'KP-3-TOILET','#e53935':'KP-4-LED'}
for c,txt in re.findall(r'<circle([^>]*)>\s*<text[^>]*>(\d)</text>',svg):
    cx,cy=P(float(A(c,'cx')),float(A(c,'cy'))); L=cl[A(c,'fill')]
    msp.add_circle((cx,cy),0.26,dxfattribs={'layer':L})
    h=msp.add_hatch(dxfattribs={'layer':L}); h.set_solid_fill(color=256)
    h.paths.add_edge_path().add_arc((cx,cy),0.26,0,360)
    msp.add_text(txt,height=0.26,dxfattribs={'layer':'KP-BUBBLE','color':7,'style':'Standard'}).set_placement((cx,cy),align=TextEntityAlignment.MIDDLE_CENTER)
# legend at right of plan
LX,LY=44.6,-86.4
def T(s,y,h=0.16,x=LX,col=256,lay_='KP-TEXT',w=6.2):
    m=msp.add_mtext(s,dxfattribs={'layer':lay_,'char_height':h,'width':w,'color':col,'insert':(x,y)}); return m
T('DETAIL LOCATION KEY PLAN',LY+0.3,0.34,w=9)
T('Villa JEEDA Type A - First Floor Ceiling - R-SH-JA-ARCH-0007-R08',LY-0.4,0.15,w=9)
T('Number on plan = detail number on Sheet 02 - all dimensions in meters',LY-0.7,0.15,w=9)
items=[('1','KP-1-SHADOW-GAP','SHADOW GAP 0.02 - green dashed line','Along the full wall perimeter of every room: Bedroom 01, 02, 03, Master Bedroom, Dressing, Lobby / corridors, Pantry. NOT in toilets. NOT at Ladder (no ceiling).'),
 ('2','KP-2-CURTAIN-BOX','CURTAIN BOX 0.25 - blue band','At every window, 0.25 from window face: Bedroom 03 (east) - Bedroom 02 (north) - Bedroom 01 (south) - Master Bedroom (sliding door + east return) - Lobby (east glazing).'),
 ('3','KP-3-TOILET','TOILET CEILING EDGE - orange area','Toilet 01, Toilet 02, M. Toilet - MR board tight to wall with sealant, NO shadow gap, R.C.L. +2.50.'),
 ('4','KP-4-LED','LED GROOVE 0.09 - red line','In the Lobby along the east glazing, 0.35 from the curtain box. Position and length as approved electrical ELE R01. Cut by SEC-E2; installation step by step in Detail 4.')]
y=LY-1.6
for n,L,hd,body in items:
    msp.add_circle((LX+0.3,y-0.15),0.26,dxfattribs={'layer':L})
    h=msp.add_hatch(dxfattribs={'layer':L}); h.set_solid_fill(color=256); h.paths.add_edge_path().add_arc((LX+0.3,y-0.15),0.26,0,360)
    msp.add_text(n,height=0.26,dxfattribs={'layer':'KP-BUBBLE','color':7}).set_placement((LX+0.3,y-0.15),align=TextEntityAlignment.MIDDLE_CENTER)
    T(hd,y,0.2,x=LX+0.8,lay_=L,w=5.4)
    T(body,y-0.38,0.15,x=LX+0.8,w=5.4)
    y-=2.1
T('SECTIONS: SEC-E1 shows the shadow gap at a room wall, SEC-E2 shows curtain box + LED groove in the Lobby, SEC-E3 shows a toilet ceiling. The bubbles 1 / 2 / 3 on the sections refer to the details on Sheet 02.',y,0.15)
d.header['$INSUNITS']=6
d.saveas(out); print('removed',len(dead),'kept',len(msp))
