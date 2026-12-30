"""Let the first gallery share the surfaces in 05_3D_models/textures, and save its .blend and .fbx again.   python first_gallery_fbx.py 05_3D_models out_dir gallery3d/textures"""
import bpy,sys,os,glob,shutil
A,O=[os.path.abspath(p) for p in sys.argv[1:3]]; bpy.ops.wm.open_mainfile(filepath=A+'/First_Gallery/Blender/RRB_Gallery.blend'); n=0
for i in bpy.data.images:
    if i.source!='FILE' or not i.filepath: continue
    f=A+'/textures/'+os.path.splitext(os.path.basename(i.filepath.replace('\\','/')))[0]
    if not glob.glob(f+'.*'):                        # a surface only the first gallery has
        g=glob.glob(sys.argv[3]+'/'+os.path.basename(f)+'.*')[0]; os.makedirs(O+'/textures',exist_ok=True); shutil.copy(g,A+'/textures'); shutil.copy(g,O+'/textures')
    f=glob.glob(f+'.*')[0]
    c=i.colorspace_settings.name; i.filepath='//../../textures/'+os.path.basename(f); i.reload(); i.colorspace_settings.name=c; n+=1
print('RELINKED',n); bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.export_scene.fbx(filepath=A+'/First_Gallery/Models/RRB_Gallery.fbx',use_selection=False,object_types={'MESH','EMPTY'},path_mode='RELATIVE',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',bake_space_transform=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
os.makedirs(O,exist_ok=True); shutil.copy(A+'/First_Gallery/Blender/RRB_Gallery.blend',O); shutil.copy(A+'/First_Gallery/Models/RRB_Gallery.fbx',O)
