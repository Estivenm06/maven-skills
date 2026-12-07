import hashlib, json, math, os, struct, subprocess, sys, tempfile, unittest, wave
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import upload_and_analyze as ua  # noqa: E402
import reconcile_and_correct as rc  # noqa: E402

KEY = "test-key-0123456789"


def write_wav(path, samples, rate=16000, channels=1, extra_chunk=False):
    data = struct.pack(f"<{len(samples)}h", *samples)
    fmt = struct.pack("<HHIIHH", 1, channels, rate, rate * channels * 2, channels * 2, 16)
    chunks = b"fmt " + struct.pack("<I", 16) + fmt
    if extra_chunk:
        chunks += b"LIST" + struct.pack("<I", 26) + b"x" * 26
    chunks += b"data" + struct.pack("<I", len(data)) + data
    Path(path).write_bytes(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tone(n, amp=3000):
    return [int(amp * math.sin(i / 7)) for i in range(n)]


class Fake:
    def __init__(self, body=b"", headers=None, status=200):
        self.body, self.headers, self.status = body, headers or {}, status

    def read(self):
        return self.body


class Remote:
    """Router standing in for the provider; counts calls per operation."""
    def __init__(self, gen=None, state="ACTIVE", poll_state="ACTIVE", delete_fail=False):
        self.gen, self.state, self.poll_state, self.delete_fail = gen, state, poll_state, delete_fail
        self.calls, self.n = [], 0

    def __call__(self, url, data=None, headers=None, method=None, timeout=60, *, key):
        assert key == KEY
        if "/upload/v1beta/files" in url:
            self.calls.append("start")
            return Fake(headers={"X-Goog-Upload-URL": "https://up.example/upload?upload_id=SECRET"})
        if "up.example" in url:
            self.calls.append("finalize")
            self.n += 1
            return Fake(json.dumps({"file": {"name": f"files/f{self.n}", "uri": "u", "state": self.state}}).encode())
        if method == "DELETE":
            self.calls.append("delete")
            if self.delete_fail:
                raise ua.ProviderError("HTTP 500", 500, "boom")
            return Fake(status=200)
        if ":generateContent" in url:
            self.calls.append("generate")
            r = self.gen() if callable(self.gen) else self.gen
            if isinstance(r, Exception):
                raise r
            return Fake(json.dumps(r).encode())
        self.calls.append("poll")
        return Fake(json.dumps({"name": "files/f1", "uri": "u", "state": self.poll_state}).encode())


def gen_ok(payload):
    return {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(payload)}]}}]}


SPEECH = {"activity": "speech", "text": "Hola.", "uncertain_spans": [], "events": []}
SILENCE = {"activity": "silence", "text": "", "uncertain_spans": [], "events": []}


class Env(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        self.addCleanup(self.t.cleanup)
        for ch in (0, 1):
            write_wav(self.d / f"ch{ch}.wav", tone(16000 * 4, 1000 + ch))
        self.clips = []
        for i, (ch, s, e, kind) in enumerate([(0, 0.5, 1.5, "child"), (0, 1.5, 2.0, "gap"), (1, 1.0, 2.0, "child")]):
            f = self.d / f"c{i}.wav"
            write_wav(f, tone(int(round((e - s) * 16000)), 500))
            self.clips.append({"orig": "0", "kind": kind, "channel": ch, "start": s, "end": e, "file": f.name,
                               "dur": e - s, "clip_sha": sha(f), "source_sha": sha(self.d / f"ch{ch}.wav"),
                               "source_file": f"ch{ch}.wav"})
        self.manifest = {"raw_hashes": {"ch0_raw": "a" * 64, "ch1_raw": "b" * 64},
                         "norm": {"0": sha(self.d / "ch0.wav"), "1": sha(self.d / "ch1.wav")}, "clips": self.clips}

    def save(self):
        (self.d / "m.json").write_text(json.dumps(self.manifest))


class TestImportAndCli(Env):
    def test_import_is_inert(self):
        code = ("import sys,os,urllib.request\n"
                "def boom(*a,**k): raise SystemExit('network')\n"
                "urllib.request.urlopen=boom\n"
                f"sys.path.insert(0,{str(SCRIPTS)!r})\n"
                "import upload_and_analyze, reconcile_and_correct\n"
                "print(os.getcwd(), os.listdir('.'))")
        wd = self.d / "wd"
        wd.mkdir()
        env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
        env["HOME"] = str(wd)
        r = subprocess.run([sys.executable, "-B", "-c", code], cwd=wd, env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), f"{wd} []")

    def test_bad_manifest_fails_before_any_request(self):
        self.manifest["clips"][0]["end"] = 1.5 + 1 / 16000 * 3  # clip is 1 s, interval now longer
        self.save()
        out = self.d / "out"
        with mock.patch.object(ua, "req", side_effect=AssertionError("network")), \
                mock.patch.dict(os.environ, {"GEMINI_API_KEY": KEY}):
            rc_ = ua.main(["clips", "--manifest", str(self.d / "m.json"), "--source-dir", str(self.d),
                           "--output-dir", str(out), "--model", "m"])
        self.assertEqual(rc_, 2)
        self.assertFalse(out.exists())

    def test_hash_and_format_mismatch_reject(self):
        self.manifest["clips"][1]["clip_sha"] = "0" * 64
        with self.assertRaisesRegex(ua.ValidationError, "clip hash"):
            ua.validate_manifest(self.manifest, self.d, self.d)
        self.manifest["clips"][1]["clip_sha"] = sha(self.d / "c1.wav")
        self.manifest["clips"][0]["source_sha"] = "1" * 64
        with self.assertRaisesRegex(ua.ValidationError, "source_sha"):
            ua.validate_manifest(self.manifest, self.d, self.d)
        self.manifest["clips"][0]["source_sha"] = self.manifest["norm"]["0"]
        write_wav(self.d / "c0.wav", tone(32000), channels=2)
        self.manifest["clips"][0]["clip_sha"] = sha(self.d / "c0.wav")
        with self.assertRaisesRegex(ua.ValidationError, "mono 16 kHz"):
            ua.validate_manifest(self.manifest, self.d, self.d)

    def test_real_sample_duration_with_extra_header_chunk(self):
        f = self.d / "x.wav"
        write_wav(f, tone(24000), extra_chunk=True)
        self.assertEqual(ua.wav_info(f)["duration"], 1.5)
        self.assertGreater(f.stat().st_size - 24000 * 2, 44)

    def test_zero_signal_measurement_is_null(self):
        f = self.d / "z.wav"
        write_wav(f, [0] * 3200)
        m = ua.measure_pcm(f)
        self.assertTrue(m["zero_signal"])
        self.assertIsNone(m["rms_dbfs"])
        json.dumps(m, allow_nan=False)


class TestResponseValidation(unittest.TestCase):
    def v(self, **kw):
        base = dict(SPEECH)
        base.update(kw)
        return ua.validate_clip_response(base, 2.28)

    def test_silence_noise_reject_content(self):
        for act in ("silence", "noise"):
            for extra in ({"text": "hola"}, {"events": [{"start": 0, "end": 1, "tag": "laugh"}]}, {"uncertain_spans": ["?"]}):
                with self.assertRaises(ua.ValidationError):
                    self.v(activity=act, text=extra.get("text", ""), **{k: v for k, v in extra.items() if k != "text"})

    def test_quiet_speech_stays_speech(self):
        self.assertEqual(self.v()["activity"], "speech")

    def test_uncertain_is_unresolved_not_empty(self):
        r = self.v(uncertain_spans=["nombre"])
        self.assertTrue(r["unresolved"])

    def test_event_validation(self):
        bad = [{"start": 0, "end": 2.48, "tag": "laugh"}, {"start": float("nan"), "end": 1, "tag": "laugh"},
               {"start": True, "end": 1, "tag": "laugh"}, {"start": 1, "end": 0.5, "tag": "laugh"},
               {"start": -1, "end": 0.5, "tag": "laugh"}, {"start": 0, "end": 1, "tag": "snort"}]
        for e in bad:
            with self.assertRaises(ua.ValidationError, msg=str(e)):
                self.v(activity="vocal_event", text="[laugh]", events=[e])
        with self.assertRaises(ua.ValidationError):
            self.v(text="Hola [snort]")

    def test_tag_forms_canonicalize_once(self):
        r = self.v(activity="vocal_event", text="[laugh]", events=[{"start": 0, "end": 1, "tag": "[laugh]"},
                                                                  {"start": 1, "end": 2, "tag": "laugh"}])
        self.assertEqual([e["tag"] for e in r["events"]], ["laugh", "laugh"])
        self.assertEqual(r["text"], "[laugh]")

    def test_non_stop_and_multi_candidate_rejected(self):
        for raw in ({"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{}"}]}}]},
                    {"candidates": []}, {"promptFeedback": {"blockReason": "SAFETY"}, "candidates": []}):
            with self.assertRaises(ua.ValidationError):
                ua.extract_text(raw)


class TestLifecycle(Env):
    def run_one(self, remote, n=1):
        self.save()
        entries = ua.load_entries(self.d / "m.json", self.d)[:n]
        out = self.d / f"out{remote.n}{len(remote.calls)}"
        with mock.patch.object(ua, "req", remote), mock.patch.object(ua.time, "sleep"):
            res = ua.run_clips(entries, out, "m", KEY)
        return res, out

    def test_processing_failure_deletes_and_logs_name_first(self):
        r = Remote(state="PROCESSING", poll_state="FAILED")
        res, out = self.run_one(r)
        self.assertEqual(res[0]["status"], "failed")
        self.assertIn("delete", r.calls)
        self.assertNotIn("generate", r.calls)
        ops = [json.loads(l) for l in (out / "operations.jsonl").read_text().splitlines()]
        self.assertEqual([o["op"] for o in ops], ["remote_file", "delete"])
        self.assertTrue(ops[1]["acknowledged"])

    def test_503_single_generation_attempt_and_batch_stops(self):
        r = Remote(gen=ua.ProviderError("HTTP 503", 503, "unavailable"))
        res, _ = self.run_one(r, n=3)
        self.assertEqual(r.calls.count("generate"), 1)
        self.assertEqual([x["status"] for x in res], ["failed", "not_attempted", "not_attempted"])
        self.assertEqual(r.calls.count("delete"), 1)

    def test_invalid_response_stops_but_is_preserved(self):
        r = Remote(gen=gen_ok({"activity": "silence", "text": "hola", "uncertain_spans": [], "events": []}))
        res, out = self.run_one(r, n=2)
        self.assertEqual([x["status"] for x in res], ["failed", "not_attempted"])
        self.assertTrue(any(p.name.endswith(".raw.json") for p in out.iterdir()))

    def test_deletion_failure_visible_and_stops(self):
        r = Remote(gen=gen_ok(SPEECH), delete_fail=True)
        res, out = self.run_one(r, n=2)
        self.assertEqual(res[0]["status"], "failed")
        self.assertFalse(res[0]["deletion"]["acknowledged"])
        self.assertEqual(res[1]["status"], "not_attempted")
        self.assertEqual(r.calls.count("generate"), 1)

    def test_success_records_flags_and_levels(self):
        r = Remote(gen=gen_ok(SPEECH))
        res, out = self.run_one(r)
        self.assertEqual(res[0]["status"], "ok")
        self.assertTrue(res[0]["automatic_draft"] and not res[0]["human_reviewed"])
        self.assertTrue(res[0]["deletion"]["acknowledged"])
        self.assertTrue((out / "evidence.jsonl").is_file())

    def test_output_dir_not_overwritten(self):
        self.save()
        entries = ua.load_entries(self.d / "m.json", self.d)
        (self.d / "exists").mkdir()
        with self.assertRaises(ua.RunError):
            ua.run_clips(entries, self.d / "exists", "m", KEY)

    def test_errors_do_not_leak_secrets(self):
        s = ua.scrub("x https://up.example/upload?upload_id=SECRET y " + KEY, KEY)
        self.assertNotIn("SECRET", s)
        self.assertNotIn(KEY, s)


class TestReconcile(unittest.TestCase):
    def setUp(self):
        self.src = {0: "s0" * 32, 1: "s1" * 32}

    def clip(self, orig, ch, s, e, kind, h="c"):
        return {"orig": orig, "kind": kind, "channel": ch, "start": s, "end": e, "file": "f", "dur": e - s,
                "clip_sha": (h * 64)[:64], "source_sha": self.src[ch], "source_file": f"ch{ch}.wav"}

    def ev(self, c, resp, status="ok", **kw):
        r = {"id": "x", "orig": c["orig"], "kind": c["kind"], "channel": c["channel"], "start": c["start"],
             "end": c["end"], "clip_sha": c["clip_sha"], "source_sha": c["source_sha"], "status": status,
             "response": resp, "measurements": {"rms_dbfs": -75.0}}
        r.update(kw)
        return r

    def snap(self, *rows):
        return {"unit": "u", "rows": [{"start": s, "end": e, "text": t, "channel": ch} for ch, s, e, t in rows]}

    def test_row22_gap_sigh_unresolved_despite_low_rms(self):
        gap = self.clip("22", 1, 299.2, 301.8, "gap")
        prior = [{"orig": "22", "kind": "gap", "channel": 1, "start": 299.2, "end": 301.8,
                  "parsed": {"activity": "vocal_event", "text": "[sigh]", "uncertain_spans": [], "events": []}}]
        res = rc.reconcile_clips({"clips": [gap]}, [self.ev(gap, dict(SILENCE, unresolved=False))],
                                 self.snap(), prior)
        g = res["parents"][0]["gaps"][0]
        self.assertEqual(g["status"], "unresolved")
        self.assertIn("gap_disagrees_with_prior_evidence", g["unresolved"])

    def test_gap_with_speech_unresolved_and_silent_gap_only_corroborated(self):
        gap = self.clip("1", 0, 1, 2, "gap")
        r = rc.reconcile_clips({"clips": [gap]}, [self.ev(gap, dict(SPEECH, unresolved=False))], self.snap())
        self.assertEqual(r["parents"][0]["gaps"][0]["status"], "unresolved")
        r = rc.reconcile_clips({"clips": [gap]}, [self.ev(gap, dict(SILENCE, unresolved=False))], self.snap())
        self.assertEqual(r["parents"][0]["gaps"][0]["status"], "corroborated_empty_not_human_verified")

    def test_empty_asr_never_a_deletion_candidate(self):
        ch = self.clip("0", 0, 1, 2, "child")
        r = rc.reconcile_clips({"clips": [ch]}, [self.ev(ch, dict(SILENCE, unresolved=False))],
                               self.snap((0, 1, 2, "texto actual")))
        c = r["parents"][0]["children"][0]
        self.assertIsNone(c["candidate_text"])
        self.assertEqual(c["status"], "unresolved")

    def test_wrong_channel_or_hash_not_assigned(self):
        ch = self.clip("0", 0, 1, 2, "child")
        other = dict(ch, channel=1, source_sha=self.src[1])
        r = rc.reconcile_clips({"clips": [ch]}, [self.ev(other, dict(SPEECH, unresolved=False))],
                               self.snap((0, 1, 2, "x")))
        c = r["parents"][0]["children"][0]
        self.assertIn("missing_evidence", c["unresolved"])
        self.assertEqual(r["issues"][0]["issue"], "orphan_evidence")
        bad = self.ev(ch, dict(SPEECH, unresolved=False), clip_sha="f" * 64)
        r = rc.reconcile_clips({"clips": [ch]}, [bad], self.snap((0, 1, 2, "x")))
        self.assertIn("evidence_hash_mismatch", r["parents"][0]["children"][0]["unresolved"])

    def test_ambiguous_rows_and_duplicate_evidence_not_matched_by_index(self):
        ch = self.clip("0", 0, 1, 2, "child")
        e = self.ev(ch, dict(SPEECH, unresolved=False))
        r = rc.reconcile_clips({"clips": [ch]}, [e], self.snap((0, 1, 2, "a"), (0, 1.003, 2, "b")))
        self.assertIn("ambiguous_rows", r["parents"][0]["children"][0]["unresolved"])
        r = rc.reconcile_clips({"clips": [ch]}, [e, dict(e)], self.snap((0, 1, 2, "a")))
        self.assertIn("ambiguous_evidence", r["parents"][0]["children"][0]["unresolved"])

    def test_context_never_becomes_child_text(self):
        ch = self.clip("0", 0, 1, 2, "child")
        cx = self.clip("0", 0, 0.5, 3, "context", "d")
        r = rc.reconcile_clips({"clips": [ch, cx]}, [self.ev(ch, dict(SPEECH, text="uno", unresolved=False)),
                                                    self.ev(cx, dict(SPEECH, text="cero uno dos", unresolved=False))],
                               self.snap((0, 1, 2, "uno")))
        p = r["parents"][0]
        self.assertEqual(p["children"][0]["candidate_text"], "uno")
        self.assertTrue(p["contexts"][0]["context_only"])

    def test_legacy_and_exact_options_are_exclusive(self):
        with self.assertRaises(SystemExit):
            rc.main(["--output", "x"])


if __name__ == "__main__":
    unittest.main()
