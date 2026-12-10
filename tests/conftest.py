import os
import signal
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


# Per-test time limit: a test that never returns (an emulated 6502 loop waiting for a condition the harness never
# provides) fails after SIDNOEL_TEST_TIMEOUT seconds (default 900, 0 disables) instead of blocking the run.
TEST_TIMEOUT = float(os.environ.get("SIDNOEL_TEST_TIMEOUT", "900"))


class TestTimeout(Exception):
    """Raised inside the running test by the SIGALRM timer."""

    __test__ = False


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    limit = float(getattr(item.get_closest_marker("timeout"), "args", (TEST_TIMEOUT,))[0])
    if not limit or not hasattr(signal, "setitimer"):
        return (yield)

    def expired(signum, frame):
        raise TestTimeout(f"{item.nodeid} ran longer than {limit:g} s (SIDNOEL_TEST_TIMEOUT)")

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        return (yield)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def pytest_configure(config):
    config.addinivalue_line("markers", "timeout(seconds): per-test time limit, overriding SIDNOEL_TEST_TIMEOUT")
