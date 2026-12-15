# Ayah Shorts

## Series format (chosen): format B on the user's template, no character

Each episode is the design template, animated: surah title and chapter at the top in Cinzel, the verse
inside the arch synced to the recitation, then the English meaning typed out in Cinzel. There is no
narrator or character.

| File (`out/`) | Size | Length |
|---|---|---|
| `nahl-16-90_2160x3474.mp4` | 2160×3474 (2× the template), 30 fps, H.264 High 5.2, AAC 256k | 28.7 s |
| `nahl-16-90_1080x1736.mp4` | 1080×1736 | 28.7 s |

**Episode 1:** An-Nahl 16:90, recited by Maher Al-Muaiqly (EveryAyah `MaherAlMuaiqly128kbps/016090.mp3`,
16.1 s). Husary's recitation of this verse runs 33.5 s and would break the 30 s limit before the
translation even starts.

### Timeline (`src/build_episode.py` → `timing/nahl-16-90.json`)

| Time | What happens |
|---|---|
| 0.1–1.3 s | Title opens from the centre; the chapter line rises in, its rules draw outward and the diamonds pop |
| 0.45 s | The full verse fades in as a 36% ghost |
| 1.0–17.0 s | Recitation. A gold pill springs from word to word on each onset; the word inside turns cream, then settles to ink once recited. The pill's glow and scale follow the reciter's loudness, and it pulses when Maher repeats يَعِظُكُمْ |
| 17.2 s | A gold shimmer runs right-to-left across the finished verse |
| 17.8 s | The divider draws out from the centre; its diamonds pop |
| 18.4–26.1 s | The translation types out character by character (30 cps, small pauses at commas and full stops) with a gold caret |
| 26.1–28.7 s | Hold on the finished card |

### Making a new episode

1. Copy `episodes/nahl-16-90.json`. Set the title, chapter label, audio file, the words (Arabic, start
   time in the clip, line 0–2, optional waqf `mark`, optional `repeat_at` when the reciter repeats a
   word) and the six translation lines exactly as they should break.
2. `python3 src/build_episode.py <episode>` builds the timeline and the audio mix.
3. `node src/render_episode.mjs <episode> --stills 2,10,20` checks frames; without `--stills` it renders
   both videos.

The layout (`LAY` in `src/template.html`) was calibrated against the design file
(`assets/design-nahl-16-90.webp`) to within 1–3 px. The background (`assets/bg-nahl@2x.png`) is the
template rebuilt at 2× with the title removed, so the text is live and sharp at 2160 px.

**Font note:** the Arabic is set in Amiri Quran. The design uses a slightly different Uthmani face, so a
few letter shapes differ. Swap the `@font-face` in `src/template.html` if the design font file is
available.

---

# Pilot (earlier): three formats compared on Ad-Duha 93:3

One verse per episode, 4:5 (1080×1350, 30 fps), 30 s maximum. The Arabic is animated in sync with a
reciter, and the meaning follows once the verse ends. Three formats are built from the same verse so
they can be compared:

| File (`out/`) | Format | Verse treatment | Look | Length |
|---|---|---|---|---|
| `A_recitation-meaning_no-narrator.mp4` | Recitation + on-screen meaning, no narrator | **Ink sweep** | Lectern (white/gold) | 14.6 s |
| `B_recitation-narrator-meaning.mp4` | Recitation, then narrator explains the meaning | **Gliding karaoke pill** | Mihrab (cream/green) | 22.2 s |
| `C_recitation-narrator-tafsir.mp4` | Hook, recitation, then narrator: meaning + Tafsir Ibn Kathir (why/when/what happened) | **Word-by-word gloss** | Mihrab (cream/green) | 30.0 s |

`out/contact-sheet.jpg` shows seven frames from each.

**Pilot verse:** Ad-Duha 93:3, مَا وَدَّعَكَ رَبُّكَ وَمَا قَلَىٰ ("Your Lord has not taken leave of you, nor
has He detested you"). It was chosen because its reason for revelation is authentic (Jundub ibn Sufyan,
in Sahih al-Bukhari and Sahih Muslim, cited by Ibn Kathir), and because it recites in about 6 s, which
leaves room for narration within 30 s. The verses first considered run much longer: 39:53 takes 24 to
41 s and 16:90 takes 16 to 33 s depending on the reciter, so they leave no room for the narrator.
(The title on the supplied template, "Suratul Nahl 17:90", should read **16:90**; An-Nahl is surah 16.)

**Reciter:** Mahmoud Khalil Al-Husary, from EveryAyah (`Husary_128kbps/093003.mp3`). Every reciter in
EveryAyah's folder layout works the same way; only the word timings change.

## How the verse is synced to the recitation

1. **Word timings** (`src/prepare.py` → `VERSE`): each word's start and end in the recitation, plus one
   syllable keyframe inside longer words (`keys`). With the keyframe, the reveal slows on held
   consonants (the shadda in وَدَّعَكَ, رَبُّكَ) and on the long madd of قَلَىٰ, instead of moving at a
   constant speed.
   * For this pilot the timings were read from a spectrogram of the clip and checked by cutting the
     audio at each energy valley and transcribing every slice independently.
   * **For production, use quran.com's per-word segments** (`api.qurancdn.com/api/qdc/audio/reciters/{id}/audio_files?chapter=N&segments=true`),
     which give millisecond timings for every word and many reciters. That host is blocked in this build
     environment, so it needs to be allowed first.
2. **Amplitude**: the recitation's loudness is measured per frame (`rec_env`). The active word's glow,
   the pill's breathing and the reciter chip's level bars follow the voice itself, not a timer.
3. **Treatments** (`src/compose.html` → `renderVerse`):
   * **Ink (A):** the whole verse sits as a 13% ghost. A gold fill sweeps right-to-left across each word
     as it is recited, the word lifts 10 px into place, then settles from gold to ink over 0.6 s. The
     ayah marker ۝٣ blooms (spring scale and rotation) on the reciter's last syllable.
   * **Pill (B):** the full verse waits at 38% opacity. A gold pill springs from word to word on each
     onset (about 12% overshoot), the word inside turns cream, and the pill's glow and scale breathe with
     the reciter's loudness. At a line break the pill pops instead of sliding.
   * **Gloss (C):** each word rises out of a mask on its onset, gold while recited and green once done.
     Its English gloss (NOT · FORSAKEN YOU · YOUR LORD · AND NOT · DISPLEASED) slides up 0.1 s later. A
     hairline under the verse fills right-to-left with the recitation.
4. **No sound effects or music play under the recitation.** The mixer drops any effect that would land
   within 0.3 s of it.

## Motion language taken from the reference short

| Reference | Here |
|---|---|
| "Plugin No 1–5" step row | Header pill `AD-DUHA 93:3` + steps `VERSE · MEANING · CONTEXT`; the active step springs in |
| UI window over a grid background | The template's arch is the content window: drafting-corner brackets, dashed rules, a faint 36 px grid |
| Presenter in a framed box with corner reticles | Narrator window (bottom 40%) with gold border, L-brackets, cross ticks and a section tab (`MEANING` / `TAFSIR IBN KATHIR`) |
| Presenter hidden during UI-only shots | The narrator is never on screen during the recitation |
| Full-screen presenter for the hook | C opens full-bleed on the narrator with a headline pill, then shrinks into the window |
| 1–3-word captions, direct cuts, keyword in a solid pill | Same; the keyword pill fills left-to-right as its word is spoken |
| Pixel mascot hopping beside keywords | The series' 8-point star hops on each keyword |
| Highlight boxes snapping onto key text | Gold boxes snap (spring + 3 px shake + tick) onto the Arabic words the narrator is explaining |
| Zoom punches on emphasis | 5–6% punches on "mockery", "abandoned", "answered", "two reassurances" |
| UI screens swapping in the top window | C's context cards: Tafsir source, night sky with Night 1/2/3 moons, the mocker's quote typing in sync |
| Ends on a CTA pill | "Follow for one verse a day" + source line |

## The narrator

The character is a single still (`assets/narrator.webp`), turned into a talking head in code
(`src/puppet.py`):

* **Mouth:** 10 jaw-open levels, warping the lower lip, chin and beard along the lip line, with an inside
  mouth and teeth.
* **Eyes:** 4 blink levels.
* **Driving it:** the narrator's own loudness opens the mouth (fast attack, quick release, dead zone so
  pauses close it). Blinks are seeded, plus breathing, a slow head sway and a small nod on every keyword.

**Known limit:** without phoneme data the mouth cannot close fully on m/b/p, and the base image's smile
always shows. For production, use a lip-sync model on the character (or a rigged version of it). The
rest of the pipeline stays the same.

**Voice:** Gemini TTS, voice *Sadaltager*. It is a placeholder. It anglicises "Allah", so a human
voice-over is recommended.

## Content to verify before publishing

Have a qualified reviewer check these.

* **Translation:** Sahih International for 93:3 (A's on-screen text). The narration paraphrases it as
  "Your Lord has not left you, nor is He displeased."
* **Tafsir (C):** the Prophet ﷺ fell ill and did not stand for night prayer for two or three nights. A
  woman said "I think your devil has abandoned you", and Allah revealed the opening of Ad-Duha. Source:
  Jundub ibn Sufyan, Sahih al-Bukhari (Book of Tafsir, Surah Ad-Duha) and Sahih Muslim, cited by Ibn
  Kathir. Ibn Kathir also cites other reports about the pause in revelation.
* **"Revealed in Makkah · early period":** Ad-Duha is a Makkan surah.

## Rebuild

```bash
python3 src/puppet.py      # narrator sprites  -> assets/puppet/
python3 src/prepare.py     # timelines + mixes -> timing/<v>.json, timing/<v>.wav
node src/render.mjs A      # -> out/A_*.mp4   (also B, C)
node src/render.mjs C --stills 12,25   # single frames for checking
```

Needs Python (numpy, scipy, soundfile, opencv-python-headless), Node with Playwright/Chromium, and
ffmpeg. Each variant is defined as data in `VARIANTS` (`src/prepare.py`): narration clips, caption
groups with keyword words, and events (`step`, `verse`, `presenter`, `hbox`, `card`, `punch`, …)
anchored to a spoken word (`"C_main:42"`). A new episode means new word timings, new narration and a
new event list; the compositor stays the same.
