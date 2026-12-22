# Say It Again (Surah Al-Fatihah, picture story)

- **Status:** story and prompts written December 2026, awaiting the user's review; no pictures generated yet.
- **Replaces** "He Answers You" (rejected: one living room, reused Lights Out frames, Jiddo saying "my son" to Rayan).
- **Format (user's choice):** 20 single 4:5 pictures, 3D look, one picture per image with a bubble and/or short line.
  A new place in nearly every picture. NEVER reuse video frames or earlier episode pictures, not even in mock-ups.
- **Story:** Rayan is tired of saying Al-Fatihah every day. Jiddo takes him on a day's journey where each verse turns up in
  real life, until he is lost in a dust storm and the words he was tired of are the ones he needs.
- **Lesson:** Al-Fatihah is not repetition; it is you talking to Allah, and He answers.
- **Source:** the user's Tafsir Ibn Kathir text; hadith qudsi Sahih Muslim 395 (Abu Hurayrah).
- **Credits:** the user wants none spent. Unlimited is refused in Claude Code, so pictures are made in Claude chat.

## Workflow
1. In Claude chat with Higgsfield connected, attach `claude-chat-handoff.md` and say "Follow this file".
2. Bring the job ids back; download each into `art/<n>.png`; set bubbles in `place.json`; run `node compose.mjs`.
`build.py` is the single source for text and prompts.

## Pictures
| # | Place | Bubble | Verse, hadith, caption |
|---|---|---|---|
| 1 | Red road, giant baobab, sunrise |  | A journey through Surah Al-Fatihah |
| 2 | Neighbourhood masjid steps, dawn | Rayan: Al-Fatihah AGAIN? We say it every day! | After Fajr. |
| 3 | Masjid courtyard, neem tree | Jiddo: Come on a journey with me, Rayan. Then ask me again. |  |
| 4 | Family compound gate, morning | Kareem: I'll meet you in the village before dark! | Mama baked bread for Jiddo's old village. |
| 5 | Misty river bank, painted canoe | Rayan: Bismillah! | 1:1. Every good thing starts with His Name. |
| 6 | Middle of a wide river, sunrise | Rayan: Who takes care of ALL of them? | 1:2. |
| 7 | Green millet farm, sudden rain |  | 1:3. Rain on every farm. Mercy for all creation. |
| 8 | Crowded market, mango stall | The Whisper: She gave you too much. Keep it! Nobody saw. | At the market. |
| 9 | Dye yard, hanging indigo cloths | Rayan: A‘udhu billahi minash-shaytanir-rajim! | “I seek refuge with Allah from the cursed Shaytan.” |
| 10 | Back at the mango stall, late morning | Rayan: One Day, I'll be asked about this. | 1:4. |
| 11 | Deep stone well, burning noon | Rayan: It's… too… heavy! | One deep well. One small boy. |
| 12 | The well, water at last |  | 1:5. Ask Allah first. Then pull. |
| 13 | Crossroads in a dust storm | Jiddo: Rayan… what do you ask Allah for, every single day? | Then the dust came, and the road disappeared. |
| 14 | Inside the dust storm | Rayan: Guide us to the straight path! | 1:6. The words he was tired of saying. |
| 15 | Straight road to the village, dusk | Rayan: BABA! | The road was there all along. |
| 16 | Village square, shared bread |  | 1:7. |
| 17 | Campfire outside the village, stars | Jiddo: Now the secret. Each time you say it, Allah answers you. |  |
| 18 | Tiny mud-brick masjid, moonlight |  | “I have divided the prayer into two halves between Myself and My servant, and My servant shall have what he asks for.” That night, he says every word slowly. |
| 19 | Round guest hut, before dawn | Rayan: Baba! Wake up! It's time to say it AGAIN! | The next morning. |
| 20 | Path to the mud-brick masjid, sunrise |  | They are not just the same words. They are you, talking to Allah. |

## Continuity
One day: dawn (2-3), morning (4-7), midday market and well (8-12), dust storm (13-14), dusk (15), night (16-18), next dawn (19-20).
Basket with yellow cloth from picture 4 to 16. Rayan wears his backpack until 16. Kareem's promise (4) pays off in 15.

## For the scholar
- The supplied tafsir explains up to Ar-Rahman Ar-Rahim. For verses 2 and 4 to 7 the scenes are our illustrations.
- Bismillah is counted as 1:1 (Kufan count); the tafsir records that scholars differ.
- Picture 9: seeking refuge when tempted; the Whisper stands for temptation, not Shaytan himself.
- Picture 13-15: a supplication followed by a cleared road; confirm it does not read as a promise of instant results.
- Allah's words appear only in a gold box with the reference; nothing is drawn.
