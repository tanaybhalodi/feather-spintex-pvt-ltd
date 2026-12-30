"""SPIN: a ring spinning frame. Roving hangs in the creel, three pairs of rollers draw it out,
each yarn runs through a wire eye, swings round its spindle as a balloon and is wound on the cop."""
from kit import *
reset(5)
# light bouncing between terracotta walls deepens the colour, so the paint itself is paler than the result
room('#c96046','SPIN',notch_top=0,notch_bottom=0)
lights(key=1.0,fill=1.2,world=.42,sun=5.0)
paint=mat('paint','#f0ede5',.45); navy=mat('navy','#1b365d',.42); char=mat('char','#1e2229',.5)
P=.285; K=range(-8,9); xs=[k*P for k in K]; gaps=[(k+.5)*P for k in range(-8,8)]
L=4.92; Y=-1.8                                     # clear length between the end plates; spindle line
# drafting plane: F = front nip, thread climbs up and back along d, n points to the visitor
F=np.array([-1.57,1.93]); d=np.array([math.cos(math.radians(50)),math.sin(math.radians(50))]); n=np.array([-d[1],d[0]])
S=(0,.16,.31)                                      # front, middle, back roller pair along d
yz=lambda s,h: tuple(F+d*s+n*h)
RAIL,EYE,SP=.97,1.56,.51                           # height of ring rail, wire eyes, spindle rail

def rounded(poly,r,k=6):
    """round the corners of a polygon; r is one radius or one per corner"""
    out=[]; m=len(poly); R=r if hasattr(r,'__len__') else [r]*m
    for i in range(m):
        a,b,c=[np.array(poly[j%m],float) for j in (i-1,i,i+1)]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b)
        if R[i]<=0: out.append(tuple(b)); continue
        ang=math.acos(np.clip(u@v,-1,1)); t=R[i]/math.tan(ang/2); q=b+(u+v)/np.linalg.norm(u+v)*R[i]/math.sin(ang/2); p0,p1=b+u*t,b+v*t
        a0=math.atan2(*(p0-q)[::-1]); a1=math.atan2(*(p1-q)[::-1]); da=(a1-a0+math.pi)%(2*math.pi)-math.pi
        out+=[tuple(q+R[i]*np.array([math.cos(a0+da*j/k),math.sin(a0+da*j/k)])) for j in range(k+1)]
    return out
def weld(o):
    """the caps and edges of an extruded plate come as separate shells; join them so no light shines through the seams"""
    import bmesh
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-4); b.to_mesh(o.data); b.free(); return o
def flat(o,y=0,z=0):
    """turn an 'xz' plate so that it lies level"""
    o.rotation_euler=(0,0,0); o.location=(0,y,z); return o
def row(o,at,**k):
    """o already stands at the first place; add linked copies at the others"""
    return instance(o,[l for l in at if (Vector(l)-o.location).length>1e-5],**k)

# ---------- end plates ----------
prof=rounded([(-2.12,0),(-2.12,.62),(-1.66,2.35),(-1.52,3.2),(-1.0,3.2),(-.74,1.9),(-.62,0),(-.98,0),(-1.06,.17),(-1.68,.17),(-1.76,0)],[.02,.3,.5,.16,.16,.6,.02,.02,.08,.08,.02])
holes=[ring((-1.36,1.02),.33,40),ring((-1.29,1.86),.23,34),ring((-1.26,2.46),.155,28),ring((-1.255,2.9),.095,22)]
for sx in (-1,1):
    a,b=sorted((sx*L/2,sx*(L/2+.15))); weld(extrude('plate',prof,a,b,paint,'body',.028,holes=holes,plane='yz'))
    cyl('shaft',(sx*(L/2+.2),-1.2,.4),.045,.16,dark(),'steel','x',32); cyl('sheave',(sx*(L/2+.21),-1.2,.4),.2,.07,navy,'move','x',56,.012,spin=3*sx)
# ---------- long members ----------
box('base',(0,-1.36,.09),(L,.34,.13),char,'body',.02)
box('spindle_rail',(0,Y,SP),(L,.24,.085),paint,'body',.022)
box('roller_beam',(0,-1.27,1.83),(L,.13,.2),paint,'body',.025)
box('creel_beam',(0,-1.255,3.13),(L,.15,.075),paint,'body',.022)
box('eye_rail',(0,-1.53,EYE+.005),(L,.05,.045),char,'body',.012)
for x in (gaps[0],gaps[5],gaps[10],gaps[15]): box('eye_arm',(x,-1.405,1.668),(.03,.045,.36),char,'body',.01,rot=(math.radians(-53),0,0))
cyl('drum',(0,-1.2,.4),.12,L,steel(),'move','x',56,.008,spin=3)
# ---------- creel: hanging roving bobbins, the centre place is fed from the floor above ----------
cb=[(x,-1.255,2.74) for x in xs if abs(x)>.01]
rb=lathe('rovingbobbin',[(.034,-.235),(.05,-.225),(.082,-.175),(.1,-.14),(.104,-.12),(.104,.12),(.1,.14),(.082,.175),(.05,.225),(.034,.235)],roving(),'move',cb[8],'z',40,60,spin=-1.5); row(rb,cb)
tb=lathe('rovingtube',[(0,-.29),(.028,-.29),(.034,-.284),(.034,-.262),(.028,-.255),(.028,.255),(.036,.262),(.036,.284),(.03,.29),(0,.29)],char,'move',cb[8],'z',22,30,spin=-1.5); row(tb,cb)
hk=lathe('hanger',[(0,.28),(.017,.28),(.017,.315),(.009,.32),(.009,.36)],steel(),'move',cb[8],'z',20,30); row(hk,cb)
cyl('guide_rod',(0,-1.424,2.37),.013,L,steel(),'steel','x',20,.002)
# ---------- drafting: steel below, soft charcoal rollers above, one slim arm in every gap ----------
for s,sp in zip(S,(8,5,4)):
    y,z=yz(s,-.040); cyl('bottom',(0,y,z),.038,L,steel(),'move','x',40,.004,spin=sp)
    y,z=yz(s,.046); cyl('axle',(0,y,z),.013,L-.1,steel(),'steel','x',16,.002)
first=None; spots=[(x,*yz(s,.046)) for s in S for x in xs]
c=lathe('cot',[(0,-.068),(.016,-.068),(.018,-.062),(.034,-.062),(.042,-.054),(.042,.054),(.034,.062),(.018,.062),(.016,.068),(0,.068)],char,'move',spots[8],'x',26,35,spin=-4); row(c,spots)
arm=rounded([yz(-.075,.03),yz(-.075,.098),yz(.34,.118),yz(.47,.075),yz(.47,.02)],[.03,.03,.12,.028,.026])
a=weld(extrude('arm',arm,-.018,.018,paint,'move',.007,plane='yz')); a.location=(gaps[8],0,0); row(a,[(x,0,0) for x in gaps])
y,z=yz(.43,.048); cyl('arm_bar',(0,y,z),.022,L,dark(),'steel','x',24,.003)
kn=cyl('knob',(gaps[8],*yz(.2,.118)),.013,.014,navy,'move','z',12,.003); kn.rotation_euler=(math.radians(50),0,0); row(kn,[(x,*yz(.2,.118)) for x in gaps])
# ---------- wire eyes ----------
t=np.linspace(0,1,26); ey=[(0,-1.54,EYE+.02),(0,-1.6,EYE+.02),(0,-1.68,EYE+.014)]+[(.021*math.sin(a_),Y+.021*math.cos(a_)+.0,EYE+.010-.02*u) for u,a_ in zip(t,np.linspace(-.5,2*math.pi*1.18,26))]
e=tube('eye',[(p[0],p[1]-Y,p[2]) for p in ey],.0048,steel(),'move',8); e.location=(xs[8],Y,0); row(e,[(x,Y,0) for x in xs])
# ---------- spindles ----------
at=[(x,Y,0) for x in xs]; c0=at[8]; spin=-7
cop=[(.031,.60),(.05,.605),(.064,.625),(.073,.665),(.0755,.70),(.0755,.92),(.073,.945),(.064,.99),(.052,1.06),(.041,1.135),(.034,1.18),(.0315,1.185)]
row(lathe('cop',cop,yarn(),'move',c0,'z',48,50,spin=spin),at)
row(lathe('tube',[(.012,.565),(.034,.565),(.037,.57),(.037,.592),(.032,.60),(.032,.612),(.0005,.614),(.0005,1.155),(.031,1.158),(.0265,1.31),(.0285,1.315),(.0285,1.352),(.025,1.36),(.013,1.36)],navy,'move',c0,'z',26,30,spin=spin),at)
row(lathe('spindle',[(0,.30),(.012,.302),(.016,.31),(.016,.345),(.032,.35),(.032,.358),(.026,.363),(.026,.402),(.032,.407),(.032,.415),(.016,.42),(.016,.46)],dark(),'move',c0,'z',20,30,spin=spin),at)
row(lathe('collar',[(.046,.552),(.046,.563),(.042,.568),(.014,.568),(.0005,.57),(.0005,1.345),(.0125,1.348),(.0125,1.372),(.009,1.38),(0,1.381)],steel(),'move',c0,'z',20,30),at)
row(box('tape',(xs[8],-1.5,.453),(.026,.616,.005),paint,'move',.0015,1,rot=(.2275,0,0)),[(x,-1.5,.453) for x in xs])   # driving belts over the drum
# ---------- ring rail: rides slowly up and down on the page ----------
w=.155; rail=rounded([(-L/2+.02,-w),(L/2-.02,-w),(L/2-.02,w),(-L/2+.02,w)],.03)
rr=flat(weld(extrude('ringrail',rail,-.017,.017,char,'move',.006,holes=[ring((x,0),.112,26) for x in xs])),Y,RAIL)
row(lathe('ring',[(.1175,-.01),(.1175,.0175),(.123,.018),(.123,.022),(.1165,.0225),(.1165,.034),(.1185,.036),(.1185,.041),(.1165,.043),(.0985,.043),(.0965,.041),(.0965,.036),(.1005,.033),(.1005,-.018)],steel(),'move',(xs[8],Y,RAIL),'z',52,30),[(x,Y,RAIL) for x in xs])
for sx in (-1,1): cyl('lifter',(sx*(L/2-.07),Y+.1,1.05),.014,1.0,steel(),'steel','z',20)
# ---------- guide wheels: roving in at the top, yarn out at the bottom ----------
R=.085
def wheel(name,y,z,spin):
    disc=flat(weld(extrude('disc',ring((0,0),R-.006,40),-.007,.007,navy,'move',.002,holes=[ring((.046*math.cos(a_),.046*math.sin(a_)),.015,12) for a_ in np.linspace(0,2*np.pi,6)[:-1]])))
    rim=lathe('rim',[(R-.012,-.02),(R+.008,-.022),(R+.009,-.019),(R-.001,-.007),(R-.001,.007),(R+.009,.019),(R+.008,.022),(R-.012,.02),(R-.012,-.02)],navy,'move',(0,0,0),'z',44,30)
    return fuse(name,[disc,rim],(0,y,z),'x',spin=spin)
WT=(-2.4+.014+R,2.98); WB=(-2.4+.007+R,.80-R-.007)
instance(wheel('wheel',*WT,1.6),[(0,*WB)],spin=3.2)
def fork(y0,z0,y1,z1,h0,h1,mt):
    """two thin plates that carry a wheel"""
    v=np.array([y1-y0,z1-z0]); l=np.linalg.norm(v); v/=l; q=np.array([-v[1],v[0]]); A,B=np.array([y0,z0]),np.array([y1,z1])
    poly=[tuple(A+q*h0),tuple(A-q*h0)]+[tuple(B+h1*(math.cos(t_)*-q+math.sin(t_)*v)) for t_ in np.linspace(0,math.pi,14)]
    for sx in(-1,1):
        a_,b_=sorted((sx*.034,sx*.050)); weld(extrude('fork',poly,a_,b_,mt,'body',.004,plane='yz'))
    cyl('pin',(0,y1,z1),.012,.125,steel(),'steel','x',20)
fork(-1.323,3.125,*WT,.026,.026,paint); fork(-1.912,SP+.004,*WB,.028,.026,paint)
# ---------- anchors ----------
for nm,p in dict(In=(0,-2.4,7.2),wheelIn=(0,*WT),wheelOut=(0,*WB),rod=(0,-1.424,2.37),front=(0,*yz(S[0],0)),mid=(0,*yz(S[1],0)),back=(0,*yz(S[2],0)),eye=(0,Y,EYE),rail=(0,Y,RAIL),bobbin=(0,-1.255,2.74),out=(0,-2.4,-.8)).items(): anchor(nm,p)
# only wound yarn needs texture coordinates; dropping the rest keeps the file small
for o in bpy.context.scene.objects:
    if o.get('role')=='move' and not o.name.startswith(('cop','rovingbobbin')):
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
if __name__=='__main__':
    if 'shot' in sys.argv:
        shot('spin_wide',(0,-15,3.9),(0,0,3.1)); shot('spin_near',(-2.4,-6.4,2.9),(-.6,-1.6,1.75),30); shot('spin_macro',(-.6,-3.5,1.55),(-.2,-1.8,1.08),28)
    if 'bake' in sys.argv: finish('spin',expose=.76)
