#!/usr/bin/env python3
"""Gemini File API helper: whole-channel audit and exact-clip recognition. Import-safe, stdlib only.

  audit --audio-dir DIR --output-dir OUT [--model MODEL]
      Legacy whole-channel audit (CHANNELS env, default ch0,ch1) of DIR/chN.wav.
  clips --manifest FILE --source-dir DIR --output-dir OUT --model MODEL
      Exact child/gap/context clips from a manifest ({raw_hashes, norm, clips[]}).

OUT must not exist (created 0700). Every request is single-attempt: no automatic retry, no model
fallback. Every finalized remote file is deleted in `finally`. Measured levels are diagnostics only
and never decide whether speech or vocal events exist. Outputs are automatic drafts, not human review.
"""
import argparse, array, hashlib, json, math, os, re, sys, time, wave
import urllib.error, urllib.request
from pathlib import Path

B = "https://generativelanguage.googleapis.com"
TAGS = ("laugh cry cough throat_clear sigh sneeze hiccup burp gasp breath gag melodic_vocalization "
        "yell cheer boo other_vocalization unintelligible code_switch").split()
KINDS = ("child", "gap", "context")
ACTIVITIES = ("speech", "vocal_event", "silence", "noise", "uncertain")
RATE = 16000
POLL_SECONDS = 120.0
CLIP_GENERATE_TIMEOUT = 240


class RunError(Exception):
    pass


class ProviderError(RunError):
    def __init__(self, msg, status=None, detail=""):
        super().__init__(msg)
        self.status, self.detail = status, detail


class ValidationError(RunError):
    pass


def scrub(text, key=None):
    text = str(text)
    if key:
        text = text.replace(key, "<key>")
    text = re.sub(r"(upload_id=|key=)[^&\s\"']+", r"\1<redacted>", text)
    return re.sub(r"https?://[^\s\"']*upload[^\s\"']*", "<upload-url>", text)


# ---------------------------------------------------------------- credentials / HTTP
def load_key(env=None, bashrc="~/.bashrc"):
    env = os.environ if env is None else env
    key = env.get("GEMINI_API_KEY")
    if not key:
        try:
            text = Path(bashrc).expanduser().read_text()
        except OSError:
            raise RunError("GEMINI_API_KEY not set and ~/.bashrc unreadable") from None
        m = re.search(r'GEMINI_API_KEY=["\']?([^"\'\s]+)', text)
        if not m:
            raise RunError("GEMINI_API_KEY not set and not found in ~/.bashrc")
        key = m.group(1)
    if not re.fullmatch(r"[\w.\-]{8,}", key):
        raise RunError("GEMINI_API_KEY is malformed")
    return key


def req(url, data=None, headers=None, method=None, timeout=60, *, key):
    """Single HTTP attempt. Key goes in a header, never in the URL. No retries."""
    h = dict(headers or {})
    h["x-goog-api-key"] = key
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        return urllib.request.urlopen(r, timeout=timeout)
    except urllib.error.HTTPError as e:
        body = e.read()[:1500].decode("utf-8", "replace")
        raise ProviderError(f"HTTP {e.code}", e.code, scrub(body, key)) from None
    except (urllib.error.URLError, OSError) as e:
        raise ProviderError("transport " + type(e).__name__, None, scrub(getattr(e, "reason", ""), key)) from None


def read_json(resp, key=None):
    try:
        return json.loads(resp.read())
    except (OSError, ValueError) as e:
        raise ProviderError("unreadable provider response: " + type(e).__name__, None, scrub(e, key)) from None


def upload(path, *, key):
    """Upload and finalize; return File metadata immediately (before ACTIVE polling)."""
    data = Path(path).read_bytes()
    r = req(f"{B}/upload/v1beta/files",
            json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(),
            {"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
             "X-Goog-Upload-Header-Content-Length": str(len(data)),
             "X-Goog-Upload-Header-Content-Type": "audio/wav", "Content-Type": "application/json"}, key=key)
    url = r.headers.get("X-Goog-Upload-URL")
    if not url:
        raise ProviderError("upload start returned no upload URL")
    r = req(url, data, {"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize",
                        "Content-Length": str(len(data))}, timeout=120, key=key)
    f = read_json(r, key).get("file")
    if not isinstance(f, dict) or "name" not in f:
        raise ProviderError("upload finalize returned no file")
    return f


def wait_active(f, *, key, limit=POLL_SECONDS):
    deadline = time.monotonic() + limit
    while f.get("state") != "ACTIVE":
        if f.get("state") == "FAILED":
            raise ProviderError("remote file processing FAILED")
        left = deadline - time.monotonic()
        if left <= 0:
            raise ProviderError(f"remote file not ACTIVE after {limit:g}s")
        time.sleep(min(3, left))
        left = deadline - time.monotonic()
        if left <= 0:
            raise ProviderError(f"remote file not ACTIVE after {limit:g}s")
        f = read_json(req(f"{B}/v1beta/{f['name']}", timeout=max(1, min(30, left)), key=key), key)
    return f


def delete_file(name, *, key):
    return req(f"{B}/v1beta/{name}", method="DELETE", timeout=30, key=key).status


def generate(f, *, key, model, prompt, response_schema, timeout, max_tokens=65000):
    body = {"contents": [{"parts": [{"file_data": {"mime_type": "audio/wav", "file_uri": f["uri"]}},
                                    {"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
                                 "responseSchema": response_schema, "maxOutputTokens": max_tokens}}
    r = req(f"{B}/v1beta/models/{model}:generateContent", json.dumps(body).encode(),
            {"Content-Type": "application/json"}, timeout=timeout, key=key)
    return read_json(r, key)


def analyze_file(path, *, key, model, prompt, response_schema, on_remote, on_delete,
                 on_generate=None, generate_timeout=CLIP_GENERATE_TIMEOUT, max_tokens=65000):
    """Lifecycle owner: upload, record name, poll (<=120 s), one generation, always delete."""
    f = None
    try:
        f = upload(path, key=key)
        on_remote(f["name"])
        f = wait_active(f, key=key)
        if on_generate:
            on_generate(f["name"])
        return generate(f, key=key, model=model, prompt=prompt, response_schema=response_schema,
                        timeout=generate_timeout, max_tokens=max_tokens)
    finally:
        if f is not None:
            try:
                status = delete_file(f["name"], key=key)
                on_delete(f["name"], status, None if status == 200 else f"HTTP {status}")
            except BaseException as e:  # never mask the original error
                on_delete(f["name"], None, scrub(e, key))


# ---------------------------------------------------------------- audio inspection
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wav_info(path):
    try:
        with wave.open(str(path), "rb") as w:
            return {"channels": w.getnchannels(), "rate": w.getframerate(), "width": w.getsampwidth(),
                    "frames": w.getnframes(), "comptype": w.getcomptype(),
                    "duration": w.getnframes() / w.getframerate()}
    except (wave.Error, EOFError, OSError) as e:
        raise ValidationError(f"{path}: not a readable WAV ({type(e).__name__})") from None


def require_pcm16_mono_16k(path):
    i = wav_info(path)
    if (i["channels"], i["rate"], i["width"], i["comptype"]) != (1, RATE, 2, "NONE"):
        raise ValidationError(f"{path}: need mono 16 kHz 16-bit PCM, got {i}")
    return i


def _db(x):
    return None if x <= 0 else round(20 * math.log10(x), 2)


def measure_pcm(path):
    """Diagnostic levels only. Digital silence -> null dB plus zero_signal=True (never NaN/inf)."""
    i = require_pcm16_mono_16k(path)
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(i["frames"])
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()
    n = len(a)
    scale = 32768.0
    peak = max((abs(x) for x in a), default=0) / scale
    rms = math.sqrt(sum(x * x for x in a) / n) / scale if n else 0.0
    win = RATE // 10
    windows = []
    for s in range(0, n, win):
        seg = a[s:s + win]
        windows.append(_db(math.sqrt(sum(x * x for x in seg) / len(seg)) / scale))
    return {"rms_dbfs": _db(rms), "peak_dbfs": _db(peak), "zero_signal": peak == 0.0,
            "window_ms": 100, "window_rms_dbfs": windows}


# ---------------------------------------------------------------- manifest
def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _sha(v):
    return isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) is not None


def clip_id(c):
    return f"orig{c['orig']}-ch{c['channel']}-{c['start']:.2f}-{c['end']:.2f}-{c['kind']}"


def validate_manifest(manifest, manifest_dir, source_dir):
    """Local checks only (no network). Returns entries with resolved `clip_path`/`id`."""
    if not isinstance(manifest, dict):
        raise ValidationError("manifest must be an object")
    norm, raw_hashes, clips = manifest.get("norm"), manifest.get("raw_hashes"), manifest.get("clips")
    if not isinstance(norm, dict) or not isinstance(raw_hashes, dict) or not isinstance(clips, list) or not clips:
        raise ValidationError("manifest needs norm, raw_hashes and nonempty clips")
    if not all(_sha(v) for v in list(norm.values()) + list(raw_hashes.values())):
        raise ValidationError("manifest source hashes must be 64-hex SHA-256")
    source_dir, manifest_dir = Path(source_dir), Path(manifest_dir)
    src_cache, seen, out = {}, set(), []
    for n, c in enumerate(clips):
        where = f"clips[{n}]"
        if not isinstance(c, dict):
            raise ValidationError(f"{where}: not an object")
        for k in ("orig", "kind", "channel", "start", "end", "file", "clip_sha", "source_sha", "source_file"):
            if k not in c:
                raise ValidationError(f"{where}: missing {k}")
        if c["kind"] not in KINDS:
            raise ValidationError(f"{where}: kind must be one of {KINDS}")
        if c["channel"] not in (0, 1) or isinstance(c["channel"], bool):
            raise ValidationError(f"{where}: channel must be 0 or 1")
        if not (_num(c["start"]) and _num(c["end"]) and 0 <= c["start"] < c["end"]):
            raise ValidationError(f"{where}: invalid interval")
        if not (_sha(c["clip_sha"]) and _sha(c["source_sha"])):
            raise ValidationError(f"{where}: invalid hash")
        if c["source_sha"] != norm.get(str(c["channel"])):
            raise ValidationError(f"{where}: source_sha does not match norm[{c['channel']}]")
        if Path(c["source_file"]).name != f"ch{c['channel']}.wav":
            raise ValidationError(f"{where}: source_file inconsistent with channel")
        ident = (c["channel"], round(c["start"], 3), round(c["end"], 3), c["kind"])
        if ident in seen:
            raise ValidationError(f"{where}: duplicate channel/interval/kind {ident}")
        seen.add(ident)
        sp = source_dir / c["source_file"]
        if c["source_file"] not in src_cache:
            if not sp.is_file():
                raise ValidationError(f"{where}: source {sp} missing")
            if sha256_file(sp) != c["source_sha"]:
                raise ValidationError(f"{where}: source hash mismatch for {c['source_file']}")
            src_cache[c["source_file"]] = require_pcm16_mono_16k(sp)["duration"]
        if c["end"] > src_cache[c["source_file"]] + 1 / RATE:
            raise ValidationError(f"{where}: interval beyond source duration")
        cp = Path(c["file"])
        cp = cp if cp.is_absolute() else manifest_dir / cp
        if not cp.is_file():
            raise ValidationError(f"{where}: clip {cp} missing")
        if sha256_file(cp) != c["clip_sha"]:
            raise ValidationError(f"{where}: clip hash mismatch")
        info = require_pcm16_mono_16k(cp)
        if abs(info["frames"] - round((c["end"] - c["start"]) * RATE)) > 1:
            raise ValidationError(f"{where}: clip duration {info['duration']:.6f}s != interval {c['end'] - c['start']:.6f}s")
        e = dict(c)
        e["clip_path"], e["id"], e["clip_duration"] = str(cp), clip_id(c), info["duration"]
        out.append(e)
    return out


# ---------------------------------------------------------------- clip prompt / schema / validation
CLIP_SCHEMA = {"type": "OBJECT", "properties": {
    "activity": {"type": "STRING", "enum": list(ACTIVITIES)},
    "text": {"type": "STRING"},
    "uncertain_spans": {"type": "ARRAY", "items": {"type": "STRING"}},
    "events": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "start": {"type": "NUMBER"}, "end": {"type": "NUMBER"}, "tag": {"type": "STRING"}},
        "required": ["start", "end", "tag"]}}},
    "required": ["activity", "text", "uncertain_spans", "events"]}

ROLE_TEXT = {"child": "one transcript segment of a single speaker",
             "gap": "a short interval between two segments, to be checked for speech or vocal events",
             "context": "a short stretch of surrounding audio provided as context only"}


def clip_prompt(kind, duration):
    tags = " ".join(f"[{t}]" for t in TAGS)
    extra = (" This clip is CONTEXT ONLY: transcribe all of it, but it is evidence for neighbouring segments, "
             "not a segment itself." if kind == "context" else "")
    return (f"This audio file is {ROLE_TEXT[kind]} from a Spanish conversation (single microphone, mono), "
            f"exactly {duration:.3f} seconds long.{extra}\n"
            "Report what is actually audible, using only the audio.\n"
            "- activity: speech, vocal_event (only non-word human sounds), silence, noise (non-vocal) or uncertain.\n"
            "- text: verbatim Spanish word for word, keeping fillers, repetitions, false starts and dialect forms; "
            "numbers/dates/money in Spanish words; Spanish punctuation with ¿ ¡; only these tags: "
            f"{tags}. Empty string when there is no speech or vocal event.\n"
            "- events: each vocal event with clip-local start and end in seconds (0 to the clip duration) and its tag.\n"
            "- uncertain_spans: list any quiet, clipped or unclear sound you cannot resolve; do not raise gain "
            "mentally and invent speech to fill it.\n"
            "Never invent subtitles, credits, contextual completions, laughter, or words on silence or noise. "
            "Do not guess names; if a name or word is unclear, say so in uncertain_spans.\nReturn JSON only.")


def canon_tag(tag):
    if not isinstance(tag, str):
        raise ValidationError("event tag must be a string")
    t = tag[1:-1] if tag.startswith("[") and tag.endswith("]") else tag
    if t not in TAGS:
        raise ValidationError(f"unknown event tag {tag!r}")
    return t


def validate_clip_response(payload, duration):
    """Return canonical evidence or raise ValidationError. Never clamps."""
    if not isinstance(payload, dict):
        raise ValidationError("response is not an object")
    act, text, unc, events = (payload.get(k) for k in ("activity", "text", "uncertain_spans", "events"))
    if act not in ACTIVITIES:
        raise ValidationError(f"invalid activity {act!r}")
    if not isinstance(text, str):
        raise ValidationError("text must be a string")
    if not isinstance(unc, list) or not all(isinstance(u, str) for u in unc):
        raise ValidationError("uncertain_spans must be a string array")
    if not isinstance(events, list):
        raise ValidationError("events must be an array")
    tol = 1 / RATE
    canon = []
    for e in events:
        if not isinstance(e, dict):
            raise ValidationError("event must be an object")
        s, t = e.get("start"), e.get("end")
        if not (_num(s) and _num(t)):
            raise ValidationError("event times must be finite numbers")
        if s < 0 or t < s:
            raise ValidationError("event times negative or unordered")
        if t > duration + tol:
            raise ValidationError(f"event end {t} beyond clip duration {duration:.3f}")
        canon.append({"start": s, "end": t, "tag": canon_tag(e.get("tag"))})
    bad = sorted(set(re.findall(r"\[([^\[\]]*)\]", text)) - set(TAGS))
    if bad:
        raise ValidationError(f"unknown bracketed tags in text: {bad}")
    if act in ("silence", "noise"):
        if text.strip() or canon or unc:
            raise ValidationError(f"{act} must have empty text, events and uncertain_spans")
    elif act == "speech":
        if not text.strip():
            raise ValidationError("speech requires text")
    elif act == "vocal_event":
        if not canon:
            raise ValidationError("vocal_event requires an event")
    if act in ("speech", "vocal_event"):
        for e in canon:
            if f"[{e['tag']}]" not in text:
                raise ValidationError(f"event {e['tag']} has no matching tag in text")
    return {"activity": act, "text": text, "uncertain_spans": unc, "events": canon,
            "unresolved": act == "uncertain" or bool(unc)}


def extract_text(raw):
    if not isinstance(raw, dict):
        raise ValidationError("provider response is not an object")
    if (raw.get("promptFeedback") or {}).get("blockReason"):
        raise ValidationError("prompt blocked")
    cands = raw.get("candidates") or []
    if len(cands) != 1:
        raise ValidationError(f"expected exactly one candidate, got {len(cands)}")
    c = cands[0]
    if c.get("finishReason") != "STOP":
        raise ValidationError(f"finishReason {c.get('finishReason')!r} is not STOP")
    parts = (c.get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought"))
    if not text.strip():
        raise ValidationError("candidate has no text")
    return text


def parse_clip_response(raw, duration):
    try:
        payload = json.loads(extract_text(raw))
    except ValueError:
        raise ValidationError("candidate text is not valid JSON") from None
    return validate_clip_response(payload, duration)


# ---------------------------------------------------------------- run plumbing
class Ledger:
    def __init__(self, out):
        self.out = Path(out)
        self.ops = open(self.out / "operations.jsonl", "x")
        self.deletion_failed = False

    def op(self, **kw):
        kw["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        self.ops.write(json.dumps(kw, ensure_ascii=False) + "\n")
        self.ops.flush()

    def write_json(self, name, obj):
        with open(self.out / name, "x") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1)

    def callbacks(self, item):
        deleted = {}

        def on_remote(name):
            self.op(id=item, op="remote_file", name=name)

        def on_generate(name):
            self.op(id=item, op="generate_attempt", name=name)

        def on_delete(name, status, err):
            ok = status == 200
            deleted.update(name=name, acknowledged=ok, status=status, error=err)
            if not ok:
                self.deletion_failed = True
            self.op(id=item, op="delete", name=name, acknowledged=ok, status=status, error=err)
        return on_remote, on_generate, on_delete, deleted

    def close(self):
        self.ops.close()


def make_out_dir(path):
    p = Path(path)
    old = os.umask(0o077)
    try:
        p.mkdir(mode=0o700)
    except FileExistsError:
        raise RunError(f"output dir {p} already exists; refusing to overwrite") from None
    finally:
        os.umask(old)
    return p


def load_entries(manifest_path, source_dir):
    mp = Path(manifest_path)
    try:
        manifest = json.loads(mp.read_text())
    except (OSError, ValueError) as e:
        raise ValidationError(f"manifest unreadable: {type(e).__name__}") from None
    return validate_manifest(manifest, mp.resolve().parent, source_dir)


def run_clips(entries, out_dir, model, key):
    out = make_out_dir(out_dir)
    led = Ledger(out)
    results, stopped = [], None
    try:
        for e in entries:
            rec = {"id": e["id"], "orig": e["orig"], "kind": e["kind"], "channel": e["channel"],
                   "start": e["start"], "end": e["end"], "source_sha": e["source_sha"],
                   "clip_sha": e["clip_sha"], "clip_path": e["clip_path"], "model": model,
                   "automatic_draft": True, "human_reviewed": False}
            if stopped:
                rec.update(status="not_attempted", reason=stopped)
                results.append(rec)
                continue
            rec["measurements"] = measure_pcm(e["clip_path"])
            on_remote, on_generate, on_delete, deleted = led.callbacks(e["id"])
            raw = err = None
            try:
                raw = analyze_file(e["clip_path"], key=key, model=model, response_schema=CLIP_SCHEMA,
                                   prompt=clip_prompt(e["kind"], e["clip_duration"]),
                                   on_remote=on_remote, on_generate=on_generate, on_delete=on_delete)
            except RunError as ex:
                err = scrub(f"{ex} {getattr(ex, 'detail', '')}".strip(), key)
            except Exception as ex:
                err = f"unexpected {type(ex).__name__}: {scrub(ex, key)}"
            rec["deletion"] = deleted or None
            if raw is not None:
                led.write_json(e["id"] + ".raw.json", raw)
                try:
                    parsed = parse_clip_response(raw, e["clip_duration"])
                    led.write_json(e["id"] + ".parsed.json", parsed)
                    rec.update(status="unresolved" if parsed["unresolved"] else "ok", response=parsed)
                except ValidationError as ex:
                    err = f"invalid response: {ex}"
            if err:
                rec.update(status="failed", error=err)
                stopped = f"stopped after failure on {e['id']}"
            if led.deletion_failed:
                rec.setdefault("error", "remote deletion not acknowledged")
                rec["status"] = "failed"
                stopped = stopped or f"stopped: deletion failure on {e['id']}"
            results.append(rec)
    finally:
        with open(out / "evidence.jsonl", "x") as fh:
            for r in results:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        led.close()
    return results


# ---------------------------------------------------------------- legacy whole-channel audit
PROMPT = """You are auditing one channel (single microphone, mono) of a two-person Spanish conversation for a transcription project. Listen carefully to the whole file.
Screening (verdict 'absent' or 'present' + timestamped evidence): child_voice (any child voice incl. faint background), channel_bleed (the other participant's speech leaking into this mic), sensitive_content (profanity, violence, illicit drugs, sexual content, hate speech, etc.), synthetic_voice (TTS/AI), pre_recorded (TV/radio/podcast/video playing). Also scripted: 'spontaneous' or 'scripted'.
Speaker: distinct_speaker_count, extra_speaker ('yes'/'no' - anyone else speaking besides the primary participant, incl. background voices) with evidence, sex, accent: the specific regional dialect (e.g. Venezuelan, Colombian Caribbean, Rioplatense, Chilean; cite lexical markers such as chama/pana/chamo/fino) else 'Latin American Spanish'. This project EXCLUDES Mexican Spanish: never label the speech or its features Mexican; pick the closest non-Mexican dialect.
Transcription: verbatim word-for-word Spanish, timestamps in seconds, keep colloquialisms, repetitions, false starts, dialect forms (vos, ta, re, etc.); numbers/dates/money in words; Spanish punctuation with ¿ ¡; only these tags: [laugh] [cry] [cough] [throat_clear] [sigh] [sneeze] [hiccup] [burp] [gasp] [breath] [gag] [melodic_vocalization] [yell] [cheer] [bool] [other_vocalization] [unintelligible] [code_switch]. Cover the entire duration.
Topics: list 3 to 9 distinct topics discussed across the recording, each with a short title and a one-sentence English summary.
Return JSON only."""
_ev = {"type": "OBJECT", "properties": {"verdict": {"type": "STRING"}, "evidence": {"type": "STRING"}}, "required": ["verdict", "evidence"]}
_scr = ["child_voice", "channel_bleed", "sensitive_content", "synthetic_voice", "pre_recorded", "scripted"]
AUDIT_SCHEMA = {"type": "OBJECT", "properties": {
    "screening": {"type": "OBJECT", "properties": {k: _ev for k in _scr}, "required": _scr},
    "speaker": {"type": "OBJECT", "properties": {"distinct_speaker_count": {"type": "INTEGER"}, "extra_speaker": _ev,
                                                 "sex": {"type": "STRING"}, "accent": {"type": "STRING"}},
                "required": ["distinct_speaker_count", "extra_speaker", "sex", "accent"]},
    "segments": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "start": {"type": "NUMBER"}, "end": {"type": "NUMBER"}, "text": {"type": "STRING"}},
        "required": ["start", "end", "text"]}},
    "topics": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "title": {"type": "STRING"}, "summary_en": {"type": "STRING"}}, "required": ["title", "summary_en"]}}},
    "required": ["screening", "speaker", "segments", "topics"]}


def run_audit(audio_dir, out_dir, model, channels, key):
    for ch in channels:
        if ch not in ("ch0", "ch1"):
            raise RunError(f"invalid channel {ch!r}; only ch0, ch1")
        if not (Path(audio_dir) / f"{ch}.wav").is_file():
            raise RunError(f"{audio_dir}/{ch}.wav missing")
    out = make_out_dir(out_dir)
    led = Ledger(out)
    failed = False
    try:
        for ch in channels:
            on_remote, on_generate, on_delete, _ = led.callbacks(ch)
            try:
                raw = analyze_file(str(Path(audio_dir) / f"{ch}.wav"), key=key, model=model, prompt=PROMPT,
                                   response_schema=AUDIT_SCHEMA, on_remote=on_remote, on_generate=on_generate,
                                   on_delete=on_delete, generate_timeout=1200)
                led.write_json(f"{ch}-raw.json", raw)
                led.write_json(f"{ch}-audit.json", json.loads(extract_text(raw)))
                print(ch, "ok", raw["candidates"][0].get("finishReason"), flush=True)
            except (RunError, ValueError) as ex:
                print(ch, "FAILED", scrub(f"{ex} {getattr(ex, 'detail', '')}", key), file=sys.stderr)
                failed = True
            if failed or led.deletion_failed:
                break
    finally:
        led.close()
    return 1 if failed or led.deletion_failed else 0


# ---------------------------------------------------------------- CLI
def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("audit", help="legacy whole-channel audit")
    a.add_argument("--audio-dir", required=True)
    a.add_argument("--output-dir", required=True)
    a.add_argument("--model", default=None)
    c = sub.add_parser("clips", help="exact child/gap/context clip recognition")
    c.add_argument("--manifest", required=True)
    c.add_argument("--source-dir", required=True)
    c.add_argument("--output-dir", required=True)
    c.add_argument("--model", required=True)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "clips":
            entries = load_entries(args.manifest, args.source_dir)  # all local checks before any upload
            key = load_key()
            results = run_clips(entries, args.output_dir, args.model, key)
            for r in results:
                print(r["id"], r["status"], r.get("error", ""))
            return 0 if all(r["status"] in ("ok", "unresolved") for r in results) else 1
        chans = [c.strip() for c in os.environ.get("CHANNELS", "ch0,ch1").split(",")]
        model = args.model or os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
        return run_audit(args.audio_dir, args.output_dir, model, chans, load_key())
    except RunError as e:
        print("error:", scrub(f"{e} {getattr(e, 'detail', '')}".strip()), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
