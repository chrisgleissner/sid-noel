"""tools/region_metrics.py on small scores with known content."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import region_metrics as M  # noqa: E402
import render_fidelity as R  # noqa: E402

TEMPO = 60 * R.PAL_FPS / 44


def doc(layers_per_section, insts=None, sids=None):
    voices = {}
    timeline = []
    for k, layers in enumerate(layers_per_section):
        lay = {}
        for vid, pat in layers.items():
            voices.setdefault(vid, {"id": vid, "name": f"v{vid}", "instrument": "tri", "patterns": {}})
            voices[vid]["patterns"][f"p{k}"] = pat
            lay[f"v{vid}"] = f"p{k}"
        timeline.append({"section": f"s{k}", "bars": 1, "layers": lay})
    return {"tempo": TEMPO, "meter": 4, "instruments": insts or {"tri": {"waveform": "triangle"}},
            "sids": sids or {}, "voices": list(voices.values()), "timeline": timeline}


def test_chord_labels():
    w = np.zeros(12)
    w[[0, 4, 7]] = 1
    assert M.label_chord(w, 0) == (0, "")
    w[11] = 1
    assert M.label_chord(w, 0) == (0, "maj7")
    w = np.zeros(12)
    w[[9, 0, 4]] = 1
    assert M.label_chord(w, 9) == (9, "m")
    assert M.label_chord(np.eye(12)[0], 0) is None


def test_chords_changes_and_repetition():
    cmaj = {1: {"groove": "C4 ~ ~ ~"}, 2: {"groove": "E4 ~ ~ ~"}, 3: {"groove": "G3 ~ ~ ~"}}
    amin = {1: {"groove": "C4 ~ ~ ~"}, 2: {"groove": "E4 ~ ~ ~"}, 3: {"groove": "A3 ~ ~ ~"}}
    m = M.metrics(doc([cmaj, amin, cmaj]))
    assert m["distinct_chords"] == 2
    assert m["chord_changes_per_min"] > 0
    assert m["repeated_bar_share"] == round(1 / 3, 2)
    assert m["voices_mean"] == 3.0 and m["voices_max"] == 3
    assert m["lowest_note"] == "G3" and m["share_sub_c2"] == 0.0


def test_effect_shares():
    insts = {"tri": {"waveform": "triangle"},
             "pwm": {"waveform": "pulse", "pulsetable": [{"set": 0.3}, {"add": 5, "frames": 40}]},
             "ring": {"waveform": "triangle", "wavetable": [{"wave": "tri", "ring": True}], "vibrato": {"depth": 0.1, "rate": 5}},
             "sweep": {"waveform": "saw", "filtertable": [{"cutoff": 300}, {"add": 4, "frames": 30}]}}
    sids = {"overrides": {"sid1": {"filter": {"owner": "v1", "route": [1]}}}}
    arp = {"length": 4.0, "groove": [{"chord": "C", "arp": "0,4,7", "speed": 2}]}
    d = doc([{1: {"groove": "C3@sweep ~ ~ ~"}, 2: {"groove": "E4@pwm ~ ~ ~"}},
             {2: arp, 3: {"groove": "G4@ring ~ - -"}}], insts, sids)
    m = M.metrics(d)
    assert m["share_filter"] == 0.5 and m["share_pwm"] == 0.5 and m["share_arp"] == 0.5
    assert 0.2 < m["share_syncring"] < 0.3 and m["share_vibrato"] == m["share_syncring"]
    assert M.instrument_flags({"waveform": "pulse", "loop": 0, "wavetable": [{"note": "+0"}, {"note": "+12"}]}) == {"arp"}


def test_cli_writes_json(tmp_path, capsys):
    import json

    import yaml
    p = tmp_path / "r.yaml"
    p.write_text(yaml.safe_dump(doc([{1: {"groove": "C4 E4 G4 C5"}}])))
    M.main.__globals__["sys"].argv = ["region_metrics.py", str(p), "--json", str(tmp_path / "o.json")]
    M.main()
    assert "r" in json.loads((tmp_path / "o.json").read_text())
    assert '"minutes"' in capsys.readouterr().out


def test_instrument_flags_detect_each_effect():
    assert M.instrument_flags({"waveform": "triangle"}) == set()
    pwm = {"waveform": "pulse", "pulsetable": [{"set": 0.5}, {"add": 8}]}
    assert M.instrument_flags(pwm) == {"pwm"}
    assert M.instrument_flags({"waveform": "saw", "pulsetable": [{"add": 8}]}) == set()
    wt = {"wavetable": {"steps": [{"wave": "pulse", "sync": True}, {"wave": "saw", "ring": True}]},
          "pulsetable": {"steps": [{"add": 1}]}}
    assert M.instrument_flags(wt) == {"pwm", "sync", "ring"}
    arp = {"wavetable": [{"note": "0"}, {"note": "+7"}], "loop": 0}
    assert M.instrument_flags(arp) == {"arp"}
    assert "arp" not in M.instrument_flags({"wavetable": [{"note": "0"}, {"note": "+7"}]})
    assert M.instrument_flags({"vibrato": {"depth": 1}, "filtertable": {"steps": [{"add": 3}]}}) == {"vibrato", "filtermove"}
    assert "filtermove" not in M.instrument_flags({"filtertable": [{"set": 3}]})


def test_sid_filters_maps_owner_and_routed_voices():
    d = {"sids": {"overrides": {"sid2": {"filter": {"owner": "v4", "route": [0, 2]}}, "sid3": {}}}}
    assert M.sid_filters(d) == {1: (4, [3, 5])}
    assert M.sid_filters({}) == {}


def test_main_prints_metrics_and_writes_json(tmp_path, monkeypatch, capsys):
    import json

    import yaml
    d = doc([{1: {"length": 1, "groove": "C4 ~ ~ ~"}}])
    src = tmp_path / "score.yaml"
    src.write_text(yaml.safe_dump(d))
    out = tmp_path / "m.json"
    monkeypatch.setattr(sys, "argv", ["region_metrics.py", str(src), "--json", str(out)])
    M.main()
    assert capsys.readouterr().out.startswith("score ")
    assert "score" in json.loads(out.read_text())
