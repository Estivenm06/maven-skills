#!/usr/bin/env python3
"""Reconcile model evidence with Maven rows. Review artifacts only; nothing here edits the UI.

Legacy mode:   reconcile_and_correct.py DIR
  Compares DIR/ch0-audit.json, DIR/ch1-audit.json with DIR/baseline.json; writes DIR/reconcile.json.
  Per segment: digit numbers (+ Spanish words), unbalanced ¿¡, known prefill typos, wording diff vs
  overlapping model text, model boundaries inside the segment, silence-split hints from 'err' fields.

Exact mode:    reconcile_and_correct.py --clip-manifest M --evidence E --snapshot S --output O [--prior P]
  Uses exact interval evidence (upload_and_analyze.py clips -> evidence.jsonl) keyed by original parent,
  channel and interval, never by UI index and never by full-channel similarity. Gaps with speech/events,
  uncertainty, missing evidence or disagreement with prior evidence stay unresolved regardless of level
  or platform flag. Model agreement is corroboration, not human verification."""
import argparse, difflib, json, math, re, sys
from pathlib import Path

U = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve".split()
T = {3:"treinta",4:"cuarenta",5:"cincuenta",6:"sesenta",7:"setenta",8:"ochenta",9:"noventa"}
def words(n):
    if n < 30: return U[n]
    if n < 100:
        t, u = divmod(n, 10); return T[t] + (f" y {U[u]}" if u else "")
    if n == 100: return "cien"
    if n < 1000:
        h, r = divmod(n, 100)
        H = {1:"ciento",2:"doscientos",3:"trescientos",4:"cuatrocientos",5:"quinientos",6:"seiscientos",7:"setecientos",8:"ochocientos",9:"novecientos"}[h]
        return H + (f" {words(r)}" if r else "")
    if n < 1000000:
        k, r = divmod(n, 1000)
        return ("mil" if k == 1 else f"{words(k)} mil") + (f" {words(r)}" if r else "")
    return str(n)  # caller must spell manually

TYPOS = {r"\baver\b": "a ver", r"\bunoveía\b": "uno veía", r"\bporque\s+qué\b": "por qué", r"\bsiquiera\b": None}
TAGS = set("laugh cry cough throat_clear sigh sneeze hiccup burp gasp breath gag melodic_vocalization yell cheer boo other_vocalization unintelligible code_switch".split())
norm = lambda s: re.sub(r"[^\w\s]", "", s.lower())


def legacy(D):
    D = Path(D)
    base = json.load(open(D / "baseline.json"))["segments"]
    audits = {c: json.load(open(D / f"ch{c}-audit.json")) for c in (0, 1) if (D / f"ch{c}-audit.json").exists()}
    model_segs = lambda ch: audits.get(ch, {}).get("segments", [])
    out = []
    for s in base:
        t = s["text"] or ""; st, en = float(s["start"]), float(s["end"]); ch = int(dict(s["sel"]).get("channel", 0))
        f = {"idx": s["idx"], "channel": ch, "start": st, "end": en, "issues": []}
        for m in re.finditer(r"\b\d[\d.,]*\b", t):
            try: f["issues"].append({"digits": m.group(), "words": words(int(re.sub(r"[.,]", "", m.group())))})
            except ValueError: f["issues"].append({"digits": m.group(), "words": "?"})
        if t.count("¿") != t.count("?"): f["issues"].append({"punct": f"¿={t.count('¿')} ?={t.count('?')}"})
        if t.count("¡") != t.count("!"): f["issues"].append({"punct": f"¡={t.count('¡')} !={t.count('!')}"})
        for pat, fix in TYPOS.items():
            for m in re.finditer(pat, t, re.I):
                f["issues"].append({"typo": m.group(), "fix": fix})
        bad = set(re.findall(r"\[(\w+)\]", t)) - TAGS
        if bad: f["issues"].append({"unknown_tags": sorted(bad)})
        for m in re.finditer(r"(\d+(?:\.\d+)?)s of silence at (\d+):(\d+\.\d+)[–-](\d+):(\d+\.\d+)", " ".join(s.get("err", []))):
            a = int(m[2]) * 60 + float(m[3]); b = int(m[4]) * 60 + float(m[5])
            f["issues"].append({"split_silence": [a, b]})
        # Model timestamps drift (tens of seconds on 15-min files), so match by text, not time.
        segs = model_segs(ch); bw = norm(t).split(); best = (0.0, None, None)
        for i in range(len(segs)):
            for j in (i, i + 1, i + 2):
                if j >= len(segs): break
                mt = " ".join(m["text"] for m in segs[i:j + 1])
                r = difflib.SequenceMatcher(None, bw, norm(mt).split(), autojunk=False).ratio()
                if r > best[0]: best = (r, mt, (segs[i]["start"], segs[j]["end"]))
        f["wording_similarity"] = round(best[0], 3)
        if best[1] is not None:
            f["model_time"] = best[2]
            if best[0] < 0.85: f["model_text"] = best[1]
        out.append(f)
    json.dump(out, open(D / "reconcile.json", "w"), ensure_ascii=False, indent=1)
    for f in out:
        if f["issues"] or f.get("wording_similarity", 1) < 0.85:
            print(f["idx"], f["channel"], f["start"], f["end"], f.get("wording_similarity"), json.dumps(f["issues"], ensure_ascii=False))


# ---------------------------------------------------------------- exact interval mode
TOL = 0.006


def _key(orig, ch, st, en, kind):
    return (str(orig), int(ch), round(float(st), 2), round(float(en), 2), kind)


def _tokens(t):
    return norm(re.sub(r"\[\w+\]", lambda m: m.group().replace("_", ""), t or "")).split()


def _worddiff(cur, new):
    a, b = (cur or "").split(), (new or "").split()
    na, nb = [norm(w) for w in a], [norm(w) for w in b]
    ops = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, na, nb, autojunk=False).get_opcodes():
        if op != "equal":
            ops.append({"op": op, "current": " ".join(a[i1:i2]), "candidate": " ".join(b[j1:j2])})
    return ops


def _brief(r):
    p = r.get("response") or r.get("parsed") or {}
    return {"activity": p.get("activity"), "text": p.get("text"), "uncertain_spans": p.get("uncertain_spans"),
            "events": p.get("events")}


def reconcile_clips(manifest, evidence, snapshot, prior=()):
    """Pure. Per original parent + channel + interval review candidates; never mutates or applies."""
    issues = []
    clips = manifest.get("clips") if isinstance(manifest, dict) else None
    if not isinstance(clips, list) or not clips:
        raise ValueError("manifest has no clips")
    rows = snapshot.get("rows") if isinstance(snapshot, dict) else None
    if not isinstance(rows, list):
        raise ValueError("snapshot has no rows")

    def index(records, label):
        d = {}
        for r in records:
            try:
                d.setdefault(_key(r["orig"], r["channel"], r["start"], r["end"], r["kind"]), []).append(r)
            except (KeyError, TypeError, ValueError):
                issues.append({"issue": f"malformed_{label}_record"})
        return d
    ev, pr = index(evidence, "evidence"), index(prior, "prior")
    used = set()
    parents = {}
    for c in clips:
        k = _key(c["orig"], c["channel"], c["start"], c["end"], c["kind"])
        p = parents.setdefault((k[0], k[1]), {"orig": k[0], "channel": k[1], "children": [], "gaps": [],
                                              "contexts": [], "unresolved": []})
        item = {"interval": [k[2], k[3]], "unresolved": [], "automatic_draft": True, "human_reviewed": False}
        recs = ev.get(k, [])
        resp = None
        if not recs:
            item["unresolved"].append("missing_evidence")
        elif len(recs) > 1:
            item["unresolved"].append("ambiguous_evidence")
            used.add(k)
        else:
            used.add(k)
            r = recs[0]
            item["measurements"] = r.get("measurements")
            item["evidence_id"] = r.get("id")
            if r.get("source_sha") != c["source_sha"] or r.get("clip_sha") != c["clip_sha"]:
                item["unresolved"].append("evidence_hash_mismatch")
            elif r.get("status") not in ("ok", "unresolved") or not isinstance(r.get("response"), dict):
                item["unresolved"].append(f"evidence_{r.get('status')}")
            else:
                resp = r["response"]
                item["new_reference"] = _brief(r)
                if resp.get("unresolved") or resp.get("uncertain_spans") or resp.get("activity") == "uncertain":
                    item["unresolved"].append("model_uncertain: " + "; ".join(resp.get("uncertain_spans") or ["activity uncertain"]))
        old = pr.get(k, [])
        item["old_references"] = [_brief(o) for o in old]
        if resp is not None:
            for o in old:
                ob = _brief(o)
                if ob["activity"] != resp["activity"] or _tokens(ob["text"]) != _tokens(resp["text"]):
                    item.setdefault("prior_discrepancies", []).append({"old": ob, "new": _brief({"response": resp})})
        kind = k[4]
        if kind == "gap":
            if resp is not None and resp["activity"] != "silence":
                item["unresolved"].append(f"gap_{resp['activity']}")
            if item.get("prior_discrepancies"):
                item["unresolved"].append("gap_disagrees_with_prior_evidence")
            if resp is not None and not item["unresolved"]:
                item["status"] = "corroborated_empty_not_human_verified"
            else:
                item["status"] = "unresolved"
            p["gaps"].append(item)
        elif kind == "context":
            item["context_only"] = True
            item["status"] = "unresolved" if item["unresolved"] else "reference"
            p["contexts"].append(item)
        else:
            m = [r for r in rows if str(r.get("channel")) == str(c["channel"])
                 and abs(float(r["start"]) - k[2]) <= TOL and abs(float(r["end"]) - k[3]) <= TOL]
            if len(m) != 1:
                item["unresolved"].append("row_not_found" if not m else "ambiguous_rows")
                cur = None
            else:
                cur = m[0].get("text") or ""
                item["current_text"] = cur
            item["candidate_text"] = None
            if resp is not None and cur is not None:
                if resp["activity"] in ("silence", "noise", "uncertain") and not resp["text"].strip():
                    if cur.strip():
                        item["unresolved"].append("empty_recognition_is_not_deletion_evidence")
                elif resp["text"].strip():
                    item["candidate_text"] = resp["text"]
                    item["changes"] = _worddiff(cur, resp["text"])
                if item.get("prior_discrepancies"):
                    item["notes"] = ["differs_from_prior_evidence"]
            item["status"] = "unresolved" if item["unresolved"] else "candidate"
            p["children"].append(item)
    for k in ev:
        if k not in used:
            issues.append({"issue": "orphan_evidence", "key": list(k)})
    # context references stay separate; list which parent items they overlap
    for p in parents.values():
        for ctx in p["contexts"]:
            a, b = ctx["interval"]
            ctx["overlaps"] = [{"kind": kind, "interval": it["interval"]} for kind, lst in (("child", p["children"]), ("gap", p["gaps"]))
                               for it in lst if it["interval"][0] < b and it["interval"][1] > a]
        for it in p["children"] + p["gaps"] + p["contexts"]:
            for reason in it["unresolved"]:
                p["unresolved"].append({"interval": it["interval"], "reason": reason})
    out = sorted(parents.values(), key=lambda p: (int(p["orig"]) if p["orig"].isdigit() else 0, p["channel"]))
    return {"unit": snapshot.get("unit"), "automatic_draft": True, "human_reviewed": False,
            "parents": out, "issues": issues}


def _load_jsonl_or_json(path):
    text = Path(path).read_text()
    try:
        d = json.loads(text)
        return d if isinstance(d, list) else [d]
    except ValueError:
        return [json.loads(l) for l in text.splitlines() if l.strip()]


def exact(args):
    manifest = json.loads(Path(args.clip_manifest).read_text())
    evidence = _load_jsonl_or_json(args.evidence)
    snapshot = json.loads(Path(args.snapshot).read_text())
    prior = _load_jsonl_or_json(args.prior) if args.prior else []
    res = reconcile_clips(manifest, evidence, snapshot, prior)
    out = Path(args.output)
    with open(out, "x") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    for p in res["parents"]:
        print(f"parent {p['orig']} ch{p['channel']}: {len(p['children'])} children, {len(p['gaps'])} gaps, "
              f"{len(p['contexts'])} context, {len(p['unresolved'])} unresolved")
        for u in p["unresolved"]:
            print("   unresolved", u["interval"], u["reason"])
    for i in res["issues"]:
        print("issue", i)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", nargs="?", help="legacy mode directory")
    ap.add_argument("--clip-manifest"); ap.add_argument("--evidence"); ap.add_argument("--snapshot")
    ap.add_argument("--output"); ap.add_argument("--prior", help="optional earlier evidence list for discrepancy reporting")
    a = ap.parse_args(argv)
    opts = [a.clip_manifest, a.evidence, a.snapshot, a.output]
    if any(opts):
        if not all(opts):
            ap.error("--clip-manifest, --evidence, --snapshot and --output are required together")
        if a.dir:
            ap.error("DIR (legacy mode) cannot be combined with exact-mode options")
        return exact(a)
    if a.prior:
        ap.error("--prior needs the exact-mode options")
    if not a.dir:
        ap.error("DIR or the four exact-mode options are required")
    legacy(a.dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
