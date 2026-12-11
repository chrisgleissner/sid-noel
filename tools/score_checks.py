"""Checks on a SIDWave master score (build/master.yaml or build/region-NN.yaml).

The functions return lists of problem descriptions so tests can assert on an empty list and the
injected-defect tests can assert on the specific message.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_score import events, find_clashes  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAL_CLOCK = 985_248
CYCLES_PER_FRAME = 19_656
FRAMES_PER_BEAT = 44  # music/kit.py FPB
FPS = PAL_CLOCK / CYCLES_PER_FRAME
GRID = 0.25  # beats
# Written swing (music/regions/idiom.py swing(), e.g. eighths of 18 + 10 frames at 28 frames per beat) puts notes on
# whole frames of that tempo, a 28th of a beat. A note fits when it fits either grid.
SWING_GRID = 1 / 28
MIN_MIDI, MAX_MIDI = 12, 106  # C0 .. Bb7; word 65535 at the PAL clock is 3848 Hz, just above Bb7 (3729 Hz)
CYCLE_MINUTES = (44.0, 46.0)
MAX_CLASHES_PER_REGION = 32  # observed 0-27


def midi_to_frequency_word(midi: int, clock: int = PAL_CLOCK) -> int:
    return round(440 * 2 ** ((midi - 69) / 12) * 2**24 / clock)


def beats_to_minutes(beats: float) -> float:
    return beats * FRAMES_PER_BEAT / FPS / 60


@dataclass
class Region:
    module: str
    beats: float
    start: float  # beat offset of the region within the cycle
    seconds: float = 0.0  # duration, from each block's own frames per beat
    frames: int = 0  # duration in engine frames (the sum of the blocks' frames)

    @property
    def end(self):
        return self.start + self.beats


def build_cycle(out_dir) -> list:
    """Build the whole cycle in this process into out_dir/master.yaml (never the shared build/).

    Returns the regions with their beat counts and offsets. Call it once per process: music/kit.py
    accumulates blocks in module-level state.
    """
    sys.path[:0] = [str(ROOT / "music"), str(ROOT / "music" / "regions")]
    previous = os.environ.get("SIDNOEL_BUILD_DIR")
    os.environ["SIDNOEL_BUILD_DIR"] = str(out_dir)
    try:
        import importlib

        import cycle
        import kit

        regions, start = [], 0.0
        for module in cycle.REGIONS:
            kit.mark_song()
            before = len(kit.P.blocks)
            importlib.import_module(module).build()
            blocks = kit.P.blocks[before:]
            beats = float(sum(b.beats for b in blocks))
            frames = sum(b.frames for b in blocks)
            if frames != int(frames):
                raise ValueError(f"{module}: {frames} frames is not a whole number")
            regions.append(Region(module, beats, start, float(frames) / FPS, int(frames)))
            start += beats
        kit.emit("master.yaml", cycle.header([]))
    finally:
        if previous is None:
            os.environ.pop("SIDNOEL_BUILD_DIR")
        else:
            os.environ["SIDNOEL_BUILD_DIR"] = previous
    return regions


def load_score(path) -> dict:
    return yaml.safe_load(Path(path).read_text())


def check_grid(ev, grid: float = GRID, alt: float = SWING_GRID) -> list:
    """Every note starts and ends on the grid (multiples of a quarter beat), or on the swing grid (28ths)."""
    def on(e, g):
        return abs(e[0] / g - round(e[0] / g)) <= 1e-6 and abs(e[1] / g - round(e[1] / g)) <= 1e-6
    bad = [e for e in ev if not on(e, grid) and not (alt and on(e, alt))]
    return [f"{len(bad)} notes are off the {grid}-beat grid, first at beat {bad[0][0]:.4f}-{bad[0][1]:.4f} (voice {bad[0][3]})"] if bad else []


def check_range(ev, lo: int = MIN_MIDI, hi: int = MAX_MIDI) -> list:
    """Every note maps to a 16-bit SID frequency word at the PAL clock."""
    problems = []
    out = [e for e in ev if not lo <= e[2] <= hi]
    if out:
        problems.append(f"{len(out)} notes outside MIDI {lo}-{hi}, first {out[0][2]} at beat {out[0][0]:.2f} (voice {out[0][3]})")
    return problems


def check_length(total_beats: float, minutes=CYCLE_MINUTES) -> list:
    m = beats_to_minutes(total_beats)
    return [] if minutes[0] <= m <= minutes[1] else [f"cycle is {m:.2f} min, expected {minutes[0]}-{minutes[1]}"]


def clash_counts(doc: dict, spans) -> list:
    """Harmony clashes (analyze_score.find_clashes) among notes starting in each (start, end) beat span."""
    ev, _ = events(doc)
    names = {v["id"]: v.get("name", str(v["id"])) for v in doc["voices"]}
    return [sum(find_clashes(sorted(e for e in ev if a <= e[0] < b), names)[0].values()) for a, b in spans]


def check_score(doc: dict, *, whole_cycle: bool = False) -> list:
    ev, total = events(doc)
    problems = check_grid(ev) + check_range(ev)
    if not ev:
        problems.append("score has no note events")
    if whole_cycle:
        m = score_minutes(doc)
        lo, hi = CYCLE_MINUTES
        if not lo <= m <= hi:
            problems.append(f"cycle is {m:.2f} min, expected {lo}-{hi}")
    return problems


def score_minutes(doc: dict) -> float:
    """Duration of the timeline in minutes, with each section's own tempo (or the document's)."""
    from analyze_score import bar_beats

    sec = 0.0
    for e in doc["timeline"]:
        sec += e["bars"] * bar_beats(e.get("meter", doc.get("meter", 4))) * 60 / e.get("tempo", doc["tempo"])
    return sec / 60


def melody_signature(text: str):
    """(semitone intervals between consecutive pitched notes, note durations in beats as strings).

    Rests do not break the interval chain. A tie ("~") lengthens the previous note.
    """
    from arrange import midi, parse_line

    pitches, durations = [], []
    for token, duration in parse_line(text):
        if token in ("(", ")", "|", "r"):
            continue
        if token == "~":
            if durations:
                durations[-1] += duration
            continue
        pitches.append(midi(token.lstrip("/").rstrip("!").split("@")[0]))
        durations.append(duration)
    return [b - a for a, b in zip(pitches, pitches[1:])], [str(d) for d in durations]
