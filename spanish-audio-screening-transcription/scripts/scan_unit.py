#!/usr/bin/env python3
"""Read-only scan of a Maven unit snapshot for reviewer-feedback defects.

Flags (1) hyphens/dashes in row text, (2) segments shorter than --min-dur seconds
(with the same-channel neighbour as merge candidate), (3) inconsistent spellings:
PII tag values of one type that nearly match ({name|Elian} vs {name|Eliana}) and
capitalised words that nearly match (Arequipa vs Arekipa). Never edits anything.

Snapshot: JSON {"rows":[{"idx","ch"|"channel","start","end","text"}, ...]}
(the same file used by aistudio_review.py --snapshot).

Usage: scan_unit.py --snapshot snapshot.json [--min-dur 2.0] [--out scan.json]
Exit code: 0 clean, 1 findings.
"""
import argparse
import difflib
import json
import re
import sys

DASHES = re.compile(r"[-\u2010\u2011\u2012\u2013\u2014\u2015\u2212]")
PII = re.compile(r"\{([^|{}]+)\|([^{}]+)\}")
CAP = re.compile(r"\b[A-ZÁÉÍÓÚÑÜ][a-záéíóúñü]{2,}\b")


def _variants(occ, ratio=0.75):
    """occ: {value: [idx,...]} -> near-duplicate groups with differing spellings."""
    keys = sorted(occ)
    out, seen = [], set()
    for i, a in enumerate(keys):
        if a in seen:
            continue
        group = [a] + [b for b in keys[i + 1:] if b not in seen and
                       difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio() >= ratio]
        if len(group) > 1:
            seen.update(group)
            out.append({v: sorted(set(occ[v])) for v in group})
    return out


def consistency(rows):
    pii, caps = {}, {}
    for r in rows:
        text = r.get("text") or ""
        for typ, val in PII.findall(text):
            pii.setdefault(typ.strip(), {}).setdefault(val.strip(), []).append(r["idx"])
        for w in CAP.findall(PII.sub(" ", text)):
            caps.setdefault(w, []).append(r["idx"])
    pii_v = [{"type": t, "variants": g} for t, occ in sorted(pii.items()) for g in _variants(occ)]
    return pii_v, _variants(caps)


def scan(rows, min_dur=2.0):
    rows = [dict(r, ch=int(r.get("ch", r.get("channel"))), start=float(r["start"]), end=float(r["end"]))
            for r in rows]
    dashes, short = [], []
    for r in rows:
        text = r.get("text") or ""
        found = DASHES.findall(text)
        if found:
            dashes.append({"idx": r["idx"], "ch": r["ch"], "start": r["start"], "end": r["end"],
                           "count": len(found), "text": text})
    for ch in sorted({r["ch"] for r in rows}):
        own = sorted((r for r in rows if r["ch"] == ch), key=lambda r: r["start"])
        for i, r in enumerate(own):
            dur = r["end"] - r["start"]
            if dur >= min_dur:
                continue
            prev = own[i - 1] if i else None
            nxt = own[i + 1] if i + 1 < len(own) else None
            cands = [(abs(r["start"] - n["end"]) if n is prev else abs(n["start"] - r["end"]), n)
                     for n in (prev, nxt) if n]
            near = min(cands, key=lambda c: c[0]) if cands else None
            short.append({"idx": r["idx"], "ch": ch, "start": r["start"], "end": r["end"],
                          "duration": round(dur, 3), "text": r.get("text", ""),
                          "merge_with": near[1]["idx"] if near else None,
                          "gap_to_merge_s": round(near[0], 3) if near else None})
    pii_v, noun_v = consistency(rows)
    return {"rows": len(rows), "min_dur": min_dur, "dashes": dashes, "short_segments": short,
            "pii_variants": pii_v, "proper_noun_variants": noun_v}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--min-dur", type=float, default=2.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.snapshot) as f:
        res = scan(json.load(f)["rows"], a.min_dur)
    for d in res["dashes"]:
        print("DASH  ch%d %.2f-%.2f idx=%s x%d: %s" % (d["ch"], d["start"], d["end"], d["idx"], d["count"], d["text"]))
    for s in res["short_segments"]:
        print("SHORT ch%d %.2f-%.2f idx=%s %.2fs merge_with=%s gap=%s: %s" % (
            s["ch"], s["start"], s["end"], s["idx"], s["duration"], s["merge_with"], s["gap_to_merge_s"], s["text"]))
    for p in res["pii_variants"]:
        print("PII   {%s|...} spelled differently: %s" % (p["type"], json.dumps(p["variants"], ensure_ascii=False)))
    for n in res["proper_noun_variants"]:
        print("NOUN  spelled differently: %s" % json.dumps(n, ensure_ascii=False))
    print("rows=%d dashes=%d short=%d pii_variants=%d noun_variants=%d" % (
        res["rows"], len(res["dashes"]), len(res["short_segments"]),
        len(res["pii_variants"]), len(res["proper_noun_variants"])))
    if a.out:
        with open(a.out, "w") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    sys.exit(1 if any(res[k] for k in ("dashes", "short_segments", "pii_variants", "proper_noun_variants")) else 0)


if __name__ == "__main__":
    main()
