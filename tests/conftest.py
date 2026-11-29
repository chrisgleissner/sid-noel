import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("tools", "music", "music/regions", "art", "capture"):
    sys.path.insert(0, str(ROOT / sub))
sys.path.insert(0, str(ROOT))

SIDWAVE_DIST = Path("/home/chris/dev/c64/sidwave/sidwave/dist/sidwave.js")


@pytest.fixture(scope="session")
def cycle(tmp_path_factory):
    """The whole cycle built once into a temporary directory: (regions, master document)."""
    import score_checks

    out = tmp_path_factory.mktemp("cycle")
    regions = score_checks.build_cycle(out)
    return regions, score_checks.load_score(out / "master.yaml"), out / "master.yaml"


@pytest.fixture
def need_sidwave():
    import os
    import shutil

    if not Path(os.environ.get("SIDWAVE_DIR", SIDWAVE_DIST.parent.parent)).joinpath("dist/sidwave.js").exists():
        pytest.skip("local sidwave checkout not found (set SIDWAVE_DIR)")
    if shutil.which("node") is None:
        pytest.skip("node is not installed")
