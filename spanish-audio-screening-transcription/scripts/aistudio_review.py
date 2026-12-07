#!/usr/bin/env python3
"""Compare Maven rows with Google AI Studio channel transcripts and plan blocker-clearing actions.

Import-safe: stdlib only, no network, no writes or exit at import. AI Studio timestamps drift up to
~2.2 s, so AI lines only LOCATE speech and supply wording; they never supply segment boundaries.
Everything produced is automatic_draft: true, human_reviewed: false.
"""
import argparse
import difflib
import json
import os
import re
import sys
import unicodedata

LINE_RE = re.compile(r"^\[(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\]\s*(.*)$")
FILLERS = {"eh", "mm", "mmm", "este", "aja", "ah", "uh", "um", "hm"}
END_PUNCT = (".", "?", "!")


def parse_ai_lines(text):
    out = []
    for raw in text.splitlines():
        m = LINE_RE.match(raw.strip())
        if m:
            out.append((float(m.group(1)), float(m.group(2)), m.group(3).strip()))
    return out


def _strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def norm_tokens(s):
    # keep ñ: normalise via NFC placeholder before stripping other accents
    s = s.lower().replace("ñ", "\x00")
    s = _strip_accents(s).replace("\x00", "ñ")
    return re.findall(r"[a-zñ0-9']+", s)


def _overlap(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


def match_row(row, lines, window=2.5):
    """Best (similarity, ai_text) for a row dict {start,end,text} against AI lines near it."""
    s, e = float(row["start"]), float(row["end"])
    near = [l for l in lines if _overlap(l[0], l[1], s - window, e + window) > 0]
    if not near:
        return 0.0, ""
    rt = norm_tokens(row["text"])
    best = (0.0, "")
    for i in range(len(near)):
        for j in range(i, min(i + 3, len(near))):
            txt = " ".join(x[2] for x in near[i:j + 1])
            sim = difflib.SequenceMatcher(None, rt, norm_tokens(txt)).ratio()
            if sim > best[0]:
                best = (sim, txt)
    return best


def _words(s):
    return s.split()


def single_word_candidate(page_text, ai_text):
    """(index, old, new) when both texts differ in exactly one safe word, else None."""
    pw, aw = _words(page_text), _words(ai_text)
    pt = [norm_tokens(w) for w in pw]
    at = [norm_tokens(w) for w in aw]
    if len(pw) != len(aw) or any(len(t) != 1 for t in pt + at):
        return None
    diffs = [i for i in range(len(pw)) if pt[i] != at[i]]
    if len(diffs) != 1:
        return None
    i = diffs[0]
    old, new = pt[i][0], at[i][0]
    if pw[i].startswith("[") or aw[i].startswith("[") or pw[i].rstrip(".,;:?!").endswith("-"):
        return None
    if old in FILLERS or new in FILLERS:
        return None
    if i == 0 or pw[i][:1].isupper():  # sentence-initial or capitalised = possible name/restart
        return None
    if {old, new} == {"para", "pa'"}:
        return None
    if len(pw) < 4:  # one differing token of >=4 keeps similarity >= 0.75
        return None
    lead = re.match(r"^\W*", pw[i]).group(0)
    trail = re.search(r"\W*$", pw[i]).group(0)
    core = re.sub(r"^\W+|\W+$", "", aw[i])
    core = (core[:1].lower() if pw[i].lstrip("¿¡")[:1].islower() else core[:1].upper()) + core[1:]
    return (i, pw[i], lead + core + trail)


def classify_gap(channel, s, e, rows, lines, tol=2.2, exclude=()):
    """Decide add_segment/not_speech for an uncovered stretch. rows: dicts ch,start,end,text (floats)."""
    own = [r for r in rows if r["ch"] == channel]
    near_toks = set()
    for r in own:
        if _overlap(r["start"], r["end"], s - 6, e + 6) > 0:
            near_toks.update(norm_tokens(r["text"]))
    cand = [l for l in lines if _overlap(l[0], l[1], s - tol, e + tol) > 0]
    for l in cand:
        if l in exclude:
            continue
        words = _words(l[2])
        missing = [bool(norm_tokens(w)) and not set(norm_tokens(w)) <= near_toks for w in words]
        total = sum(1 for w in words if norm_tokens(w))
        if total and sum(missing) / total >= 0.5:
            best, cur = [], []
            for w, m in zip(words, missing):
                if m:
                    cur.append(w)
                else:
                    best = cur if len(cur) > len(best) else best
                    cur = []
            best = cur if len(cur) > len(best) else best
            if len(best) < 2 and total > 1:
                continue
            return {"action": "add_segment", "text": " ".join(best), "basis": "ai_line_unmatched_tokens %.1f-%.1f" % (l[0], l[1]), "line": list(l)}
    other = [r for r in rows if r["ch"] != channel]
    cov = sum(max(0.0, _overlap(r["start"], r["end"], s, e)) for r in other)
    if e > s and cov / (e - s) >= 0.5:
        return {"action": "not_speech", "text": "", "basis": "other_channel_covers"}
    if not cand:
        return {"action": "not_speech", "text": "", "basis": "no_ai_line_nearby"}
    return {"action": "not_speech", "text": "", "basis": "ai_line_already_covered", "unresolved_review": True}


def pair_action(a_text, b_text):
    a = a_text.rstrip().rstrip("\"'»”)")
    b = b_text.lstrip().lstrip("¿¡\"'«“(")
    if not a.endswith(END_PUNCT) or (b[:1].isalpha() and b[:1].islower()):
        return "merge"
    return "dismiss"


def _clock(s):
    m = re.match(r"(?:(\d+):)?(\d+(?:\.\d+)?)$", s)
    return int(m.group(1) or 0) * 60 + float(m.group(2))


GAP_RE = re.compile(r"\((\d+:\d+(?:\.\d+)?)[–-](\d+:\d+(?:\.\d+)?)\)")


def _section(text, start_pat, end_pat):
    m = re.search(start_pat, text, re.S | re.I)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(end_pat, rest, re.S | re.I)
    return rest[:n.start()] if n else rest


def parse_metadata(text):
    b = text[text.find("Part B"):] if "Part B" in text else ""

    def verdict(label_pat):
        m = re.search(label_pat + r"[^\n]*?:\s*(present|absent|uncertain)", b, re.I)
        return m.group(1).lower() if m else "unknown"

    sex = "female" if re.search(r"\bfemale\b", b, re.I) else ("male" if re.search(r"\bmale\b", b, re.I) else "")
    am = re.search(r"([A-Z][a-z]+ Spanish)(?:\s*[—-]\s*([^,(\n]+?))?(?:\s+accent|,|\(|\n)", b)
    accent = am.group(1) if am else ""
    quotes = len(re.findall(r"\"[^\"]+\"", _section(b, r"Speaker sex[^\n]*\n", r"\nTopics")))
    if am and am.group(2) and quotes >= 3:
        accent += " (%s)" % am.group(2).strip()
    t = _section(b, r"\nTopics:?\s*\n", r"\n\s*Whether the entire")
    topics = [x.strip() for x in t.split("\n") if x.strip()]
    first = re.search(r"other speaker[^\n]*", b, re.I)
    extra = "yes" if ("[OTHER VOICE]" in text or (first and re.search(r":\s*present", first.group(0), re.I))) else "no"
    return {
        "extra_speaker": extra,
        "sex": sex,
        "accent": accent,
        "child": verdict(r"Child voice") == "present",
        "synthetic_or_prerecorded": verdict(r"Channel bleed") == "present",
        "profanity_note": re.search(r"present \(mild[^)]*\)", b, re.I).group(0) if re.search(r"present \(mild[^)]*\)", b, re.I) else "",
        "topics": topics,
        "entire_file_reviewed": bool(re.search(r"entire[^\n]*reviewed|reviewed[^\n]*entire", b, re.I)),
        "automatic_draft": True,
        "human_reviewed": False,
    }


def build_plan(snapshot, ai0, ai1):
    rows = []
    for r in snapshot["rows"]:
        rows.append({"idx": r["idx"], "ch": int(r.get("ch", r.get("channel"))), "start": float(r["start"]), "end": float(r["end"]),
                     "text": r["text"], "flags": r.get("flags", [])})
    lines = {0: ai0, 1: ai1}
    compare, wording, gaps, pairs = [], [], {}, []
    bych = {0: [], 1: []}
    for r in rows:
        bych[r["ch"]].append(r)
    for r in rows:
        sim, ai = match_row(r, lines[r["ch"]])
        cls = "same" if sim >= 0.97 else "minor" if sim >= 0.8 else "differs"
        compare.append({"idx": r["idx"], "ch": r["ch"], "start": r["start"], "end": r["end"], "similarity": round(sim, 3), "class": cls})
        if cls in ("minor", "differs") and ai:
            c = single_word_candidate(r["text"], ai) if cls == "minor" else None
            if c:
                words = r["text"].split()
                words[c[0]] = c[2]
                wording.append({"ch": r["ch"], "start": r["start"], "end": r["end"], "old": r["text"], "new": " ".join(words), "word": [c[1], c[2]], "basis": "ai_studio_single_word"})
        for f in r["flags"]:
            ft = f["t"]
            if "Spanish questions open with" in ft and ai and ai.lstrip().startswith("¿") and not r["text"].lstrip().startswith("¿"):
                wording.append({"ch": r["ch"], "start": r["start"], "end": r["end"], "old": r["text"], "new": "¿" + r["text"].lstrip(), "basis": "opening_question_mark"})
            if "speech right" in ft and "has no segment" in ft:
                m = GAP_RE.search(ft)
                if m:
                    s, e = _clock(m.group(1)), _clock(m.group(2))
                    key = (r["ch"], round(s, 2), round(e, 2))
                    if key not in gaps:
                        d = classify_gap(r["ch"], s, e, rows, lines[r["ch"]])
                        d.update({"ch": r["ch"], "start": s, "end": e})
                        gaps[key] = d
            m = re.search(r"before segment (\d+) \(same speaker", ft)
            if m:  # the flag sits on A and names B; segment numbers equal the page's data-idx
                b = next((x for x in rows if x["idx"] == m.group(1)), None)
                if b and b["ch"] == r["ch"]:
                    pairs.append({"ch": r["ch"], "a": [r["start"], r["end"]], "b": [b["start"], b["end"]],
                                  "action": pair_action(r["text"], b["text"])})

    # each AI line may seed at most one new segment: the nearest gap keeps it, the rest are re-decided without it
    def dist(g):
        mid = (g["line"][0] + g["line"][1]) / 2
        return max(g["start"] - mid, mid - g["end"], 0.0)

    used = {0: set(), 1: set()}
    for _ in range(len(gaps) + 1):
        by_line = {}
        for k, g in gaps.items():
            if g["action"] == "add_segment":
                by_line.setdefault((g["ch"], tuple(g["line"])), []).append(k)
        redo = []
        for (ch, ln), ks in by_line.items():
            ks.sort(key=lambda k: dist(gaps[k]))
            redo.extend(ks[1:])
            used[ch].add(ln)
        if not redo:
            break
        for k in redo:
            g = gaps[k]
            d = classify_gap(g["ch"], g["start"], g["end"], rows, lines[g["ch"]], exclude=used[g["ch"]])
            d.update({"ch": g["ch"], "start": g["start"], "end": g["end"]})
            gaps[k] = d
    meta = {"ch0": parse_metadata(_RAW[0]), "ch1": parse_metadata(_RAW[1])}
    return {"automatic_draft": True, "human_reviewed": False, "compare_counts": {k: sum(1 for c in compare if c["class"] == k) for k in ("same", "minor", "differs")},
            "wording": wording, "pairs": pairs, "gaps": list(gaps.values()), "metadata": meta, "compare": compare}


_RAW = {0: "", 1: ""}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--ch0", required=True)
    ap.add_argument("--ch1", required=True)
    ap.add_argument("--out", required=True, help="plan_actions.json path; must not exist")
    a = ap.parse_args(argv)
    if os.path.exists(a.out):
        print("refusing to overwrite " + a.out, file=sys.stderr)
        return 2
    with open(a.snapshot) as f:
        snap = json.load(f)
    raw = []
    for p in (a.ch0, a.ch1):
        with open(p) as f:
            raw.append(f.read())
    _RAW[0], _RAW[1] = raw
    plan = build_plan(snap, parse_ai_lines(raw[0]), parse_ai_lines(raw[1]))
    fd = os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in plan.items() if k != "metadata"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
