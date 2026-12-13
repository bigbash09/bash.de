# Rebecca Randall Bryan Art Gallery: 3D structure model (pass 2)

A clay massing model of the gallery and its entry corridor, built from the site photos.
This pass covers **structure only**: size, alignment, placement, the exposed ceiling, the
lighting grid, openings and the corridor. Finishes and artwork are left out on purpose.

## Files

| File | What it is |
|---|---|
| `build_gallery.py` | Parametric build script. Run it inside Blender (Scripting tab, then Run Script) to rebuild the scene from scratch. |
| `make_all.py` | Headless pipeline: build, save `.blend`, export `.glb`, render every camera. |
| `output/rrb_gallery_structure.blend` | Blender 5.3 scene, organised in collections. |
| `output/rrb_gallery_structure.glb` | Same scene as glTF 2.0 (Y-up, with lights and cameras) for VR, three.js, Unity or Unreal. |
| `viewer/` | Browser viewer (three.js): orbit, walk mode, photo-matched camera stations, hide roof. `model.json` is the scene as glTF with the buffer embedded. Serve the folder with the renders beside it. |
| `plan/floor_plan.{png,pdf,svg}` | Dimensioned floor plan drawn from the same parameters (`make_plan.py`), for marking up corrections. |
| `renders/` | Clay renders from camera stations matched to the reference photos (`CAM_xx_..._IMG55xx`). |

```bash
pip install bpy==5.3.1 pillow   # Python 3.13; or use Blender's own Python
python make_all.py              # build + export + render (about 3 to 5 min per view on CPU)
python make_all.py --no-render  # rebuild .blend/.glb only
python make_all.py --preview --cams 04 07   # quick low-sample check of two views
```

## Coordinate system

Origin: inside south-west corner of the gallery, at floor level. Units are meters.
+X runs east along the window wall, +Y runs north toward it, +Z is up.

## What is modelled

**Gallery room (21.0 x 12.0 m inside)**
- North exterior wall, 0.35 m thick masonry, with 6 windows (0.82 x 1.40 m, sill 0.95 m, 2x3 lites, interior stool and apron)
  and 2 glazed exit doors (1.0 x 2.2 m, 2x4 lites, panic bar, closer). Pattern from west to east: W-D-W, W, TV pilaster, W, W-D-W.
- Pilasters at X=10.5 on both long walls carrying a north-south steel girder, plus a corner column at the north-east corner.
- Maple strip floor: 57 mm boards in random lengths running east-west, with flush floor boxes. White 9 cm baseboard.
- Exposed ceiling: bar joists (0.62 m deep, 1.5 m on centre, spanning east-west to the girder), bridging,
  corrugated deck at 5.08 m, rows of white insulation tubes in the joist bays, two sprinkler mains with drops, and perimeter ledgers.
- Track lighting grid at 4.02 m on chain hangers: a perimeter loop (1.5 m from the walls, 2.1 m on the duct side),
  3 north-south and 3 east-west interior runs, and about 120 cylinder heads in two sizes.
  Perimeter heads are aimed at the walls at 1.55 m (art centre line). Each lit head has a real spot light.
- A 0.72 m spiral supply duct along the south wall at 3.85 m, with seams, hangers, a terminal box at the west end
  and four side diffuser boxes.
- Movable partition: three 1.22 x 3.35 m panels on levelling feet plus a return panel, screening the reception corner.
- Reception counter: L-shaped, top at 1.0 m, with open brochure shelves facing the entry.
- Fixtures kept for scale: TVs, the pendant dish, EXIT signs, strobes and pull stations, security domes.

**Corridor and lobby** (pass 2: moved to the east side, per the marked-up plan)
- The corridor runs north-south along the gallery's east wall (X 21.2 to 23.9) and ends in a wall at Y 4.02.
  The gallery entry E is in the east wall at Y 2.50 to 3.90, beside reception.
- The corridor is built in its own local frame and rotated onto the east side by `place_corridor()`:
  world (x, y) = (GAL_W - y_local, x_local - CORR_SHIFT).
- Blue corridor, 2.70 m wide, with a 2.74 m drop ceiling: 2'x2' lay-in tiles, T-bar grid, recessed downlights in a row near the gallery wall,
  sprinklers and a dome camera.
- 12" vinyl tile floor and dark rubber cove base.
- Gallery entry: 1.40 m opening with a hollow-metal frame. The single leaf stands open 90 degrees into the corridor, against the end wall.
  It has a push bar, vertical rod, closer and kick plate.
- Logo wall opposite (east side), with the office door OD at Y 3.2. Mirror on the end wall. Bulkhead soffit at the corridor mouth (Y -0.4 to 0).
- TV on the wall south of the gallery corner (X 21.2, Y -1.5 to 0).
- Lobby south-east of the gallery: X 21.2 to 27.5, Y -5.5 to -0.15, with a white north wall and bulletin board. Its south and east walls are assumed.

**Context**: plaza ground outside the windows and a simple building mass across it, so the windows read correctly.

## Collections (toggle these in Blender)

`Gallery` holds Shell, Floor, Openings, Ceiling_Structure, Track_Lighting, HVAC, Partitions and Fixtures.
`Corridor` holds Shell, Floor, Ceiling, Doors and Fixtures. The other top-level collections are `Context`, `Lights` and `Cameras`.

## Estimated dimensions (please verify)

Every dimension was read from photos, using doors (about 2.1 to 2.2 m), windows, ceiling tiles (610 mm) and floor tiles (305 mm) as scale references.
Each value lives in the `P` dictionary at the top of `build_gallery.py`. Change it there and re-run.

| Parameter | Current value | Confidence |
|---|---|---|
| Gallery inside length x depth | 21.0 x 12.0 m | medium: the most useful thing to measure |
| Underside of joists / deck | 4.45 / 5.08 m | medium |
| Track rail height | 4.02 m | medium |
| Window size / sill | 0.82 x 1.40 m / 0.95 m | good |
| Exit door | 1.0 x 2.2 m | good |
| Entry opening | 1.40 x 2.18 m | medium |
| Corridor width / ceiling | 2.70 / 2.74 m | good |
| Duct diameter / centre height | 0.72 / 3.85 m | medium |
| Partition panel | 1.22 x 3.35 m | medium |
| Window and door X positions | see `WINDOWS`, `EXIT_DOORS` | medium |

Known open questions:
- The photos disagree about which jamb of the entry door is hinged: from the corridor (IMG_5541) it looks east, from inside (IMG_5532) it looks west.
  The model follows the corridor photo.
- The exact track grid layout is simplified. Tracks were placed to match the density in the photos, not fixture by fixture.
- The lobby's south and east extent follows the marked-up plan. No photo covers it.
- The bulkhead sits at the corridor mouth. The markup showed it about 1.6 m further south; this needs confirming.

## Next passes

1. Calibrate with 3 or 4 tape measurements (room length and width, joist height, entry width).
2. Materials: maple floor, blue corridor paint with the "rd" pattern, VCT, ceiling tile, white steel, orange door, brick outside.
3. Props and art: pedestals, scrolls, instrument plinth, desk dressing.
4. VR optimisation: bake lighting, join meshes per material, LODs for the joists and track heads,
   and add a navmesh or teleport floor.
