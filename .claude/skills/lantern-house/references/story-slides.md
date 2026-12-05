# Story slides (the storyboard deck)

Story slides are a swipeable deck in which **each slide is one panel** of the
episode. Swiping through must tell the whole story and land the lesson with no
narration and no explanation from us. They are the test of continuity before any
video is spent.

## Deck structure

1. **Cover**: episode title, series, lesson in one line, reference, length, cast.
2. **One slide per panel**, in order (6–9 for a 15 s episode).
3. **Lantern card slide**: Arabic, English, reference (this is also the last panel).
4. **Lesson & source slide**: full source block, supporting narrations, scholar notes.
5. **Continuity sheet**: who wears what, props, set, time of day, screen direction.

## A panel slide

Left: the 9:16 frame (463 × 824 px on the 1920 × 1080 canvas) holding the panel
image (or the staging sketch) with speech bubbles laid OVER it as real text.
Right: the panel card:

- Eyebrow: `Panel N of M · 0:00–0:02`
- Heading: the beat in 2–5 words ("The scrape")
- Action: one or two plain sentences of what we see
- Shot · Light · Sound: three short facts
- Continuity: what must match the previous panel

Footer: a progress strip with one segment per panel, the current one in gold, so
the viewer always knows where they are in the story.

## Speech bubbles

- One speaker per bubble, **8 words or fewer**, plain English. Local flavour is
  welcome ("Sorry o!") if it stays clear.
- Placement: near the speaker's head, never over a face, tail toward the mouth.
  Reading order is top-left to bottom-right; the first speaker is higher.
- Styles: family and neighbours: cream bubble, dark text. The Whisper: violet
  bubble, italic cream text. Inner thought or dhikr: dashed outline, no tail
  (or a trail of small circles). Sound effects: bold, slanted, no bubble.
- Arabic phrases a layperson may not know get a short English gloss in the
  caption of the same panel ("I seek refuge in Allah from Shaytan").
- At most two bubbles per panel, three in a crowd scene.

## Writing panels that read

- Each panel shows ONE change from the last (a new action, a new expression or a
  new character). If two things change, split the panel.
- The face carries the emotion: use a close-up for every emotional turn.
- Alternate shot sizes (wide → medium → close-up) so the eye is guided; never
  three of the same size in a row.
- The lesson must be visible in an action, not only said.
- The Whisper's appearance and exit are each a panel of their own.
- End on a human payoff BEFORE the lantern card, so the hadith confirms what the
  viewer already felt.

## Staging sketches (before panels are rendered)

When image credits are not available, draw each panel as a simple flat SVG
staging sketch: the set's key shapes, characters as colour-blocked figures in
their canonical colours (Kareem sky blue, Rayan light blue with an afro and rust
backpack, Salma sage and dusty rose, Jiddo white and cream, Sadiq green, the
Whisper crimson with violet smoke), and the light state as an overlay (violet
tint when the Whisper is winning, gold at the lantern card). Label them "staging
sketch" so nobody mistakes them for final art. Swap in the rendered 3D panel
later by replacing the `<svg>` with an `<img>` of the same size.

## Building it

Use the Slides artifact type in the Lantern House look: copy
`assets/story-deck.css` into `project/deck.css`; faces Young Serif (headings),
Figtree (text), Amiri (Arabic). One slide file per panel, ids `p1`, `p2`… so
panel numbers and slide ids match. Put the panel's image prompt in the slide's
speaker notes so it travels with the panel.

Start from `assets/example-deck/`: copy `deck.json` (change the title, order and
section names) and the slide closest to each beat (`p1` wide establishing, `p3`
close-up with the Whisper, `p4` over-the-shoulder, `p5` the turn, `p8` lantern
card, `lesson`, `continuity`). Reuse its SVG figures: Kareem, Rayan and Sadiq are
built from the same few shapes, so moving and rescaling them with `transform` keeps
them on-model from panel to panel.

### Checks learned on The Strong One
- A bubble or caption near the frame edge can be clipped: keep it inside the
  446x792 frame with about 70px of height per line of 24px text.
- SFX words get `white-space:nowrap` and must not cover the thing they describe
  (the scratch must stay visible).
- The lesson slide fits two short cards beside the hadith card, not three.
- Look at the deck once in the artifact emulator before handing it over.
