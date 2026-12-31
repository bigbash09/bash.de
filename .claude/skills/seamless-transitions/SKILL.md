---
name: seamless-transitions
description: Makes a multi-scene video flow as one continuous shot, with no jump cuts. Each scene turns into the next inside a moving shot (a web unravels and the chair and phone settle in its place), then the clips are joined with matched motion. Use for /seamless-transitions, for any storyboard being animated into a video, or when someone mentions jump cuts, continuity, seamless scenes, or one scene transforming into the next.
---

# /seamless-transitions: one unbroken shot from a storyboard

The rule: **a scene never ends, it becomes the next scene.** Something already in the picture
moves, opens, unravels, falls or is flown through, and the next scene is what is left.

You need still pictures for each scene (one key picture per scene, same style and shape), a video
model that takes a first and a last frame, and Python with `opencv-python-headless`, `numpy` and
ffmpeg. `${CLAUDE_SKILL_DIR}` is this folder.

## 1. Write the hand-over for every pair of scenes

Before spending anything, fill one line per join: *what in scene A carries us into scene B?*

| Hand-over | Example that worked |
|---|---|
| Transform in place | the silk house unravels into threads that sink; coins, trophy, chair and phone float down into its place |
| Fly through | the camera passes through the silk wall and is inside the house |
| Shrink or grow | push in to one thread until a spider is life-size on it; pull back until the thread is one of thousands |
| Weather or light change | the sky darkens, rain starts, the lamp goes out |
| Matching object | the wet web becomes a dusty cobweb in a sunny room, raindrops turn into gold dust |
| Wipe by an object | a broom fills the frame; when it passes we are somewhere else |
| Fall or sink | everything drops into mist; the camera follows into empty dark |
| Light becomes place | a glow behind a web rises and is the sunrise over the next scene |

Rules:
- Use a different hand-over each time, and let it say something about the story.
- Characters: someone who is in both scenes stays in the picture through the change, with the same
  clothes, side of frame and direction of travel. Someone new walks in from an edge or is found by
  the camera. Nobody pops in or out.
- If two key pictures share nothing (no shape, colour or object), fix a picture first. That is cheap;
  a failed clip is not.

## 2. Sound first, then lengths

Make the narration first and time each line. Clip N shows scene N and turns into scene N+1, so give
each clip the length of its line plus about 1 second, never under 4 seconds. The change belongs in
the second half, while the line finishes, so the next line starts on the new scene.

## 3. One clip per join

Clip N has scene N's picture as `start_image` and scene N+1's picture as `end_image`. Every picture is
used twice, which is why the clips meet. The last clip has only a start picture.

Higgsfield, MAGI-2 (`magi_2`): 9:16, 1080p, `generate_audio: false`, 4 to 30 s, about 2.5 credits a
second (check the price first). Prompt shape:

> One continuous unbroken shot, no cuts, no fades, no dissolves. [Style.] [What moves in scene A.]
> [The hand-over, step by step.] [What we arrive at.] Constant smooth camera speed from the first
> frame to the last. No text, no letters.

Say how the new things arrive ("float down slowly from above and settle"). Without that they fade in.

**Make the hardest join first, alone.** Look at it. Then make the rest in one batch.

## 4. Check every clip

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/check.py clip1.mp4 clip2.mp4
python3 ${CLAUDE_SKILL_DIR}/scripts/check.py clip1.mp4 --strip clip1.jpg   # then look at the picture
```

It reports hidden cuts and the last usable frame. MAGI-2 clips finish with 4 to 8 frozen or
stuttering frames: left in, they are the "stop and start" people notice as a jump cut.

## 5. Join them

Write `plan.json`; `out` is the last usable frame from the check:

```json
{"fps": 30, "overlap": 10, "clips": [
  {"f": "clip1.mp4", "in": 0, "out": 97},
  {"f": "clip2.mp4", "in": 0, "out": 121, "ease": true},
  {"f": "clip3.mp4", "in": 0, "out": 97}]}
```

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/join.py plan.json picture.mp4 --plan-only   # prints when each clip starts
python3 ${CLAUDE_SKILL_DIR}/scripts/join.py plan.json picture.mp4               # about 0.1 s per frame on 4 cores
```

- It drops the frozen tails, retimes to 30 fps, and morphs `overlap` frames across each join by following the motion.
- `"ease": true` when the camera changes direction at the join to the next clip (forward, then back). It
  slows both sides so it feels like a breath, not a bounce. Leave it out when the direction is the same.
- `"speed": 0.6` slows a calm clip down. This saves credits on long, quiet shots; don't use it on fast action.
- `"sfps"` is the clip's own frame rate if it isn't 25.
- If a clip starts nearly still, add a slow zoom over it in the edit and take it out again during the next move.

## 6. Prove the joins

1. Run `check.py` on the finished picture track: it should list no sudden jumps.
2. For every join, look at frames from about 6 before to 6 after, side by side. Look for doubled edges,
   a colour shift, or an object that moves sideways.
3. Fix a bad join by changing `overlap` on the first of the two clips, or adding `ease`. Use 3 for legs,
   hands, faces and anything else with thin moving parts (10 gave a spider ghost legs, 3 was clean),
   5 for one big object, 10 for scenery and camera moves. A person at a join always gets 3.
   Regenerate a clip only if the clip itself is wrong.

## 7. Sound carries it too

Start the next scene's sound 0.5 to 1 second before its picture and let the last one fade under it.
Text on screen fades in and out; two texts never overlap,
and a title leaves before an object floats behind it.
