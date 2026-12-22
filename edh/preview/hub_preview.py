"""Hub flow previews: welcome panel, globe, six pedestals, floating title, inside the real gallery model.
   python hub_preview.py welcome hub popup [--fast]"""
import bpy, os, sys, math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(H,'..','..','gallery3d')
bpy.ops.wm.open_mainfile(filepath=os.path.join(G,'export/RRB_Gallery/Blender/RRB_Gallery.blend'))
S=bpy.context.scene; C=bpy.data.collections.new('EDH_Hub'); S.collection.children.link(C)
if 'Pedestals' in bpy.data.objects: bpy.data.objects['Pedestals'].hide_render=True
def mat(n,c,r=.5,m=0,e=0,img=None,coat=0):
    k=bpy.data.materials.new(n); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Coat Weight'].default_value=coat
    if img:
        t=k.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'tex',img)); 
        if e:
            b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Specular IOR Level'].default_value=0
            k.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=e
        else: k.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return k
def hexc(h):
    f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))
def fin(o,m,parent=None,smooth=False,bevel=0):
    for c in list(o.users_collection): c.objects.unlink(o)
    C.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=4
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def box(l,s,m,parent=None,bevel=.004,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,parent,bevel=bevel)
def cyl(l,r,d,m,parent=None,rot=(0,0,0),r2=None,v=64,bevel=0):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d,location=l,rotation=rot); return fin(bpy.context.object,m,parent,bevel=bevel)
def tor(l,R,r,m,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=96,minor_segments=16,location=l,rotation=rot); return fin(bpy.context.object,m,parent,True)
def tube(pts,r,m,parent,closed=False,rad=.035):
    P=[Vector(p) for p in pts]; out=[]; n=len(P)
    for i,p in enumerate(P):
        if not closed and i in(0,n-1): out.append(p); continue
        a=(P[i-1]-p).normalized(); b=(P[(i+1)%n]-p).normalized()
        for k in range(9):
            t=k/8; out.append((p+a*rad)*(1-t)**2+p*2*t*(1-t)+(p+b*rad)*t*t)
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; s=cu.splines.new('POLY'); s.points.add(len(out)-1)
    for q,p in zip(s.points,out): q.co=(*p,1)
    s.use_cyclic_u=closed; o=bpy.data.objects.new('tube',cu); C.objects.link(o); cu.materials.append(m); o.parent=parent; return o
def text(s,f,size,ext,bev,m,loc,rot,parent=None,al='CENTER',off=0):
    c=bpy.data.curves.new('txt','FONT'); c.body=s; c.font=bpy.data.fonts.load(os.path.join(H,'fonts',f),check_existing=True); c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=8; c.offset=off; c.align_x=al; c.align_y='CENTER'
    o=bpy.data.objects.new('txt_'+s,c); C.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m); o.parent=parent; return o
def quad(w,h,m,loc,face,parent=None,tilt=0):
    """image plane whose front points along heading `face` (radians, world XY)"""
    me=bpy.data.meshes.new('q'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=u
    o=bpy.data.objects.new('quad',me); C.objects.link(o); me.materials.append(m); o.location=loc; o.rotation_euler=(-tilt,0,face+math.pi/2); o.parent=parent; return o
def empty(l,rz=0,s=1,tilt=0):
    o=bpy.data.objects.new('e',None); C.objects.link(o); o.location=l; o.rotation_euler=(tilt,0,rz); o.scale=(s,)*3; return o
COL=dict(Africa='c98a1b',MiddleEast='1f5fa8',Asia='2f7d5b',WesternEurope='1b1a17',EasternEurope='c8372d',TheAmericas='1d8f95')
white=mat('ped',(.82,.81,.78),.55); steel=mat('chrome',(.82,.83,.85),.12,1); clay=mat('clay',hexc('b98a5e'),.85); wood=mat('wd',hexc('7a4a26'),.5); canvas=mat('canvas',(.025,.024,.022),.8)
brass=mat('brass',hexc('c9a45a'),.25,1); stone=mat('stone',hexc('b9ab8f'),.9); lead=mat('lead',(.45,.46,.48),.35,1); red=mat('red',hexc('c8372d'),.35,coat=.5); ivory=mat('ivory',hexc('efe8d8'),.5)
# ---- globe ----
gx,gy,gz=13.6,6.0,1.12; R=.40
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=R); gl=fin(bpy.context.object,mat('globe',(1,1,1),.35,img='globe_color.jpg',coat=.6),smooth=True); gl.location=(gx,gy,gz)
lon0=22; gl.rotation_euler=(0,math.radians(22),0)   # tilt Europe toward the visitor
base=empty((gx,gy,gz)); 
uvl=gl.data.uv_layers.active.data   # find longitude offset of the sphere's UVs
def sph(lat,lon,r=R): a,b=math.radians(lat),math.radians(lon-lon0); return Vector((r*math.cos(a)*math.cos(b),r*math.cos(a)*math.sin(b),r*math.sin(a)))
off=None
for p in gl.data.polygons:
    for li in p.loop_indices:
        v=gl.data.vertices[gl.data.loops[li].vertex_index].co
        if abs(v.z)<.02 and off is None: off=math.degrees(math.atan2(v.y,v.x))-(uvl[li].uv.x*360-180)
for v in gl.data.vertices:
    a=math.radians(-off-lon0); x,y=v.co.x,v.co.y; v.co.x=x*math.cos(a)-y*math.sin(a); v.co.y=x*math.sin(a)+y*math.cos(a)
for lat,lon,k in [(50.98,11.33,'WesternEurope'),(47.37,8.54,'WesternEurope'),(31.32,45.64,'MiddleEast'),(6.7,-1.6,'Africa'),(29.87,31.22,'Africa'),(55.75,37.6,'EasternEurope'),(35,135.8,'Asia'),(17,-89.6,'TheAmericas')]:
    big=lat==50.98; c=mat('pin'+str(lat),hexc('ffb000' if big else COL[k]),.3,e=0,coat=1); n=sph(lat,lon).normalized(); L=.13 if big else .07
    q=n.to_track_quat('Z','Y').to_euler(); o=cyl(n*(R+L/2),.0035,L,steel,gl,q,v=12); bpy.ops.mesh.primitive_uv_sphere_add(radius=.024 if big else .015,location=n*(R+L)); fin(bpy.context.object,c,gl,True)
tor((gx,gy,gz),R+.07,.012,brass); cyl((gx,gy,.33),.04,.66,brass); cyl((gx,gy,.03),.30,.06,wood,bevel=.01); tor((gx,gy,gz),R+.07,.01,brass,rot=(math.pi/2,0,0))
# ---- pedestals ----
ax,ay,AR=15.6,6.0,5.1
def pos(i): t=math.radians([-60,-38,-16,16,38,60][i]); return ax-AR*math.cos(t),ay+AR*math.sin(t),-t
def ped(i,k):
    x,y,f=pos(i); r=empty((x,y,0),f); box((0,0,.02),(.52,.52,.04),canvas,r,0); box((0,0,.52),(.60,.60,.96),white,r); m=mat('lab'+k,(1,1,1),e=1.0,img=f'label_{k}.png'); quad(.54,.54*330/640,m,(.303,0,.80),0,r)
    c=mat('band'+k,hexc(COL[k]),.4); box((0,0,1.008),(.60,.60,.016),c,r,.002)
    l=bpy.data.lights.new('s'+k,'SPOT'); l.energy=170; l.spot_size=.42; l.spot_blend=.6; l.shadow_soft_size=.08; l.color=(1,.94,.85); o=bpy.data.objects.new('s'+k,l); C.objects.link(o); d=Vector((x,y,1.2)); o.location=(x+1.5*math.cos(f),y+1.5*math.sin(f),3.95); o.rotation_euler=(d-o.location).to_track_quat('-Z','Y').to_euler(); return r
A=lambda r,z=1.38,rz=.5,s=1,t=0:(lambda e:(setattr(e,'parent',r),e)[1])(empty((0,0,z+.08),rz,s*1.4,t))
a=A(ped(0,'Africa'),1.36,.3,1,.0)            # Adinkra stamp, face tilted to the visitor: Adinkrahene, three rings
q=(0,math.radians(65),0); face=empty((0,0,0)); face.parent=a; face.rotation_euler=q
cyl((0,0,0),.15,.04,wood,face,bevel=.006); [tor((0,0,.025),x,.011,brass,face) for x in(.125,.08,.035)]; tube([(-.02,0,-.02),(-.02,0,-.2)],.018,wood,face); 
a=A(ped(1,'MiddleEast'),1.36,.25)            # clay tablet with wedges
b=box((0,0,0),(.09,.27,.34),clay,a,.04); import random; random.seed(4); dk=mat('cut',hexc('6d4a2c'),.95)
for r_ in range(7):
    for c_ in range(6):
        if random.random()<.85:
            h=random.random()<.5; o=cyl((.0455,-.095+c_*.038,.125-r_*.041),.0075,.03,dk,a,(math.pi/2 if h else 0,0,0),r2=.0015,v=3); o.scale=(.4,1,1)
a=A(ped(2,'Asia'),1.36,.45); a.rotation_euler=(0,1.0,.25)                 # metal sort carrying the character yong
box((0,0,-.05),(.2,.2,.24),lead,a,.008); box((.0,.0,-.12),(.205,.205,.02),mat('nick',(.1,.1,.1),.6),a,0)
fnt='/usr/share/fonts'; cj=[os.path.join(d,f) for d,_,fs in os.walk(fnt) for f in fs if any(s in f.lower() for s in('cjk','wqy','ipa','droidsansfallback','unifont'))]
print('CJK',cj[:3])
if cj:
    o=text('永','Jost-Bold.ttf',.2,.012,.001,lead,(0,0,.082),(0,0,math.pi/2),a); o.data.font=bpy.data.fonts.load(cj[0])
a=A(ped(3,'WesternEurope'),1.10,.55,.46)      # tubular steel armchair (simplified)
w,d,h=.38,.36,.72
for s in(-1,1): tube([(d,s*w,0),(d,s*w,.58),(-d,s*w,.58),(-d,s*w,0)],.013,steel,a,True,.07)
tube([(d-.05,-w+.08,.30),(d-.05,-w+.08,.44),(-.22,-w+.08,.27),(-.38,-w+.08,h),(-.38,w-.08,h),(-.22,w-.08,.27),(d-.05,w-.08,.44),(d-.05,w-.08,.30)],.013,steel,a,False,.05)
tube([(d-.05,-w,.30),(d-.05,w,.30)],.012,steel,a); tube([(-.25,-w,.30),(-.25,w,.30)],.012,steel,a)
o=box((.06,0,.355),(.56,.60,.012),canvas,a,.004,(0,-.285,0)); o=box((-.345,0,.60),(.012,.60,.17),canvas,a,.004,(0,-.34,0)); o=box((-.27,0,.40),(.012,.60,.10),canvas,a,.004,(0,-.34,0))
for s in(-1,1): box((0,s*w,.594),(.5,.055,.012),canvas,a,.004)
a=A(ped(4,'EasternEurope'),1.40,.2)          # red wedge and circle
cyl((0,.05,0),.15,.05,ivory,a,(0,math.pi/2,0),bevel=.004)
me=bpy.data.meshes.new('w'); P=[(-.05,-.23,.17),(-.05,-.13,-.12),(-.05,.09,-.01)]; V=P+[(x+.12,y,z) for x,y,z in P]; me.from_pydata(V,[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); o=bpy.data.objects.new('w',me); C.objects.link(o); fin(o,red,a,bevel=.003)
a=A(ped(5,'TheAmericas'),1.36,.2)            # stone with Maya bar-and-dot numeral 13
box((0,0,0),(.11,.30,.32),stone,a,.018)
for z in(-.085,-.03): box((.058,0,z),(.03,.21,.038),stone,a,.01)
for y in(-.075,0,.075): cyl((.058,y,.055),.027,.03,stone,a,(0,math.pi/2,0),bevel=.008)
tor((.055,0,0),.0001,.0001,stone,a)
# ---- floating title, NW corner, facing the visitor ----
T=empty((5.6,8.6,2.6),math.radians(-15)); T.rotation_euler=(math.pi/2,0,math.radians(72)); pal=['c8372d','e0a520','2f7d5b','1f5fa8','1d8f95','e2722e']; k=0
for li,(line,z) in enumerate([('Experiential',.80),('Design',.0),('History',-.80)]):
    f='Fredoka-Bold.ttf'; sz=.95; x=0; os_=[]
    for ch in line:
        m=mat('ttl%d'%k,hexc(pal[k%6]),.18,coat=1); o=text(ch,f,sz,.045,.03,m,(0,0,0),(0,0,0),T,'LEFT'); o.data.align_y='BOTTOM_BASELINE'; bpy.context.view_layer.update(); bb=[v[0] for v in o.bound_box]; os_.append((o,min(bb),max(bb))); k+=1
    for o,l_,r_ in os_: o.location.x=x-l_; x+=(r_-l_)+.045
    for i,(o,_,_) in enumerate(os_): o.location.x-=x/2; o.location.y=z*.92+.05*math.sin(i*1.3+li); o.rotation_euler.z=.05*math.sin(i*2.1+li)
# ---- cameras ----
def cam(n,l,t,lens):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.05; o=bpy.data.objects.new(n,c); C.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); return o
def panel(img,w,h,l,t):
    f=math.atan2(t[1]-l[1],t[0]-l[0]); r=empty(l,f); box((-.012,0,0),(.02,w+.02,h+.02),mat('bz',(.02,.02,.02),.3),r,.008); quad(w,h,mat(img,(1,1,1),e=1.05,img=img),(0,0,0),0,r); return r
E1,E2,E3=(19.7,6.2,1.6),(17.3,6.0,1.7),(12.9,6.75,1.55); P1=(17.3,5.45,1.5); px,py,_=pos(3); P3=(px+.30,py+.78,1.55)
want=[a for a in sys.argv[1:] if not a.startswith('-')] or ['welcome','hub','popup']; fast='--fast' in sys.argv
r1=panel('welcome.png',1.35,1.35*.64,P1,E1); r3=panel('popup.png',.86,.86*.64,P3,E3)
shots=dict(welcome=(cam('w',E1,(15.0,6.35,1.62),20),r1),hub=(cam('h',E2,(10.6,6.15,1.55),17),None),popup=(cam('p',E3,(px,py+.38,1.40),24),r3))
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=16 if fast else 48; cy.use_denoising=True; cy.max_bounces=6; cy.sample_clamp_indirect=8; cy.use_adaptive_sampling=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92; S.render.resolution_percentage=100
S.render.resolution_x,S.render.resolution_y=(800,450) if fast else (1600,900)
def show(r,v):
    for o in [r,*r.children_recursive]: o.hide_render=not v
for n in want:
    c,p=shots[n]; [show(x,x is p) for x in(r1,r3)]; S.camera=c; S.render.filepath=os.path.join(H,'renders',('fast_' if fast else 'hub_')+n+'.jpg'); bpy.ops.render.render(write_still=True); print('done',n,flush=True)
