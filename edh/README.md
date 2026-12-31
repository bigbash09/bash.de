# Experiential Design History: Quest app

| Folder | What it holds |
|---|---|
| `unity/` | The Unity 2022.3.62f3 project: scripts, shaders, one-click setup. Its rooms, light, pictures and sounds are made by `build/` and not kept in git. |
| `build/` | Everything that makes those files. |
| `export/` | Saves every asset for people without the project: 3D files, vector graphics, Figma pages, and one folder with it all (`pack.py`). |
| `preview/` | The gallery scene (`hub_scene.py`) and preview renders. |

## Remaking the content (Blender 5 as a Python module, Node with Playwright)

```
python build/content.py                                                 # every word: lines, panels, labels -> content.json
python build/studio_textures.py ; python build/africa_textures.py ; node build/art/make_art.js ; python build/letters.py
python build/hub.py ; python build/studio.py ; python build/court.py ; python build/village.py ; python build/common.py
python build/finish.py Hub Bauhaus1 Kumasi Printing                     # denoise, reflections, textures
node build/make_ui.js ; python build/make_voice_batch.py ; python build/make_sound.py
python build/assemble.py --zip                                          # build/out/EDH_Quest_v1.1.zip
```

`hub.py --only=bcd` rebakes single light maps, `--geometry` changes moving parts and named points without baking.

## Checks

`build/check/view.js` draws the finished files with the headset's formulas. `compile_scripts.py` and `compile_shaders.py`
compile the C# and shaders against an unpacked copy of Unity's own libraries: set `UNITY_LIBS` for the scripts, and run the shader check from a folder that holds `Packages/`.

`check_names.py` makes sure every line, panel, sound, point and part the scripts ask for exists.

`sim/` plays the lessons without Unity: `build.sh` compiles the project's own scripts against a very small stand-in engine,
and `run.sh "village hands" "village badly" ...` sends a visitor made of code through a room. Rooms: gallery, bauhaus, court,
village, home. Ways: hands (carry and press), badly (wrong answers and quick clicks), mouse. It finds steps that get stuck and
panels that open inside walls. It does not replace a visit in the headset.
