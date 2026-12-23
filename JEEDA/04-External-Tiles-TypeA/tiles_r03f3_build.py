import sys, ezdxf, math
from ezdxf import bbox
from ezdxf.entities.boundary_paths import BoundaryPathType
src,out=sys.argv[1],sys.argv[2]
d=ezdxf.readfile(src); msp=d.modelspace()
M=0.45; OX,OY=-24.345,15.297       # global joint grid origin (cuts >=0.15 everywhere)
# ---- 1) remove old per-tile polylines (keep curb edge lines / open polylines)
n=0
for e in list(msp.query('LWPOLYLINE[layer=="TILE"]')):
    b=bbox.extents([e],fast=True)
    if b.size.x>0.02 and b.size.y>0.02 and -25.2<b.center.x<-18.2 and 14.85<b.center.y<39.5:
        msp.delete_entity(e); n+=1
print('old tile polylines removed',n)
# ---- 2) zone boundaries (layer TILE) + associative user-defined 45x45 hatch
T=d.layers.get('TILE'); T.dxf.color=7; T.dxf.lineweight=13
ZA=[(-24.716,14.901),(-18.266,14.901),(-18.266,20.631),(-24.716,20.631)]
ZB=[(-25.136,38.051),(-23.441,38.051),(-23.441,36.626),(-20.041,36.626),(-20.041,20.696),(-18.266,20.696),(-18.266,39.451),(-25.136,39.451)]
HA=[[(-23.766,16.676),(-23.016,16.676),(-23.016,17.427),(-23.766,17.427)],
    [(-19.295,15.584),(-18.945,15.584),(-18.945,15.934),(-19.295,15.934)],
    [(-18.716,20.022),(-18.266,20.022),(-18.266,20.356),(-18.716,20.356)]]
HB=[[(-23.456,38.581),(-23.191,38.581),(-23.191,39.001),(-23.456,39.001)],
    [(-18.716,39.0),(-18.266,39.0),(-18.266,39.451),(-18.716,39.451)]]
def zone(outer,holes):
    h=msp.add_hatch(dxfattribs={'layer':'TILE','color':256})
    h.dxf.pattern_type=0; h.dxf.pattern_name='_USER'; h.dxf.solid_fill=0
    h.dxf.pattern_angle=0; h.dxf.pattern_scale=M; h.dxf.pattern_double=1; h.dxf.hatch_style=0
    h.set_pattern_definition([[0,(OX,OY),(0,M),[]],[90,(OX,OY),(-M,0),[]]])
    h.dxf.pattern_type=0; h.dxf.pattern_double=1
    h.dxf.associative=1
    for k,pts in enumerate([outer]+holes):
        pl=msp.add_lwpolyline(pts,close=True,dxfattribs={'layer':'TILE','color':256})
        p=h.paths.add_polyline_path(pts,is_closed=True,flags=(1 if k==0 else 0))
        h.associate(p,[pl])
    return h
hA=zone(ZA,HA); hB=zone(ZB,HB)
open(out+'.h','w').write(hA.dxf.handle+' '+hB.dxf.handle)
# ---- 3) interlock hatch -> associative boundary
ih=d.entitydb['93F0']
from ezdxf.entities.boundary_paths import LineEdge
for p in ih.paths:
    if all(isinstance(e,LineEdge) for e in p.edges):
        pts=[tuple(e.start) for e in p.edges]
        pl=msp.add_lwpolyline(pts,close=True,dxfattribs={'layer':ih.dxf.layer})
        ih.associate(p,[pl])
    else: print('interlock path not all lines', p)
ih.dxf.associative=1
d.saveas(out); print('saved')
# ================= part 2: dimensions =================
from shapely.geometry import Polygon as SP, box as sbox
from shapely.ops import unary_union
d=ezdxf.readfile(out); msp=d.modelspace()
if 'TILE-ARIAL' not in d.styles: d.styles.add('TILE-ARIAL',font='arial.ttf')
if 'A-DIMS-TILE' not in d.layers: d.layers.add('A-DIMS-TILE',color=7,lineweight=13)
H=0.1875
if 'TILE75' not in d.dimstyles:
    ds=d.dimstyles.new('TILE75')
    for k,v in dict(dimtxt=H,dimscale=1.0,dimasz=0.12,dimtsz=0.075,dimexo=0.04,dimexe=0.08,dimgap=0.05,dimtad=1,dimjust=0,
                    dimtih=0,dimtoh=0,dimdec=2,dimzin=0,dimlunit=2,dimdsep=46,dimclrd=256,dimclre=256,dimclrt=256,dimtxsty='TILE-ARIAL',
                    dimtix=0,dimtmove=2,dimlfac=1.0,dimdle=0.0).items():
        ds.dxf.set(k,v)
def tw(s): return 0.62*H*len(s)
DIMS=[]
def dim(p1,p2,base,vertical,text=None,shift=None):
    ang=90 if vertical else 0
    dm=msp.add_linear_dim(base=base,p1=p1,p2=p2,angle=ang,dimstyle='TILE75',text=text if text else '<>',dxfattribs={'layer':'A-DIMS-TILE'})
    L=abs((p2[1]-p1[1]) if vertical else (p2[0]-p1[0]))
    s=text if text else '%.2f'%L
    if shift is None and tw(s)+0.10>L: shift=0  # signal auto outside
    if shift is not None:
        g=tw(s)/2+0.12
        if vertical:
            yc=max(p1[1],p2[1])+g if shift>=0 else min(p1[1],p2[1])-g
            dm.set_location((base[0]-H*0.75,yc),leader=False)
        else:
            xc=max(p1[0],p2[0])+g if shift>=0 else min(p1[0],p2[0])-g
            dm.set_location((xc,base[1]+H*0.75),leader=False)
    dm.render(); DIMS.append(dm.dimension); return dm
def chain(nodes,fixed,base,vertical,texts=None,inside=False):
    # nodes along the measured axis; fixed = coordinate of ext origins on the other axis
    for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
        t=texts[i] if texts else None
        p1=(fixed,a) if vertical else (a,fixed); p2=(fixed,b) if vertical else (b,fixed)
        L=b-a; s=t if t else '%.2f'%L; sh=None
        if tw(s)+0.10>L and not inside: sh=-1 if i==0 else 1
        dm=dim(p1,p2,base,vertical,t,sh)
        if tw(s)+0.10>L and inside:
            c=(a+b)/2; w=tw(s)
            if i==0: c=a+0.02+w/2
            elif i==len(nodes)-2: c=b-0.02-w/2
            dm.set_location(((c, base[1]+H*0.75+H*1.25) if not vertical else (base[0]-H*0.75-H*1.25,c)),leader=False); dm.render()
def grid(a,b,o):
    # tile joints of global grid between a,b
    k=math.ceil((a-o)/M-1e-6); out=[]
    while o+k*M<b-1e-6: out.append(o+k*M); k+=1
    return out
def tchain(a,b,o):
    g=[x for x in grid(a,b,o) if x-a>0.01 and b-x>0.01]
    nodes=[a]; texts=[]
    if g[0]-a<M-1e-3: nodes.append(g[0]); texts.append('%.2f'%(g[0]-a))
    last=g[-1] if b-g[-1]<M-1e-3 else b
    n=round((last-nodes[-1])/M); nodes.append(last); tt='%d@0.45=%.2f'%(n,n*M)
    if tw(tt)+0.15>n*M: tt='%d@0.45'%n
    texts.append(tt)
    if last<b: nodes.append(b); texts.append('%.2f'%(b-last))
    return nodes,texts
# --- right side (outside): Y chains, ext origins beyond labels
XR=-15.55
for (a,b) in ((14.901,20.631),(20.696,39.451)):
    n,t=tchain(a,b,OY); chain(n,XR,(XR+0.45,0),True,t)
chain([20.696,36.626,38.051,39.451],XR+0.55,(XR+0.95,0),True)
dim((XR+0.55,14.901),(XR+0.55,20.631),(XR+0.95,0),True)
dim((XR+1.05,20.696),(XR+1.05,39.451),(XR+1.40,0),True)
# --- top (outside): X chains of back zone
YT=40.45
n,t=tchain(-25.136,-18.266,OX); chain(n,YT,(0,YT+0.30),False,t)
chain([-25.136,-23.441,-20.041,-18.266],YT+0.40,(0,YT+0.63),False)
dim((-25.136,YT+0.73),(-18.266,YT+0.73),(0,YT+0.96),False)
# --- front yard X (inside, clear row) : tiles + overall
n,t=tchain(-24.716,-18.266,OX); chain(n,18.70,(0,18.70),False,t,True)
dim((-24.716,18.25),(-18.266,18.25),(0,18.25),False)
# --- side passage X (inside, clear part) : tiles + overall
n,t=tchain(-20.041,-18.266,OX); chain(n,35.30,(0,35.30),False,t,True)
dim((-20.041,34.85),(-18.266,34.85),(0,34.85),False)
# --- stair treads (plan): horizontal text inside the clear tread band
def tread(y1,y2,x,tx,ty):
    dm=msp.add_linear_dim(base=(x,0),p1=(x,y1),p2=(x,y2),angle=90,dimstyle='TILE75',override={'dimtih':1,'dimtoh':1},dxfattribs={'layer':'A-DIMS-TILE'})
    dm.set_location((tx,ty),leader=False); dm.render(); DIMS.append(dm.dimension)
tread(20.616,20.911,-22.30,-21.95,20.70)     # front entry, 1st tread (2nd already 0.3)
tread(26.726,26.926,-22.60,-23.05,26.76)     # entry sec.6
tread(36.426,36.626,-25.00,-24.95,36.24)     # entry sec.7
# --- curb 0.10
dim((-24.816,19.30),(-24.716,19.30),(0,19.30),False,None,1)
# --- parking interlock overall
dim((-27.616,20.451),(-27.616,15.101),(-30.25,0),True)
dim((-27.616,20.451),(-25.016,20.451),(0,21.25),False)
# ---- text islands in tile hatches (no text over joints)
from ezdxf import bbox as BB
ha,hb=open(out+'.h').read().split()
boxes=[]
def addbox(e):
    try: b=BB.extents([e])
    except Exception: return
    if b.has_data: boxes.append(sbox(b.extmin.x-0.03,b.extmin.y-0.03,b.extmax.x+0.03,b.extmax.y+0.03))
for e in msp.query('TEXT MTEXT'):
    if e.dxf.layer in ('E-ELEC-REF','E-LTG','M-LEADER','E01-LOW CURRENT DEVICES'): continue
    addbox(e)
for e in msp.query('DIMENSION'):
    try: blk=d.blocks.get(e.dxf.geometry)
    except Exception: continue
    if blk is None: continue
    for t in blk.query('TEXT MTEXT'): addbox(t)
U=unary_union(boxes)
for hh,outer,holes in ((ha,ZA,HA),(hb,ZB,HB)):
    h=d.entitydb[hh]; Z=SP(outer).buffer(-0.01,join_style=2)
    for q in holes: Z=Z.difference(SP(q).buffer(0.005,join_style=2))
    I=U.intersection(Z); n=0
    for g in getattr(I,'geoms',[I]):
        if g.geom_type!='Polygon' or g.area<1e-4: continue
        h.paths.add_polyline_path([(x,y) for x,y in list(g.exterior.coords)[:-1]],is_closed=True,flags=0); n+=1
    print('text islands',hh,n)
# ---- draw order: tiles & interlock hatch at the very back, dims/text on top
back=[ha,hb,'93F0']
ro=dict(zip(back,['1B','1C','1D']))
msp.set_redraw_order(ro)
d.saveas(out); print('dims',len(DIMS),'draw order',ro)
