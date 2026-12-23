import sys, ezdxf
from ezdxf import bbox
src,out=sys.argv[1],sys.argv[2]
d=ezdxf.readfile(src)
L=d.layouts.get('EX-01 PLAN'); lo=L.dxf_layout.dxf
DX=-123.0; DY=123.0
lo.paper_width=297.0; lo.paper_height=420.0; lo.paper_size='ISO_full_bleed_A3_(297.00_x_420.00_MM)'
L.dxf.limmax=(297,420); 
try: L.dxf.extmax=(297,420,0)
except Exception: pass
for e in list(L):
    t=e.dxftype()
    if t in('VIEWPORT','OLE2FRAME'): continue
    try: b=bbox.extents([e],fast=True)
    except Exception: continue
    if not b.has_data: continue
    if t=='LWPOLYLINE' and e.dxf.layer=='TEXT' and b.size.x>390:      # sheet frame
        e.set_points([(10,10),(287,10),(287,410),(10,410)],format='xy'); e.closed=True; continue
    if t=='LINE' and e.dxf.layer=='TEXT' and abs(b.extmin.x-360)<0.5:  # frame divider
        e.dxf.start=(237,10,0); e.dxf.end=(237,410,0); continue
    if b.extmin.x>=355:
        e.translate(DX,0,0)
        if t=='LWPOLYLINE' and b.size.y>250:   # inner title border
            e.set_points([(x,(y+DY+0.0 if y>280 else y)) for x,y in e.get_points('xy')],format='xy'); continue
        if t=='LINE':
            s,en=e.dxf.start,e.dxf.end
            if abs(s.y-284)<0.2 and abs(en.y-284)<0.2: e.dxf.start=(s.x,407,0); e.dxf.end=(en.x,407,0); continue
            if abs(s.x-en.x)<1e-6 and max(s.y,en.y)>283: 
                if s.y>en.y: e.dxf.start=(s.x,407,0)
                else: e.dxf.end=(en.x,407,0)
                continue
        if b.extmin.y>=265: e.translate(0,DY,0)
# plan viewport: portrait, no twist, 1:75
vp=d.entitydb['93A6']; S=0.075
vp.dxf.center=(124.0,210.0,0); vp.dxf.width=224.0; vp.dxf.height=398.0
vp.dxf.view_twist_angle=0.0; vp.dxf.view_center_point=(-22.40,26.80,0); vp.dxf.view_height=398.0*S
vp.dxf.view_direction_vector=(0,0,1)
# the small spare viewport (empty) -> keep, park it in the title column blank area
v2=d.entitydb['313']; c=v2.dxf.center; v2.dxf.center=(c.x+DX+239,c.y,0) if False else c
# sheet title group (circle + A + title + scale) -> bottom right of plan area
grp=[e for e in L.query('TEXT CIRCLE') if e.dxf.layer=='TEXT']
for e in grp:
    e.translate(-15.5,-18.0,0)
    if e.dxftype()=='TEXT' and 'SCALE' in e.dxf.text: e.dxf.text='SCALE 1:75'
# ---- sections: hatch the unhatched marble landing bands, denser concrete for print
msp=d.modelspace()
for h,sc in (('7AB7',0.008),('8EB5',0.004),('8EF0',0.004)):
    pl=d.entitydb[h]; hh=msp.add_hatch(dxfattribs={'layer':'MARBLE'})
    hh.set_pattern_fill('ANSI31',scale=sc)
    p=hh.paths.add_polyline_path(pl.get_points('xy'),is_closed=True,flags=1); hh.associate(p,[pl])
for h,sc in (('7AB1',0.005),('8E70',0.0035),('8EAD',0.0035),('8EE9',0.0035)):
    e=d.entitydb[h]; e.set_pattern_scale(sc)
t=d.entitydb['420']; t.dxf.text=t.dxf.text.replace('Dimensions in mm unless noted.','Dimensions in meters unless noted.')
d.saveas(out)
# OLE frames: shift corner points in the text file
H={'7F91','7F92','7F93'}
Ls=open(out,encoding='utf-8',errors='surrogateescape').read().split('\n')
i=0;n=0
while i<len(Ls)-1:
    if Ls[i].strip()=='0' and Ls[i+1].strip()=='OLE2FRAME':
        j=i+2; h=None
        while not(Ls[j].strip()=='0'):
            if Ls[j].strip()=='5': h=Ls[j+1].strip()
            if h in H and Ls[j].strip() in('10','11'): Ls[j+1]=repr(float(Ls[j+1])+DX); n+=1
            j+=2
        i=j
    else: i+=1
open(out,'w',encoding='utf-8',errors='surrogateescape').write('\n'.join(Ls)); print('ole pts moved',n)
