# re-apply hatch associativity + draw order after clean_keep (it strips reactors/sortents)
import sys, ezdxf
src,out=sys.argv[1],sys.argv[2]
d=ezdxf.readfile(src); msp=d.modelspace()
pls={}
for e in msp.query('LWPOLYLINE'):
    if e.closed: pls.setdefault(tuple((round(x,3),round(y,3)) for x,y in e.get_points('xy')),[]).append(e)
n=0
for hh in ('DFE2','DFE7','93F0'):
    h=d.entitydb[hh]
    for p in h.paths:
        if not hasattr(p,'vertices'):
            pts=tuple((round(e.start[0],3),round(e.start[1],3)) for e in p.edges)
        else: pts=tuple((round(v[0],3),round(v[1],3)) for v in p.vertices)
        c=[e for e in pls.get(pts,[]) if e.dxf.layer==h.dxf.layer]
        if c: h.associate(p,[c[0]]); n+=1
    h.dxf.associative=1
for e in msp.query('HATCH[layer=="MARBLE"]'):
    pass
msp.set_redraw_order({'DFE2':'1B','DFE7':'1C','93F0':'1D'})
d.saveas(out); print('associated paths',n)
