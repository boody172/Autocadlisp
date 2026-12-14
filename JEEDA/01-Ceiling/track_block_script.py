import ezdxf, math
from ezdxf.enums import TextEntityAlignment
d=ezdxf.new('R2010', setup=True); d.units=6; d.header['$INSUNITS']=6; d.header['$MEASUREMENT']=1
for n,c,lw in [('L-PROFILE',4,35),('L-SPOT',1,35),('L-ADAPTER',6,25),('L-LIGHT',2,13),('A-CLNG-BOARD',8,35),
               ('A-CLNG-FRAME',3,25),('A-CLNG-PLASTER',9,13),('A-ANNO',7,18),('A-DIMS',7,13),('A-HATCH',8,9)]:
    d.layers.add(n,color=c,lineweight=lw)
d.styles.add('ARIALN',font='arial.ttf')
def pl(b,pts,layer,close=True): return b.add_lwpolyline(pts,close=close,dxfattribs={'layer':layer})
# ---------- BLOCK 1: cross section of trimless profile + adapter + track spot (insert point = ceiling face, centre of slot)
B=d.blocks.new('TRACK_TRIMLESS_SPOT_SECTION')
W=0.086; S=0.050; H=0.060; t=0.002   # wing width overall, slot, profile depth, wall
# U body (outer)
o=S/2+t
pl(B,[(-o,0),(-o,H),(o,H),(o,0),(S/2,0),(S/2,H-t),(-S/2,H-t),(-S/2,0)],'L-PROFILE')
# plaster wings flush with ceiling face
for s in (-1,1):
    pl(B,[(s*o,0),(s*W/2,0),(s*W/2,0.0015),(s*o,0.0015)],'L-PROFILE')
    # perforations on wings
    for k in range(3):
        x=s*(o+0.003+k*0.0055); B.add_circle((x,0.00075),0.0006,dxfattribs={'layer':'L-PROFILE'})
# inner conductor rails (2) on side walls
for s in (-1,1):
    pl(B,[(s*S/2,H-0.030),(s*(S/2-0.004),H-0.030),(s*(S/2-0.004),H-0.012),(s*S/2,H-0.012)],'L-ADAPTER')
# adapter in slot
aw=0.040; ah=0.026
pl(B,[(-aw/2,H-t-0.004-ah),(aw/2,H-t-0.004-ah),(aw/2,H-t-0.004),(-aw/2,H-t-0.004)],'L-ADAPTER')
for s in (-1,1):  # contacts
    pl(B,[(s*aw/2,H-0.026),(s*(S/2-0.004),H-0.026),(s*(S/2-0.004),H-0.018),(s*aw/2,H-0.018)],'L-ADAPTER')
yb=H-t-0.004-ah
# stem from adapter down through slot to below ceiling
pl(B,[(-0.006,yb),(0.006,yb),(0.006,-0.018),(-0.006,-0.018)],'L-ADAPTER')
# pivot/yoke
B.add_circle((0,-0.024),0.006,dxfattribs={'layer':'L-SPOT'})
pl(B,[(-0.038,-0.024),(-0.038,-0.032),(0.038,-0.032),(0.038,-0.024)],'L-SPOT',close=False)
# spot head: cylinder dia 0.07 x 0.13 (as ELE block), hanging vertical
R=0.035; top=-0.032; L=0.130
pl(B,[(-R,top),(R,top),(R,top-L),(-R,top-L)],'L-SPOT')
for k in range(1,7):   # cooling fins
    y=top-0.008*k; B.add_line((-R,y),(R,y),dxfattribs={'layer':'L-SPOT'})
# front glass / reflector
pl(B,[(-R+0.004,top-L),(R-0.004,top-L),(R-0.004,top-L+0.006),(-R+0.004,top-L+0.006)],'L-SPOT')
P=d.blocks.new('TRACK_SPOT_PLAN')
pl(P,[(-0.035,0),(0.035,0),(0.035,0.13),(-0.035,0.13)],'L-SPOT')
P.add_arc((0,0.13),0.035,0,180,dxfattribs={'layer':'L-SPOT'})
P.add_circle((0,0.03),0.012,dxfattribs={'layer':'L-ADAPTER'})
# ---------- BLOCK 3: plan of trimless profile 1.00 long (stretch / array as needed)
Q=d.blocks.new('TRIMLESS_PROFILE_PLAN_1M')
pl(Q,[(-W/2,0),(W/2,0),(W/2,1.0),(-W/2,1.0)],'L-PROFILE')
pl(Q,[(-S/2,0),(S/2,0),(S/2,1.0),(-S/2,1.0)],'L-PROFILE')
# ---------- sample assembled section in model space (1:1, meters)
m=d.modelspace()
X0,Y0=0,0
m.add_blockref('TRACK_TRIMLESS_SPOT_SECTION',(X0,Y0),dxfattribs={'layer':'0'})
# gypsum board 0.0125 each side, cut to wing width (opening 0.086)
for s in (-1,1):
    x1=s*W/2; x2=s*0.40
    pl(m,[(x1,0),(x2,0),(x2,0.0125),(x1,0.0125)],'A-CLNG-BOARD')
    h=m.add_hatch(dxfattribs={'layer':'A-HATCH'}); h.set_pattern_fill('ANSI31',scale=0.004)
    h.paths.add_polyline_path([(x1,0),(x2,0),(x2,0.0125),(x1,0.0125)],is_closed=True)
    # furring channel each side (0.027 x 0.050 indicative) above board, close to opening
    fx=s*(o+0.035)
    pl(m,[(fx-0.025,0.0125),(fx+0.025,0.0125),(fx+0.025,0.0395),(fx-0.025,0.0395)],'A-CLNG-FRAME')
    # profile screwed to channel via bracket
    pl(m,[(s*o,H-0.01),(fx,H-0.01),(fx,0.0395)],'L-ADAPTER',close=False)
    # cross furring channels (run across the track, cut at opening) - seen in elevation
    pl(m,[(s*(o+0.062),0.0125),(s*0.40,0.0125),(s*0.40,0.0395),(s*(o+0.062),0.0395)],'A-CLNG-FRAME')
    m.add_line((s*(o+0.062),0.0255),(s*0.40,0.0255),dxfattribs={'layer':'A-CLNG-FRAME','linetype':'HIDDEN'})
    # main channel (runs parallel to track) + hanger (max 0.30 from opening)
    hx=s*0.25
    pl(m,[(hx-0.019,0.0395),(hx+0.019,0.0395),(hx+0.019,0.0775),(hx-0.019,0.0775)],'A-CLNG-FRAME')
    m.add_line((hx,0.0775),(hx,0.30),dxfattribs={'layer':'A-CLNG-FRAME'})
    # plaster skim over wing joint
    pl(m,[(s*(o+0.001),-0.0012),(s*(W/2+0.03),-0.0012)],'A-CLNG-PLASTER',close=False)
# slab
pl(m,[(-0.45,0.30),(0.45,0.30),(0.45,0.36),(-0.45,0.36)],'A-CLNG-BOARD')
hs=m.add_hatch(dxfattribs={'layer':'A-HATCH'}); hs.set_pattern_fill('AR-CONC',scale=0.002)
hs.paths.add_polyline_path([(-0.45,0.30),(0.45,0.30),(0.45,0.36),(-0.45,0.36)],is_closed=True)
# dims
ds='EZDXF'
def dim(p1,p2,base,angle=0,fx=False):
    dd=m.add_linear_dim(base=base,p1=p1,p2=p2,angle=angle,dimstyle=ds,dxfattribs={'layer':'A-DIMS'},
        override={'dimtxt':0.010,'dimasz':0.008,'dimexe':0.004,'dimexo':0.003,'dimdec':4,'dimzin':8,'dimtad':1,'dimgap':0.002,'dimlfac':1.0,'dimpost':'<>','dimdsep':46,**({'dimfxlon':1,'dimfxl':0.010} if fx else {})})
    dd.render()
dim((-W/2,0),(W/2,0),(0,-0.22),fx=True)
dim((-S/2,0),(S/2,0),(0,-0.20),fx=True)
dim((-W/2,0),(-0.25,0),(0,-0.045),fx=True)
dim((0.43,0),(0.43,0.0125),(0.43,0),90)
dim((R,-0.032),(R,-0.162),(0.075,0),90)
# labels with leaders
def lab(txt,pt,tx,ty):
    m.add_line(pt,(tx,ty),dxfattribs={'layer':'A-ANNO'})
    m.add_line((tx,ty),(tx+(0.02 if tx>0 else -0.02),ty),dxfattribs={'layer':'A-ANNO'})
    t=m.add_text(txt,height=0.010,dxfattribs={'layer':'A-ANNO','style':'ARIALN'})
    t.set_placement((tx+(0.025 if tx>0 else -0.025),ty),align=TextEntityAlignment.MIDDLE_LEFT if tx>0 else TextEntityAlignment.MIDDLE_RIGHT)
lab('TRIMLESS ALU PROFILE (LENO) - AS MANUFACTURER',(o,0.045),0.29,0.13)
lab('TRACK ADAPTER CLICKED IN PROFILE',(0.02,0.03),0.29,0.105)
lab('TRACK SPOT SPOT97 - 42W COB 15 DEG - AS ELE',(0.02,-0.165),0.29,-0.185)
lab('PROFILE WING FLUSH - TAPE + PLASTER SKIM',(W/2+0.01,-0.001),0.29,-0.03)
lab('FIX PROFILE TO CHANNEL - NOT TO GYPSUM ONLY',(o+0.02,H-0.01),0.29,0.08)
lab('GYPSUM BOARD 0.0125',(-0.33,0.006),-0.36,-0.08)
lab('TRIMMER FURRING CHANNEL EACH SIDE OF OPENING',(-(o+0.035),0.03),-0.32,0.12)
lab('FURRING CHANNEL (CUT AT OPENING)',(-0.15,0.026),-0.32,0.09)
lab('MAIN CHANNEL',(-0.25,0.06),-0.32,0.18)
lab('M6 ROD @ 0.60 c/c MAX - MAX 0.30 FROM OPENING',(-0.25,0.2),-0.30,0.24)
for txt,y,h in [('TRIMLESS TRACK PROFILE + TRACK SPOT - LOBBY - SECTION',-0.27,0.016),
                ('SCALE 1:5 - DIMENSIONS IN METERS - C-02 / R.C.L. +2.90',-0.295,0.011),
                ('PROFILE SIZES INDICATIVE - FINAL AS LENO DATASHEET - LENGTH & POSITION AS ELE (TBC)',-0.315,0.011)]:
    t=m.add_text(txt,height=h,dxfattribs={'layer':'A-ANNO','style':'ARIALN'}); t.set_placement((0,y),align=TextEntityAlignment.MIDDLE_CENTER)
# plan view sample
m.add_blockref('TRIMLESS_PROFILE_PLAN_1M',(0.75,-0.30),dxfattribs={'layer':'0'})
m.add_blockref('TRACK_SPOT_PLAN',(0.75,0.20),dxfattribs={'layer':'0'})
t=m.add_text('PLAN - PROFILE 0.086 + SPOT 0.07x0.13',height=0.012,dxfattribs={'layer':'A-ANNO','style':'ARIALN'}); t.set_placement((0.75,-0.34),align=TextEntityAlignment.TOP_CENTER)
d.audit(); d.saveas('TRACK_TRIMLESS_SPOT_BLOCK.dxf'); print('ok')
