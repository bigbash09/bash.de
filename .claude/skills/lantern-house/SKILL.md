---
name: lantern-house
description: Series bible and episode workflow for "The Lantern House" (بيت الفانوس), a stylised 3D Islamic story series for Shorts, Reels and TikTok. Use whenever writing, storyboarding, generating panels or video for, reviewing, or publishing a Lantern House episode, story slides, character sheets or series material, or when the user mentions the Lantern House, Jiddo, Kareem, Salma, Rayan or the Whisper.
---

# The Lantern House: series bible and episode workflow

One family in a West African Zongo neighbourhood lives out ONE short lesson per
episode: a single hadith, a single Qur'anic verse, or a single moral lesson,
explained so a layperson gets it the first time. English narration and speech
bubbles; Arabic only at the lantern moment.

Read the parts you need:

| File | When |
|---|---|
| `references/cast.md` | Any time a character appears: canonical looks, personalities, names |
| `references/story-slides.md` | Building story slides (the storyboard deck) for an episode |
| `references/continuity.md` | Before writing panels or image prompts; when checking a sequence |
| `references/sources.md` | Choosing, quoting or checking a hadith or verse |
| `references/production.md` | Generating images or video, voice, edit, costs |
| `episodes/` | Worked episodes. `the-strong-one.md` is the reference example |
| `assets/story-deck.css` | The shared CSS for a story-slides deck (Slides artifact type) |
| `assets/example-deck/` | The Strong One deck files (deck.json + slides): copy a slide as the starting point for a new panel; its SVG figures are the staging-sketch vocabulary |

## Non-negotiables (check every episode against these)

1. **Never depict** the Prophet Muhammad ﷺ, any prophet, his wives or family, the
   Companions, angels or Allah. No face, body, silhouette, hand, shadow or voice
   actor. Seerah is told only through places, objects and light, with Jiddo and
   Rayan the only people on screen.
2. **Authentic sources only**: sahih or hasan, with collection and number. A weak
   narration is dropped however moving. A hadith is never labelled "Qur'an" and a
   verse is never labelled "hadith".
3. **No character is named after a prophet or a Companion** (no Musa, Yusuf,
   Ibrahim, Isa, Idris, Yahya, Ali, Umar, Bilal, Khadijah, Aisha, Fatimah…), so no
   viewer confuses a cast member with history.
4. **The Whisper is temptation, not a demon.** Stylised, a little comic, never
   horror. He loses every episode and never enters the masjid.
5. **No text from the image model.** Speech bubbles, captions, Arabic and source
   cards are added in the deck or the edit with real fonts. Image prompts always
   say "no text, no letters, no speech bubbles".
6. **Qur'an recitation and the adhan are real human recordings**, never AI voices.
7. **One lesson per episode**, and it is named on screen with its reference.
8. A scholar or trusted teacher reviews every script before publishing.

## Episode lengths

| Tier | Length | Panels | Use |
|---|---|---|---|
| **Short (default)** | ~15 s | 6–9 | One simple visual moment or moral. Hook, turn, choice, payoff, lantern card |
| Standard | 30 s | 8–12 | A small arc with one complication |
| Flagship | 50–60 s | 10–14 | Seerah Nights, Friday episodes, compilations |

At 15 s there is no room for narration over the story: the story is told by
picture and speech bubbles, and the only voice-over is the hadith or verse at the
lantern card (about 4–5 s). Every panel must read in under two seconds.

## The beat shape every episode follows

1. **Setup**: who, where, the normal moment (one panel).
2. **Trigger**: the thing that goes wrong or tempts (one panel).
3. **Pull**: the wrong choice looks attractive; the Whisper may appear; the scene
   desaturates and shadows go violet.
4. **Turn**: something makes the character pause (a child watching, a memory of
   Jiddo, a word of dhikr). The violet starts to warm.
5. **Right choice**: the action that embodies the lesson.
6. **Payoff**: the human result (relief, a smile, a child's line).
7. **Lantern card**: the scene turns gold; Arabic writes on, then English, then the
   reference. Same treatment every episode.
8. (Optional) **Close**: rooftop lantern end card with a question for comments.

## Three series

- **Hadith in the House**: everyday character in warm ochre interiors and the
  compound courtyard. The Whisper appears here most.
- **Ayah in Real Life**: a modern problem met by one verse. Daylight, cool blue
  grade warming to gold.
- **Seerah Nights**: Jiddo tells Rayan a seerah moment on the rooftop at blue
  night. The story itself is shown only through places, objects and light.

## Workflow for a new episode

1. **Lesson**: pick or receive the hadith/verse. Fill the source block in
   `references/sources.md` format: Arabic, English, collection and number,
   grading, narrator, and any parallel wording. Flag anything doubtful.
2. **Story**: write the beats (above) in one line each, then the panel list.
   Check rule 3 for every new name.
3. **Panels**: for each panel write timecode, shot, action, speech bubble (8
   words or fewer, one speaker), light state, and continuity notes, following
   `references/story-slides.md` and `references/continuity.md`.
4. **Story slides**: build the deck (Slides artifact type, `assets/story-deck.css`),
   one panel per slide, so swiping through tells the whole story with no
   narration. Until panels are rendered, use staging sketches.
5. **Image prompts**: one per panel, from the template in
   `references/production.md`, with the character sheets attached as references.
6. **Review**: run the checklist in `references/continuity.md` and the
   non-negotiables above. Note what the scholar must confirm.
7. **Save the episode** as `episodes/<slug>.md` so later work can build on it.

## Voice and tone

Warm, plain English. Short sentences. Gentle humour. Characters are never
villains (the person who causes the problem stays likeable; the temptation is
the pull, not the people). Kids' lines are honest and a bit blunt. Elders speak
with warmth, not lectures.
