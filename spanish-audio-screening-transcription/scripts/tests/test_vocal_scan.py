import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vocal_scan import events  # noqa: E402


def db_track(seconds, loud=(), level=-20.0, floor=-85.0):
    d = np.full(int(seconds * 100), floor, dtype=np.float32)
    for s, e in loud:
        d[int(s * 100): int(e * 100)] = level
    return d


def test_uncovered_own_sound_found_and_bleed_and_covered_ignored():
    rows = [{"idx": 0, "ch": 0, "start": 1.0, "end": 3.0, "text": "hola"},
            {"idx": 1, "ch": 0, "start": 6.0, "end": 8.0, "text": "bien"}]
    own = db_track(10, loud=[(1.2, 2.8), (3.4, 3.9), (4.5, 4.9)])
    other = db_track(10, loud=[(4.5, 4.9)], level=-10.0)  # louder on the other channel: bleed
    ev = events(rows, own, other, 0)
    assert len(ev) == 1
    e = ev[0]
    assert abs(e["start"] - 3.4) < 0.02 and abs(e["end"] - 3.9) < 0.02
    assert e["prev"]["idx"] == 0 and e["next"]["idx"] == 1


def test_sound_under_the_other_speaker_is_found_only_when_channels_are_separated():
    rows = [{"idx": 0, "ch": 1, "start": 1.0, "end": 9.0, "text": "habla"}]
    other = db_track(10, loud=[(1.0, 9.0)], level=-20.0)
    separated = db_track(10, loud=[(1.0, 9.0)], level=-80.0)
    separated[400:450] = -35.0  # breath, 15 dB below the other speaker
    ev = events(rows, separated, other, 0)
    assert [(e["start"], e["end"], e["masked"]) for e in ev] == [(4.0, 4.5, True)]
    bleeding = db_track(10, loud=[(1.0, 9.0)], level=-27.0)  # other voice leaks in 7 dB down
    assert events(rows, bleeding, other, 0) == []


def test_digital_silence_does_not_flag_hiss_but_keeps_real_sound():
    own = db_track(10, loud=[(3.0, 7.0)], level=-75.0, floor=-180.0)
    own[800:850] = -30.0
    ev = events([], own, db_track(10, floor=-180.0), 0)
    assert [(e["start"], e["end"]) for e in ev] == [(8.0, 8.5)]


def test_too_short_event_ignored():
    rows = [{"idx": 0, "ch": 0, "start": 0.0, "end": 1.0, "text": "sí"}]
    ev = events(rows, db_track(5, loud=[(2.0, 2.1)]), db_track(5), 0)
    assert ev == []
