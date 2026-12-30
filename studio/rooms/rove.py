"""ROVE: a speed frame. Rollers draw the slivers thin, seventeen flyers twist them and lay them on soft roving bobbins."""
from kit import *
from kit import _select
import kit
def _true_denoise(img,raw=kit._denoise,state={}):
    """the kit's denoiser hands back sRGB-coded values, which would be coded twice (pale, greenish walls). Measure it once on a grey card and undo it if needed."""
    if 'coded' not in state:
        t=bpy.data.images.new('card',64,64,float_buffer=True); t.colorspace_settings.name='Linear Rec.709'; t.pixels.foreach_set(np.tile(np.array([.2,.2,.2,1],np.float32),64*64)); t.update(); state['coded']=float(raw(t)[32,32,1])>.3; print('denoiser coded twice:',state['coded'],flush=True)
    a=raw(img)
    if state['coded']: c=a[:,:,:3]; a[:,:,:3]=np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
    return a
kit._denoise=_true_denoise
reset(11)
room('#324562','ROVE',notch_top=0,notch_bottom=0,letter_colour='#3d5479',floor='#324561')      # a little greyer than the page's #1b365d, because toning deepens it
lights(key=1.45,sun=7.5,fill=1.6,world=.8,sun_at=(.8,4,3.7),world_col='#fff7ec')
paint=mat('paint','#c2c0bc',.45); slate=mat('slate','#39424f',.45); accent=mat('accent','#c86d51',.5); char=mat('char','#1e2229',.5); canp=mat('canp','#2a4266',.5); alu=mat('alu','#dfe2e6',.2,1.)
P=.47; YF,YB=-1.25,-.85; ZC=1.05; XE=2.18                   # flyer pitch, front/back row, bobbin centre height, inside of the end frames
FRONT=[(i*P,YF,ZC) for i in range(-4,5)]; BACK=[((i+.5)*P,YB,ZC) for i in range(-4,4)]; LANES=[i*P/2 for i in range(-8,9)]
rad=math.radians

def fillet(poly,r,n=7):
    """round the corners of a polygon; r is one radius or one per corner"""
    out=[]; m=len(poly); rr=r if hasattr(r,'__len__') else [r]*m
    for i in range(m):
        a,b,c=[np.array(poly[(i+k)%m],float) for k in(-1,0,1)]; u=(a-b); v=(c-b); lu,lv=np.linalg.norm(u),np.linalg.norm(v); u/=lu; v/=lv
        ang=math.acos(max(-1,min(1,float(u@v)))); 
        if ang>3.1 or rr[i]<=0: out.append(tuple(b)); continue
        t=min(rr[i]/math.tan(ang/2),lu*.48,lv*.48); p,q=b+u*t,b+v*t
        for k in range(n): s=k/(n-1); out.append(tuple((1-s)**2*p+2*s*(1-s)*b+s*s*q))
    return out
def sweep(name,Q,U,V,a,b,material,role='move',seg=16,power=2.4,**props):
    """bar with a soft oval section: centre Q[i], half sizes a[i] along U[i] and b[i] along V[i]"""
    n=len(Q); Q,U,V=[np.asarray(x,float) for x in (Q,U,V)]; a=np.broadcast_to(a,(n,)); b=np.broadcast_to(b,(n,)); t=np.linspace(0,2*np.pi,seg,endpoint=False); e=2/power
    c,s=np.sign(np.cos(t))*np.abs(np.cos(t))**e,np.sign(np.sin(t))*np.abs(np.sin(t))**e
    W=[Q[i]+U[i]*a[i]*c[j]+V[i]*b[i]*s[j] for i in range(n) for j in range(seg)]
    F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]+[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))]
    o=mesh(name,W,F,material,role,**props); _select([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    return smooth_by_angle(o,50)
pol=lambda r,th,h:(r*math.cos(rad(th)),r*math.sin(rad(th)),h)

# ---------- flyer: aluminium inverted U, hollow spindle, presser finger with paddle and eye ----------
def centred(r=.25):
    """four specks that make the bounding box symmetric: packing moves a part's origin to the middle of its box, and it must stay on the axis"""
    e=1e-5; return mesh('specks',[(x*r+a,y*r+b_,0) for x in(-1,1) for y in(-1,1) for a,b_ in((0,0),(e,0),(0,e))],[(i*3,i*3+1,i*3+2) for i in range(4)],alu,'move',False)
def flyer():
    A=[]; t=np.linspace(0,1,12); sh=[(.195*math.sin(k*math.pi/2)**.85,.30+.245*max(0,math.cos(k*math.pi/2))**.85) for k in t]
    leg=sh+[(.195,z) for z in np.linspace(.30,-.055,5)[1:]]; Q=np.array([(x,0,z) for x,z in leg]); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); U=np.stack([-T[:,2],T[:,1]*0,T[:,0]],1); n=len(Q); s=np.linspace(0,1,n)
    a=.0170-.0035*s; b=.036*(1-s)**1.3+.0225
    for m in(1,-1): A.append(sweep('leg',Q*[m,1,1],U*[m,1,1],np.tile([0,1,0],(n,1)),a,b,alu,seg=12))
    A.append(lathe('boss',[(0,.500),(.040,.503),(.054,.515),(.058,.535),(.054,.556),(.040,.568),(.033,.580),(.033,.70)],alu,seg=24,split=60))
    A.append(lathe('legring',[(.0,-.064),(.023,-.064),(.0265,-.060),(.0265,-.030),(.023,-.026),(.0,-.026)],dark(),loc=(.195,0,0),seg=20)); A.append(lathe('legtip',[(.0,-.068),(.011,-.066),(.017,-.060),(.0195,-.045),(.0195,-.03)],alu,loc=(-.195,0,0),seg=16,split=60))
    # presser: rod from the leg, a finger round the bobbin, a paddle that touches it, and a wire eye for the roving
    rod=[pol(.200,-3,-.05),pol(.200,-3,-.075)]+[pol(.200-.002*k,-3+9*(1-math.cos(k*math.pi/2)),-.075-.027*math.sin(k*math.pi/2)) for k in np.linspace(0,1,6)[1:]]+[pol(.198-.0135*k**2,6+56*k,-.102+.006*k) for k in np.linspace(0,1,16)[1:]]
    A.append(tube('finger',rod,.0082,dark(),'move',10))
    k=-np.cos(np.linspace(0,math.pi,13)); th=73+17*k; hh=.0265*np.sqrt(np.maximum(0,1-np.abs(k)**2.5))+.0006
    A.append(sweep('paddle',[pol(.1865,x,-.092) for x in th],[pol(1,x,0) for x in th],[(0,0,1)]*13,.0042*np.sqrt(np.maximum(.02,1-np.abs(k)**6)),hh,dark(),seg=12,power=4))
    e=[pol(.194+.0165*math.cos(q),52,-.077+.0165*math.sin(q)) for q in np.linspace(0,2*math.pi,17)]; A.append(tube('eye',e,.0040,dark(),'move',6))
    A.append(lathe('cap',[(.037,.695),(.038,.712),(.043,.728),(.046,.748),(.041,.762),(.031,.769),(.022,.766),(.0185,.756),(.0185,.700)],accent,seg=24,split=60))
    A.append(centred()); return fuse('flyer',A,FRONT[4],spin=3.)
f=flyer(); FL=[f]+instance(f,[p for p in FRONT if p[0]!=0]+BACK,'flyer')
# the roving on the finger: leaves the hollow leg, goes twice round the finger, through the eye and under the paddle (the page draws the centre one in fibres)
def cord(name,path,r,material,seg=8,**props):
    """tube with a uv: metres along, turns round"""
    Q=np.asarray(path,float); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); N=np.array([.3,.2,1.]); W=[]; U=[]; k=seg+1
    for i in range(len(Q)):
        N=N-T[i]*(N@T[i]); N/=np.linalg.norm(N); B=np.cross(T[i],N)
        for j in range(k): a=2*math.pi*j/seg; W.append(Q[i]+r*(N*math.cos(a)+B*math.sin(a))); U.append((L[i],j/seg))
    return mesh(name,W,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(Q)-1) for j in range(seg)],material,'move',True,U,**props)
def laypath():
    q=[pol(.195,2,-.045),pol(.196,3,-.072)]
    for k in np.linspace(0,1,34): th=10+30*k; b=math.pi*.55-4*math.pi*k; r=.198-.0135*((th-6)/56)**2; q.append(pol(r+.0205*math.cos(b),th,-.102+.0205*math.sin(b)))
    return q+[pol(.194,52,-.077),pol(.184,60,-.076),pol(.174,70,-.075),pol(.1655,84,-.074),pol(.162,100,-.073),pol(.160,118,-.071)]
l=fuse('lay',[cord('lay',laypath(),.0112,yarn()),centred()],BACK[0],spin=3.); instance(l,[p for p in FRONT if p[0]!=0]+BACK[1:],'lay')

# ---------- bobbins: parallel wraps with conical ends on a terracotta tube. The upper part already has its new layer ----------
prof=[(.050,-.375),(.098,-.329),(.140,-.286),(.149,-.270),(.151,-.250),(.151,-.100),(.156,-.088),(.166,-.080),(.168,-.070),(.168,.240),(.166,.256),(.158,.272),(.104,.322),(.050,.372)]
b=lathe('bobbin',prof,roving(),'move',BACK[4],seg=48,split=0,spin=3.6); instance(b,BACK[:4]+BACK[5:],'bobbin')
b2=lathe('bobbinfront',prof,roving(),'move',FRONT[3],seg=48,split=0,spin=3.6); instance(b2,FRONT[:3]+FRONT[5:],'bobbinfront')     # own mesh, so the front row gets its own shade
g=lathe('hero',prof,roving(),'ghost',FRONT[4],seg=48,split=0)         # only throws a shadow; the page draws the centre bobbin itself
tb=lathe('tubes',[(.030,-.470),(.050,-.470),(.053,-.466),(.053,-.36),(.0525,.36),(.053,.440),(.050,.446),(.030,.446),(.030,.40)],accent,'move',FRONT[4],seg=32,spin=3.6); instance(tb,[p for p in FRONT if p[0]!=0]+BACK,'tubes')

# ---------- rails ----------
box('bobbinrail',(0,-1.05,.475),(2*XE+.04,.90,.17),paint,'body',.035)
box('flyerrail',(0,-1.05,1.668),(2*XE+.04,.66,.088),paint,'body',.030)
SPOTS=[(0,YF,0)]+[(x,y,0) for x,y,_ in FRONT+BACK if (x,y)!=(0,YF)]
o=lathe('seat',[(.096,.556),(.100,.561),(.100,.572),(.094,.578),(.050,.578)],dark(),'move',SPOTS[0],seg=26,split=50); instance(o,SPOTS[1:],'seat')
o=lathe('collar',[(.059,1.71),(.061,1.714),(.061,1.727),(.055,1.733),(.033,1.733)],steel(),'move',SPOTS[0],seg=26,split=50); instance(o,SPOTS[1:],'collar')
for sx in(-1,1):
    cyl('lift',(sx*1.41,-1.05,.2),.032,.40,steel(),'steel','z',24); lathe('liftfoot',[(.105,0),(.105,.016),(.10,.022),(.058,.03),(.058,.154),(.052,.16),(0,.16)],char,'steel',(sx*1.41,-1.05,0),seg=28)
box('base',(0,.12,.20),(2*XE+.04,.36,.22),paint,'body',.03)

# ---------- drafting: three lines of steel rollers on a sloping beam, soft black top rollers, pressure arms ----------
d=np.array((-.8,-.6)); n_=np.array((-.6,.8)); F0=np.array((-.34,2.44)); S=(0,.275,.575); RB,RT=.048,.053
box_=[(-.335,2.35),(.275,2.808),(.345,2.79),(.345,2.16),(-.24,2.16),(-.335,2.215)]
extrude('beam',fillet(box_,[.012,.03,.03,.03,.05,.05]),-XE-.02,XE+.02,paint,'body',.008,plane='yz')
def rod(name,y,z,r,material,seg,role='move',**props):
    X=XE+.01; xs=[-X]+[i*P/4 for i in range(-18,19)]+[X]; return lathe(name,[(r,x) for x in xs],material,role,(0,y,z),'x',seg,split=0,**props)
for s,w in zip(S,(3.4,1.6,.9)):
    c=F0-d*s-n_*RB; rod('fluted',c[0],c[1],RB,steel(),32,spin=w)
    c=F0-d*s+n_*RT; rod('axle',c[0],c[1],.013,steel(),10,'steel')
c0=F0+n_*RT; cot=lathe('cot',[(.012,-.075),(.046,-.075),(RT,-.069),(RT,.069),(.046,.075),(.012,.075)],char,'move',(0,c0[0],c0[1]),'x',24,spin=-3.0); instance(cot,[(x,*(F0-d*s+n_*RT)) for s in S for x in LANES if (s or x)],'cot')
loc=lambda s,h:tuple(F0-d*s+n_*h)
arm=fillet([loc(-.050,.028),loc(-.055,.088),loc(.02,.116),loc(.60,.116),loc(.70,.160),loc(.80,.160),loc(.80,.10),loc(.66,.028)],[.02,.03,.05,.05,.05,.028,.028,.04],4)
a0=extrude('arm',arm,P/4-.017,P/4+.017,slate,'move',.006,plane='yz'); instance(a0,[((j+.5)*P/2,0,0) for j in range(-8,8) if j],'arm')

# guide roller behind the drafting, with a thin disc between the lanes
G=(.50,3.00); RG=.055
rod('guide',*G,RG,steel(),32,spin=.9)
dk=lathe('disc',[(.05,-.006),(.082,-.005),(.082,.005),(.05,.006)],char,'move',(-8.5*P/2,*G),'x',24,spin=.9); instance(dk,[((j+.5)*P/2,*G) for j in range(-8,9)],'disc')

# ---------- end frames, drive ----------
fr=[(-1.62,0),(-1.62,1.80),(-1.42,1.92),(-.62,2.40),(-.34,2.76),(.36,3.13),(.62,3.13),(.66,2.90),(.66,0),(.26,0),(.12,.26),(-1.10,.26),(-1.24,0)]
fr=fillet(fr,[.02,.14,.10,.40,.40,.12,.13,.3,.02,.02,.12,.12,.02],6); D1,D2=(.14,1.32),tuple(F0-n_*RB); R1,R2=.27,.13
def belt(r1,r2):
    v=np.array(D2)-np.array(D1); L=np.linalg.norm(v); a=math.atan2(v[1],v[0]); g=math.acos((r1-r2)/L)
    return [(D1[0]+r1*math.cos(t),D1[1]+r1*math.sin(t)) for t in np.linspace(a+g,a+2*math.pi-g,30)]+[(D2[0]+r2*math.cos(t),D2[1]+r2*math.sin(t)) for t in np.linspace(a-g,a+g,18)]
for sx in(-1,1):
    x0,x1=sorted((sx*XE,sx*(XE+.16))); extrude('frame',fr,x0,x1,paint,'body',.028,holes=[ring((-1.05,1.08),.33,40),ring((-.32,1.92),.15,30),ring((.14,.72),.15,30)],plane='yz')
    X=sx*(XE+.215); extrude('belt',belt(R1+.012,R2+.012),X-.026,X+.026,char,'body',.004,holes=[belt(R1,R2)],plane='yz')
    for (y,z),r,w in ((D1,R1,1.64),(D2,R2,3.4)): cyl('pulley',(X,y,z),r,.075,accent,'move','x',56,.008,spin=w); cyl('pulleyhub',(X+sx*.042,y,z),r*.36,.03,steel(),'steel','x',32); cyl('shaft',(sx*(XE+.17),y,z),r*.25,.03,dark(),'steel','x',24)
    cyl('hub',(sx*(XE+.165),*G),.05,.03,dark(),'steel','x',24)

# ---------- way out: a small guide wheel on a slim arm in front of the machine ----------
WY,WZ,WR=-2.4+.092+.012,.62,.092
cyl('wheel',(0,WY,WZ),.092,.030,accent,'move','x',48,.004,spin=1.1)
for sx in(-1,1): lathe('flange',[(.02,-.006),(.112,-.006),(.116,-.002),(.112,.004),(.094,.010),(.02,.010)] if sx>0 else [(.02,-.010),(.094,-.010),(.112,-.004),(.116,.002),(.112,.006),(.02,.006)],accent,'move',(sx*.022,WY,WZ),'x',48,spin=1.1)
cyl('wheelpin',(0,WY,WZ),.014,.135,steel(),'steel','x',20)
fk=fillet([(-1.49,.415),(-1.49,.535),(-1.60,.535),(WY+.02,WZ+.034),(WY-.034,WZ+.030),(WY-.034,WZ-.034),(WY+.02,WZ-.034),(-1.62,.415)],[.01,.01,.06,.03,.033,.033,.05,.06],6)
for sx in(-1,1): a_,b_=sorted((sx*.044,sx*.060)); extrude('fork',fk,a_,b_,paint,'body',.005,plane='yz')

# ---------- cans behind the machine: the other sixteen slivers rise from them ----------
CANS=[(x,1.30 if round(x/P*2)%2==0 else 1.70) for x in LANES if x]
o=lathe('can',[(.208,.0),(.208,.90),(.217,.91),(.212,.93),(.200,.925),(.200,.84)],canp,'move',(*CANS[8],0),seg=24,split=50); instance(o,[(x,y,0) for i,(x,y) in enumerate(CANS) if i!=8],'can')
o=lathe('fill',[(.200,.84),(.17,.90),(.11,.925),(.05,.90),(0,.88)],cotton(),'cotton',(*CANS[8],0),seg=18); instance(o,[(x,y,0) for i,(x,y) in enumerate(CANS) if i!=8],'fill')
for o in bpy.context.scene.objects:      # no pattern on these, so no uv either
    if o.type=='MESH' and o.get('role')=='move' and o.name.split('.')[0] not in('bobbin','bobbinfront','lay'):
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)

for n,p in dict(In=(0,-2.6,7.6),guide=(0,*G),back=(0,*(F0-d*S[2])),mid=(0,*(F0-d*S[1])),front=(0,*F0),flyer=FRONT[4],flyerback=BACK[0],wheel=(0,WY,WZ),out=(0,-2.4,-.9),can=(P,1.30,.9),canback=(P/2,1.70,.9)).items(): anchor(n,p)
if __name__=='__main__':
    if 'shot' in sys.argv:
        shot('rove_wide',(0,-13.2,3.5),(0,0,3.35)); shot('rove_near',(2.6,-5.6,2.9),(.3,-.9,1.6),30)
        if 'macro' in sys.argv: shot('rove_macro',(.1,-2.6,1.35),(0,-1.25,1.05),24); shot('rove_side',(4.6,-5.2,2.6),(1.6,-.5,1.7),26)
    if 'bake' in sys.argv: finish('rove',expose=1.8)
