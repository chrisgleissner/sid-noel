"""The per-test time limit in conftest.py turns a test that never returns into a failure."""
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_a_hanging_test_fails_after_the_limit(tmp_path):
    shutil_conftest = (ROOT / "tests/conftest.py").read_text()
    (tmp_path / "conftest.py").write_text(shutil_conftest)
    (tmp_path / "test_hang.py").write_text(textwrap.dedent("""
        import pytest

        def test_loops_forever():
            while True:
                pass

        @pytest.mark.timeout(30)
        def test_marker_overrides_and_passes():
            pass
    """))
    env = {"SIDNOEL_TEST_TIMEOUT": "2", "PATH": "/usr/bin:/bin"}
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c", "/dev/null",
                          "--rootdir", str(tmp_path), str(tmp_path)],
                         capture_output=True, text=True, timeout=60, env=env, cwd=tmp_path)
    assert "1 failed, 1 passed" in run.stdout, run.stdout + run.stderr
    assert "ran longer than 2 s" in run.stdout
