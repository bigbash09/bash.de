"""Resolve each variant's script into an absolute timeline and build its audio.

Inputs   audio/husary_093003.mp3          recitation (EveryAyah, Husary 128kbps)
         audio/{B_main,C_hook,C_main}.wav narrator takes (Gemini TTS, voice Sadaltager)
         audio/*.words.json               word timestamps for the narrator takes
Outputs  timing/<variant>.json            everything the compositor needs, per frame
         timing/<variant>.wav             the final mix (recitation + narrator + sfx)

Run: python3 src/prepare.py
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "audio")
TIM = os.path.join(ROOT, "timing")
FPS = 30
SR = 48000

# ---------------------------------------------------------------- the verse
# Word boundaries were read off the spectrogram of Husary's 93:3 and confirmed
# by transcribing slices cut at each valley (see README). Times are in the clip.
# "keys" = [time fraction, reveal fraction]: one syllable keyframe inside the
# word, so the reveal sweep slows on held consonants and long vowels (madd).
VERSE = {
    "ref": "93:3", "surah": "Ad-Duha", "surah_ar": "الضحى",
    "reciter": "Mahmoud Khalil Al-Husary",
    "words": [
        {"ar": "مَا", "s": 0.03, "e": 0.75, "gloss": "not"},
        {"ar": "وَدَّعَكَ", "s": 0.75, "e": 2.42, "gloss": "forsaken you", "keys": [0.42, 0.45]},
        {"ar": "رَبُّكَ", "s": 2.45, "e": 3.60, "gloss": "your Lord", "keys": [0.63, 0.55]},
        {"ar": "وَمَا", "s": 3.60, "e": 4.22, "gloss": "and not"},
        {"ar": "قَلَىٰ", "s": 4.22, "e": 5.65, "gloss": "displeased", "keys": [0.44, 0.42]},
    ],
    "lines": [[0, 1, 2], [3, 4]],
    "translation": "Your Lord has not taken leave of you, [O Muhammad], nor has He detested [you].",
    "translation_src": "Sahih International",
    "clip_len": 6.3,
}


def load(path):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    if sr != SR:
        n = int(round(len(x) * SR / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return x.astype(np.float32)


def tempo(src, dst, factor):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter:a", f"atempo={factor}",
                    "-ar", str(SR), dst], check=True)


def envelope(x, fps=FPS, win=0.04):
    hop = SR // fps
    w = int(SR * win)
    n = len(x) // hop + 1
    out = np.zeros(n, np.float32)
    for i in range(n):
        c = i * hop
        seg = x[max(0, c - w // 2): c + w // 2]
        out[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    return out


def snap_words(words, x):
    """Gemini's word times are close but loose; snap phrase edges to real
    speech onsets/offsets found in the energy envelope."""
    hop = SR // 200
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    thr = max(np.percentile(env, 95) * 0.06, 1e-4)
    voiced = env > thr
    on = [i / 200 for i in range(1, len(voiced)) if voiced[i] and not voiced[i - 1]]
    off = [i / 200 for i in range(1, len(voiced)) if not voiced[i] and voiced[i - 1]]
    if voiced[0]:
        on = [0.0] + on
    for i, w in enumerate(words):
        gap_before = i == 0 or w["s"] - words[i - 1]["e"] > 0.08
        gap_after = i == len(words) - 1 or words[i + 1]["s"] - w["e"] > 0.08
        if gap_before:
            c = [o for o in on if abs(o - w["s"]) < 0.16]
            if c:
                w["s"] = min(c, key=lambda o: abs(o - w["s"]))
        if gap_after:
            c = [o for o in off if abs(o - w["e"]) < 0.16]
            if c:
                w["e"] = min(c, key=lambda o: abs(o - w["e"]))
    for a, b in zip(words, words[1:]):
        if b["s"] < a["e"]:
            a["e"] = b["s"]
        if a["e"] - a["s"] < 0.06:
            a["e"] = min(a["s"] + 0.06, b["s"])
    return words


# ---------------------------------------------------------------- variants
# Captions: [first_word, last_word, keyword_word_indices, display_text]
# Events: ("type", anchor, {params}); anchor is a time in seconds or "clip:index[:s|e]".
VARIANTS = {
    "A": {
        "title": "A · Recitation + meaning (no narrator)",
        "template": "lectern", "treatment": "ink", "duration": 14.6,
        "recite_at": 0.6, "narration": [], "steps": ["Verse", "Meaning"],
        "captions": [],
        "events": [
            ("step", 0.35, {"n": 0}),
            ("verse", 0.2, {"mode": "solo"}),
            ("step", 7.35, {"n": 1}),
            ("verse", 7.35, {"mode": "raised"}),
            ("meaning", 7.6, {}),
            ("underline", 9.7, {"phrase": 0}),
            ("underline", 10.5, {"phrase": 1}),
            ("endcard", 12.9, {}),
        ],
    },
    "B": {
        "title": "B · Recitation + narrator (meaning)",
        "template": "mihrab", "treatment": "pill", "duration": 22.2,
        "recite_at": 0.6,
        "narration": [{"clip": "B_main", "at": 7.55, "tempo": 1.0}],
        "steps": ["Verse", "Meaning"],
        "captions": [
            [0, 2, [0], "Allah is speaking"], [3, 5, [5], "to His Messenger ﷺ"],
            [6, 9, [], "peace be upon him"], [10, 11, [], "Your Lord"],
            [12, 15, [14, 15], "has not left you"], [16, 19, [], "and He is not"],
            [20, 22, [20], "displeased with you"], [23, 24, [23, 24], "Two reassurances"],
            [25, 27, [26, 27], "in five words"],
        ],
        "events": [
            ("step", 0.35, {"n": 0}),
            ("verse", 0.2, {"mode": "solo"}),
            ("step", 7.2, {"n": 1}),
            ("verse", 7.2, {"mode": "top"}),
            ("presenter", 7.25, {"mode": "window", "label": "Meaning"}),
            ("hbox", "B_main:13", {"id": "a", "words": [0, 1, 2], "label": "1"}),
            ("hbox", "B_main:19", {"id": "b", "words": [3, 4], "label": "2"}),
            ("pulse", "B_main:23", {"ids": ["a", "b"]}),
            ("punch", "B_main:24", {"k": 0.05}),
            ("count", "B_main:26", {}),
            ("endcard", "B_main:27:e+0.3", {}),
        ],
    },
    "C": {
        "title": "C · Recitation + narrator (meaning + Tafsir Ibn Kathir)",
        "template": "mihrab", "treatment": "gloss", "duration": 30.0,
        "recite_at": 3.85,
        "narration": [{"clip": "C_hook", "at": 0.15, "tempo": 1.0},
                      {"clip": "C_main", "at": 10.2, "tempo": 1.07}],
        "steps": ["Verse", "Meaning", "Context"],
        "captions": [
            [0, 1, [], "This verse…", "C_hook"], [2, 4, [4], "was the answer", "C_hook"],
            [5, 7, [7], "to a mockery.", "C_hook"],
            [0, 1, [], "Your Lord"], [2, 5, [4, 5], "has not left you,"],
            [6, 9, [9], "nor is He displeased."], [10, 11, [10, 11], "Ibn Kathir"],
            [12, 13, [], "records why"], [14, 16, [15, 16], "it came down."],
            [17, 18, [], "The Prophet ﷺ"], [19, 22, [], "peace be upon him,"],
            [23, 24, [23, 24], "fell ill"], [25, 26, [], "and missed"],
            [27, 29, [28, 29], "the night prayer"], [30, 34, [31, 32, 33], "for two or three nights."],
            [35, 36, [], "A woman"], [37, 38, [37], "mocked him:"],
            [39, 40, [], "“Your devil"], [41, 43, [42], "has abandoned you.”"],
            [44, 45, [45], "So Allah"], [46, 46, [46], "answered…"], [47, 48, [], "with this."],
        ],
        "events": [
            ("presenter", 0.0, {"mode": "full"}),
            ("punch", "C_hook:7", {"k": 0.06}),
            ("presenter", 3.3, {"mode": "off", "via": "shrink"}),
            ("step", 3.45, {"n": 0}),
            ("verse", 3.45, {"mode": "solo"}),
            ("step", 10.0, {"n": 1}),
            ("verse", 10.0, {"mode": "top"}),
            ("presenter", 10.05, {"mode": "window", "label": "Meaning"}),
            ("hbox", "C_main:4", {"id": "a", "words": [0, 1], "label": ""}),
            ("hbox", "C_main:9", {"id": "b", "words": [3, 4], "label": ""}),
            ("step", "C_main:10", {"n": 2}),
            ("label", "C_main:10", {"text": "Tafsir Ibn Kathir"}),
            ("card", "C_main:10", {"kind": "source"}),
            ("chip", "C_main:15", {"text": "Revealed in Makkah · early period"}),
            ("card", "C_main:17", {"kind": "night"}),
            ("moon", "C_main:31", {"i": 0}), ("moon", "C_main:32", {"i": 1}), ("moon", "C_main:33", {"i": 2}),
            ("card", "C_main:35", {"kind": "quote"}),
            ("punch", "C_main:42", {"k": 0.05}),
            ("card", "C_main:44", {"kind": "answer"}),
            ("punch", "C_main:46", {"k": 0.06}),
            ("glow", "C_main:48", {}),
            ("endcard", "C_main:48:e+0.2", {}),
        ],
    },
}

SFX_FOR = {"presenter": "whoosh", "card": "whoosh", "hbox": "tick", "moon": "pop",
           "count": "pop", "endcard": "whoosh", "chip": "tick", "punch": "thump"}


def synth_sfx():
    rng = np.random.default_rng(7)
    out = {}
    n = int(SR * 0.42)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # whoosh: noise through a moving one-pole band, swelled and released
    f = 300 + 3200 * np.sin(np.pi * t / t[-1]) ** 2
    y = np.zeros(n)
    lp = hp = 0.0
    for i in range(n):
        a = 1 - np.exp(-2 * np.pi * f[i] / SR)
        lp += a * (noise[i] - lp)
        hp += 0.02 * (lp - hp)
        y[i] = lp - hp
    out["whoosh"] = (y * np.sin(np.pi * t / t[-1]) ** 1.6 * 0.22).astype(np.float32)
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    out["tick"] = (np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 70) * 0.16
                   + np.sin(2 * np.pi * 1150 * t) * np.exp(-t * 50) * 0.08).astype(np.float32)
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    f = 520 + 380 * np.exp(-t * 30)
    out["pop"] = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * 0.2).astype(np.float32)
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    f = 95 * np.exp(-t * 4)
    out["thump"] = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.32).astype(np.float32)
    return out


def main():
    os.makedirs(TIM, exist_ok=True)
    sfx = synth_sfx()
    recite_src = os.path.join(AUD, "husary_093003.mp3")
    recite = load(recite_src)[: int(SR * VERSE["clip_len"])]
    fade = int(SR * 0.5)
    recite[-fade:] *= np.linspace(1, 0, fade) ** 2

    for key, V in VARIANTS.items():
        dur = V["duration"]
        mix = np.zeros(int(SR * (dur + 0.5)), np.float32)
        nfr = int(round(dur * FPS))

        # recitation
        r0 = V["recite_at"]
        i0 = int(SR * r0)
        mix[i0:i0 + len(recite)] += recite * 0.95
        rec_env = np.zeros(nfr, np.float32)
        e = envelope(recite)
        e = e / (np.percentile(e, 97) + 1e-6)
        for k in range(len(e)):
            f = int(round(r0 * FPS)) + k
            if 0 <= f < nfr:
                rec_env[f] = min(1.0, e[k])
        words = [dict(w, s=round(w["s"] + r0, 3), e=round(w["e"] + r0, 3)) for w in VERSE["words"]]

        # narration
        clips = {}
        mouth = np.zeros(nfr, np.float32)
        talk = np.zeros(nfr, np.float32)
        for n in V["narration"]:
            src = os.path.join(AUD, n["clip"] + ".wav")
            if n["tempo"] != 1.0:
                tmp = os.path.join(TIM, f"{n['clip']}_t.wav")
                tempo(src, tmp, n["tempo"])
                x = load(tmp)
                os.remove(tmp)
            else:
                x = load(src)
            raw = json.load(open(os.path.join(AUD, n["clip"] + ".words.json")))
            ws = [dict(w=w["w"], s=w["s"] / n["tempo"], e=w["e"] / n["tempo"]) for w in raw]
            ws = snap_words(ws, x)
            ws = [dict(w=w["w"], s=round(w["s"] + n["at"], 3), e=round(w["e"] + n["at"], 3)) for w in ws]
            clips[n["clip"]] = ws
            a = int(SR * n["at"])
            mix[a:a + len(x)] += x * 0.9
            env = envelope(x, win=0.05)
            env = env / (np.percentile(env, 95) + 1e-6)
            # mouth: fast attack, slower release, dead zone so pauses close the mouth
            m, prev = [], 0.0
            for v in env:
                tgt = np.clip((v - 0.16) / 0.7, 0, 1) ** 0.85
                prev = prev + (tgt - prev) * (0.8 if tgt > prev else 0.65)
                m.append(prev)
            for k, v in enumerate(m):
                f = int(round(n["at"] * FPS)) + k
                if 0 <= f < nfr:
                    mouth[f] = v
                    talk[f] = 1.0 if env[k] > 0.12 else 0.0

        def resolve(anchor):
            if isinstance(anchor, (int, float)):
                return float(anchor)
            parts = anchor.split(":")
            clip, idx = parts[0], int(parts[1])
            w = clips[clip][idx]
            if len(parts) == 2:
                return w["s"]
            spec = parts[2]
            base = w["e"] if spec.startswith("e") else w["s"]
            off = float(spec[1:]) if len(spec) > 1 else 0.0
            return base + off

        events = []
        for typ, anchor, params in V["events"]:
            t = round(resolve(anchor), 3)
            events.append(dict(type=typ, t=t, **params))
        events.sort(key=lambda ev: ev["t"])

        caps = []
        default_clip = V["narration"][-1]["clip"] if V["narration"] else None
        for c in V["captions"]:
            a, b, keys, text = c[:4]
            clip = c[4] if len(c) > 4 else default_clip
            ws = clips[clip][a:b + 1]
            caps.append(dict(text=text, s=ws[0]["s"], e=ws[-1]["e"],
                             words=[dict(s=w["s"], e=w["e"], key=(a + i) in keys) for i, w in enumerate(ws)]))
        for c, nxt in zip(caps, caps[1:]):
            c["hold"] = min(nxt["s"], c["e"] + 0.6)
        if caps:
            caps[-1]["hold"] = caps[-1]["e"] + 0.8

        # sfx: never under the recitation
        rec_lo, rec_hi = r0 - 0.3, r0 + VERSE["clip_len"]
        placed = []
        for ev in events:
            name = SFX_FOR.get(ev["type"])
            if not name or (ev["type"] == "presenter" and ev.get("mode") == "full"):
                continue
            t = ev["t"] - (0.12 if name == "whoosh" else 0.0)
            clip = sfx[name]
            if t + len(clip) / SR > rec_lo and t < rec_hi:
                continue
            a = int(SR * max(t, 0))
            mix[a:a + len(clip)] += clip[: len(mix) - a]
            placed.append(dict(name=name, t=round(t, 3)))

        mix = mix[: int(SR * dur)]
        peak = np.max(np.abs(mix))
        if peak > 0.97:
            mix *= 0.97 / peak
        raw_wav = os.path.join(TIM, f"{key}_raw.wav")
        sf.write(raw_wav, mix, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw_wav, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
                        os.path.join(TIM, f"{key}.wav")], check=True)
        os.remove(raw_wav)

        json.dump(dict(key=key, title=V["title"], template=V["template"], treatment=V["treatment"],
                       fps=FPS, duration=dur, frames=nfr, steps=V["steps"],
                       verse=dict(VERSE, words=words), recite=dict(at=r0, end=r0 + VERSE["clip_len"]),
                       captions=caps, events=events, sfx=placed, narration=clips,
                       rec_env=[round(float(v), 3) for v in rec_env],
                       mouth=[round(float(v), 3) for v in mouth],
                       talk=[int(v) for v in talk]),
                  open(os.path.join(TIM, f"{key}.json"), "w"), ensure_ascii=False)
        print(key, f"{dur:.1f}s", len(events), "events", len(caps), "captions", len(placed), "sfx")


if __name__ == "__main__":
    main()
