"""Legacy instrument library of the reference scores v1-v4 (music/score*.py), kept so they still build. The cycle uses music/instruments.py."""

# Essential parts live on the eight UltiSIDs (SIDs 1-8), so the music is complete without socket SIDs.
# SIDs 4 and 8 are centre-panned UltiSIDs; the socket SIDs 9-10 only add optional width and echo.
ROLES = {
    "keysL1": 1, "keysL2": 2, "keysL3": 3,          # sid1 L  electric piano
    "pluckL1": 4, "bellL": 5, "wind": 6,            # sid2 L  (filter: wind)
    "pluckL2": 7, "percL": 8, "lead2": 9,           # sid3 L
    "bass": 10, "kick": 11, "lead": 12,             # sid4 C  (filter: bass)
    "keysR1": 13, "keysR2": 14, "keysR3": 15,       # sid5 R  electric piano
    "pluckR1": 16, "bellR": 17, "brass": 18,        # sid6 R  (filter: brass)
    "pluckR2": 19, "percR": 20, "vib": 21,          # sid7 R
    "padL1": 22, "padL2": 23, "padL3": 24,          # sid8 C  strings
    "padR1": 25, "padR2": 26, "padR3": 27,          # sid9 socket, optional: detuned string doubling
    "echo": 28, "atmos": 29, "spare": 30,           # sid10 socket, optional: lead echo
}
ESSENTIAL_SIDS = 8


def _sid(pan, owner=None, route=None, volume=15):
    s = {"model": "8580", "pan": pan, "volume": volume}
    if owner:
        s["filter"] = {"owner": owner, "route": route}
    return s


SIDS = {
    "layout": "ultisid8+sockets",
    "overrides": {
        "sid1": _sid("Left 3", "v1", [1, 2, 3], volume=5),
        "sid2": _sid("Left 3", "v6", [3]),
        "sid3": _sid("Left 3"),
        "sid4": _sid("Center", "v10", [1]),
        "sid5": _sid("Right 3", "v13", [1, 2, 3], volume=5),
        "sid6": _sid("Right 3", "v18", [3]),
        "sid7": _sid("Right 3"),
        "sid8": _sid("Center", "v22", [1, 2, 3], volume=10),
        "sid9": _sid("Center", volume=10),
        "sid10": _sid("Center"),
    },
}

INSTRUMENTS = {
    # C64 chord arpeggio: soft pulse with slow PWM; the chord tones cycle every few frames (shimmering chord).
    "shimmer": {
        "waveform": "pulse", "pulse_width": 0.3, "adsr": [3, 8, 10, 11],
        "pulsetable": {"loop": 1, "steps": [{"set": 0.25}, {"add": 3, "frames": 90}, {"add": -3, "frames": 90}]},
        "filtertable": [{"cutoff": "1500Hz", "resonance": 6, "type": "lowpass"}, {"add": 2, "frames": 60}, {"add": -2, "frames": 60}],
    },
    # Classic SID pad: pulse with wide, slow pulse-width modulation, slow attack and long release.
    "pwmpad": {
        "waveform": "pulse", "pulse_width": 0.5, "adsr": [9, 8, 12, 11], "legato": True, "hard_restart": {"frames": 0},
        "pulsetable": {"loop": 1, "steps": [{"set": 0.12}, {"add": 4, "frames": 120}, {"add": -4, "frames": 120}]},
        "vibrato": {"depth": 0.05, "rate": 4, "delay": 40, "fade": 60},
        "filtertable": [{"cutoff": "1800Hz", "resonance": 4, "type": "lowpass"}],
    },
    # SID lead: pulse with moving width, delayed vibrato that fades in, short glides.
    "chiplead": {
        "waveform": "pulse", "pulse_width": 0.4, "adsr": [2, 7, 11, 9], "portamento": 4,
        "pulsetable": {"loop": 1, "steps": [{"set": 0.3}, {"add": 6, "frames": 60}, {"add": -6, "frames": 60}]},
        "vibrato": {"depth": 0.2, "rate": 5.2, "delay": 18, "fade": 30},
    },
    # Electric piano: pulse tine with a one-frame octave triangle strike, slow pulse-width chorus, low-pass.
    "ep": {
        "waveform": "pulse", "pulse_width": 0.22, "adsr": [0, 10, 5, 9],
        "pulsetable": {"loop": 1, "steps": [{"set": 0.22}, {"add": 5, "frames": 70}, {"add": -5, "frames": 70}]},
        "filtertable": [{"cutoff": "2200Hz", "resonance": 3, "type": "lowpass"}, {"add": -3, "frames": 40}],
    },
    # Strings: sawtooth through a soft low-pass, slow attack, delayed vibrato; legato inside phrases.
    "strings": {
        "waveform": "sawtooth", "adsr": [10, 8, 11, 10], "legato": True, "hard_restart": {"frames": 0},
        "vibrato": {"depth": 0.08, "rate": 4.5, "delay": 30, "fade": 60},
        "filtertable": [{"cutoff": "1300Hz", "resonance": 5, "type": "lowpass"}],
    },
    # Plucked voice (kora / guitar): a one-frame sawtooth bite, then a narrow pulse that decays to silence.
    "pluck": {
        "waveform": "pulse", "pulse_width": 0.32, "adsr": [0, 8, 0, 8],
        "wavetable": [{"wave": "saw", "frames": 1}, {"wave": "pulse"}],
        "pulsetable": [{"set": 0.32}, {"add": 3, "frames": 30}],
    },
    # Nylon guitar: softer, rounder pluck (an 8 ms attack: at attack 0 the pulse strike clicked).
    "nylon": {
        "waveform": "triangle", "adsr": [1, 9, 0, 9],
        "wavetable": [{"wave": "pulse", "frames": 1}, {"wave": "tri"}], "pulse_width": 0.4,
    },
    # Flute: triangle with a breath chiff and delayed, fading vibrato.
    "flute": {
        "waveform": "triangle", "adsr": [3, 6, 14, 7],
        "wavetable": [{"wave": "noise", "note": "+24", "frames": 1}, {"wave": "tri", "note": "+0"}],
        "vibrato": {"depth": 0.16, "rate": 5.2, "delay": 16, "fade": 30},
        "filtertable": [{"cutoff": "6000Hz", "resonance": 0, "type": "lowpass"}],
    },
    # Woodwind (clarinet colour): square wave through the SID's own low-pass.
    "reed": {
        "waveform": "pulse", "pulse_width": 0.5, "adsr": [3, 6, 10, 6],
        "vibrato": {"depth": 0.1, "rate": 5, "delay": 20, "fade": 30},
        "filtertable": [{"cutoff": "1100Hz", "resonance": 4, "type": "lowpass"}],
    },
    # Soft brass (flugelhorn): sawtooth whose filter swells open on each note.
    "brass": {
        "waveform": "sawtooth", "adsr": [4, 7, 10, 6],
        "vibrato": {"depth": 0.12, "rate": 5, "delay": 22, "fade": 30},
        "filtertable": [{"cutoff": "400Hz", "resonance": 4, "type": "lowpass"}, {"add": 22, "frames": 10}, {"add": -3, "frames": 40}],
    },
    # Celeste / bell: triangle with an octave strike, long free decay.
    "bell": {
        "waveform": "triangle", "adsr": [0, 10, 0, 10],
        "wavetable": [{"note": "+12", "frames": 1}, {"note": "+0"}],
    },
    # Vibraphone: triangle, long decay, slight motor shimmer.
    "vibes": {
        "waveform": "triangle", "adsr": [0, 11, 0, 10], "vibrato": {"depth": 0.05, "rate": 6},
    },
    # Soul lead: pulse with a slowly moving width, singing vibrato and glides.
    "vox": {
        "waveform": "pulse", "pulse_width": 0.42, "adsr": [2, 6, 11, 7], "portamento": 3,
        "pulsetable": {"loop": 1, "steps": [{"set": 0.42}, {"add": -4, "frames": 40}, {"add": 4, "frames": 40}]},
        "vibrato": {"depth": 0.2, "rate": 5.4, "delay": 14, "fade": 35},
    },
    # Upright bass: pulse attack, triangle body.
    "upright": {
        "waveform": "triangle", "adsr": [1, 9, 6, 3], "pulse_width": 0.45,
        "hard_restart": {"frames": 2, "test": True},
        "filtertable": [{"cutoff": "1600Hz", "resonance": 2, "type": "lowpass"}],
    },
    # Electric bass: pulse through a resonant low-pass that closes after the attack.
    "ebass": {
        "waveform": "pulse", "pulse_width": 0.5, "adsr": [0, 8, 9, 3],
        "filtertable": [{"cutoff": "900Hz", "resonance": 6, "type": "lowpass"}, {"add": -6, "frames": 20}],
        "hard_restart": {"frames": 2, "test": True},
    },
    # Percussion (kit instruments play at C3; pitches come from absolute wavetable notes).
    "brush": {"waveform": "noise", "adsr": [2, 6, 0, 6], "wavetable": [{"wave": "noise", "note": "A6"}]},
    "hat": {"waveform": "noise", "adsr": [0, 3, 0, 3], "wavetable": [{"wave": "noise", "note": "C7"}]},
    "shaker": {"waveform": "noise", "adsr": [1, 4, 0, 4], "wavetable": [{"wave": "noise", "note": "G6"}]},
    "rim": {"waveform": "pulse", "adsr": [0, 4, 0, 4], "pulse_width": 0.5,
            "wavetable": [{"wave": "noise", "note": "C6", "frames": 1}, {"wave": "pulse", "note": "D5"}]},
    "kick": {"waveform": "triangle", "adsr": [0, 7, 0, 0],
             "wavetable": [{"wave": "tri", "note": "E3", "slide_to": "G#1", "frames": 5}, {"wave": "tri", "note": "G#1"}],
             "hard_restart": {"frames": 2, "test": True}},
    "conga": {"waveform": "triangle", "adsr": [0, 6, 0, 6],
              "wavetable": [{"wave": "noise", "note": "C6", "frames": 1}, {"wave": "tri", "note": "D4", "slide_to": "A3", "frames": 4}, {"wave": "tri", "note": "A3"}]},
    "congalo": {"waveform": "triangle", "adsr": [0, 7, 0, 7],
                "wavetable": [{"wave": "noise", "note": "C6", "frames": 1}, {"wave": "tri", "note": "G3", "slide_to": "D3", "frames": 5}, {"wave": "tri", "note": "D3"}]},
}

KIT = {"k": "kick", "h": "hat", "z": "shaker", "w": "brush", "t": "rim", "q": "conga", "o": "congalo"}

LEVELS = {
    "keysL1": 9, "keysL2": 9, "keysL3": 9, "keysR1": 9, "keysR2": 9, "keysR3": 9,
    "padL1": 7, "padL2": 7, "padL3": 7,
    "pluckL1": 10, "pluckL2": 10, "pluckR1": 10, "pluckR2": 10,
    "wind": 12, "brass": 11, "percL": 7, "percR": 7, "bellL": 9, "bellR": 9, "vib": 10,
    "bass": 14, "kick": 10, "lead2": 10, "lead": 15, "atmos": 6,
}
