# Production

## Tools
- **Higgsfield** (connected as an MCP server): images and video. The free plan
  runs one job at a time and has almost no credits; the recommended plan is Plus
  (about $30/month, 1,200 credits).
  - Panels and frames: `nano_banana_2` (~1.5 credits, accepts reference images
    as job IDs or uploaded media IDs) or `seedream_5_5` (~1.5 credits) for
    character sheets. Previews: `z_image` (~0.15).
  - Video: Seedance 2.5 (720p ≈ 7 credits/second) for key acting shots; MAGI-2
    (~15 credits per 6 s clip at 1080p) for the rest.
  - Upload a character sheet with `media_upload` → curl PUT → `media_confirm`,
    then pass its media ID in `medias` with the model's reference role.
- **Gemini TTS** (`gemini-2.5-flash-preview-tts`, free tier, network secret on
  generativelanguage.googleapis.com, header `x-goog-api-key`): English narration.
  Voices tested: Algieba (warm), Charon (deep), Sadaltager (teacherly). Ask the
  model for a brisk, warm delivery or takes run long.
- **ffmpeg** in the container for the edit; Playwright/Chromium for HTML → PDF.

## Panel image prompt template

```
Stylised 3D animated feature film still, vertical 9:16. [SET: e.g. a West African
Zongo compound courtyard, ochre plastered walls, a mango tree, washing line,
blue metal door], [TIME/LIGHT: late-afternoon warm sun from the left, soft global
illumination | desaturated with violet shadows | warm gold glow].
[SHOT: medium shot / close-up / wide], [CHARACTER from the attached sheet, with
the canonical outfit from cast.md], [ACTION and EXPRESSION in one sentence].
[Other characters and where they stand: left/right per the continuity sheet].
Big expressive eyes, soft rounded forms, rich materials, cinematic depth of field.
No text, no letters, no speech bubbles, no watermark.
```

Attach every character sheet that appears in the panel. Keep the same model and
settings for the whole episode. Generate the panel set in order and compare each
with the previous one before moving on.

## Cost guide
- Story slides for a 15 s episode: 7–9 panels ≈ 11–14 credits on nano_banana_2.
- A 15 s video: ~7 clips; Seedance for 2 key shots plus MAGI-2 ≈ 100–130 credits.
- Retakes: budget 20% extra.

## Edit
Captions burned in (Figtree), Whisper lines in italics, Arabic in Amiri at the
lantern card, source line on screen, end card with the rooftop lantern. Export
9:16 1080 × 1920. Qur'an and adhan from cleared human recordings only.
