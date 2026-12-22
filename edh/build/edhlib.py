"""Shared Blender tools: cull, unwrap, bake light, and write the files the Unity project reads.

Coordinates: Unity (x,y,z) = Blender (x,z,y); triangle order is reversed to suit Unity's left-handed space.
A room is one `<name>.edhroom` file: 'EDHR', version, JSON length, JSON, then raw little-endian buffers."""
import bpy, bmesh, os, sys, json, struct, math, random, shutil, subprocess, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'out'); PY=os.environ.get('EDH_PY','python3')
def log(*a): print('[edh]',*a,flush=True)
def world_mesh(o,dg):
    """evaluated copy of an object's mesh in world space"""
    e=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); m.transform(o.matrix_world)
    if o.matrix_world.determinant()<0: m.flip_normals()
    return m
def link(m,name,coll):
    o=bpy.data.objects.new(name,m); coll.objects.link(o); return o
def ensure_uv(m):
    uv=m.uv_layers.get('UVMap') or (m.uv_layers[0] if m.uv_layers else m.uv_layers.new(name='UVMap')); uv.name='UVMap'
    for l in [l.name for l in m.uv_layers if l.name!='UVMap']: m.uv_layers.remove(m.uv_layers[l])
def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; return o
def visible_split(objs,views,coll,seed=1):
    """split each object in two: faces a visitor can see (returned) and faces nobody can see (kept only to block light)"""
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];n=0
    for o in objs:
        me=o.data; V+= [tuple(v.co) for v in me.vertices]; F+=[tuple(n+i for i in p.vertices) for p in me.polygons]; n+=len(me.vertices)
    bvh=BVHTree.FromPolygons(V,F); rnd=random.Random(seed); seen=[];hid=[]; views=[Vector(v) for v in views]
    for o in objs:
        me=o.data; keep=np.zeros(len(me.polygons),bool)
        for p in me.polygons:
            vs=[me.vertices[i].co for i in p.vertices]; c=p.center; pts=[c]+[c.lerp(v,.9) for v in vs[:4]]
            if p.area>.3:
                for _ in range(24):
                    w=[rnd.random()**2 for _ in vs]; s=sum(w); pts.append(sum((v*(k/s) for v,k in zip(vs,w)),Vector()))
            ok=False
            for q in pts:
                for e in views:
                    d=q-e
                    if d.dot(p.normal)>=0: continue
                    L=d.length; h=bvh.ray_cast(e,d/L,L-.004)
                    if h[0] is None: ok=True;break
                if ok: break
            keep[p.index]=ok
        for flag,lst in((keep,seen),(~keep,hid)):
            if not flag.any(): continue
            m=me.copy(); b=bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table()
            bmesh.ops.delete(b,geom=[f for f in b.faces if not flag[f.index]],context='FACES'); b.to_mesh(m); b.free(); lst.append(link(m,o.name+('' if lst is seen else '_hidden'),coll))
    log('visible',sum(len(o.data.polygons) for o in seen),'of',len(F),'faces'); return seen,hid
def unwrap(o,margin,angle=66):
    t=time.time(); me=o.data; lm=me.uv_layers.get('LM') or me.uv_layers.new(name='LM'); me.uv_layers.active=lm
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=margin,area_weight=0,correct_aspect=False,scale_to_bounds=False,margin_method='FRACTION')
    bpy.ops.object.mode_set(mode='OBJECT'); log('unwrapped',o.name,len(me.polygons),'%.0fs'%(time.time()-t))
def bake(o,size,samples,name):
    """irradiance bake (direct + bounced light, no surface colour) -> float array, denoised"""
    t=time.time(); im=bpy.data.images.new('LM_'+name,size,size,float_buffer=True,alpha=True); im.generated_color=(0,0,0,0)
    for m in o.data.materials:
        nt=m.node_tree; n=nt.nodes.get('LMTARGET') or nt.nodes.new('ShaderNodeTexImage'); n.name='LMTARGET'; n.image=im; n.select=True; nt.nodes.active=n
    o.data.uv_layers.active=o.data.uv_layers['LM']; S=bpy.context.scene; S.cycles.samples=samples
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,use_clear=True,uv_layer='LM')
    a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(size,size,4); d=os.path.join(OUT,'raw'); os.makedirs(d,exist_ok=True)
    np.save(os.path.join(d,name+'.npy'),a[::-1]); log('baked',name,'%.0fs'%(time.time()-t),'max',float(a[...,:3].max()),'fill %.2f'%(a[...,3]>0).mean())
def bake_ao(o):
    bpy.context.scene.world.light_settings.distance=.22      # only close contact darkens a moving object
    me=o.data; c=me.color_attributes.get('AO') or me.color_attributes.new('AO','BYTE_COLOR','CORNER'); me.color_attributes.active_color=c; S=bpy.context.scene; S.cycles.samples=48
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    if any(material_info(m)['kind']=='cutout' for m in me.materials):       # flat cut-outs: nothing to shade, and clear corners would come out black
        c.data.foreach_set('color_srgb',np.ones(len(c.data)*4,np.float32)); return
    others=[x for x in S.objects if x is not o and not x.hide_render]; [setattr(x,'hide_render',True) for x in others]      # it will move, so only its own shape counts
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); [setattr(x,'hide_render',False) for x in others]
# ---- materials -> json ----
def srgb(c): return [round(float(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055),4) for x in c[:3]]
def material_info(m,extra={}):
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); d=dict(name=m.name,base='',normal='',color=[1,1,1],rough=.5,metal=0.,emission=0.,emissionColor=[0,0,0],kind='lit')
    def img(s):
        for l in s.links:
            n=l.from_node
            if n.type=='TEX_IMAGE': return bpy.path.abspath(n.image.filepath)
            if n.type=='NORMAL_MAP': return img(n.inputs['Color'])
        return ''
    if b:
        i=b.inputs; d['base']=img(i['Base Color']); d['color']=[1,1,1] if d['base'] else srgb(i['Base Color'].default_value); d['normal']=img(i['Normal'])
        r=img(i['Roughness'])
        def mean(p): im=bpy.data.images.load(p,check_existing=True); a=np.empty(im.size[0]*im.size[1]*im.channels,np.float32); im.pixels.foreach_get(a); return round(float(a.reshape(-1,im.channels)[:,0].mean()),3)
        d['rough']=mean(r) if r else round(i['Roughness'].default_value,3)
        mt=img(i['Metallic']); d['metal']=mean(mt) if mt else round(i['Metallic'].default_value,3)
        e=i['Emission Strength'].default_value; ei=img(i['Emission Color'])
        if e>0 and ei: d.update(kind='unlit',base=ei,color=[1,1,1],emission=e)
        elif e>0 and max(i['Emission Color'].default_value[:3])>0: d.update(kind='unlit',base='',color=srgb(i['Emission Color'].default_value),emission=e)
        if i['Transmission Weight'].default_value>.5: d['kind']='glass'
        if i['Alpha'].is_linked: d['kind']='cutout'
        if i['Coat Weight'].default_value>0: d['coat']=round(i['Coat Weight'].default_value,2)
    d.update(extra.get(m.name,{})); return d
# ---- room file ----
def mesh_buffers(o,pivot,by_material=True):
    """vertex-split mesh in Unity space relative to the pivot matrix"""
    me=o.data.copy(); me.transform(pivot.inverted()); me.calc_loop_triangles(); L=len(me.loops); T=len(me.loop_triangles)
    vi=np.empty(L,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]
    no=np.empty(L*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3)
    def uv(n):
        l=me.uv_layers.get(n)
        if not l: return np.zeros((L,2),np.float32)
        a=np.empty(L*2,np.float32); l.uv.foreach_get('vector',a); return a.reshape(-1,2)
    u0,u1=uv('UVMap'),uv('LM'); ao=np.ones((L,1),np.float32); c=me.color_attributes.get('AO')
    if c and c.domain=='CORNER': a=np.empty(L*4,np.float32); c.data.foreach_get('color_srgb',a); ao=a.reshape(-1,4)[:,:1]
    P=np.hstack([co[:,[0,2,1]],no[:,[0,2,1]],u0,u1,ao]).astype(np.float32); Q=np.round(P*np.array([2e4]*3+[2e2]*3+[8e3]*4+[255]),0).astype(np.int64)
    _,first,inv=np.unique(Q,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); V=P[first]
    tl=np.empty(T*3,np.int32); me.loop_triangles.foreach_get('loops',tl); tl=inv[tl.reshape(-1,3)][:,[0,2,1]]; tm=np.empty(T,np.int32); me.loop_triangles.foreach_get('material_index',tm)
    ok=(tl[:,0]!=tl[:,1])&(tl[:,1]!=tl[:,2])&(tl[:,0]!=tl[:,2]); subs=[]
    for k in sorted(set(tm.tolist())):
        t=tl[(tm==k)&ok]
        if len(t): subs.append((me.materials[k].name if me.materials else 'none',t.astype(np.uint32)))
    bpy.data.meshes.remove(me); return V,subs
def u3(v): return [round(float(v[0]),4),round(float(v[2]),4),round(float(v[1]),4)]
def yaw_unity(f): return round(math.degrees(math.pi/2-f),2)      # heading in Blender's XY plane -> Unity Y rotation whose +Z looks along it
class Room:
    def __init__(s,name): s.name=name; s.meshes=[]; s.buf=[]; s.off=0; s.mats={}; s.points={}
    def put(s,a): b=a.tobytes(); s.buf.append(b); o=s.off; s.off+=len(b); return o
    def add(s,o,pivot=None,lightmap='',name=None):
        pivot=pivot or Matrix(); V,subs=mesh_buffers(o,pivot); used={n for n,_ in subs}
        for m in o.data.materials:
            if m and m.name in used: s.mats[m.name]=m
        q=pivot.to_quaternion(); P=Matrix(((1,0,0),(0,0,1),(0,1,0))); Ru=(P@pivot.to_3x3().normalized()@P).to_quaternion()
        s.meshes.append(dict(name=name or o.name,lightmap=lightmap,pos=u3(pivot.translation),rot=[round(c,6) for c in(Ru.x,Ru.y,Ru.z,Ru.w)],verts=len(V),vo=s.put(V),subs=[dict(mat=n,count=int(t.size),io=s.put(t)) for n,t in subs]))
    def point(s,n,p,face=0,**k): s.points[n]=dict(pos=u3(p),yaw=yaw_unity(face),**k)
    def save(s,extra={},**k):
        d=os.path.join(OUT,'rooms'); os.makedirs(d,exist_ok=True); mats=[material_info(m,extra) for m in s.mats.values()]; tx=os.path.join(OUT,'textures'); os.makedirs(tx,exist_ok=True)
        for m in mats:
            for c in('base','normal'):
                if m[c]: f=os.path.basename(m[c]); shutil.copy2(m[c],os.path.join(tx,f)); m[c]=f
        j=json.dumps(dict(name=s.name,meshes=s.meshes,materials=mats,points=[dict(name=n,**p) for n,p in s.points.items()],**k)).encode(); j+=b' '*(-len(j)%4)
        with open(os.path.join(d,s.name+'.edhroom'),'wb') as f: f.write(b'EDHR'+struct.pack('<ii',1,len(j))+j); [f.write(b) for b in s.buf]
        log('saved',s.name,len(s.meshes),'meshes',sum(x['count']//3 for m in s.meshes for x in m['subs']),'triangles',sum(len(m['subs']) for m in s.meshes),'draw calls')
def panorama(name,loc,samples=48,w=1024,hide=[]):
    """360 degree picture of the room for reflections and soft fill light"""
    S=bpy.context.scene; c=bpy.data.cameras.new('pano'); o=bpy.data.objects.new('pano',c); S.collection.objects.link(o); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.clip_start=.05
    o.location=loc; o.rotation_euler=(math.pi/2,0,0); S.camera=o; S.render.resolution_x,S.render.resolution_y=w,w//2; S.render.resolution_percentage=100; S.cycles.samples=samples; S.cycles.use_denoising=True
    h=[(x,x.hide_render) for x in hide]; [setattr(x,'hide_render',True) for x in hide]
    S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='32'; p=os.path.join(OUT,'raw',name+'_pano.exr'); S.render.filepath=p; bpy.ops.render.render(write_still=True); [setattr(x,'hide_render',v) for x,v in h]
    im=bpy.data.images.load(p); a=np.empty(w*(w//2)*im.channels,np.float32); im.pixels.foreach_get(a); np.save(p[:-4]+'.npy',a.reshape(w//2,w,-1)[::-1,:,:3]); log('panorama',name,a.max())
def cycles(bounces=8):
    S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.max_bounces=bounces; c.diffuse_bounces=bounces; c.sample_clamp_indirect=6; c.use_adaptive_sampling=False; S.render.bake.use_selected_to_active=False; c.caustics_reflective=c.caustics_refractive=False
