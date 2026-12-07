"""SID instrument vocabulary for Christmas After Dark: the ensemble layout and instrument *builders*.

Each region defines its own instruments (named `rNN_<name>`) with these builders, so no two regions share a sound
(user, 2026-12-05: every composition its own character and instruments). The builders encode the SID idiom:
pulse tables as breath (PWM), filter tables as per-note envelopes, delayed and faded vibrato, attack programs
(noise breath, octave strike, grace note), looping wavetables (trills, octave flips, organ mixtures), ring and
sync programs, drum programs on melodic voices, hard restart with the test bit. Units: pulse widths as fractions
of the period (0-1), filter cutoffs in Hz on the 8580 curve or register units, table times in frames (50 Hz).

Harsh starts (2026-12-05): an attack of 0 with a sawtooth, noise or a pulse narrower than 0.31 on an unfiltered
voice of a loud SID chirps. `harsh()` finds such instruments; `music/kit.py` refuses them at emit time.
"""

# Essential parts live on the eight UltiSIDs (SIDs 1-8), so the music is complete without socket SIDs. The C64U mixer
# pans per UltiSID, not per SID (docs/reviews/multisid-1.0.1.md): SIDs 1-4 are UltiSID 1 (Left 3), SIDs 5-8 are
# UltiSID 2 (Right 3); the socket SIDs 9-10 sit in the centre and only add optional, independent lines.
# The role names are historical labels for the 30 voices; every region assigns its own instruments to them.
ROLES = {
    "keysL1": 1, "keysL2": 2, "keysL3": 3,          # sid1 L  filter (owner keysL1, all channels)
    "pluckL1": 4, "bellL": 5, "wind": 6,            # sid2 L  filter on channel 3 (wind)
    "pluckL2": 7, "percL": 8, "lead2": 9,           # sid3 L  filter on channel 1 (pluckL2)
    "bass": 10, "kick": 11, "lead": 12,             # sid4 L  filter on channel 1 (bass)
    "keysR1": 13, "keysR2": 14, "keysR3": 15,       # sid5 R  filter (owner keysR1, all channels)
    "pluckR1": 16, "bellR": 17, "brass": 18,        # sid6 R  filter on channel 3 (brass)
    "pluckR2": 19, "percR": 20, "vib": 21,          # sid7 R  filter on channel 1 (pluckR2)
    "padL1": 22, "padL2": 23, "padL3": 24,          # sid8 R  filter (owner padL1, all channels)
    "padR1": 25, "padR2": 26, "padR3": 27,          # sid9 socket, optional, no filter
    "echo": 28, "atmos": 29, "spare": 30,           # sid10 socket, optional, no filter
}
ESSENTIAL_SIDS = 8


def _sid(pan, owner=None, route=None, volume=15):
    s = {"model": "8580", "pan": pan, "volume": volume}
    if owner:
        s["filter"] = {"owner": owner, "route": route}
    return s


# Release 1.0.2: every UltiSID runs at volume 15 for the whole cycle (1.0.1 had SIDs 1 and 5 at 5 and SID 8 at 10,
# which made their content inaudible). The volume nibble also moves a DC offset on the UltiSID, so it never changes
# during the cycle; balance comes from waveforms, filters and score levels. Every UltiSID has a filter.
SIDS = {
    "layout": "ultisid8+sockets",
    "overrides": {
        "sid1": _sid("Left 3", "v1", [1, 2, 3]),
        "sid2": _sid("Left 3", "v6", [3]),
        "sid3": _sid("Left 3", "v7", [1]),
        "sid4": _sid("Left 3", "v10", [1]),
        "sid5": _sid("Right 3", "v13", [1, 2, 3]),
        "sid6": _sid("Right 3", "v18", [3]),
        "sid7": _sid("Right 3", "v19", [1]),
        "sid8": _sid("Right 3", "v22", [1, 2, 3]),
        "sid9": _sid("Center", volume=12),
        "sid10": _sid("Center", volume=12),
    },
}

# Voices whose SID filter routes them, and the quiet SIDs (volume < 8) where an unfiltered bright attack is harmless.
FILTERED_VOICES = {1, 2, 3, 6, 7, 10, 13, 14, 15, 18, 19, 22, 23, 24}
QUIET_SIDS = set()

# A neutral default for every role. Regions name an instrument on every note; this one only fills gaps.
INSTRUMENTS = {"plain": {"waveform": "triangle", "adsr": [2, 8, 8, 8]}}

LEVELS = {
    # Voice levels multiply every section level (sustain x voice/15 x section/15). 1.0.2 regions write their balance
    # with Block.dyn, so the voice levels are near neutral.
    **{role: 13 for role in ROLES},
    "bass": 14, "lead": 14, "lead2": 14, "atmos": 10, "spare": 12,
}


# ---------------------------------------------------------------------------------------------------------------------
# Builders

def pwm(lo, hi, frames, start=None, reset=True):
    """Pulse width breathing between `lo` and `hi` (fractions) over `frames` each way, looping.
    `start` (fraction) is where a note begins; `reset=False` lets the breath run on across notes."""
    lo12, hi12 = round(lo * 4095), round(hi * 4095)
    step = max(1, round((hi12 - lo12) / frames))
    steps = [{"set": start if start is not None else lo}]
    left = frames
    while left > 0:                     # one direction may need several steps (at most 255 frames each)
        n = min(255, left)
        steps.append({"add": step, "frames": n})
        left -= n
    up = len(steps) - 1
    for k in range(up):
        steps.append({"add": -step, "frames": steps[1 + k]["frames"]})
    t = {"loop": 1, "steps": steps}
    if not reset:
        t["reset"] = False
    return t


def pw_sweep(start, end, frames):
    """One-way pulse-width move (a note that opens or narrows), then hold."""
    a, b = round(start * 4095), round(end * 4095)
    step = round((b - a) / frames) or (1 if b > a else -1)
    out, left = [{"set": start}], frames
    while left > 0:                     # a table step lasts at most 255 frames
        out.append({"add": step, "frames": min(255, left)})
        left -= 255
    return out


def fenv(cutoff, res=4, ftype="lowpass", *moves, loop=None, reset=True):
    """Filter envelope: start at `cutoff` ("900Hz" or register units), then each (add, frames) move in turn."""
    steps = [{"cutoff": cutoff, "resonance": res, "type": ftype}]
    steps += [{"add": a, "frames": f} for a, f in moves]
    if loop is None and reset:
        return steps
    t = {"steps": steps}
    if loop is not None:
        t["loop"] = loop
    if not reset:
        t["reset"] = False
    return t


def vib(depth, rate, delay=0, fade=None):
    v = {"depth": depth, "rate": rate}
    if delay:
        v["delay"] = delay
    if fade:
        v["fade"] = fade
    return v


def breath(wave, noise_note="+24"):
    """One frame of noise (the breath or the bow), then the wave at the played pitch."""
    return [{"wave": "noise", "note": noise_note, "frames": 1}, {"wave": wave, "note": "+0"}]


def strike(wave, up=12, frames=1, first="tri"):
    """An octave (or other interval) strike on the first frame(s), then the wave at pitch."""
    return [{"wave": first, "note": f"+{up}", "frames": frames}, {"wave": wave, "note": "+0"}]


def grace(wave, step, frames=3):
    """A grace note `step` semitones away (negative: from below) before the note: a SID scoop without a slide."""
    return [{"wave": wave, "note": f"{step:+d}", "frames": frames}, {"wave": wave, "note": "+0"}]


def flip(wave, offsets, frames):
    """A looping wavetable over note offsets: a trill (0, 2), an octave flip (0, 12), an organ mixture (0, 12, 19)
    at one frame, which sounds as one timbre. Returns (wavetable, loop index)."""
    return [{"wave": wave, "note": f"+{o}" if o >= 0 else f"{o}", "frames": frames} for o in offsets], 0


def ring(wave="tri", up=None):
    """Ring modulation on every step: the voice before this one on the same SID is the modulator (score it)."""
    first = {"wave": wave, "ring": True}
    if up is not None:
        first["note"] = f"+{up}"
        return [first, {"wave": wave, "ring": True, "note": "+0"}]
    return [first]


def sync(wave="saw", attack_wave=None):
    """Hard sync on every step (the voice before is the master oscillator: score it)."""
    st = [{"wave": wave, "sync": True}]
    if attack_wave:
        st.insert(0, {"wave": attack_wave, "sync": True, "frames": 1})
    return st


def inst(wave, adsr, *, pw=None, pulse=None, filt=None, vibrato=None, table=None, loop=None, legato=False,
         hr=None, porta=None):
    """One instrument dict. `pulse` a pulse table (pwm()/pw_sweep()), `filt` a filter table (fenv()), `table` a
    wavetable (list of steps, or (steps, loop) from flip()), `hr` hard restart frames (with the test bit when
    given as ("test", n)), `porta` portamento calls."""
    d = {"waveform": wave, "adsr": list(adsr)}
    if pw is not None:
        d["pulse_width"] = pw
    if pulse is not None:
        d["pulsetable"] = pulse
    if filt is not None:
        d["filtertable"] = filt
    if vibrato is not None:
        d["vibrato"] = vibrato
    if table is not None:
        if isinstance(table, tuple):
            table, loop = table
        d["wavetable"] = table
    if loop is not None:
        d["loop"] = loop
    if legato:
        d["legato"] = True
        d["hard_restart"] = {"frames": 0}
    if hr is not None:
        d["hard_restart"] = {"frames": hr[1], "test": True} if isinstance(hr, tuple) else {"frames": hr}
    if porta:
        d["portamento"] = porta
    return d


def first_wave(d):
    wt = d.get("wavetable") or []
    if isinstance(wt, dict):
        wt = wt.get("steps", [])
    return str((wt[0].get("wave") if wt else None) or d.get("waveform", "pulse"))


def first_width(d):
    pt = d.get("pulsetable")
    steps = pt.get("steps", []) if isinstance(pt, dict) else (pt or [])
    w = steps[0]["set"] if steps and "set" in steps[0] else d.get("pulse_width", 0.5)
    return w / 4095 if w > 1 else w


def harsh(d) -> bool:
    """True when the instrument's note start chirps on an unfiltered, loud voice: attack 0 and a bright wave."""
    if d.get("adsr", [2])[0] != 0:
        return False
    w = first_wave(d)
    if "saw" in w or "noise" in w:
        return True
    if "pulse" in w:
        x = first_width(d)
        return min(x, 1 - x) < 0.31
    return False
