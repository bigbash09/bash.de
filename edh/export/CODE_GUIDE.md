# The code, file by file

Open `Experiential_Design_History.code-workspace` in Visual Studio Code. The folders on the left are in the order the project was made.
You can read every file without installing anything. To run the Python, see the end of this page.

## 1. The first gallery: `gallery3d`

| File | What it does |
|---|---|
| `build_gallery.py` | Builds the room from measurements: walls, windows, doors, ceiling joists, ducts, light tracks, corridor. **Start here.** The sizes are at the top, in `P`. |
| `make_plan.py` | Draws the floor plan from those same sizes. |
| `textures.py` | Makes every surface picture (maple, brick, paint) with maths. No photographs. |
| `materials.py` | Puts the surfaces on the model and adds pedestals and the wall logo. |
| `make_all.py` | Runs everything and makes the pictures. |
| `export_unity.py` | Saves the model for Unity. |

## 2. The VR rooms: `edh/build`

| File | What it does |
|---|---|
| `content.py` | Every word in the app: narration, panels, labels. |
| `hub.py` | The gallery with the globe and pedestals. The scene itself is in `edh/preview/hub_scene.py`. |
| `letters.py` | The 25 letters of the floating title. |
| `studio.py` | The Bauhaus studio, Weimar, 1922. |
| `studio_textures.py` | Its surfaces. |
| `court.py` | The court at Kumasi, 1817. |
| `village.py` | The printing village, 1924. |
| `outdoor.py` | Houses, trees, cloth and signs that both Adinkra rooms use. |
| `africa_textures.py` | Their surfaces: clay, thatch, silk, stamped cloth. |
| `common.py` | The controllers, the tutorial cube and the study frame. |
| `edhlib.py` | Shared tools: fitting surfaces, baking light, saving room files. |
| `finish.py`, `stitch.py` | Clean up the baked light and close hairline gaps. |
| `make_voice.py`, `make_voice_batch.py` | Record the narration with a computer voice (Google Gemini), then check it by writing it back down. |
| `make_sound.py` | Makes all 29 sounds with maths. |
| `make_ui.js` | Draws every panel, button, caption and label. |
| `art/make_art.js` | The printed pieces on the studio walls. |
| `assemble.py` | Puts everything into the Unity project. |
| `check/` | Tests: a visitor made of code plays each room, well and badly. |

## 3. UI and logo: `edh/design`

`kit.js` holds the logo, colours, type, glass and buttons. **Start here for the look.** `screens.js` and `adinkra.js` use those parts to draw the design screens.

## 4. Flow chart: `edh/flow`

`content.py` holds every step. `board.py` places them. `draw.js` draws the chart.

## 5. The Unity project: `edh/unity`

C# scripts in `Assets/EDH/Scripts`. Each room has one file that runs its lesson: `HubFlow.cs`, `BauhausFlow.cs`, `CourtFlow.cs`, `VillageFlow.cs`.
`Rig.cs`, `Hand.cs` and `Carry.cs` handle moving, pointing and picking up. `Cloth.cs` is the printing. The way surfaces look is in `Assets/EDH/Shaders`.

This folder has the scripts only. The project you can open and build is in `EDH_Quest_v1.1.zip`, sent earlier.

## 6. This export: `edh/export`

`export_models.py` saved the 3D files, `vectors.js` the graphics, `boards.js` the Figma pages, `pack.py` this folder.

## To run the Python

1. Install Python 3.13.
2. In the terminal: `pip install bpy==5.3.1 pillow numpy scipy`. `bpy` is Blender without its window.
3. In the folder `gallery3d`: `python make_all.py --clay` builds the plain first gallery.

The commands that rebuild the VR rooms, in order, are in `edh/README.md`. Baking the light for the rooms is slow.
