"""
Build the gallery, save .blend + .glb, and render the camera stations.

    python make_all.py                 # surfaced build + Unity package + colour renders
    python make_all.py --clay          # structure-only clay build (output/, renders/)
    python make_all.py --no-render     # build + export only
    python make_all.py --no-zip        # skip zipping the Unity package
    python make_all.py --cams 01 04    # render only cameras whose name contains these
    python make_all.py --preview       # fast low-sample renders

Requires the `bpy` module (pip install bpy) or run inside Blender:
    blender -b -P make_all.py -- --no-render
"""
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_gallery  # noqa: E402

OUT = os.path.join(HERE, 'output')
REN = os.path.join(HERE, 'renders')
REN_COLOR = os.path.join(HERE, 'renders_color')
EXPOSURE_COLOR = 0.35


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    cams = []
    if '--cams' in a:
        i = a.index('--cams') + 1
        while i < len(a) and not a[i].startswith('--'):
            cams.append(a[i]); i += 1
    return dict(render='--no-render' not in a, preview='--preview' in a, cams=cams,
                clay='--clay' in a, zip='--no-zip' not in a)


def render_setup(scn, preview):
    scn.render.engine = 'CYCLES'
    cy = scn.cycles
    cy.device = 'CPU'
    cy.samples = 24 if preview else 48
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    cy.max_bounces = 6
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 2
    cy.transmission_bounces = 4
    cy.transparent_max_bounces = 4
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 8.0
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
    scn.view_settings.exposure = 0.5
    scn.render.image_settings.file_format = 'JPEG'
    scn.render.image_settings.quality = 90
    scn.render.film_transparent = False


def set_hidden(names, hide):
    for n in names:
        c = bpy.data.collections.get(n)
        if c:
            c.hide_render = hide


def main():
    o = args()
    t0 = time.time()
    scn = build_gallery.build()
    ren = REN
    lights = probes = None
    if not o['clay']:
        import materials
        lights, probes = materials.apply()
        ren = REN_COLOR
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ren, exist_ok=True)
    render_setup(scn, o['preview'])

    nverts = sum(len(ob.data.vertices) for ob in bpy.data.objects if ob.type == 'MESH')
    nfaces = sum(len(ob.data.polygons) for ob in bpy.data.objects if ob.type == 'MESH')
    nlights = sum(1 for ob in bpy.data.objects if ob.type == 'LIGHT')
    print(f"built in {time.time() - t0:.1f}s: {nverts} verts, {nfaces} faces, {nlights} lights")

    if o['clay']:
        blend = os.path.join(OUT, 'rrb_gallery_structure.blend')
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
        glb = os.path.join(OUT, 'rrb_gallery_structure.glb')
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_lights=True,
                                  export_cameras=True, export_apply=True, export_yup=True)
        print('saved', blend, 'and', glb)
    else:
        import export_unity
        root = export_unity.export(lights, probes)
        print('Unity package written to', root, flush=True)

    if not o['render']:
        finish(o, ren)
        return
    long_side, short_side = (960, 540) if o['preview'] else (1440, 810)
    for ob in sorted([ob for ob in bpy.data.objects if ob.type == 'CAMERA'], key=lambda b: b.name):
        if o['cams'] and not any(k in ob.name for k in o['cams']):
            continue
        portrait = bool(ob.get('portrait', False))
        scn.render.resolution_x, scn.render.resolution_y = \
            (short_side, long_side) if portrait else (long_side, short_side)
        aerial = 'Axon' in ob.name or 'Plan' in ob.name
        plan = 'Plan' in ob.name
        set_hidden(['G_Ceiling_Structure', 'C_Ceiling', 'Context'], aerial)
        set_hidden(['G_Track_Lighting', 'G_HVAC', 'Lights'], plan)
        bg = scn.world.node_tree.nodes['Background']
        bg.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1) if aerial else (0.42, 0.56, 0.82, 1)
        bg.inputs['Strength'].default_value = 0.9 if aerial else 1.2
        if o['clay']:
            scn.view_settings.exposure = -0.9 if aerial else 0.2
        else:
            scn.view_settings.exposure = -0.6 if aerial else EXPOSURE_COLOR
        scn.camera = ob
        scn.render.filepath = os.path.join(ren, ob.name + '.jpg')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"rendered {ob.name} in {time.time() - t:.0f}s", flush=True)
        set_hidden(['G_Ceiling_Structure', 'C_Ceiling', 'Context', 'G_Track_Lighting', 'G_HVAC', 'Lights'], False)
    finish(o, ren)


def finish(o, ren):
    if o['clay']:
        return
    import export_unity
    export_unity.add_renders(ren)
    if o['zip']:
        z = export_unity.zip_package()
        print('zipped', z, f'{os.path.getsize(z) / 1e6:.1f} MB', flush=True)


if __name__ == '__main__':
    main()
