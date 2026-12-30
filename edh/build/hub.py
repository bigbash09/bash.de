"""Headset assets for the gallery hub.  python hub.py [--fast]"""
import os, sys, math
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','preview'),os.path.dirname(os.path.abspath(__file__))]
import hub_scene as hs, bpy
from edhlib import *
fast='--fast' in sys.argv; only=next((a[7:] for a in sys.argv if a.startswith('--only=')),'abcd'); S=bpy.context.scene; cycles(); q=(lambda a,b:b if fast else a)
if 'Pedestals' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Pedestals'])
for c in bpy.data.curves: 
    if c.name.startswith('txt'): c.resolution_u=5; c.bevel_resolution=3
    elif c.bevel_depth>0: c.bevel_resolution=3
for o in list(hs.T.children): bpy.data.objects.remove(o)        # the title is made by letters.py
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
W=bpy.data.collections.new('EXPORT'); S.collection.children.link(W)
def under(o,p):
    while o: 
        if o is p: return True
        o=o.parent
    return False
# ---- find the moving things ----
arts={}                                              # pedestal key -> pivot empty
for k,i in zip(['Africa','MiddleEast','Asia','WesternEurope','EasternEurope','TheAmericas'],range(6)):
    x,y,f=hs.pos(i); e=[o for o in hs.C.objects if o.type=='EMPTY' and o.parent and o.matrix_world.translation.z>.8 and (o.matrix_world.translation.xy-Vector((x,y))).length<.05 and o.parent.parent is None]; assert len(e)==1,(k,e); arts[k]=e[0]
geo=[o for o in S.objects if o.type in('MESH','CURVE','FONT') and not o.hide_render]; dyn={}
for o in geo:
    if under(o,hs.gl): dyn.setdefault('Globe',[]).append(o)
    else:
        for k,e in arts.items():
            if under(o,e): dyn.setdefault('Artifact_'+k,[]).append(o)
D=[o for v in dyn.values() for o in v]; static=[o for o in geo if o not in D]
piv={'Globe':Matrix.Translation(hs.gl.matrix_world.translation)}
for k,e in arts.items(): piv['Artifact_'+k]=Matrix.Translation(e.matrix_world.translation)
made={}
for n,objs in dyn.items():
    parts=[]
    for o in objs: m=world_mesh(o,dg); ensure_uv(m); parts.append(link(m,n,W))
    made[n]=join(parts,n)
    if n not in piv: piv[n]=Matrix.Translation(sum((Vector(c) for c in made[n].bound_box),Vector())/8)
# ---- the floating title: centred behind the pedestals, every letter its own size ----
LT=np.load(os.path.join(OUT,'letters.npz')); TX=9.75; TY=6.0; CANDY=['ff7d6c','ffd966','6cce8f','6ba4f6','50d0be','ffac70']; tm=[hs.mat('title%d'%i,hs.hexc(c),.2,coat=1) for i,c in enumerate(CANDY)]
for i in range(25):
    v,n,f,c=(LT[f'{k}{i}'] for k in 'vnfc'); me=bpy.data.meshes.new('L'); me.from_pydata(np.c_[v[:,2]+TX,v[:,0]+c[0]+TY,v[:,1]+c[1]].tolist(),[],f.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(n[:,[2,0,1]].tolist()); me.materials.append(tm[[0,1,2,3,4,5][(i if i<12 else i-12 if i<18 else i-18)%6]]); ensure_uv(me); k='Letter_%02d'%i; made[k]=link(me,k,W); piv[k]=Matrix.Translation((TX,c[0]+TY,c[1]))
# ---- the still things, by lightmap ----
col=lambda o:o.users_collection[0].name
grp=dict(G_Ceiling_Structure='b',G_Track_Lighting='b',G_HVAC='b',C_Shell='c',C_Floor='c',C_Ceiling='c',C_Doors='c',C_Fixtures='c',Context='d'); parts={k:[] for k in 'abcd'}
for o in static:
    m=world_mesh(o,dg); ensure_uv(m)
    if o.name.startswith('Metal_Deck'): m.flip_normals()     # modelled facing the roof; the headset only draws front sides
    parts[grp.get(col(o),'a')].append(link(m,o.name,W))
for o in geo: o.hide_render=True; o.hide_viewport=True
views=[(x+.13*(i%3),y,z) for i,(x,y,z) in enumerate((x,y,z) for x in(.5,3,6,9,12,15,18,20.4) for y in(.5,3.2,6,9,11.5) for z in(.35,1.6,2.3))]
plain=[]; R=Room('Hub'); keep={}
def is_plain(m): return material_info(m)['kind'] in('glass','unlit')
for g,objs in parts.items():
    o=join(objs,'Hub_'+g); 
    # glass and glowing surfaces need no lightmap
    b=bmesh.new(); b.from_mesh(o.data); idx={i for i,m in enumerate(o.data.materials) if m and is_plain(m)}
    if any(f.material_index in idx for f in b.faces):
        p=link(o.data.copy(),'Plain_'+g,W); bb=bmesh.new(); bb.from_mesh(p.data); bmesh.ops.delete(bb,geom=[f for f in bb.faces if f.material_index not in idx],context='FACES'); bb.to_mesh(p.data); plain.append(p)
        bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in idx],context='FACES'); b.to_mesh(o.data)
    b.free(); keep[g]=o
seen,hid=visible_split(list(keep.values()),views,W); [bpy.data.objects.remove(o) for o in keep.values()]
glass=[]
for p in plain:
    kinds={material_info(m)['kind'] for m in p.data.materials if m and any(f.material_index==i for f in p.data.polygons for i in [p.data.materials.find(m.name)])}
    if 'glass' in kinds:                              # separate glass so daylight is not blocked while baking
        b=bmesh.new(); b.from_mesh(p.data); g=link(p.data.copy(),'Glass',W); gi={i for i,m in enumerate(p.data.materials) if m and material_info(m)['kind']=='glass'}
        bb=bmesh.new(); bb.from_mesh(g.data); bmesh.ops.delete(bb,geom=[f for f in bb.faces if f.material_index not in gi],context='FACES'); bb.to_mesh(g.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in gi],context='FACES'); b.to_mesh(p.data); g.hide_render=True; glass.append(g)
size=dict(a=q(2048,512),b=q(2048,512),c=q(1024,256),d=q(512,128)); samp=dict(a=q(72,16),b=q(36,12),c=q(64,16),d=q(48,8))
if not '--geometry' in sys.argv:
    metal=[]
    for m in bpy.data.materials:                      # metals have no diffuse light of their own: bake them as plain surfaces
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    metal.append((m,n,n.inputs['Metallic'].default_value,[l.from_socket for l in n.inputs['Metallic'].links]))
    if only=='abcd': panorama('Hub',(12.0,6.0,1.6),q(64,16))
    for m,n,v,ls in metal:
        [m.node_tree.links.remove(l) for l in list(n.inputs['Metallic'].links)]; n.inputs['Metallic'].default_value=0
for n,o in made.items():                           # the letters move about, so they must not leave shadows behind
    if n.startswith('Letter'): o.hide_render=True
for o in seen:
    g=o.name.split('_')[1][0]; unwrap(o,{'a':.0035,'b':.0012,'c':.004,'d':.01}[g])
    if '--geometry' not in sys.argv and g in only: bake(o,size[g],samp[g],'Hub_'+g)
    R.add(o,lightmap='Hub_'+g,name='Static_'+g)
if '--geometry' not in sys.argv:
    for m,n,v,ls in metal:
        n.inputs['Metallic'].default_value=v; [m.node_tree.links.new(s,n.inputs['Metallic']) for s in ls]
for p in plain:
    if p.data.polygons: R.add(p,name=p.name)
for g in glass: R.add(g,name=g.name)
for n,o in made.items():
    [setattr(x,'hide_render',True) for x in made.values()]; o.hide_render=False
    bake_ao(o); R.add(o,piv[n],name=n)
for i,(k,e) in enumerate(arts.items()): x,y,f=hs.pos(i); R.point('Pedestal_'+k,(x,y,0),f)
PINS=dict(bauhaus=(50.98,11.33),swiss=(47.37,8.54),cuneiform=(31.32,45.64),adinkra=(6.7,-1.6),hieroglyphs=(29.87,31.22),constructivism=(55.75,37.6),type=(36.64,127.49),maya=(17,-89.6))
for k,(la,lo) in PINS.items(): R.point('Pin_'+k,hs.gl.matrix_world@hs.sph(la,lo,hs.R+(.13 if k=='bauhaus' else .07)),0)
a_=math.radians(27); R.point('Study',(hs.ax-hs.AR*math.cos(a_),hs.ay+hs.AR*math.sin(a_),0),-a_)
R.point('Spawn',(19.7,6.2,0),math.pi); R.point('Welcome',(17.62,7.55,1.5),math.atan2(6.2-7.55,19.7-17.62)); R.point('GlobeCentre',(hs.gx,hs.gy,hs.gz),0); R.point('Return',(12.75,7.0,0),math.pi+.25); b_=math.radians(-49); R.point('Cloth',(hs.ax-hs.AR*math.cos(b_),hs.ay+hs.AR*math.sin(b_),0),-b_); R.point('Compare',(11.75,5.95,0),0)
floor=[dict(min=u3((.45,.45,0)),max=u3((20.6,11.6,0)))]; block=[dict(pos=u3((*hs.pos(i)[:2],0)),r=.62) for i in range(6)]+[dict(pos=u3((hs.gx,hs.gy,0)),r=.72),*[dict(pos=u3((hs.ax-hs.AR*math.cos(q_),hs.ay+hs.AR*math.sin(q_),0)),r=.4) for q_ in(a_,b_)]]
boxes0=[dict(min=u3((9.35,3.2,0)),max=u3((10.15,8.8,3)))]; part=[o for o in S.objects if o.name.startswith(('Movable_Wall_Panels','Reception_Counter_Base'))]; boxes=boxes0
for o in part: c=[o.matrix_world@Vector(v) for v in o.bound_box]; boxes.append(dict(min=u3([min(v[i] for v in c)-.35 for i in range(3)]),max=u3([max(v[i] for v in c)+.35 for i in range(3)])))
R.save(extra={'globe':dict(coat=.6),**{'title%d'%i:dict(color=[round(int(c[k:k+2],16)/255*1.25,4) for k in(0,2,4)]) for i,c in enumerate(CANDY)}},floor=floor,block=block,blockBoxes=boxes,exposure=2**.35,ambient=1.0)
