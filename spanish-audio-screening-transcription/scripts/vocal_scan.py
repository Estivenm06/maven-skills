#!/usr/bin/env python3
"""Read-only scan for audible sounds that no row of their own channel covers.

QA rejects units for missing vocalization tags and for segment boundaries that
cut vocalizations off. AI Studio full-channel runs under-report breaths and
sighs, so this script checks the audio itself: 10 ms RMS frames that are
--thr dB above the channel's noise floor (20th percentile, never below
FLOOR_MIN_DB so digital silence cannot make hiss look loud) and --dom dB louder
than the other speaker's leak into this channel (so not bleed), outside every
own-channel row (+-margin), grouped into events of at least --minlen seconds.

The leak level is measured per file from the stretches where only the other
speaker has a row. On well separated channels a cough or breath is therefore
found even while the other speaker talks over it; such events are marked
"masked" and need a listen with the other channel muted.

Each event lists the nearest own-channel rows before/after so the fix is clear:
extend that row's edge to cover the sound, or add a segment. Energy cannot say
WHICH tag (breath vs laugh): type it with an exact-clip AI Studio pack
(references/aistudio_clip_pack_prompt.txt) or by ear. Never edits anything.

Usage: vocal_scan.py --snapshot snapshot.json --ch0 ch0.wav --ch1 ch1.wav [--out vocal.json]
Audio: mono 16 kHz PCM16 WAV per channel (extract_audio.js + ffmpeg).
Exit code: 0 no events, 1 events found.
"""
import argparse
import json
import sys
import wave

import numpy as np

HOP = 0.01
FLOOR_MIN_DB = -85.0
LEAK_SPREAD_DB = 30.0  # leaked speech swings this far above its median level


def load_db(path):
    with wave.open(path) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop = int(sr * HOP)
    n = len(a) // hop
    f = a[: n * hop].reshape(n, hop)
    return 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9)


def leak_db(own_db, other_db, own_cov, other_cov):
    """Highest own-minus-other level that leaked speech alone can explain (<= 0)."""
    m = other_cov & ~own_cov & (other_db > np.percentile(other_db, 95) - 30)
    if m.sum() < 1 / HOP:  # under 1 s of evidence: assume full bleed
        return 0.0
    return min(0.0, float(np.median((own_db - other_db)[m])) + LEAK_SPREAD_DB)


def events(rows, own_db, other_db, ch, thr=35.0, dom=6.0, minlen=0.15, margin=0.1, bridge=5):
    n = min(len(own_db), len(other_db))
    own_db, other_db = own_db[:n], other_db[:n]
    floor = max(float(np.percentile(own_db, 20)), FLOOR_MIN_DB)
    own_rows = sorted((r for r in rows if r["ch"] == ch), key=lambda r: r["start"])

    def covered(rs):
        c = np.zeros(n, bool)
        for r in rs:
            c[max(0, int((r["start"] - margin) / HOP)): int((r["end"] + margin) / HOP)] = True
        return c

    cov = covered(own_rows)
    leak = leak_db(own_db, other_db, cov, covered(r for r in rows if r["ch"] != ch))
    m = (own_db > floor + thr) & (own_db > other_db + leak + dom) & ~cov
    out, i = [], 0
    while i < n:
        if not m[i]:
            i += 1
            continue
        j = i
        while j < n and (m[j] or m[j: j + bridge + 1].any()):
            j += 1
        s, e = i * HOP, j * HOP
        if e - s >= minlen:
            prev = max((r for r in own_rows if r["end"] <= s + 0.2), key=lambda r: r["end"], default=None)
            nxt = min((r for r in own_rows if r["start"] >= e - 0.2), key=lambda r: r["start"], default=None)
            out.append({
                "ch": ch, "start": round(s, 2), "end": round(e, 2),
                "peak_db": round(float(own_db[i:j].max()), 1),
                "above_floor_db": round(float(own_db[i:j].max() - floor), 1),
                "masked": bool(other_db[i:j].max() + dom > own_db[i:j].max()),
                "prev": {"idx": prev["idx"], "end": prev["end"], "gap": round(s - prev["end"], 2)} if prev else None,
                "next": {"idx": nxt["idx"], "start": nxt["start"], "gap": round(nxt["start"] - e, 2)} if nxt else None,
            })
        i = j
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--ch0", required=True)
    ap.add_argument("--ch1", required=True)
    ap.add_argument("--thr", type=float, default=35.0)
    ap.add_argument("--dom", type=float, default=6.0)
    ap.add_argument("--minlen", type=float, default=0.15)
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.snapshot) as f:
        rows = [dict(r, ch=int(r.get("ch", r.get("channel"))), start=float(r["start"]), end=float(r["end"]))
                for r in json.load(f)["rows"]]
    db = [load_db(a.ch0), load_db(a.ch1)]
    found = []
    for ch in (0, 1):
        found += events(rows, db[ch], db[1 - ch], ch, a.thr, a.dom, a.minlen)
    for e in found:
        p, nx = e["prev"], e["next"]
        print("VOCAL ch%d %.2f-%.2f peak %.1f dB%s  prev=%s next=%s" % (
            e["ch"], e["start"], e["end"], e["peak_db"], " masked" if e["masked"] else "",
            "%s(+%.2fs)" % (p["idx"], p["gap"]) if p else "-",
            "%s(+%.2fs)" % (nx["idx"], nx["gap"]) if nx else "-"))
    print("events=%d" % len(found))
    if a.out:
        with open(a.out, "w") as f:
            json.dump(found, f, indent=1)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
