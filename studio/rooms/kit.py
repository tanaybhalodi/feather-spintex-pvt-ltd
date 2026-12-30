"""Shared Blender kit for the mill. Z up, camera side is -Y, metres.
A room is 26 m wide (x -13..13), 7.2 m high (z 0..7.2), 10 m deep (y -5 front .. +5 back wall).
Every object gets a role; finish() bakes and exports one GLB plus lightmaps.
  shell  walls, floor, letters            -> lightmap texture <room>_shell.webp
  body   static painted machine parts     -> lightmap texture <room>_body.webp
  cotton dense static cotton meshes       -> lighting baked in vertex colours
  steel  static bare metal                -> AO in vertex colours, live reflections
  move   moving parts (one node each)     -> AO in vertex colours, live reflections; give spin=<rad/s>
         (the page turns the part round its own lathe axis; linked copies become one instanced batch)
Anchors (empties) mark points the web page needs: thread path, camera targets.
"""
import bpy, math, numpy as np, time, sys, os, json
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','out'); FONT=os.path.join(HERE,'..','fonts','Montserrat-Black.ttf')
W,H,D=26.0,7.2,10.0; SLAB=.8
EXPOSE=.8                         # brightness of the baked light; finish(expose=..) changes it per room
QUICK='quick' in sys.argv          # low samples, small lightmaps
THREADS=int(os.environ.get('THREADS','0'))
rng=np.random.default_rng(7)

# ---------- basics ----------
def reset(seed=7):
    global rng; rng=np.random.default_rng(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('io_scene_gltf2')
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.use_denoising=True; c.max_bounces=6; c.diffuse_bounces=5; c.glossy_bounces=3; c.sample_clamp_indirect=4; c.use_adaptive_sampling=True
    if THREADS: s.render.threads_mode='FIXED'; s.render.threads=THREADS
    s.view_settings.view_transform='Khronos PBR Neutral'
    s.world=bpy.data.worlds.new('w'); return s
def hexl(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
_m={}
def mat(name,col='#ffffff',rough=.6,metal=0.):
    """One material per name. Names starting with these are special on the page: steel, yarn, cotton."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=hexl(col); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Specular IOR Level'].default_value=.3; m.diffuse_color=hexl(col); return m
def steel(): return mat('steel','#c9ccd1',.28,1.)
def wire():  return mat('wire','#b9bdc4',.35,1.)   # drums covered in fine wire: the page draws the rings
def dark():  return mat('darksteel','#3a3f48',.4,1.)
def roving():return mat('roving','#f5f0e6',1.)    # soft thick wraps lying side by side (roving bobbins)
def yarn():  return mat('yarn','#f3eee4',.9)
def cotton():return mat('cotton','#f7f3ea',1.)

def link(o,role=None,**props):
    bpy.context.scene.collection.objects.link(o)
    if role: o['role']=role
    for k,v in props.items(): o[k]=v
    return o
def mesh(name,V,F,material,role=None,smooth=True,uv=None,**props):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,np.float32)[vi].ravel())
    me.materials.append(material); return link(bpy.data.objects.new(name,me),role,**props)
def smooth_by_angle(o,deg=35):
    m=o.modifiers.new('es','EDGE_SPLIT'); m.split_angle=math.radians(deg); return o
def place(o,loc=(0,0,0),axis='z',rot=None):
    """axis: which way the object's own z axis (the lathe axis) should point"""
    o.rotation_euler=rot or {'z':(0,0,0),'y':(-math.pi/2,0,0),'x':(0,math.pi/2,0)}[axis]; o.location=loc; return o

# ---------- shapes ----------
def box(name,c,s,material,role='body',bevel=.03,seg=3,rot=(0,0,0),**props):
    """box centred at c with size s and rounded edges"""
    x,y,z=[v/2 for v in s]; V=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    o=mesh(name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],material,role,False,**props)
    o.location=c; o.rotation_euler=rot
    if bevel:
        m=o.modifiers.new('b','BEVEL'); m.width=min(bevel,min(s)*.45); m.segments=seg; m.harden_normals=True
        o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def lathe(name,prof,material,role='move',loc=(0,0,0),axis='z',seg=48,split=35,**props):
    """revolve [(radius,height),...] round z, then point that axis along `axis`. UV: u round, v along the profile."""
    prof=np.array(prof,float); n=len(prof); a=np.linspace(0,2*np.pi,seg+1)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]); L/=L[-1]
    V=[(r*math.cos(t),r*math.sin(t),z) for r,z in prof for t in a]; U=[(j/seg,L[i]) for i in range(n) for j in range(seg+1)]; k=seg+1
    F=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n-1) for j in range(seg)]
    o=mesh(name,V,F,material,role,True,U,**props)
    if split: smooth_by_angle(o,split)
    return place(o,loc,axis)
def cyl(name,c,r,l,material,role='move',axis='y',seg=48,bev=None,**props):
    b=min(r,l)*.12 if bev is None else bev
    q=[(r-b+b*math.sin(t),b*math.cos(t)) for t in np.linspace(0,math.pi/2,4)]
    prof=[(0,-l/2)]+[(x,-l/2+b-y) for x,y in q]+[(x,l/2-b+y) for x,y in q[::-1]]+[(0,l/2)]
    return lathe(name,prof,material,role,c,axis,seg,**props)
def tube(name,path,r,material,role='steel',seg=12,**props):
    """round pipe along a polyline [(x,y,z),...]; r may be a list"""
    P=np.asarray(path,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    N=np.cross(T,[.123,.31,.94]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; B=np.cross(T,N); R=np.broadcast_to(r,(len(P),))
    a=np.linspace(0,2*np.pi,seg,endpoint=False)
    V=[P[i]+R[i]*(N[i]*math.cos(t)+B[i]*math.sin(t)) for i in range(len(P)) for t in a]
    F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(P)-1) for j in range(seg)]+[tuple(range(seg))[::-1],tuple(range((len(P)-1)*seg,len(P)*seg))]
    return smooth_by_angle(mesh(name,V,F,material,role,**props),50)
def ring(c,r,n=40): return [(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)]
def arc(c,r,a0,a1,n=24,plane='xz'):
    t=np.linspace(math.radians(a0),math.radians(a1),n); u,v=r*np.cos(t),r*np.sin(t)
    return [(c[0]+p,c[1],c[2]+q) if plane=='xz' else (c[0]+p,c[1]+q,c[2]) if plane=='xy' else (c[0],c[1]+p,c[2]+q) for p,q in zip(u,v)]
def extrude(name,poly,y0,y1,material,role='body',bevel=.02,holes=(),plane='xz',**props):
    """flat plate. plane 'xz': polygon [(x,z),...] with thickness along y from y0 to y1. plane 'yz': polygon [(y,z),...] with thickness along x. holes: more polygons"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for ring in [poly,*holes]:
        s=cu.splines.new('POLY'); s.points.add(len(ring)-1); s.use_cyclic_u=True
        for p,(x,z) in zip(s.points,ring): p.co=(x,z,0,1)
    cu.extrude=abs(y1-y0)/2-bevel; cu.bevel_depth=bevel; cu.bevel_resolution=2; cu.offset=-bevel; cu.materials.append(material)
    o=link(bpy.data.objects.new(name,cu),role,**props); o.rotation_euler=(math.pi/2,0,0) if plane=='xz' else (math.pi/2,0,math.pi/2); o.location=(0,(y0+y1)/2,0) if plane=='xz' else ((y0+y1)/2,0,0)
    bpy.context.view_layer.update(); return to_mesh(o)
def to_mesh(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=o.name; r=dict(o.items()); mw=o.matrix_world.copy()
    bpy.data.objects.remove(o); q=bpy.data.objects.new(n,me); q.matrix_world=mw; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); link(q)
    for k,v in r.items(): q[k]=v
    return smooth_by_angle(q,35)
def fuse(name,parts,loc=(0,0,0),axis='z',role='move',**props):
    """join parts that were modelled round the origin (own axis = z) into one object, then place it. Use for flyers, spindles with their bobbin..."""
    _apply(parts); _select(parts)
    if len(parts)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.name=name; o['role']=role
    if 'spin' in o: del o['spin']
    for k,v in props.items(): o[k]=v
    return place(o,loc,axis)
def instance(o,locs,name=None,**props):
    """linked copies that share one mesh (the page draws them as one instanced batch)"""
    out=[]
    for i,l in enumerate(locs):
        q=o.copy(); q.location=l; q.name=f'{name or o.name}.{i:03d}'; bpy.context.scene.collection.objects.link(q)
        for k,v in props.items(): q[k]=v
        out.append(q)
    return out
def anchor(name,loc):
    e=bpy.data.objects.new('pt_'+name,None); e.location=loc; return link(e,'anchor')
def lump(name,c,s,material=None,role='cotton',amp=.06,freq=5,sub=5,seed=0,power=.55,**props):
    """a soft cotton mass: rounded box displaced with layered noise. sub 5 = 10k faces, 6 = 40k"""
    from mathutils import noise
    bpy.ops.mesh.primitive_cube_add(size=2); o=bpy.context.object; o.name=name
    m=o.modifiers.new('s','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=m.render_levels=sub; bpy.ops.object.modifier_apply(modifier='s')
    n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    u=v/np.linalg.norm(v,axis=1,keepdims=True); v=v*(1-power)+u*power*1.15; hs=np.array(s)/2; p=v*hs
    off=seed*13.7; d=np.array([noise.fractal(Vector((q*freq+off).tolist()),.7,2.1,4) for q in p]); r=np.array([1-abs(noise.noise(Vector((q*freq*.8+off+5).tolist()))) for q in p])
    p=p+u*((d*.6+(r-.6)*1.1)*amp)[:,None]
    o.data.vertices.foreach_set('co',p.ravel()); o.data.materials.append(material or cotton()); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update()
    o.location=c; o['role']=role
    for k,q in props.items(): o[k]=q
    return o

# ---------- room ----------
def room(colour,word,notch_top=None,notch_bottom=None,letter_colour=None,floor=None,cap=4.2,step=1.9,letter_y=3.1,back=True):
    """monochrome cutaway room. notch_*: x of the slot in the ceiling / floor slab that the cotton drops through (None = no slot)"""
    wall=mat('wall',colour,.85); flo=mat('floor',floor or colour,.55); let=mat('letters',letter_colour or colour,.6); y0,y1=-D/2,D/2
    def slab(name,z,h,x,material):
        cut=mat('cut','#1e2229',.8); front=lambda a,b: box('cut',((a+b)/2,y0-.012,z),(b-a,.024,h),cut,'cut',0)     # the sawn edge of the building: flat charcoal, as in an architect's section, so it is not baked
        w=1.7; dep=6.0        # slot is 1.7 m wide and runs from the open front to y=+1
        if x is None: box(name,(0,0,z),(W,D,h),material,'shell',.02); front(-W/2,W/2); return
        front(-W/2,x-w/2); front(x+w/2,W/2)
        l=x-w/2+W/2; r=W/2-(x+w/2)
        box(name+'L',(-W/2+l/2,0,z),(l,D,h),material,'shell',.02); box(name+'R',(W/2-r/2,0,z),(r,D,h),material,'shell',.02)
        box(name+'B',(x,y0+dep+(D-dep)/2,z),(w+.06,D-dep,h),material,'shell',.02)
    slab('floor',-SLAB/4,SLAB/2,notch_bottom,flo); slab('ceil',H+SLAB/4,SLAB/2,notch_top,wall)
    if back: box('back',(0,y1+.1,H/2),(W,.2,H+.02),wall,'shell',0)
    if step: box('step',(0,y1-1.5,step/2),(W,3.0,step),flo,'shell',.05)
    if word:
        cu=bpy.data.curves.new('word','FONT'); cu.body=word; cu.font=bpy.data.fonts.load(FONT); cu.size=cap/.7; cu.align_x='CENTER'; cu.extrude=.28; cu.bevel_depth=.025; cu.bevel_resolution=2; cu.space_character=1.02; cu.resolution_u=16
        o=link(bpy.data.objects.new('word',cu),'shell'); cu.materials.append(let); o.rotation_euler=(math.pi/2,0,0); o.location=(0,letter_y,step+.025); bpy.context.view_layer.update(); o=to_mesh(o); o['role']='shell'
        xs=[(o.matrix_world@v.co).x for v in o.data.vertices]; print('WORD width',round(max(xs)-min(xs),2)); return o
def lights(key=.8,sun=5.0,sun_rot=(50,0,-42),window=(4,3),sun_at=(.8,4,3.6),fill=1.0,tint='#ffffff',sun_col='#fff1dc',world=.35,world_col='#fff7ec'):
    """big soft front key, a low sun through a mullioned window (its pattern falls on the wall), and sky fill"""
    sc=bpy.context.scene; sc.world.use_nodes=True; b=sc.world.node_tree.nodes['Background']; b.inputs[0].default_value=hexl(world_col); b.inputs[1].default_value=world
    def area(e,loc,tgt,sx,sy,col):
        l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=hexl(col)[:3]; l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o)
    area(1500*key,(-7,-13,9),(0,1,2),14,7,tint); area(420*fill,(11,-11,4),(1,1,2),6,8,tint)
    if sun:
        l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.color=hexl(sun_col)[:3]; l.angle=math.radians(.6); o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(v) for v in sun_rot]; link(o)
        # the sun ignores the ceiling, as if the roof were glass: that is how it can reach the back wall
        col=bpy.data.collections.new('noblock'); [col.objects.link(q) for q in sc.objects if q.name.startswith('ceil')]
        o.light_linking.blocker_collection=col
        for k in col.collection_objects: k.light_linking.link_state='EXCLUDE'
        # gobo: a wall with a window grid, standing between the sun and the room, invisible to every other light path
        d=o.rotation_euler.to_matrix()@Vector((0,0,1)); c=Vector(sun_at)+d*16; g=mat('gobo','#000000',1); q=o.rotation_euler.to_matrix().to_4x4(); nx,nz=window; pw,ph=1.7,1.7; gap=.2; gw=nx*(pw+gap)+gap; gh=nz*(ph+gap)+gap
        parts=[((0,gh/2+15,0),(60,30,.05)),((0,-gh/2-15,0),(60,30,.05)),((gw/2+15,0,0),(30,gh,.05)),((-gw/2-15,0,0),(30,gh,.05))]
        parts+=[((-gw/2+gap/2+i*(pw+gap),0,0),(gap,gh,.05)) for i in range(nx+1)]+[((0,-gh/2+gap/2+i*(ph+gap),0),(gw,gap,.05)) for i in range(nz+1)]
        for i,(p,s) in enumerate(parts):
            b_=box(f'gobo{i}',(0,0,0),s,g,'gobo',0); b_.matrix_world=Matrix.Translation(c)@q@Matrix.Translation(p); b_.visible_camera=b_.visible_diffuse=b_.visible_glossy=False

# ---------- preview render ----------
def shot(name,loc=(0,-13.5,3.4),target=(0,0,2.9),fov=28,w=960,h=540,samples=24):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); s.camera=o
    s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=samples; s.render.filepath=os.path.join(OUT,'prev',name+'.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',name,round(time.time()-t,1),'s',flush=True)

# ---------- bake + export ----------
def _select(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
def _role(r): return [o for o in bpy.context.scene.objects if o.get('role')==r]
def _apply(obs):
    for o in obs:
        if o.type!='MESH': continue
        if o.modifiers:
            dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def _join(obs,name):
    _apply(obs)
    for o in obs:
        if o.data.users>1: o.data=o.data.copy()
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    _select(obs); 
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def _denoise(img):
    """clean a baked image: show it on a plane, one sample per texel, and let the Cycles render denoiser (OIDN) work on it"""
    import tempfile; w,h=img.size; f=tempfile.mktemp(suffix='.exr'); img.filepath_raw=f; img.file_format='OPEN_EXR'; img.save()
    sc=bpy.data.scenes.new('dn'); src=bpy.data.images.load(f); src.colorspace_settings.name='Linear Rec.709'
    me=bpy.data.meshes.new('dn'); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='u')
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    m=bpy.data.materials.new('dn'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=src; t.interpolation='Closest'; e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('dn',me))
    c=bpy.data.cameras.new('dn'); c.type='ORTHO'; c.ortho_scale=2; co=bpy.data.objects.new('dn',c); co.location=(0,0,2); sc.collection.objects.link(co); sc.camera=co
    r=sc.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.filter_size=.01; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'; r.filepath=f+'.out.exr'
    sc.cycles.samples=1; sc.cycles.use_adaptive_sampling=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; sc.cycles.use_denoising=True; sc.cycles.denoising_input_passes='RGB'; sc.view_settings.view_transform='Standard'
    if THREADS: r.threads_mode='FIXED'; r.threads=THREADS
    bpy.ops.render.render(write_still=True,scene='dn'); q=bpy.data.images.load(f+'.out.exr'); q.colorspace_settings.name='Linear Rec.709'; a=np.empty(w*h*4,np.float32); q.pixels.foreach_get(a); bpy.data.scenes.remove(sc); return a.reshape(h,w,4)
def _tone(a):
    """soft shoulder that keeps the paint colours true (Khronos PBR Neutral); a is linear light"""
    x=a.min(-1,keepdims=True); o=np.where(x<.08,x-6.25*x*x,.04); a=a-o; p=a.max(-1,keepdims=True); d=1-.76; n=1-d*d/(p+d-.76); c=a*n/np.maximum(p,1e-6); g=1-1/(.15*(p-n)+1); return np.where(p<.76,a,c*(1-g)+n*g)
def _save(a,path,q=90):
    from PIL import Image
    a=np.clip(_tone(a[::-1,:,:3]*EXPOSE),0,1); a=np.where(a<=.0031308,a*12.92,1.055*np.power(a,1/2.4)-.055); Image.fromarray((a*255+rng.random(a.shape)*.9).clip(0,255).astype('uint8')).save(path,quality=q,method=6)
def bake_texture(obs,name,res,samples):
    s=bpy.context.scene; _select(obs)
    for o in obs: o.data.uv_layers.new(name='LM')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0015 if res>1500 else .003,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    img=bpy.data.images.new(name,res,res,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'
    for m in {m for o in obs for m in o.data.materials}:
        n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=img; m.node_tree.nodes.active=n; n.select=True
    s.cycles.samples=samples; s.cycles.use_denoising=False; t=time.time()
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT','COLOR'},margin=8,use_clear=False); print('BAKE',name,res,round(time.time()-t,1),'s',flush=True)
    try: a=_denoise(img)
    except Exception as e: print('denoise failed',e); a=np.empty(res*res*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(res,res,4)
    _save(a,os.path.join(OUT,name+'.webp'))
def bake_vertex(obs,kind,samples):
    """kind LIT: full diffuse light. AO: occlusion only. Linked copies share the bake of the first one."""
    s=bpy.context.scene; s.cycles.samples=samples; s.render.bake.target='VERTEX_COLORS'; done=set(); first=[]
    for o in obs:
        if o.type=='MESH' and o.data.name not in done: done.add(o.data.name); first.append(o)
    t=time.time()
    for o in first:
        me=o.data
        for c in list(me.color_attributes): me.color_attributes.remove(c)
        me.color_attributes.new('Color','FLOAT_COLOR','POINT'); me.color_attributes.active_color_index=0; me.color_attributes.render_color_index=0
        _select([o])
        if me.users>1:   # bake on a private copy, then hand the result back to every copy
            me2=me.copy(); o.data=me2; bpy.ops.object.bake(type='DIFFUSE' if kind=='LIT' else 'AO',**({'pass_filter':{'DIRECT','INDIRECT','COLOR'}} if kind=='LIT' else {}))
            a=np.empty(len(me2.vertices)*4,np.float32); me2.color_attributes[0].data.foreach_get('color',a); me.color_attributes[0].data.foreach_set('color',a); o.data=me
        else: bpy.ops.object.bake(type='DIFFUSE' if kind=='LIT' else 'AO',**({'pass_filter':{'DIRECT','INDIRECT','COLOR'}} if kind=='LIT' else {}))
    if kind=='LIT':
        for o in first:
            d=o.data.color_attributes[0].data; a=np.empty(len(d)*4,np.float32); d.foreach_get('color',a); a=a.reshape(-1,4); a[:,:3]=np.clip(_tone(np.power(np.maximum(a[:,:3]*EXPOSE,0),.62)),0,1); a[:,:3]=a[:,:3]*.55+a[:,:3].mean(1,keepdims=True)*np.array([1.02,.995,.955])*.45   # cotton lets light through, so its shade stays bright; d.foreach_set('color',a.ravel())
    s.render.bake.target='IMAGE_TEXTURES'; print('BAKE vertex',kind,len(first),'meshes',round(time.time()-t,1),'s',flush=True)
def finish(name,shell=2048,body=1536,samples=26,expose=.8):
    """bake everything and write out/<name>.glb, out/<name>_shell.webp, out/<name>_body.webp"""
    global EXPOSE; EXPOSE=expose; os.makedirs(OUT,exist_ok=True); s=bpy.context.scene
    if s.world and hasattr(s.world,'light_settings'): s.world.light_settings.distance=1.2   # AO reach
    if not s.camera: c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); link(c); s.camera=c
    if QUICK: shell//=2; body//=2; samples=20
    for r in ('cotton','steel','move'): _apply(_shared_first(_role(r)))
    st=_role('steel')
    if st: st=[_join(st,'steel')]
    if _role('cut'): _join(_role('cut'),'cut')
    joined={}
    for r in ('shell','body'):
        obs=_role(r); ce=[o for o in obs if o.name.startswith('ceil')]; obs=[o for o in obs if o not in ce]
        if obs: joined[r]=[_join(obs,r)]+([_join(ce,'ceil')] if ce else [])     # the ceiling stays apart until the light is baked: the sun passes through it
    for o in joined.get('shell',[]):      # faces nobody can see only waste lightmap space
        import bmesh; me=o.data; b=bmesh.new(); b.from_mesh(me); kill=[]
        for f in b.faces:
            c,n=f.calc_center_median(),f.normal
            if (n.z<-.9 and c.z<-SLAB/2+.02) or (n.z>.9 and c.z>H+SLAB/2-.02) or (n.y>.9 and c.y>D/2-.02) or (abs(n.x)>.9 and abs(c.x)>W/2-.02) or (n.z<-.9 and abs(c.z)<.01 and c.y>1.9): kill.append(f)
        bmesh.ops.delete(b,geom=kill,context='FACES'); b.to_mesh(me); b.free()
    for r,o in joined.items(): bake_texture(o,f'{name}_{r}',shell if r=='shell' else body,samples)
    if _role('cotton'): bake_vertex(_role('cotton'),'LIT',samples)
    bake_vertex(st+_role('move'),'AO',max(24,samples//2))
    for r,L in joined.items():
        _select(L)
        if len(L)>1: bpy.ops.object.join()
        o=L[0]; o.data.materials.clear(); m=bpy.data.materials.new('bake_'+r); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index=0
    ex=[o for o in s.objects if o.get('role') in ('shell','body','cut','cotton','steel','move','anchor')]
    _select(ex); f=os.path.join(OUT,name+'.glb')
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_yup=True,export_lights=False,export_cameras=False)
    print('GLB',f,os.path.getsize(f)//1024,'KB','tris',sum(len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons) for o in ex if o.type=='MESH'),flush=True)
def _shared_first(obs):
    """apply modifiers once per shared mesh, and give every linked copy the applied mesh"""
    by={}
    for o in obs:
        if o.type=='MESH': by.setdefault(o.data.name,[]).append(o)
    for L in by.values():
        if len(L)>1 and L[0].modifiers:
            dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(L[0].evaluated_get(dg))
            for o in L: o.modifiers.clear(); o.data=me
    return [o for o in obs if o.type=='MESH' and o.modifiers]
