# The Strong One (episode 1, reference episode)

- **Series:** Hadith in the House · **Tier:** short, ~15 s · **Panels:** 8 (7 rendered + lantern card)
- **Lesson:** real strength is controlling yourself when angry.
- **Source:** Sahih al-Bukhari 6114 (also Muslim 2609). Supporting: Bukhari 6115
  (seeking refuge from Shaytan when angry). Wudu-for-anger (Abu Dawud 4784) left out: weak.
- **Cast:** Kareem, Rayan, Jiddo, the Whisper. No new characters.
- **Story slides:** https://claude.ai/artifact/HcBH67fYFLtFc8WbKz7Q7D (slide ids p1–p8 =
  panel numbers). Panels rendered December 2026 on Higgsfield, Nano Banana 2;
  images in `assets/episodes/the-strong-one/`, deck source in `assets/example-deck/`.
- **Status:** storyboard rendered; awaiting the user's review, then a MAGI-2 test clip.
- An earlier draft used Uncle Sadiq scraping the car with a wheelbarrow; replaced
  so episode 1 introduces no new character.

## Continuity sheet
- **Set:** compound courtyard, late afternoon, sun from the left. Ochre walls, blue
  metal door (left), mango tree (right), washing line with coloured cloths.
- **Car:** cream saloon, centre-right, FRONT FACING RIGHT. Mud print on the REAR
  door from panel 2 onward (visible in 2, 4, 6, soft in 7).
- **Positions:** Rayan left (by the blue door), Kareem centre/right of him; Jiddo
  enters from the blue door (panel 4 background, panel 7 left).

## Panels
| # | Time | Shot | What we see | Bubble / text | Light | Higgsfield job |
|---|---|---|---|---|---|---|
| 1 | 0:00–0:02 | Wide | Kareem polishes the car; Rayan juggles a football by the blue door | Kareem: "Look at that shine!" | Normal | 78c1ff81-0962-409e-8838-7a8415c43971 |
| 2 | 0:02–0:03 | Medium | Football smacks the rear door, mud print; Rayan hands over mouth | SFX "THUD!"; Rayan: "Oops…" | Normal | 86f3ade4-81cd-4eab-8d6f-18a3bc6763df |
| 3 | 0:03–0:05 | Close-up | Kareem's jaw clenched, cloth crushed; the Whisper at his ear | Whisper: "Shout! Show him who's boss!" | Pull (violet) | 512fa3a6-30ea-4206-82d1-cc3df5fac55c |
| 4 | 0:05–0:06 | Two-shot | Kareem points at a tearful Rayan; Jiddo watches by the door | Kareem: "Rayan! How many times—"; caption "Jiddo is watching." | Pull | 5e6a5f26-3151-424c-b0ad-65ab27f3974d |
| 5 | 0:06–0:08 | Close-up | Eyes closed, hand on chest; Whisper dissolving | Thought: "A‘udhu billahi min ash-shaytan ir-rajim"; caption gloss | Turn | ec26e695-2522-41ea-9253-6d3748806034 |
| 6 | 0:08–0:09 | Medium | Kareem kneels, hand on Rayan's shoulder; mud still on car; Jiddo walks out of the blue door towards them (sets up panel 7) | Kareem: "It's only mud. Wash it with me?" | Normal | 614a0e11-4bcb-4608-bf93-0bdf5365568f (first render without Jiddo: 96b91f61-6ca0-4a09-a309-d4f5042038e2) |
| 7 | 0:09–0:10 | Three-shot | Jiddo's hand on Kareem's shoulder; Rayan hugs Kareem | Jiddo: "That, my son, is real strength." | Warm gold | 15aefcb7-8396-428b-8e13-fb25d00ce6e1 |
| 8 | 0:10–0:15 | Lantern card | Hadith in Arabic + English + "Sahih al-Bukhari 6114" (built in the edit) | — | Gold | — |

## For the scholar
Confirm the English wording of Bukhari 6114 and the use of Bukhari 6115 for the
remedy, and that a father raising his voice at his son (then stopping) is
acceptable framing for a children's audience.

## Animation pass 1 (MAGI-2) — rejected

Rejected by the producer: each clip started on its own panel, so the cut was a string of hard cuts with no continuity, and the storyboard bubbles were wrongly burned into the video. Kept for the record only.

Each panel animated with its panel image as `start_image`, 9:16, 4 s, 1080p, `generate_audio: false`, about 10 credits per clip.
Rough cut: trimmed clips (P1 0–2.0 s, P2 0–1.4, P3 1.0–3.0, P4 0.3–1.5, P5 0.5–2.3, P6 1.0–2.2, P7 1.4–3.2) with the deck's bubbles rendered as overlays, then the lantern card (Arabic, English, source, each fading in). 14.7 s, silent.

| Panel | MAGI-2 job | Notes |
|---|---|---|
| 1 | 7068cb30-c0fc-4ebc-9838-fb47f215558d | Polishing, juggling; subtle motion |
| 2 | eb31181f-624a-4ce7-8330-5bd12756ab71 | Ball rolls off the door, Rayan's hands to mouth |
| 3 | 42bdf56d-ecb0-4293-8da1-0b6e29b160a1 | Strongest clip: Whisper glows violet, colour drains |
| 4 | db79e133-7c38-4552-9a5b-95cb23381d20 | Faint violet wisp lingers by the tree (reads as the Whisper) |
| 5 | 7fa7d202-da87-4d23-a0e0-a11f6d08268d | Whisper dissolves, light warms back to gold |
| 6 | 456bc756-7959-4567-a06c-45eed2dfa32c | Jiddo walks towards them from the blue door |
| 7 | e9c4f3fd-d853-4e21-8ba2-7995b094a43f | Hug; a lens flare at ~3.5 s, so trim before it |

## Animation pass 2 (MAGI-2, linked) — final cut

Each clip uses panel N as `start_image` and panel N+1 as `end_image`, so clip N ends on the exact frame clip N+1 starts on: one continuous story, no hard cuts. No speech bubbles in the video (bubbles belong to the storyboard only). 9:16, 1080p, `generate_audio: false`.

| Link | MAGI-2 job | Length | Action |
|---|---|---|---|
| P1→P2 | bff946ab-f372-4b60-a3bb-e67e22af1dc9 | 5 s | Kick, ball smacks the rear door, bounces away |
| P2→P3 | 711d6646-9908-45aa-acb4-b5de134efff9 | 4 s | Kareem stares at the mud; colour drains; the Whisper slides in |
| P3→P4 | 5b42bc15-8bc7-472c-b538-f15a9ab9e7c2 | 4 s | Kareem rounds on Rayan; pull back; Jiddo by the door |
| P4→P5 | b27ab503-d81b-4c1f-ac78-0c8748168572 | 4 s | Kareem sees Jiddo, stops, hand to chest, eyes closed |
| P5→P6 | bfcf1275-da90-400a-81e6-2563c159569f | 5 s | Whisper gone, gold light back; Kareem walks over and kneels |
| P6→P7 | c1319c0b-6732-408f-a43e-48065861296a | 4 s | Rayan hugs him; Jiddo's hand on his shoulder |

Edit: clips played at 1.1x and motion-interpolated from 25 to 30 fps (ffmpeg `minterpolate` mci), joined end to start (first frame of each later clip dropped). Lantern card cross-fades in after the hug: Arabic first, the English fades in as the narrator reaches it, then the source; slow 7% push-in. 36 s total, -14 LUFS.

Sound: Epidemic Sound effects via Higgsfield (Zongo village ambience, kick, thud on the car, ball bounces, two low swells for the Whisper, a breath as Kareem calms, a shimmer as the Whisper dissolves, a chime on the card); a wordless humming bed (ElevenLabs Music v2.5, job 0c1e7c8c-6a29-46b4-8764-1d392fe610e9) ducked during the tension; English narration (Gemini TTS, voice Algieba): "The Prophet, peace and blessings be upon him, said: The strong is not the one who overcomes people by his strength, but the one who controls himself while in anger." It starts as Jiddo reaches Kareem.
