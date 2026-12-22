# He Answers You (Surah Al-Fatihah, picture story)

- **Status:** story and prompts written December 2026, awaiting the user's review; no pictures generated yet.
- **Format (user's choice):** 20 single pictures, 4:5, 3D look as in the episodes. ONE picture per image with a
  bubble and/or a short line. Not a comic page, not a booklet.
- **Lesson:** Al-Fatihah is a conversation; Allah answers each part of it.
- **Source:** the user's Tafsir Ibn Kathir text; spine is the hadith qudsi in Sahih Muslim 395 (Abu Hurayrah).
- **Credits:** the user wants none spent. Unlimited is refused from Claude Code; the connector says it works in Claude
  chat and Cowork. Seedream 4.5 has no unlimited mode through the connector; Nano Banana 2 does.

## Workflow
1. In Claude chat, with Higgsfield connected: attach `claude-chat-handoff.md`, say "Follow this file".
2. Bring the job ids back here. Download each into `art/<n>.png`.
3. Set bubble positions in `place.json` ({"5": {"x":400,"y":170,"tx":560,"ty":330}}), run `node compose.mjs`; results in `out/`.
`build.py` is the single source for text and prompts. `samples/` are mock-ups on Lights Out frames.

## Pictures
| # | Who | Bubble | Verse, answer, caption |
|---|---|---|---|
| 1 | rayan |  | The story of Surah Al-Fatihah |
| 2 | rayan | Quick, quick! They're starting without me! | Maghrib time. Rayan is in a hurry. |
| 3 | whisper | Faster! Nobody will notice. | Something always wants us to rush our prayer. |
| 4 | rayan | Done! That was fast! |  |
| 5 | jiddo | My son… who were you talking to? |  |
| 6 | rayan | Nobody, Jiddo. I was just praying. |  |
| 7 | jiddo | When you recite Al-Fatihah, Allah answers you. |  |
| 8 | rayan | He answers… ME? |  |
| 9 | (no people) |  | “I have divided the prayer into two halves between Myself and My servant, and My servant shall have what he asks for.” |
| 10 | rayan, whisper | A‘udhu billahi minash-shaytanir-rajim. | “I seek refuge with Allah from the cursed Shaytan.” Two more rak‘ahs, slowly this time. |
| 11 | rayan |  | 1:1 He begins with the Name of Allah. |
| 12 | rayan |  | 1:2 “My servant has praised Me.” |
| 13 | salma |  | 1:3 “My servant has extolled Me.” Ar‑Rahman: mercy for all creation. Ar‑Rahim: mercy for the believers. |
| 14 | kareem |  | 1:4 “My servant has glorified Me.” Nobody is watching. But that Day is coming. |
| 15 | rayan |  | 1:5 “This is between Me and My servant, and My servant shall have what he asks for.” |
| 16 | rayan |  | 1:6 |
| 17 | jiddo, kareem, salma, rayan |  | 1:7 “This is for My servant, and My servant shall have what he asked for.” |
| 18 | rayan | Jiddo… I WAS talking to Someone. |  |
| 19 | jiddo, rayan | Seventeen times a day, my son. At least. | Five daily prayers, seventeen rak‘ahs, Al-Fatihah in every one. |
| 20 | (no people) |  | Slow down today. You are being answered. |

## For the scholar
- Verse 3's answer: the Arabic is أَثْنَى عَلَيَّ عَبْدِي. The supplied English says "glorified" for both verses 3 and 4; we use
  "extolled" for verse 3 to keep the two apart.
- Verse numbering counts the Bismillah as 1:1 (Kufan count); the tafsir records that scholars differ.
- The supplied tafsir explains only up to Ar-Rahman Ar-Rahim. Verses 2 and 4 to 7 use its translation and the hadith's
  answers; pictures 12 and 14 to 17 are our illustrations, not tafsir.
- Picture 19: 17 = the obligatory rak'ahs of the five daily prayers.
- Allah is never drawn: His words appear only in a gold box with the reference.
