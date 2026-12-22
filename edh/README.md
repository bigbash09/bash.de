# Experiential Design History (EDH)

VR experience for Meta Quest 3S, built in Unity on top of the gallery in `../gallery3d`.

- `preview/hub_preview.py` builds the hub (welcome panel, globe, six pedestals, floating title) inside the gallery `.blend` and renders it.
  - Needs `gallery3d/export/` first: `python ../gallery3d/make_all.py --no-render`
  - Then: `python preview/hub_preview.py welcome hub popup` (`--fast` for quick tests)
- `preview/ui/` holds the panel and label designs (HTML); `node preview/ui/shoot.js` turns them into `preview/tex/*.png`.
- `preview/renders/` holds the finished previews.

Fonts: Jost and Fredoka, both under the SIL Open Font License. Map outline: Natural Earth (public domain).

Not built yet: the Unity project, controllers, voice, and the Bauhaus rooms. The flow and build order are in the "Flow and build plan" tab of the project document.
