"""Shared pieces for the two Adinkra rooms: materials, simple shapes, Asante houses, trees, cloth, signs, and the export."""
import sys, os, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from edhlib import *
fast='--fast' in sys.argv; geom='--geometry' in sys.argv; view=[a for a in sys.argv if a.startswith('--view=')]; pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; cycles(6)
C=bpy.data.collections.new('ST'); S.collection.children.link(C); W=bpy.data.collections.new('EXPORT'); S.collection.children.link(W)
TX=os.path.join(OUT,'africa_tex'); ST=os.path.join(OUT,'studio_tex'); GL=os.path.join(HERE,'..','design','glyph')
SIZE=dict(Earth_Yard=3.2,Clay_Red=2.,Clay_White=2.,Mud_Wall=2.4,Floor_Red=2.4,Relief_White=1.5,Relief_Red=1.5,Thatch=1.1,Wood_Odum=1.,Wood_Pale=.8,Cane=.4,Palm_Bark=.9,Calabash=.5,Raffia_Mat=.7,Cotton_White=.5,Cotton_Russet=.5,Rag_Pad=.5,Iron_Black=1.)
LONG={'Wood_Odum','Wood_Pale','Cane'}
def hexc(h): f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92; return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))
M={}
def mat(n,c='cccccc',r=.5,m=0,e=0,img=None,coat=0,alpha=False):
    if n in M: return M[n]
    k=bpy.data.materials.new(n); k.use_nodes=True; nt=k.node_tree; i=nt.nodes['Principled BSDF'].inputs; i['Base Color'].default_value=(*hexc(c),1); i['Roughness'].default_value=r; i['Metallic'].default_value=m; i['Coat Weight'].default_value=coat; M[n]=k
    def tx(p,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name=cs; return t
    if n in SIZE:
        d=TX if os.path.exists(f'{TX}/{n}_BaseColor.jpg') else ST; nt.links.new(tx(f'{d}/{n}_BaseColor.jpg','sRGB').outputs[0],i['Base Color']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx(f'{d}/{n}_Normal.png','Non-Color').outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],i['Normal']); nt.links.new(tx(f'{d}/{n}_Roughness.jpg','Non-Color').outputs[0],i['Roughness'])
    elif img:
        t=tx(f'{TX}/{img}','sRGB')
        if e: i['Base Color'].default_value=(0,0,0,1); nt.links.new(t.outputs[0],i['Emission Color']); i['Emission Strength'].default_value=e
        else: nt.links.new(t.outputs[0],i['Base Color'])
        if alpha: nt.links.new(t.outputs[1],i['Alpha'])
    elif e: i['Emission Color'].default_value=(*hexc(c),1); i['Emission Strength'].default_value=e
    return k
def new(me,m,name='o',loc=(0,0,0),rot=(0,0,0),parent=None,smooth=False,bevel=0,seg=2):
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=parent; me.materials.append(m) if m else None
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def bm(f): b=bmesh.new(); f(b); me=bpy.data.meshes.new('m'); b.to_mesh(me); b.free(); return me
def box(l,s,m,name='box',parent=None,bevel=.004,rot=(0,0,0)):
    def f(b): bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=s,verts=b.verts)
    return new(bm(f),m,name,l,rot,parent,bevel=bevel)
def cyl(l,r,d,m,name='cyl',parent=None,rot=(0,0,0),r2=None,v=20,bevel=0,smooth=True):
    def f(b): bmesh.ops.create_cone(b,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=d)
    o=new(bm(f),m,name,l,rot,parent,bevel=bevel)
    for p in o.data.polygons: p.use_smooth=smooth and abs(p.normal.z)<.9
    return o
def ball(l,r,m,name='ball',parent=None,s=(1,1,1),seg=16,rot=(0,0,0)):
    def f(b): bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=max(seg//2,4),radius=r); bmesh.ops.scale(b,vec=s,verts=b.verts)
    return new(bm(f),m,name,l,rot,parent,True)
def lathe(l,prof,m,name='lathe',parent=None,v=28,rot=(0,0,0),uv=False):
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(prof,prof[1:]+prof[:1]))<0 or (len(prof)==2 and prof[1][0]>prof[0][0]): prof=prof[::-1]      # a flat disc (dye, water) looks up
    me=bm(lambda b:[b.faces.new((a[i],a[(i+1)%v],c[(i+1)%v],c[i])) for R in [[[b.verts.new((r*math.cos(2*pi*i/v),r*math.sin(2*pi*i/v),z)) for i in range(v)] for r,z in prof]] for a,c in zip(R,R[1:]) for i in range(v)])
    return new(me,m,name,l,rot,parent,True)
def tube(pts,r,m,name='tube',parent=None,cyc=False,res=2,rad=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); cu.use_fill_caps=True
    for i,(q,p) in enumerate(zip(s.points,pts)): q.co=(*p,1); q.radius=rad[i] if rad else 1
    s.use_smooth=True; s.use_cyclic_u=cyc; o=bpy.data.objects.new(name,cu); C.objects.link(o); cu.materials.append(m); o.parent=parent; return o
def quad(w,h,m,l,face,parent=None,tilt=0,name='quad'):
    me=bpy.data.meshes.new('q'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=u
    me['fit']=1; return new(me,m,name,l,(-tilt,0,face+pi/2),parent)
def empty(l,rz=0,name='e',parent=None): o=bpy.data.objects.new(name,None); C.objects.link(o); o.location=l; o.rotation_euler=(0,0,rz); o.parent=parent; return o
def sheet(P,nu,nv,m,name='sheet',parent=None,loc=(0,0,0),rot=(0,0,0),uv=None,both=True,fit=True):
    """a surface from a function P(u,v); drawn from both sides"""
    vs=[P(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; n=len(vs); me=bpy.data.meshes.new('s')
    if both: eps=.0012; t=bpy.data.meshes.new('t'); t.from_pydata(vs,[],f); vs=vs+[tuple(Vector(v)-t.vertices[i].normal*eps) for i,v in enumerate(vs)]; f=f+[tuple(n+i for i in reversed(q)) for q in f]; bpy.data.meshes.remove(t)
    me.from_pydata(vs,[],f)
    if fit:
        L=me.uv_layers.new(name='UVMap').data; uv=uv or (lambda u,v:(u,v)); T=[uv(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]*2
        for l in me.loops: L[l.index].uv=T[l.vertex_index]
        me['fit']=1
    return new(me,m,name,loc,rot,parent,True)
_g={}
def sign(n,size,depth,m,name='sign',parent=None,loc=(0,0,0),rot=(0,0,0)):
    """a sign as a raised shape, centred, facing local +Z"""
    if n not in _g:
        b=set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=f'{GL}/{n}.svg'); cu=[o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); ms=[]
        for c in cu: c.data.dimensions='2D'; c.data.fill_mode='BOTH'; c.data.resolution_u=4
        bb=[c.matrix_world@Vector(p) for c in cu for p in c.bound_box]; lo=Vector([min(p[i] for p in bb) for i in range(3)]); hi=Vector([max(p[i] for p in bb) for i in range(3)]); k=1/max(hi.x-lo.x,hi.y-lo.y); mid=(lo+hi)/2
        for c in cu: c.data.extrude=.5; c.data.materials.clear()
        dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
        for c in cu:
            me=bpy.data.meshes.new_from_object(c.evaluated_get(dg)); o=len(V)
            for v in me.vertices: p=c.matrix_world@Vector((v.co.x,v.co.y,0)); V.append(((p.x-mid.x)*k,(p.y-mid.y)*k,1. if v.co.z>0 else 0.))
            F+=[tuple(o+i for i in p.vertices) for p in me.polygons]
        for c in cu: bpy.data.objects.remove(c)
        _g[n]=(V,F)
    V,F=_g[n]; me=bpy.data.meshes.new('g'); me.from_pydata([(x*size,y*size,z*depth) for x,y,z in V],[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return new(me,m,name,loc,rot,parent)
# ---- houses ----
def roof(x0,x1,y0,yr,y1,ze,zr,m,parent,seed=1,courses=13,over=.35):
    """steep thatch over a ridge along x; the ends are closed by gables of the same thatch"""
    r=random.Random(seed); nx=max(int((x1-x0+2*over)/.22),6)
    for ya in(y0,y1):
        s=1 if ya<yr else -1; L=math.hypot(yr-ya,zr-ze); u=Vector((0,(yr-ya)/L,(zr-ze)/L)); n=Vector((0,-u.z*s,u.y*s))*1; n=n if n.z>0 else -n
        for k in range(courses):
            a=L*k/courses-.30*(k==0); b=L*(k+1)/courses+.14; jag=[r.uniform(-.055,.055) for _ in range(nx+1)]; th=.06
            def P(i,t,top): c=Vector((x0-over+(x1-x0+2*over)*i/nx,ya,ze))+u*(a+(b-a)*t+(jag[i] if t==0 else 0)); return c+n*(th*(1.25-.95*t) if top else .0)
            vs=[]; f=[]
            for i in range(nx+1): vs+=[P(i,0,0),P(i,0,1),P(i,.5,1)+n*.02*r.uniform(-1,1),P(i,1,1)]
            for i in range(nx):
                q=i*4; w=q+4
                for j in range(3): f.append((q+j,w+j,w+j+1,q+j+1) if s>0 else (q+j+1,w+j+1,w+j,q+j))
            me=bpy.data.meshes.new('th'); me.from_pydata([tuple(v) for v in vs],[],f); L_=me.uv_layers.new(name='UVMap').data; me['fit']=1; o1=r.random()
            for l in me.loops: v=me.vertices[l.vertex_index].co; h=(v-Vector((0,ya,ze))).dot(u); L_[l.index].uv=((v.x)/1.1+o1,(h+(0 if l.vertex_index%4 else -.05))/1.1)
            new(me,m,'roof',(0,0,0),(0,0,0),parent)
        under=bpy.data.meshes.new('u'); q=[(x0-over,ya,ze-.02),(x1+over,ya,ze-.02),(x1+over,yr,zr-.02),(x0-over,yr,zr-.02)]; e=-u*.28; q=[tuple(Vector(p)+(e if i<2 else Vector())) for i,p in enumerate(q)]; under.from_pydata(q,[],[(3,2,1,0) if s>0 else (0,1,2,3)]); new(under,mat('Thatch'),'roof_under',(0,0,0),(0,0,0),parent)
    for i in range(int((x1-x0+2*over)/.42)+1): x=x0-over+.1+i*.42; ball((x,yr,zr+.05),.16,m,'ridge',parent,(1.5,1.15,.75),8)
def gable(x,y0,yr,y1,ze,zr,m,parent,face):
    me=bpy.data.meshes.new('gb'); me.from_pydata([(x,y0,ze),(x,y1,ze),(x,yr,zr)],[],[(0,1,2) if face>0 else (2,1,0)]); return new(me,m,'gable',(0,0,0),(0,0,0),parent)
# ---- trees ----
def palm(x,y,h,seed,lean=.12,fr=15,L=2.6):
    r=random.Random(seed); a=r.uniform(0,6.3); P=[(x+lean*h*math.cos(a)*t*t,y+lean*h*math.sin(a)*t*t,h*t) for t in[i/8 for i in range(9)]]; tube(P,.13,mat('Palm_Bark'),'TREE',res=3,rad=[1.45-.6*i/8 for i in range(9)]); top=Vector(P[-1]); lf=mat('Leaf_Palm',img='Leaf_Palm.png',r=.6,alpha=True)
    for i in range(fr):
        q=2*pi*i/fr+r.uniform(-.2,.2); up=r.uniform(-.35,1.05); ln=L*r.uniform(.85,1.1); d=Vector((math.cos(q),math.sin(q),0)); sd=Vector((-d.y,d.x,0))
        def F(u,v): 
            t=v; c=top+d*ln*(math.sin(t*1.25)/1.0)*.9*math.cos(up*.55)+Vector((0,0,ln*(math.sin(up)*t-.62*t*t))); return tuple(c+sd*(u-.5)*ln*.42+Vector((0,0,-abs(u-.5)*ln*.13)))
        sheet(F,2,7,lf,'LEAF')
    for i in range(7): q=r.uniform(0,6.3); ball(top+Vector((.17*math.cos(q),.17*math.sin(q),-.16-.05*r.random())),.085,mat('Palm_Nut','6b3a1a',.5),'nut',seg=8)
def plantain(x,y,h,seed,n=8):
    r=random.Random(seed); tube([(x,y,0),(x+.02,y,h*.5),(x+.04,y,h)],.09,mat('Plantain_Stem','8b9556',.6),'TREE',res=3,rad=[1.25,1,.6]); lf=mat('Leaf_Plantain',img='Leaf_Plantain.png',r=.45,alpha=True); top=Vector((x+.04,y,h*.94))
    for i in range(n):
        q=2*pi*i/n*1.62+r.uniform(-.3,.3); up=r.uniform(.45,1.25); ln=r.uniform(1.2,1.75); d=Vector((math.cos(q),math.sin(q),0)); sd=Vector((-d.y,d.x,0))
        def F(u,v): t=v; c=top+d*ln*(math.cos(up)*t+.22*t*t)+Vector((0,0,ln*(math.sin(up)*t-.85*t*t))); return tuple(c+sd*(u-.5)*ln*.5+Vector((0,0,-(abs(u-.5)**1.3)*ln*.22)))
        sheet(F,4,8,lf,'LEAF')
def pot(x,y,z,s,m,parent=None,liquid=None):
    lathe((x,y,z),[(1e-4,0),(.16*s,.0),(.31*s,.15*s),(.36*s,.32*s),(.30*s,.48*s),(.235*s,.55*s),(.275*s,.62*s),(.265*s,.635*s),(.21*s,.56*s),(.2*s,.5*s)],m,'pot',parent); lathe((x,y,z),[(1e-4,.50*s),(.225*s,.505*s)],liquid or mat('Pot_Dark','120a06',.9),'pot_in',parent)
def sky(img,power):
    n,m=48,16
    vs=[(90*math.cos(t)*math.cos(a),90*math.cos(t)*math.sin(a),90*math.sin(t)) for t in[(-.12+(pi/2+.12)*j/m) for j in range(m+1)] for a in[2*pi*i/n for i in range(n+1)]]; me=bpy.data.meshes.new('sky'); me.from_pydata(vs,[],[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(m) for i in range(n)]); uv=me.uv_layers.new(name='UVMap').data
    for l in me.loops: j,i=divmod(l.vertex_index,n+1); uv[l.index].uv=(1-i/n+.25,1-(pi/2-(-.12+(pi/2+.12)*j/m))/pi)
    me['fit']=1; o=new(me,mat('Sky',img=img,e=power),'SKY',(0,0,0),smooth=True); return o
def light(sun,color,direction,skyimg,power):
    global SUN; d=Vector(direction).normalized(); SUN=[round(v,4) for v in(d.x,d.z,d.y,*[c*sun/pi*.85 for c in color])]        # for things that move: Unity axes, then colour
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; g=nt.nodes['Background']; t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(f'{TX}/{skyimg}',check_existing=True); nt.links.new(t.outputs[0],g.inputs[0]); g.inputs[1].default_value=power
    l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.color=color; l.angle=.03; o=bpy.data.objects.new('sun',l); C.objects.link(o); o.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
# ---- finish ----
def tex_uv(m,q):
    ensure_uv(m); uv=m.uv_layers['UVMap'].data
    for p in m.polygons:
        k=m.materials[p.material_index].name; s=SIZE.get(k)
        if not s: continue
        a=max(range(3),key=lambda i:abs(p.normal[i])); long_x=q[0]>=q[1]
        for li in p.loop_indices:
            c=m.vertices[m.loops[li].vertex_index].co; u,v=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y))
            if k in LONG and ((a==2 and not long_x) or (a!=2 and q[2]>max(q[0],q[1]))): u,v=v,u
            uv[li].uv=(u/s,v/s)
def finish(name,piv,views,pano,points,cams,keep_rot=(),size=2048,samples=64,**save):
    """evaluate, group, bake and write the room. piv: name -> empty for everything that moves"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); geo=[o for o in C.objects if o.type in('MESH','CURVE')]; top={e:n for n,e in piv.items()}; dynp={}; stat=[]; leaf=[]; other={}
    for o in geo:
        r=o
        while r.parent and r not in top: r=r.parent
        m=world_mesh(o,dg); q=[max(v.co[i] for v in m.vertices)-min(v.co[i] for v in m.vertices) for i in range(3)]
        if 'fit' in o.data: ensure_uv(m)
        else: tex_uv(m,q)
        x=link(m,o.name,W)
        if r in top: dynp.setdefault(top[r],[]).append(x)
        elif o.name.startswith('SKY'): other['Sky']=[x]
        elif material_info(m.materials[0])['kind'] in('glass','unlit'): other.setdefault('Plain',[]).append(x)
        elif o.name.startswith('LEAF'): leaf.append(x)
        else: stat.append(x)
    for o in geo: o.hide_render=True
    P={n:(e.matrix_world.copy() if n.startswith(tuple(keep_rot)) and keep_rot else Matrix.Translation(e.matrix_world.translation)) for n,e in piv.items()}; made={n:join(v,n) for n,v in dynp.items()}; oth={n:join(v,n) for n,v in other.items()}; miss=[n for n in piv if n not in made]; assert not miss,miss
    oth['Sky'].hide_render=True                       # the picture dome is only for the headset; here the world itself is the sky
    if view:
        S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=math.log2(save['exposure']); S.cycles.samples=12; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=900,560; S.render.image_settings.file_format='JPEG'
        for n in view[0][7:].split(','):
            l,t,f=cams[n]; c=bpy.data.cameras.new(n); c.lens=f; c.clip_start=.03; c.clip_end=400; o=bpy.data.objects.new(n,c); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); S.camera=o; S.render.filepath=f'{OUT}/{name}_{n}.jpg'; bpy.ops.render.render(write_still=True)
        sys.exit()
    st_=join(stat,name); seen,hid=visible_split([st_],views,W); bpy.data.objects.remove(st_); o=seen[0]; R=Room(name); q=lambda a,b:b if fast else a
    if leaf:                                          # leaves are lit too, but every one is kept
        lv=join(leaf,name+'_leaves'); bpy.ops.object.select_all(action='DESELECT'); lv.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active
    unwrap(o,.0016)
    if not geom:
        panorama(name,pano,q(64,16)); mt=[(b.inputs['Metallic'],b.inputs['Metallic'].default_value) for m in M.values() for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED']; [setattr(i,'default_value',0) for i,_ in mt]; [setattr(x,'hide_render',True) for x in made.values()]
        bake(o,q(size,1024),q(samples,12),name+'_a'); [setattr(i,'default_value',v) for i,v in mt]
    R.add(o,lightmap=name+'_a',name='Static_a'); [R.add(x,name=n) for n,x in oth.items()]
    for n,x in made.items(): [setattr(y,'hide_render',True) for y in made.values()]; x.hide_render=False; bake_ao(x); R.add(x,P[n],name=n)
    for n,a in points.items(): R.point(n,*a)
    R.save(sun=SUN,**save)
