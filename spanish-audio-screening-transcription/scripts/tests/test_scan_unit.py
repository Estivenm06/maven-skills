import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scan_unit import scan  # noqa: E402


def row(idx, ch, s, e, t):
    return {"idx": idx, "ch": ch, "start": s, "end": e, "text": t}


def test_dash_and_short_detected_per_channel():
    rows = [
        row(0, 0, 0.0, 5.0, "yo- yo quiero"),
        row(1, 0, 5.2, 6.0, "sí"),
        row(2, 1, 5.5, 6.0, "ajá"),
        row(3, 1, 7.0, 12.0, "todo bien"),
        row(4, 0, 8.0, 11.0, "ok – bueno"),
    ]
    r = scan(rows)
    assert [d["idx"] for d in r["dashes"]] == [0, 4]
    shorts = {s["idx"]: s for s in r["short_segments"]}
    assert set(shorts) == {1, 2}
    assert shorts[1]["merge_with"] == 0 and abs(shorts[1]["gap_to_merge_s"] - 0.2) < 1e-6
    assert shorts[2]["merge_with"] == 3


def test_inconsistent_pii_and_proper_noun_spellings():
    rows = [
        row(0, 0, 0.0, 5.0, "soy {name|Elian} de Arequipa"),
        row(1, 1, 5.0, 9.0, "hola {name|Ana}"),
        row(2, 0, 9.0, 14.0, "gracias {name|Eliana} vivo en Arekipa"),
    ]
    r = scan(rows)
    assert r["pii_variants"] == [{"type": "name", "variants": {"Elian": [0], "Eliana": [2]}}]
    assert r["proper_noun_variants"] == [{"Arekipa": [2], "Arequipa": [0]}]


def test_clean_rows_and_exact_2s_boundary():
    r = scan([row(0, 0, 0.0, 2.0, "hola qué tal")])
    assert r["dashes"] == [] and r["short_segments"] == []
    assert r["pii_variants"] == [] and r["proper_noun_variants"] == []
