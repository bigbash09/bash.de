"""Resolve an episode config (episodes/<id>.json) into a frame-exact timeline
and its audio mix, for src/template.html.

  python3 src/build_episode.py nahl-16-90
  -> timing/<id>.json, timing/<id>.wav
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, SR = 30, 48000


def main(ep_id):
    ep = json.load(open(os.path.join(ROOT, "episodes", ep_id + ".json")))
    tl = ep["timeline"]
    r0 = tl["recite_at"]

    tmp = os.path.join(ROOT, "timing", ep_id + "_rec.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, ep["audio"]), "-ac", "1", "-ar", str(SR), tmp], check=True)
    rec, _ = sf.read(tmp)
    os.remove(tmp)
    rec_len = len(rec) / SR

    # absolute word times: each word runs until the next one starts
    words = ep["words"]
    for i, w in enumerate(words):
        w["s"] = round(w["s"] + r0, 3)
        if "e" in w:
            w["e"] = round(w["e"] + r0, 3)
        if "repeat_at" in w:
            w["repeat_at"] = round(w["repeat_at"] + r0, 3)
    for a, b in zip(words, words[1:]):
        a.setdefault("e", b["s"])
    rec_end = words[-1]["e"]

    # sequence after the recitation: seal shimmer -> divider -> typewriter -> hold
    seal = rec_end + 0.25
    divider = seal + 0.55
    type_start = divider + 0.6
    chars, t = [], type_start
    cps = tl["typewriter_cps"]
    for li, line in enumerate(ep["translation_lines"]):
        for ci, ch in enumerate(line):
            chars.append({"l": li, "c": ci, "t": round(t, 3)})
            t += 1.0 / cps
            if ch == ",":
                t += 0.14
            elif ch == ".":
                t += 0.3
        t += 0.06  # carriage return
    type_end = t
    duration = round(type_end + tl["hold_after"], 2)
    frames = int(round(duration * FPS))

    # loudness per frame drives the pill's glow
    hop = SR // FPS
    env = np.zeros(frames, np.float32)
    for f in range(frames):
        c = int((f / FPS - r0) * SR)
        seg = rec[max(0, c - 960): c + 960] if 0 <= c < len(rec) else []
        env[f] = np.sqrt(np.mean(np.square(seg))) if len(seg) else 0
    env /= np.percentile(env[env > 0], 97) + 1e-6
    env = np.clip(env, 0, 1)

    mix = np.zeros(int(SR * duration), np.float32)
    a = int(SR * r0)
    n = min(len(rec), len(mix) - a)
    mix[a:a + n] = rec[:n]
    raw = os.path.join(ROOT, "timing", ep_id + "_raw.wav")
    sf.write(raw, mix, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-ac", "2", os.path.join(ROOT, "timing", ep_id + ".wav")], check=True)
    os.remove(raw)

    out = dict(ep, words=words, fps=FPS, duration=duration, frames=frames,
               marks=dict(recite=r0, rec_len=round(rec_len, 3), rec_end=rec_end, seal=round(seal, 3),
                          divider=round(divider, 3), type_start=round(type_start, 3), type_end=round(type_end, 3)),
               chars=chars, env=[round(float(v), 3) for v in env])
    json.dump(out, open(os.path.join(ROOT, "timing", ep_id + ".json"), "w"), ensure_ascii=False)
    print(ep_id, f"duration {duration}s  recitation {r0}-{rec_end}s  typewriter {type_start:.2f}-{type_end:.2f}s  {len(chars)} chars")


if __name__ == "__main__":
    main(sys.argv[1])
