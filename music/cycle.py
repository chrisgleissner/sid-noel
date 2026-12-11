#!/usr/bin/env python3
"""Christmas After Dark: the full 45-minute cycle. Builds every region in order and writes build/master.yaml.

Usage: cycle.py [region numbers...]   (no arguments: the whole cycle; e.g. "cycle.py 3" builds Region 3 alone
into build/region-03.yaml for auditioning)."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "regions"))
import kit  # noqa: E402

REGIONS = sorted(p.stem for p in (Path(__file__).resolve().parent / "regions").glob("r[0-9][0-9]_*.py"))


def main():
    want = [int(a) for a in sys.argv[1:]]
    if want:
        # a region built alone starts after one silent bar: the SIDWave trace drops a note at the very first frame
        kit.P.block("lead-in", 1)
    for mod in REGIONS:
        if want and int(mod[1:3]) not in want:
            continue
        kit.mark_song()
        importlib.import_module(mod).build()
    kit.emit("master.yaml" if not want else "region-" + "-".join(f"{w:02d}" for w in want) + ".yaml")


if __name__ == "__main__":
    main()
