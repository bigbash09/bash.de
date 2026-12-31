"""Bauhaus Stage 1: a first-course studio in Weimar, winter 1922.   python studio.py [--fast] [--geometry] [--view name]"""
import sys, os, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from edhlib import *
fast='--fast' in sys.argv; geom='--geometry' in sys.argv; view=[a for a in sys.argv if a.startswith('--view=')]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; cycles(); pi=math.pi
C=bpy.data.collections.new('ST'); S.collection.children.link(C); W=bpy.data.collections.new('EXPORT'); S.collection.children.link(W)
TX=os.path.join(OUT,'studio_tex'); ART=os.path.join(OUT,'art'); GT=os.path.join(HERE,'..','..','gallery3d','textures')
SIZE=dict(Studio_Floor=1.44,Studio_Table=1.0,Studio_Beam=1.2,Studio_Pine=.8,Studio_Plaster=2.0,Studio_Dado=2.0,Wool_Ochre=.12,Felt_Grey=.12,Cloth_Black=.12,Bark=.4,Fur=.18,Iron_Black=1.0,Steel_Plate=.5)
def hexc(h): f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92; return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))
M={}
def mat(n,c='cccccc',r=.5,m=0,e=0,img=None,glass=False,coat=0,alpha=False):
    if n in M: return M[n]
    k=bpy.data.materials.new(n); k.use_nodes=True; nt=k.node_tree; b=nt.nodes['Principled BSDF']; i=b.inputs; i['Base Color'].default_value=(*hexc(c),1); i['Roughness'].default_value=r; i['Metallic'].default_value=m; i['Coat Weight'].default_value=coat; M[n]=k
    def tx(p,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name=cs; return t
    if n in SIZE:
        nt.links.new(tx(f'{TX}/{n}_BaseColor.jpg','sRGB').outputs[0],i['Base Color']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx(f'{TX}/{n}_Normal.png','Non-Color').outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],i['Normal']); nt.links.new(tx(f'{TX}/{n}_Roughness.jpg','Non-Color').outputs[0],i['Roughness'])
        if n in('Steel_Plate',): i['Metallic'].default_value=1
    elif img:
        t=tx(f'{ART}/{img}.png','sRGB')
        if e: i['Base Color'].default_value=(0,0,0,1); nt.links.new(t.outputs[0],i['Emission Color']); i['Emission Strength'].default_value=e
        else: nt.links.new(t.outputs[0],i['Base Color'])
        if alpha: nt.links.new(t.outputs[1],i['Alpha'])
    elif e: i['Emission Color'].default_value=(*hexc(c),1); i['Emission Strength'].default_value=e
    if glass: i['Transmission Weight'].default_value=1; i['Roughness'].default_value=.02
    return k
def new(me,m,name='o',loc=(0,0,0),rot=(0,0,0),parent=None,smooth=False,bevel=0,seg=2):
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=parent; me.materials.append(m) if m else None
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def bm(f):
    b=bmesh.new(); f(b); me=bpy.data.meshes.new('m'); b.to_mesh(me); b.free(); return me
def box(l,s,m,name='box',parent=None,bevel=.004,rot=(0,0,0)):
    def f(b): bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=s,verts=b.verts)
    return new(bm(f),m,name,l,rot,parent,bevel=bevel)
def cyl(l,r,d,m,name='cyl',parent=None,rot=(0,0,0),r2=None,v=28,bevel=0,smooth=True):
    def f(b): bmesh.ops.create_cone(b,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=d)
    o=new(bm(f),m,name,l,rot,parent,bevel=bevel)
    for p in o.data.polygons: p.use_smooth=smooth and abs(p.normal.z)<.9
    return o
def ball(l,r,m,name='ball',parent=None,s=(1,1,1),seg=24):
    def f(b): bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=r); bmesh.ops.scale(b,vec=s,verts=b.verts)
    return new(bm(f),m,name,l,(0,0,0),parent,True)
def lathe(l,prof,m,name='lathe',parent=None,v=28,rot=(0,0,0)):
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(prof,prof[1:]+prof[:1]))<0: prof=prof[::-1]      # outside must face out
    def f(b):
        rings=[[b.verts.new((r*math.cos(2*pi*i/v),r*math.sin(2*pi*i/v),z)) for i in range(v)] for r,z in prof]
        for a,c in zip(rings,rings[1:]):
            for i in range(v): b.faces.new((a[i],a[(i+1)%v],c[(i+1)%v],c[i]))
    return new(bm(f),m,name,l,rot,parent,True)
def tube(pts,r,m,name='tube',parent=None,cyc=False,res=2):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); cu.use_fill_caps=True
    for q,p in zip(s.points,pts): q.co=(*p,1)
    s.use_cyclic_u=cyc; o=bpy.data.objects.new(name,cu); C.objects.link(o); cu.materials.append(m); o.parent=parent; return o
def quad(w,h,m,l,face,parent=None,tilt=0,name='quad'):
    """picture plane whose front looks along heading `face`"""
    me=bpy.data.meshes.new('q'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=u
    me['fit']=1; return new(me,m,name,l,(-tilt,0,face+pi/2),parent)
def empty(l,rz=0,name='e',parent=None): o=bpy.data.objects.new(name,None); C.objects.link(o); o.location=l; o.rotation_euler=(0,0,rz); o.parent=parent; return o
floor,plas,dado,beam,tbl,pine,iron=[mat(n) for n in('Studio_Floor','Studio_Plaster','Studio_Dado','Studio_Beam','Studio_Table','Studio_Pine','Iron_Black')]
frame=mat('Window_Paint','dfe0d8',.5); white=mat('Plaster_Cast','e9e4d8',.75); ink=mat('Ink','1d1a16',.6); brass=mat('Brass_Old','a5803f',.35,1); jar=mat('Glass_Jar','cfd8d2',.05,glass=True); paper=mat('Paper','ece4d0',.85); terra=mat('Terracotta','a65f3e',.85)
X,Y,Z=8.,10.,4.1
# ---- shell ----
box((X/2,Y/2,-.05),(X,Y,.1),floor,'Floor',bevel=0); box((X/2,Y/2,Z+.05),(X,Y,.1),plas,'Ceiling',bevel=0)
for y in(1.2,3.1,5.0,6.9,8.8): box((X/2,y,Z-.13),(X,.2,.26),beam,'Beam',bevel=.012)
def wall(a,b,holes,n):
    """vertical wall from a to b (inside on the left of a->b), with rectangular holes (s0,s1,z0,z1)"""
    a,b=Vector(a),Vector(b); L=(b-a).length; u=(b-a)/L; nrm=Vector((-u.y,u.x,0)); xs=sorted({0,L,*[h for q in holes for h in q[:2]]}); zs=sorted({0,1.15,Z,*[h for q in holes for h in q[2:]]})
    for z0,z1 in zip(zs,zs[1:]):
        for s0,s1 in zip(xs,xs[1:]):
            if any(h[0]<=(s0+s1)/2<=h[1] and h[2]<=(z0+z1)/2<=h[3] for h in holes): continue
            c=a+u*(s0+s1)/2-nrm*.14; box((c.x,c.y,(z0+z1)/2),(s1-s0,.28,z1-z0),dado if z1<=1.15 else plas,n,bevel=0,rot=(0,0,math.atan2(u.y,u.x)))
wins=[(.55,2.65),(2.95,5.05),(5.35,7.45)]; zb,zt=.95,3.72
wall((0,0,0),(X,0,0),[],'Wall_S'); wall((X,0,0),(X,Y,0),[],'Wall_E'); wall((X,Y,0),(0,Y,0),[(X-b,X-a,zb,zt) for a,b in wins],'Wall_N'); wall((0,Y,0),(0,0,0),[(Y-9.15,Y-8.05,0,2.25)],'Wall_W')
for a,b in wins:                                      # tall north-light windows
    w=b-a; c=(a+b)/2; box((c,Y+.02,zb-.03),(w+.12,.42,.05),frame,'Sill')
    for x in(a+.03,b-.03,c): box((x,Y+.1,(zb+zt)/2),(.07,.08,zt-zb),frame,'Win',bevel=.006)
    for z in(zb+.03,zt-.03,2.75): box((c,Y+.1,z),(w,.08,.07),frame,'Win',bevel=.006)
    for x in(a+w*.25,a+w*.75): box((x,Y+.1,(zb+zt)/2),(.028,.05,zt-zb),frame,'Win',bevel=0)
    for z in(1.4,1.85,2.3,3.2): box((c,Y+.1,z),(w,.05,.028),frame,'Win',bevel=0)
    quad(w,zt-zb,mat('Window_Glass',glass=True),(c,Y+.1,(zb+zt)/2),-pi/2,name='GLASS')
box((X/2,.01,.07),(X,.03,.14),frame,'Skirt'); box((X-.01,Y/2,.07),(.03,Y,.14),frame,'Skirt'); box((X/2,Y-.01,.07),(X,.03,.14),frame,'Skirt'); box((.01,4.0,.07),(.03,8.0,.14),frame,'Skirt'); box((.01,9.6,.07),(.03,.8,.14),frame,'Skirt')
for y0,y1 in((0,8.),(9.2,Y)): box((.008,(y0+y1)/2,1.16),(.03,y1-y0,.05),frame,'Rail')
box((X-.008,Y/2,1.16),(.03,Y,.05),frame,'Rail'); box((X/2,.008,1.16),(X,.03,.05),frame,'Rail')
bd=quad(30,13.2,mat('Backdrop',img='backdrop',e=1.15),(4,24,3.7),-pi/2,name='BACKDROP')
for s_ in(-1,1):                                       # mirrored copies, so the street carries on past the picture
    k=quad(30,13.2,mat('Backdrop'),(4+30*s_,24,3.7),-pi/2,name='BACKDROP')
    for u in k.data.uv_layers['UVMap'].data: u.uv=(1-u.uv[0],u.uv[1])
# door, hinged on its north side, opening away from the room
for y in(8.0,9.2): box((-.1,y,1.14),(.34,.1,2.28),frame,'DoorFrame')
box((-.1,8.6,2.31),(.34,1.3,.1),frame,'DoorFrame')
hinge=empty((-.03,9.15,0),0,'P_Door'); d=lambda l,s,m=pine,**k: box(l,s,m,'DOOR',hinge,**k)
d((-.02,-.55,1.11),(.045,1.08,2.2)); [d((.012,-.55,z),(.03,1.0,.14),beam) for z in(.25,1.1,1.95)]; cyl((.05,-1.0,1.08),.016,.06,brass,'DOOR',hinge,(0,pi/2,0)); box((.075,-.94,1.08),(.02,.15,.022),brass,'DOOR',hinge)
quad(1.36,2.4,mat('Door_Light','fff0d2',e=3.2),(-2.3,8.6,1.2),0,name='DOORGLOW')      # a short passage, bright at its far end
box((-1.29,8.6,-.02),(2.06,1.36,.04),mat('Studio_Floor'),'passage',bevel=0); box((-1.29,8.6,2.42),(2.06,1.36,.04),mat('Studio_Plaster'),'passage',bevel=0); [box((-1.29,y,1.2),(2.06,.04,2.44),mat('Studio_Plaster'),'passage',bevel=0) for y in(7.9,9.3)]
l=bpy.data.lights.new('p','AREA'); l.shape='RECTANGLE'; l.size=1.3; l.size_y=2.3; l.energy=30; l.color=(1,.9,.74); o=bpy.data.objects.new('p',l); C.objects.link(o); o.location=(-2.27,8.6,1.2); o.rotation_euler=(0,-pi/2,0)
# ---- stove, pipe, coal ----
st=empty((7.35,4.55,0),0,'stove'); cyl((0,0,.62),.23,.78,iron,'stove',st); cyl((0,0,1.03),.26,.05,iron,'stove',st,bevel=.01); cyl((0,0,.24),.27,.05,iron,'stove',st,bevel=.01); [cyl((.17*math.cos(a),.17*math.sin(a),.11),.02,.22,iron,'stove',st) for a in(.8,2.4,3.9,5.5)]
[cyl((0,0,z),.238,.02,iron,'stove',st) for z in(.45,.62,.8)]; box((-.225,0,.52),(.05,.2,.2),iron,'stove',st); quad(.13,.05,mat('Embers','ff7a22',e=6),(-.253,0,.47),pi,st)
tube([(7.35,4.55,1.05),(7.35,4.55,2.9),(7.36,4.55,3.02),(7.45,4.55,3.1),(8.05,4.55,3.1)],.065,iron,'pipe',res=5); cyl((7.2,5.15,.17),.15,.34,iron,'scuttle',r2=.19); random.seed(3)
for i in range(16): ball((7.2+random.uniform(-.1,.1),5.15+random.uniform(-.1,.1),.33+random.uniform(0,.05)),.04,ink,'coal',s=(1,.8,.7),seg=6)
# ---- furniture ----
def table(x,y,w,d,h=.78,rz=0,m=tbl):
    e=empty((x,y,0),rz,'table'); box((0,0,h-.025),(w,d,.05),m,'table',e,bevel=.008); box((0,d/2-.07,h-.1),(w-.16,.03,.1),beam,'table',e); box((0,-d/2+.07,h-.1),(w-.16,.03,.1),beam,'table',e)
    for sx in(-1,1):
        box((sx*(w/2-.08),0,h-.1),(.03,d-.16,.1),beam,'table',e); [box((sx*(w/2-.08),sy*(d/2-.08),(h-.05)/2),(.07,.07,h-.05),beam,'table',e,bevel=.006) for sy in(-1,1)]
    return e
def stool(x,y,rz=0,h=.47):
    e=empty((x,y,0),rz,'stool'); cyl((0,0,h),.17,.035,tbl,'stool',e,bevel=.008)
    for i in range(4): a=pi/4+i*pi/2; r=.13; tube([(r*.8*math.cos(a),r*.8*math.sin(a),h),(r*1.45*math.cos(a),r*1.45*math.sin(a),0)],.016,beam,'stool',e)
    tube([(.155*math.cos(pi/4+i*pi/2),.155*math.sin(pi/4+i*pi/2),.17) for i in range(4)],.009,beam,'stool',e,True); return e
def easel(x,y,face,w,h,art,z=1.0,main=False):
    e=empty((x,y,0),face,'easel'); t=.16
    for s in(-1,1): tube([(-.02,s*.32,0),(-.16,s*.07,1.95)],.017,beam,'easel',e)
    tube([(-.62,0,0),(-.15,0,1.8)],.017,beam,'easel',e); box((-.035,0,z-.03),(.09,.66,.03),beam,'easel',e); box((-.085,0,1.0),(.02,.52,.03),beam,'easel',e)
    b=empty((-.01,0,z+h/2),0,'board',e); b.rotation_euler=(0,-.1,0); box((-.016,0,0),(.022,w+.03,h+.03),pine,'easel',b); 
    if art: quad(w,h,mat('Art_'+art,img=art,r=.85),(.0,0,0),0,b)
    return b
table(1.75,5.6,1.9,.85); table(4.05,5.3,1.7,.95,.80); table(6.6,7.95,.8,1.7,.78); stool(1.2,6.35,.3); stool(2.4,4.85,.9); stool(4.9,6.15,.2); stool(4.95,9.25,.5); stool(3.1,6.25,1.1)
easel(2.35,8.35,-1.95,.62,.78,'study_2'); easel(6.7,1.75,2.35,.62,.78,'study_5')
# shelves on the south wall with jars, tools, boxes and casts
for z in(1.45,1.9): 
    box((2.0,.16,z),(2.6,.3,.03),pine,'shelf'); [box((x,.1,z-.09),(.03,.2,.16),beam,'shelf') for x in(.85,2.0,3.15)]
random.seed(8); x=.85
for i in range(7):
    r=random.uniform(.045,.065); h=random.uniform(.12,.2); lathe((x,.17,1.468),[(0,.002),(r,.002),(r,h*.8),(r*.7,h*.92),(r*.72,h)],jar,'GLASSJAR'); c=['8a4b2d','c49a3a','3f5d7c','7a7a72','a33b2c','d8d2c2','4c5a3f'][i]; cyl((x,.17,1.475+h*.3),r*.9,h*.55,mat('Pigment%d'%i,c,.95),'pig',v=18); x+=r*2+random.uniform(.05,.12)
for i,(w,d,h) in enumerate([(.3,.22,.12),(.24,.2,.17),(.34,.24,.08)]): box((1.0+i*.42,.17,1.918+h/2),(w,d,h),[pine,mat('Card','8c7753',.9),pine][i],'boxes',rot=(0,0,random.uniform(-.1,.1)))
ball((2.55,.17,2.02),.1,white,'cast'); cyl((2.85,.17,2.03),.09,.22,white,'cast',r2=0,smooth=True); box((2.95,.17,1.55),(.16,.16,.16),white,'cast',rot=(0,0,.4),bevel=.004)
for i,(xx,h) in enumerate([(4.15,1.0),(4.35,.8),(4.6,1.2)]): box((xx,.03,1.85-h/2+.3),(.045,.012,h),pine,'tsq'); box((xx,.035,2.15),(.3,.02,.05),pine,'tsq')
for i,xx in enumerate((5.3,5.65,6.0,6.35)): cyl((xx,.06,1.75),.012,.09,brass,'hook',rot=(pi/2,0,0))
def coat(x,c,l):
    e=empty((x,.13,1.72),0,'coat'); lathe((0,0,0),[(.03,.0),(.09,-.06),(.17,-.16),(.19,-.5),(.2+.03,-l),(.19,-l)],mat('Coat'+c,c,.95),'coat',e,20).scale=(1,.5,1)
coat(5.65,'3a3f45',1.05); coat(6.35,'5b4634',.95); lathe((5.3,.14,1.72),[(.0,.1),(.08,.1),(.1,.02),(.17,.0),(.17,-.008),(.09,.0)],mat('Hat','2c2926',.9),'hat',rot=(-.9,0,0))
# studies pinned on the east wall and works on the side table
for i,(y,z,s,k) in enumerate([(6.3,2.15,.52,1),(6.95,2.2,.5,3),(7.6,2.1,.54,4),(8.25,2.2,.48,2),(6.6,1.55,.4,5),(7.3,1.5,.42,2)]): quad(s,s*1.25,mat('Art_study_%d'%k,img='study_%d'%k,r=.85),(X-.006,y,z),pi,tilt=0).rotation_euler[1]=random.uniform(-.03,.03)
for i,(px,py) in enumerate([(6.82,7.3),(6.86,7.55),(6.84,8.62)]): lathe((px,py,.78),[(0,.003),(.05,.003),(.055,.13),(.05,.13),(.045,.01)],terra if i else iron,'pot'); [tube([(px,py,.8),(px+random.uniform(-.07,.07),py+random.uniform(-.07,.07),1.02+random.uniform(0,.1))],.005,pine,'brush') for _ in range(6)]
for i in range(6): box((6.78+random.uniform(-.03,.03),8.1+random.uniform(-.03,.03),.784+i*.003),(.3,.5,.002),paper,'sheet',bevel=0,rot=(0,0,random.uniform(-.15,.15)))
lathe((1.35,5.75,.78),[(0,.003),(.05,.003),(.055,.13),(.05,.13),(.045,.01)],terra,'pot'); [tube([(1.35,5.75,.8),(1.35+random.uniform(-.07,.07),5.75+random.uniform(-.07,.07),1.03)],.005,pine,'brush') for _ in range(5)]; box((1.0,5.5,.785),(.4,.52,.008),paper,'sheet',bevel=0,rot=(0,0,.2))
# hanging lamps
for i,(x,y) in enumerate([(4.05,5.3),(1.75,5.6),(6.6,7.7)]):
    lathe((x,y,2.35),[(.02,.09),(.055,.09),(.205,-.004),(.21,.0),(.06,.1),(.05,.16),(.03,.17)],mat('Enamel_Green','2f4a3c',.3),'lamp'); tube([(x,y,2.5),(x,y,Z-.02 if abs(y-5)>.12 else 3.85)],.004,ink,'cord',res=1); ball((x,y,2.4),.032,mat('Bulb','ffd9a0',e=22),'BULB',seg=12)
    l=bpy.data.lights.new('l','POINT'); l.energy=26; l.color=(1,.72,.42); l.shadow_soft_size=.05; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=(x,y,2.33)
# ---- the five objects, and the piece to make ----
piv={}
def dyn(name,loc,rz=0): e=empty(loc,rz,'P_'+name); piv[name]=e; return e
piv['Door']=hinge
#  1 the programme, a folded booklet on a wall stand
box((.05,3.0,1.42),(.06,.78,.03),beam,'stand'); box((.02,3.0,1.72),(.02,.86,.66),pine,'stand'); quad(.42,.58,mat('Art_programme_page',img='programme_page',r=.85),(.045,3.0,1.73),0)
p=dyn('Programme',(.052,3.0-.21,1.73)); quad(.42,.58,mat('Art_programme_cover',img='programme_cover',r=.85),(.004,.21,0),0,p); box((-.0,.21,0),(.004,.42,.58),paper,'cover',p,bevel=0)
#  2 the path through the school
box((.012,5.2,1.86),(.024,1.38,.94),ink,'frame'); quad(1.32,.88,mat('Art_timetable',img='timetable',r=.85),(.027,5.2,1.86),0)
k=1.32/1440
for i in range(5):
    x0,y0=70+i*262,690-i*112; hh=860-y0; p=dyn('Step_%d'%(i+1),(.031,5.2-.66+(x0+123)*k,1.86+.44-(y0+hh/2)*k)); quad(246*k,hh*k,mat('Step%d'%(i+1),img='timetable_step%d'%(i+1),e=1.0),(0,0,0),0,p)
#  3 the material box
bx=empty((1.95,5.45,.78),.12,'box'); box((0,0,.01),(.52,.36,.02),pine,'mb',bx); [box((0,s*.17,.075),(.52,.02,.13),pine,'mb',bx) for s in(-1,1)]; [box((s*.25,0,.075),(.02,.36,.13),pine,'mb',bx) for s in(-1,1)]; box((0,0,.06),(.012,.33,.09),pine,'mb',bx)
def at(n,l): v=Matrix.Translation(bx.location)@Matrix.Rotation(.12,4,'Z')@Vector(l); return dyn(n,v)
p=at('Mat_Wood',(-.17,.08,.09)); box((0,0,0),(.11,.07,.06),mat('Bark'),'mw',p,bevel=.01)
p=at('Mat_Wire',(-.13,-.08,.1)); tube([(.055*math.cos(t*.42)*(1-.002*t),.055*math.sin(t*.42)*(1-.002*t),-.03+t*.0011+.008*math.sin(t*1.7)) for t in range(75)],.0022,mat('Steel_Plate'),'mwi',p)
p=at('Mat_Glass',(.05,.08,.09)); box((0,0,0),(.09,.012,.1),mat('Glass_Green','7fa693',.04,coat=1),'mg',p,bevel=.002,rot=(.15,0,.3))
p=at('Mat_Wool',(.17,.06,.1)); ball((0,0,0),.052,mat('Wool_Ochre'),'mwo',p); [tube([(.053*math.cos(a)*math.cos(q),.053*math.sin(a)*math.cos(q)*math.cos(j)-.053*math.sin(q)*math.sin(j),.053*math.sin(a)*math.cos(q)*math.sin(j)+.053*math.sin(q)*math.cos(j)) for a in [2*pi*n/22 for n in range(22)]],.0028,mat('Wool_Ochre'),'mwo',p,True,1) for j in(0,.7,1.4,2.1) for q in(-.25,0,.25)]
p=at('Mat_Fur',(.12,-.08,.08)); ball((0,0,0),.07,mat('Fur'),'mf',p,(1.1,.75,.35))
#  4 light and dark, on the easel: five loose layers
b=easel(5.55,7.25,-2.0,.69,.92,None,.95); bpy.context.view_layer.update(); tones=b.matrix_world.copy()
for i in range(5):
    e=dyn('Tone_%d'%(i+1),b.matrix_world@Vector((.003+.002*i,0,0))); e.rotation_mode='QUATERNION'; e.rotation_quaternion=b.matrix_world.to_quaternion(); quad(.69,.92,mat('Tone%d'%(i+1),img='tone_%d'%(i+1),r=.85,alpha=i>0),(0,0,0),0,e)
#  5 three plaster shapes on a shelf, east wall
box((X-.13,2.75,1.24),(.26,1.75,.04),pine,'sh'); [box((X-.08,y,1.15),(.16,.03,.15),beam,'sh') for y in(2.1,3.4)]
def prism(pts,d):
    def f(b): vs=[b.verts.new((0,y,z)) for y,z in pts]; fc=b.faces.new(vs); r=bmesh.ops.extrude_face_region(b,geom=[fc]); bmesh.ops.translate(b,vec=(d,0,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    return bm(f)
for n,y,pts in[('Shape_Triangle',3.32,[(-.2,-.17),(.2,-.17),(0,.19)]),('Shape_Square',2.75,[(-.165,-.165),(.165,-.165),(.165,.165),(-.165,.165)]),('Shape_Circle',2.18,[(.185*math.cos(2*pi*i/56),.185*math.sin(2*pi*i/56)) for i in range(56)])]:
    z=1.26+max(-q[1] for q in pts); p=dyn(n,(X-.12,y,z)); new(prism(pts,.05),mat(n+'_M','e9e4d8',.75),n,(-.025,0,0),(0,0,0),p,bevel=.005,smooth=False)
#  the contrast study: an upright frame with six places, six scraps in front
fr=dyn('Frame',(4.05,5.52,1.06),-pi/2); fr.rotation_euler=(0,-.16,-pi/2); [box((0,s*.335,0),(.035,.03,.5),beam,'fr',fr) for s in(-1,1)]; [box((0,0,s*.235),(.035,.7,.03),beam,'fr',fr) for s in(-1,1)]; box((-.012,0,0),(.012,.66,.46),paper,'fr',fr); [box((.002,s,0),(.012,.012,.44),beam,'fr',fr) for s in(-.112,.112)]; box((.002,0,0),(.012,.64,.012),beam,'fr',fr); box((-.14,0,-.17),(.26,.04,.03),beam,'fr',fr); bpy.context.view_layer.update()
slots=[fr.matrix_world@Vector((.014,y,z)) for y in(-.224,0,.224) for z in(.112,-.112)]
SC=[('Scrap_Rough','Bark',.02),('Scrap_Smooth','Glass_Blue',.012),('Scrap_Hard','Steel_Plate',.008),('Scrap_Soft','Felt_Grey',.022),('Scrap_Light','PaperW',.004),('Scrap_Dark','Cloth_Black',.008)]; mat('Glass_Blue','6f93a8',.05,coat=1); mat('PaperW','f6f2e8',.8)
for i,j in enumerate([0,3,4,1,2,5]):
    n,m,t=SC[j]; p=dyn(n,(3.48+i*.228,5.06+.03*math.sin(i*2.2),.80+t/2+.002)); w=.17; box((0,0,0),(w,w,t),mat(m),n,p,bevel=min(.006,t*.3),rot=(0,0,.12*math.sin(i*3.1)))
#  a plaster form and a hand lamp: light makes the form
box((3.75,7.95,.52),(.34,.34,1.04),pine,'plinth',bevel=.008); box((3.75,7.95,1.05),(.40,.40,.03),beam,'plinth',bevel=.006); p=dyn('Cast',(3.75,7.95,1.065)); mt_=mat('Plaster_Form','eee9dd',.82)
def form(b):
    n,m_=72,44; R0=[]
    for j in range(m_+1):
        t=pi*j/m_; row=[]
        for i in range(n):
            a=2*pi*i/n; tw=a*3+2.6*math.cos(t)+.0; g=.5+.5*math.cos(tw); r=(.150-.045*(1-g)**1.6*math.sin(t)); row.append(b.verts.new((r*math.sin(t)*math.cos(a),r*math.sin(t)*math.sin(a),.21-.205*math.cos(t)*1.0)))
        R0.append(row)
    for A_,B_ in zip(R0,R0[1:]):
        for i in range(n): b.faces.new((A_[i],A_[(i+1)%n],B_[(i+1)%n],B_[i]))
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces)
new(bm(form),mt_,'form',(0,0,.0),(0,0,0),p,True); lathe((0,0,0),[(.02,0),(.09,0),(.088,.018),(.02,.02)],mt_,'form',p)
box((3.18,7.95,.36),(.26,.26,.72),pine,'lampstand',bevel=.008); p=dyn('HandLamp',(3.18,7.95,.84)); lathe((0,0,0),[(.012,.10),(.034,.10),(.085,-.01),(.088,-.008),(.038,.106),(.03,.125),(.012,.13)],mat('Enamel_Green'),'hl',p); cyl((0,0,.17),.014,.10,beam,'hl',p,v=16); ball((0,0,.03),.026,mat('Lamp_Bulb','ffd9a0',e=9),'hl',p,seg=12); tube([(0,0,.22),(.0,.02,.245),(.0,.045,.24)],.005,brass,'hl',p)
#  find the strongest contrast: three pairs on the side table, and a hook for finished work on the west wall
for i,(ma,mb) in enumerate((('Felt_Grey','Wool_Ochre'),('PaperW','Cloth_Black'),('Studio_Pine','Bark'))):
    p=dyn('Pair_%d'%(i+1),(6.44,7.42+i*.42,.895)); p.rotation_euler=(0,-.22,pi); box((0,0,0),(.014,.34,.21),beam,'pb',p,bevel=.003); [box((.012,s_*.081,0),(.012,.15,.17),mat(m_),'pb',p,bevel=.002) for s_,m_ in((-1,ma),(1,mb))]; box((-.045,0,-.07),(.09,.05,.05),beam,'pb',p,rot=(0,.22,0))
cyl((.03,6.9,1.905),.006,.06,brass,'hook2',rot=(0,pi/2,0)); ball((.062,6.9,1.905),.011,brass,'hook2',seg=10)
#  small ledge that explains nothing: chairs, rug of paper scraps
for i in range(10): box((random.uniform(2.8,5.4),random.uniform(3.9,4.5),.003),(random.uniform(.04,.12),random.uniform(.04,.1),.001),[paper,ink,mat('ScrapRed','b23a2e',.8)][i%3],'bits',bevel=0,rot=(0,0,random.uniform(0,6)))
# ---- light: a pale winter sky to the north ----
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
for a,b in wins:
    l=bpy.data.lights.new('sky','AREA'); l.shape='RECTANGLE'; l.size=b-a; l.size_y=zt-zb; l.energy=260; l.color=(.82,.91,1); o=bpy.data.objects.new('sky',l); C.objects.link(o); o.location=((a+b)/2,Y+.32,(zb+zt)/2); o.rotation_euler=(-pi/2-.0,0,0); o.visible_camera=False
bpy.context.view_layer.update()
# ---- finish: evaluate, uv, group ----
if '--backs' in sys.argv:                              # which surfaces would vanish in the headset because they face away?
    from collections import Counter; k=Counter(); g_=bpy.context.evaluated_depsgraph_get(); random.seed(3)
    for _ in range(60000):
        d=Vector([random.gauss(0,1) for _ in range(3)]).normalized(); h,p_,n_,f_,o_,m_=S.ray_cast(g_,Vector((random.uniform(.6,7.4),random.uniform(.6,9.4),random.uniform(1.0,1.9))),d)
        if h and n_.dot(d)>0: k[(o_.name,o_.data.materials[0].name)]+=1
    print('backs',k.most_common(20)); sys.exit()
dg=bpy.context.evaluated_depsgraph_get(); geo=[o for o in C.objects if o.type in('MESH','CURVE')]
def tex_uv(m,q):
    ensure_uv(m); uv=m.uv_layers['UVMap'].data
    for p in m.polygons:
        k=m.materials[p.material_index].name; s=SIZE.get(k)
        if not s: continue
        a=max(range(3),key=lambda i:abs(p.normal[i])); long_x=q[0]>=q[1]
        for li in p.loop_indices:
            c=m.vertices[m.loops[li].vertex_index].co; u,v=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y))
            if k in('Studio_Beam','Studio_Pine','Studio_Table') and ((a==2 and not long_x) or (a!=2 and q[2]>max(q[0],q[1]))): u,v=v,u
            uv[li].uv=(u/s,v/s)
top={}
for n,e in piv.items(): top[e]=n
dynp={}; stat=[]; other={}
for o in geo:
    r=o
    while r.parent and r not in top: r=r.parent
    m=world_mesh(o,dg); q=[max(v.co[i] for v in m.vertices)-min(v.co[i] for v in m.vertices) for i in range(3)]
    if 'fit' in o.data: ensure_uv(m)
    else: tex_uv(m,q)
    x=link(m,o.name,W)
    if r in top: dynp.setdefault(top[r],[]).append(x)
    elif material_info(m.materials[0])['kind'] in('glass','unlit'): other.setdefault('Glass' if material_info(m.materials[0])['kind']=='glass' else 'Plain',[]).append(x)
    else: stat.append(x)
for o in geo: o.hide_render=True
P={n:Matrix.Translation(e.matrix_world.translation) if not n.startswith(('Tone','Frame','Pair')) else e.matrix_world.copy() for n,e in piv.items()}
made={n:join(v,n) for n,v in dynp.items()}; oth={n:join(v,n) for n,v in other.items()}
if view:
    if 'Glass' in oth: oth['Glass'].hide_render=True
    V=dict(cast=((3.6,6.7,1.55),(3.6,7.95,1.1),30),pairs=((5.5,7.95,1.55),(6.6,7.85,.9),24),room=((4.0,.7,1.65),(4.0,7,1.35),17),west=((4.2,3.9,1.6),(0,4.4,1.6),20),table=((4.05,3.7,1.65),(4.05,5.5,.95),28),east=((4.6,4.0,1.6),(8,3.6,1.5),20),door=((5,5.2,1.6),(0,8.4,1.3),20))
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.3; S.cycles.samples=16; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=800,500; S.render.image_settings.file_format='JPEG'
    for n in view[0][7:].split(','):
        l,t,f=V[n]; c=bpy.data.cameras.new(n); c.lens=f; c.clip_start=.03; o=bpy.data.objects.new(n,c); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); S.camera=o; S.render.filepath=f'{OUT}/st_{n}.jpg'; bpy.ops.render.render(write_still=True)
    sys.exit()
views=[(x,y,z) for x in(.5,2.2,4,5.8,7.4) for y in(.6,3,5,6.6,8.4,9.5) for z in(.4,1.6,2.2)]
st_=join(stat,'Studio'); seen,hid=visible_split([st_],views,W); bpy.data.objects.remove(st_); o=seen[0]; R=Room('Bauhaus1'); q=lambda a,b:b if fast else a
glow=[x for n,x in oth.items() if n=='Glass']; [setattr(x,'hide_render',True) for x in glow]; unwrap(o,.0025)
if not geom:
    panorama('Bauhaus1',(4.0,4.6,1.6),q(64,16)); mt=bpy.data.materials['Steel_Plate'].node_tree.nodes['Principled BSDF']; [setattr(M[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'],'default_value',0) for k in('Steel_Plate','Brass_Old')]
    [setattr(x,'hide_render',True) for x in made.values()]     # things that move must not leave dark patches behind
    bake(o,q(2048,512),q(72,16),'Bauhaus1_a'); [setattr(M[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'],'default_value',1) for k in('Steel_Plate','Brass_Old')]
R.add(o,lightmap='Bauhaus1_a',name='Static_a'); [R.add(x,name=n) for n,x in oth.items()]
for n,x in made.items():
    [setattr(y,'hide_render',True) for y in made.values()]; x.hide_render=False; bake_ao(x)
    R.add(x,P[n],name=n)
R.point('Spawn',(4.0,1.5,0),pi/2); R.point('Programme',(.05,3.0,1.73),0); R.point('Timetable',(.04,5.2,1.86),0); R.point('MaterialBox',(1.95,5.45,.95),-pi/2); R.point('Tones',tones.translation,-2.0); R.point('Shapes',(X-.12,2.75,1.45),pi); R.point('Make',(4.05,5.4,1.06),-pi/2); R.point('Door',(.0,8.6,1.2),0); R.point('Wall',(.045,6.9,1.62),0); R.point('Cast',(3.75,7.95,1.28),-pi/2); R.point('Pairs',(6.44,7.84,.9),pi); R.point('Lamp',(3.18,7.95,.84),-pi/2)
for i,s in enumerate(slots): R.point('Slot_%d'%(i+1),s,-pi/2,tilt=round(math.degrees(.16),1))
R.save(floor=[dict(min=u3((.4,.45,0)),max=u3((7.6,9.6,0)))],block=[dict(pos=u3((x,y,0)),r=r) for x,y,r in[(7.35,4.55,.5),(2.35,8.35,.55),(6.7,1.75,.5),(5.55,7.25,.5),(1.2,6.35,.3),(2.4,4.85,.3),(4.9,6.15,.3),(4.95,9.25,.3),(3.75,7.95,.34),(3.1,6.25,.3)]],blockBoxes=[dict(min=u3((x-w/2-.18,y-d/2-.18,0)),max=u3((x+w/2+.18,y+d/2+.18,1))) for x,y,w,d in[(1.75,5.6,1.9,.85),(4.05,5.3,1.7,.95),(6.6,7.95,.8,1.7)]],exposure=2**.3,ambient=1.2)
