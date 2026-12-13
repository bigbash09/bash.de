# RRB Gallery: Unity package

A surfaced, VR-ready model of the Rebecca Randall Bryan Art Gallery (room 129) with its entry corridor and lobby.
Units are metres, Y is up, and the origin is the inside south-west corner of the gallery at floor level.

## What's inside
| Path | What it is |
|---|---|
| `Models/RRB_Gallery.fbx` | Main asset. Every object is named; materials are named after real finishes (`Maple_Floor`, `VCT_Tile`, ...). It also holds the `LT_*` light markers and the `RP_*` reflection-probe markers. |
| `Models/RRB_Gallery.glb` | The same scene as glTF, with textures embedded, for glTFast or UnityGLTF or a web viewer. |
| `Textures/` | PBR maps for each finish: `_BaseColor`, `_Normal` (OpenGL +Y, which Unity expects), `_Roughness`, `_MetallicSmoothness` (Unity packed: R = metallic, A = smoothness), and `_Emission`. |
| `rrb_gallery_manifest.json` | The material list (maps, colours, smoothness, emission, transparency, true tile size in metres), plus the lights and probes. |
| `Editor/RRBGalleryImporter.cs` | Editor script that wires everything up. |
| `Blender/RRB_Gallery.blend` | The surfaced Blender scene. Its textures link to `../Textures/`. |
| `Renders/` | Reference renders from Blender Cycles. |

## Import (URP, recommended for VR)
1. Set the project colour space to Linear: Project Settings > Player > Other Settings > Color Space = Linear.
2. Copy the whole `RRB_Gallery` folder into `Assets/`, keeping `Editor/` inside it.
3. Run **Tools > RRB Gallery > Set Up Everything**. It does four things:
   - sets normal maps to Normal Map, and data maps to linear (not sRGB);
   - builds 39 materials in `RRB_Gallery/Materials/`, using URP/Lit (or Standard on the built-in pipeline);
   - remaps the FBX materials to those materials by name, and generates lightmap UVs;
   - places the model in the open scene, with a spot light at every track head and downlight (aimed from the markers), plus three box-projected reflection probes (gallery, corridor and lobby).
4. Bake the lighting: Window > Rendering > Lighting > Generate Lighting. The lights are set to Baked by default, because about 100 real-time spot lights is too many for standalone VR. For dynamic objects, add Light Probes (or an Adaptive Probe Volume on URP 17+).

## Notes
- **UVs are world-scale.** One UV unit is one texture tile of known physical size (`tileMeters` in the manifest), so tiling stays at 1 x 1 and textures are never stretched. The VCT and ceiling-tile textures line up with the corridor's tile grid.
- **Glass** is transparent (alpha 0.14, smoothness 1). **Mirror** is metallic with smoothness about 1. It looks right once the reflection probes are baked; for a true mirror, use a planar-reflection script.
- **Lamp lenses, downlights and the EXIT face** are emissive. They are flagged Baked Emissive, so they add glow to the lightmaps.
- **The TV screens** are glossy black (off). To play content, put a Video Player on the `TV_Screens` or `TV_Corridor_Screen` object.
- **The logo decal and the "rl" wallcovering** are close approximations drawn from the photos. If you have the official artwork, drop it in under the same file names (`Logo_Decal_Vinyl_BaseColor.png` is RGBA, aspect 16:9).
- **Light intensities** are starting values for URP (a track spot is about 1,800 lm and roughly intensity 6, range 9 m). Tune them to taste after the first bake.
