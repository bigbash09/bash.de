# Experiential Design History: Quest app

| Folder | What it holds |
|---|---|
| `unity/` | The Unity 2022.3.62f3 project: scripts, shaders, one-click setup. Its rooms, light, pictures and sounds are made by `build/` and not kept in git. |
| `build/` | Everything that makes those files. |
| `preview/` | The gallery scene (`hub_scene.py`) and preview renders. |

## Remaking the content (Blender 5 as a Python module, Node with Playwright)

```
python build/studio_textures.py ; node build/art/make_art.js
python build/hub.py ; python build/studio.py ; python build/common.py   # rooms and baked light
python build/finish.py Hub Bauhaus1                                     # denoise, reflections, textures
node build/make_ui.js ; python build/make_voice.py ; python build/make_sound.py
python build/assemble.py --zip                                          # build/out/EDH_Quest_Build1.zip
```

`hub.py --only=bcd` rebakes single light maps, `--geometry` changes moving parts and named points without baking.

## Checks

`build/check/view.js` draws the finished files with the headset's formulas. `compile_scripts.py` and `compile_shaders.py`
compile the C# and shaders against an unpacked copy of Unity's own libraries (paths at the top of each file).
