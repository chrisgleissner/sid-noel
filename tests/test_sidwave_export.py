"""The committed SIDWave scores in music/sidwave/ must equal what music/cycle.py generates from the Python score.

The export takes a few seconds (ten region builds and the master build run in parallel, one process each), so the
comparison runs in the normal test run and needs no manifest of hashes."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMITTED = ROOT / "music" / "sidwave"
NAMES = [f"region-{n:02d}.yaml" for n in range(1, 11)] + ["master.yaml"]


def test_committed_sidwave_scores_match_the_generator(tmp_path):
    subprocess.run([sys.executable, str(ROOT / "music" / "cycle.py"), "--export", str(tmp_path)], check=True,
                   cwd=ROOT, capture_output=True)
    stale = [n for n in NAMES if not (COMMITTED / n).exists() or (COMMITTED / n).read_bytes() != (tmp_path / n).read_bytes()]
    assert not stale, ("music/sidwave/ is out of date for " + ", ".join(stale) +
                       ". Run `python3 music/cycle.py --export music/sidwave` and commit the result.")


def test_every_file_carries_the_generated_header():
    for name in NAMES:
        head = (COMMITTED / name).read_text().splitlines()[:6]
        assert head[0].startswith("# SIDWave score:") and "DO NOT EDIT" in head[2], name
