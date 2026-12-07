import json, os, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import aistudio_review as ar  # noqa: E402


class AiStudioReviewTests(unittest.TestCase):
    def test_parser_skips_non_line_text(self):
        t = "[0.5-3.7] Hola.\nPart B\n[12.0-13.5] ¿Seguro?\nAny other speaker: absent"
        self.assertEqual(ar.parse_ai_lines(t), [(0.5, 3.7, "Hola."), (12.0, 13.5, "¿Seguro?")])

    def test_single_word_candidate(self):
        self.assertEqual(ar.single_word_candidate("Sí, me camina todo", "Sí. Se camina todo"), (1, "me", "se"))

    def test_proper_name_tag_and_filler_differences_rejected(self):
        self.assertIsNone(ar.single_word_candidate("Le dije a Walter hoy", "Le dije a Walther hoy"))
        self.assertIsNone(ar.single_word_candidate("Sí [laugh] claro hoy", "Sí [cough] claro hoy"))
        self.assertIsNone(ar.single_word_candidate("Sí eh claro hoy", "Sí mm claro hoy"))

    def test_gap_other_channel_covering_is_not_speech(self):
        rows = [{"ch": 0, "start": 0.0, "end": 2.0, "text": "hola"}, {"ch": 1, "start": 2.0, "end": 6.0, "text": "bueno"}]
        self.assertEqual(ar.classify_gap(0, 2.5, 5.5, rows, [], tol=0.5)["action"], "not_speech")

    def test_gap_with_unmatched_ai_line_adds_segment(self):
        rows = [{"ch": 0, "start": 0.0, "end": 2.0, "text": "hola"}]
        lines = [(3.0, 4.5, "Ay sí claro")]
        d = ar.classify_gap(0, 2.5, 5.0, rows, lines)
        self.assertEqual((d["action"], d["text"]), ("add_segment", "Ay sí claro"))

    def test_pair_action(self):
        self.assertEqual(ar.pair_action("Bueno.", "Vamos."), "dismiss")
        self.assertEqual(ar.pair_action("un sancocho,", "para todos"), "merge")

    def test_plan_pairs_use_named_segment_not_previous_row(self):
        def row(i, s, e, t, flags=()):
            return {"idx": str(i), "ch": "0", "start": str(s), "end": str(e), "text": t, "flags": list(flags)}
        flag = {"t": "only 1.3s before segment 2 (same speaker) — closer than 2s", "a": ["merge-gap"]}
        snap = {"rows": [row(0, 0, 1, "Sí."), row(1, 5, 6, "Entonces,", [flag]), row(2, 7.3, 9, "mm, vamos")]}
        ar._RAW[0] = ar._RAW[1] = ""
        plan = ar.build_plan(snap, [], [])
        self.assertEqual(plan["pairs"], [{"ch": 0, "a": [5.0, 6.0], "b": [7.3, 9.0], "action": "merge"}])

    def test_main_refuses_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "o.json")
            Path(out).write_text("{}")
            for n in ("s.json", "a.txt", "b.txt"):
                Path(d, n).write_text("{}" if n.endswith("json") else "")
            rc = ar.main(["--snapshot", os.path.join(d, "s.json"), "--ch0", os.path.join(d, "a.txt"),
                          "--ch1", os.path.join(d, "b.txt"), "--out", out])
            self.assertEqual(rc, 2)
            self.assertEqual(Path(out).read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
