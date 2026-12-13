# Episode 2: One Coin (Ayah in Real Life)

- **Lesson:** Al-Baqarah 2:261, spending in the way of Allah is like one seed that
  grows seven ears, each with a hundred grains.
- **Translation on screen:** Saheeh International. Arabic on the card is the
  standard voweled script (the Uthmani marks render badly in Amiri).
- **Recitation:** Sheikh Ali al-Hudhaifi, real recording, per-ayah file
  `https://everyayah.com/data/Hudhaify_128kbps/002261.mp3` (33.97 s; pauses at
  12.3, 22.9 and 29.0 s). Never an AI voice and never an imitation of a reciter.
  Confirm the rights for a monetised channel before publishing.
- **Cast:** Rayan, Jiddo, the Whisper (only out in the street, by the sweets cart).
- **Status:** style frames approved (deck `https://claude.ai/artifact/RzPbYG63yUghDL8uCv1BuV`,
  slides a1–a7); animation pass 1 delivered for review (48.6 s).

## Continuity rules learned on this episode

- The sadaqah box has ONE fixed place: on its post against the right-hand green
  post of the masjid gateway, in every shot that shows it.
- Jiddo is always a full-height adult; Rayan's head reaches his chest.
- The Whisper and the sweets cart stay across the lane. Never put them in a
  shot whose background reads as the masjid courtyard.
- The courtyard is alive: worshippers in kufis and kaftans, women in hijab,
  walking or talking quietly.
- The seed moment shows exactly seven ears. Nano Banana kept drawing six or
  nine; Seedream 5.5 (`seedream_5_5`) fixed the count as an edit of the frame.
- To move a prop, do not attach the old frame as a reference (the model copies
  its layout); attach a frame that already has the prop in the right place.

## Style frames (Nano Banana 2, deck)

| Panel | Job | Notes |
|---|---|---|
| 1 | 00d708db-79bb-40ee-8e11-7a38023bec18 | Box at the gateway; colour-corrected |
| 2 | 55a7a99f-7c47-42c2-9560-bc364ba9dad0 | Rayan tempted, cart behind |
| 3 | d7944cc1-6fd8-4e00-917d-87bb0729b234 | Whisper by the cart, violet |
| 4 | c72c16b2-39c2-4837-917b-fd04c5ac4ee0 | Rayan and Jiddo at the gate |
| 5 | 13a37461-3c2a-4618-b1c1-f95b854dade8 | Clink |
| 6 | 859dbd5e-bf5f-470e-bfb4-6188290ad514 | Seed; Jiddo full height |
| 7 | 8ca4f7c0-de68-4581-9c13-363363bfeade | Walking home |

## Animation keyframes (fixes made for the video only)

| Panel | Job | Change from the style frame |
|---|---|---|
| 1 | 08e3dc5f-5556-4ac3-bb9d-a61fa3bd20ec | Worshippers in the courtyard |
| 2 | 55a7a99f-7c47-42c2-9560-bc364ba9dad0 | none |
| 3 | d7944cc1-6fd8-4e00-917d-87bb0729b234 | none |
| 4 | afc7a115-df19-41fb-a4b7-4c23a4aa5fc3 | Worshippers in the courtyard |
| 5 | c059f8d3-6cef-49ff-932c-e851b0469afc | Cart and Whisper removed; courtyard behind |
| 6 | d05fadf9-4bb7-4b54-b912-9e5767a15a7c | Seven ears (Seedream edit); worshippers |
| 7 | 17e1f253-5ee7-43e7-aa7f-94fa667a35cd | Cart removed; worshippers; stray figure removed |

## Animation pass 1 (MAGI-2, linked, 9:16, 1080p, no model audio)

| Link | Job | Length |
|---|---|---|
| 1→2 | c910e05b-59ea-4da2-8960-db8cfe650215 | 4 s |
| 2→3 | a6b38c0f-116c-46d0-b6de-09bc2b1fdb88 | 4 s |
| 3→4 | 92e3125b-f3d2-4166-abf5-4614e39d7a8e | 5 s |
| 4→5 | a8263862-970b-4868-a8b3-ef8bac6741dd | 4 s |
| 5→6 | 44d969db-0f5f-48fe-82a0-5b79c38672e3 | 5 s |
| 6→7 | 88693afd-f374-49d0-bc24-33a1139520a0 | 5 s |

## Sound

No music anywhere (the recitation must not sit over music). Epidemic Sound via
Higgsfield: African village ambience, a low swell as the Whisper appears,
footsteps on sand, a coin dropping into a wooden box. The recitation starts as
Rayan reaches Jiddo, so the seed grows while the reciter speaks of the seed;
ambience drops low under it and fades out on the lantern card.

## Edit (pass 1)

Clips at 1.0x, motion-interpolated from 25 to 30 fps (ffmpeg `minterpolate`
mci), first frame of each later clip dropped, joined end to start: story 27.7 s.
The recitation starts at 13.0 s as Rayan reaches Jiddo; the coin clinks at
18.0 s. The lantern card cross-fades in at 27.7 s: Arabic, then the English at
+2 s, then "Al-Baqarah 2:261" and the reciter credit at +4 s, with a slow 6%
push-in. The recitation ends at 47 s; total 48.6 s, -14 LUFS. Script:
`assemble.sh` (story clips t1–t6, card PNGs carda/b/c, sfx, recitation).
