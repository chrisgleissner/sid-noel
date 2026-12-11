# SIDWave scores of Christmas After Dark

This folder holds the complete music of the 45-minute cycle as [SIDWave](https://github.com/chrisgleissner/sidwave)
scores: one file per region (`region-01.yaml` to `region-10.yaml`) and `master.yaml`, the whole cycle as
`./build.sh render` compiles it. The files are generated. The source of truth is the Python score in
`music/regions/`; edit that and run the export, never the YAML. They are committed so that a reader, human or LLM,
can see exactly which notes, instruments, filters and sampler hits the machine plays without running anything.
`tests/test_sidwave_export.py` fails when a committed file differs from what the generator produces.

Generated with SIDWave 0.12.1 (language 1.6 or 1.7 as each file's `sidwave:` key says; every file that has sampler
hits is 1.7).

## Regions

| Region | File | Starts | Carols |
| --- | --- | --- | --- |
| 1 Embers | `region-01.yaml` | 0:00 | Jingle Bells, Deck the Halls |
| 2 Hearth | `region-02.yaml` | 3:25 | Good King Wenceslas, O Tannenbaum |
| 3 Noel | `region-03.yaml` | 7:58 | The First Noel, Hark! The Herald Angels Sing |
| 4 Window | `region-04.yaml` | 13:25 | We Wish You a Merry Christmas, Jolly Old Saint Nicholas |
| 5 Bells | `region-05.yaml` | 18:27 | Carol of the Bells, Ding Dong Merrily on High |
| 6 Wassail | `region-06.yaml` | 23:02 | God Rest Ye Merry Gentlemen, I Saw Three Ships |
| 7 Holy Night | `region-07.yaml` | 27:40 | O Holy Night |
| 8 Gloria | `region-08.yaml` | 32:41 | Angels We Have Heard on High |
| 9 Faithful | `region-09.yaml` | 37:14 | O Come, All Ye Faithful, Away in a Manger |
| 10 Return | `region-10.yaml` | 42:10 | Silent Night, Joy to the World |

The cycle is 45 min 39 s long and loops. Each region file is the region built alone, after one silent bar
(`lead-in-0`): SIDWave's trace drops a note at the very first frame, so a lone region starts on a rest. The master has
no lead-in; its first region follows the end of region 10, so the loop is ordinary musical continuation. Tempo and
meter change per section (a section carries its own `tempo` and `meter`), so one region can hold two carols in
different metres. Tempos are whole numbers of video frames per beat, so every note starts on a frame.

## Pipeline

```
music/regions/rNN_*.py   the score, one Python module per region (carol tunes, harmony, arrangement)
music/kit.py, expr.py,   helpers: lines and bars, expression (vibrato, glide, dynamics), idioms such as
  idiom.py               arpeggios and chord stabs
music/instruments.py     SID instruments (waveform, ADSR, pulse width, filters) and the 30 voice roles
music/digi.py            Ultimate Audio sampler hits (sample library music/samples/)
        |  music/cycle.py            one region (cycle.py N) or the whole cycle (no argument)
        v
music/sidwave/*.yaml     SIDWave score (this folder; build/master.yaml is the same file)
        |  tools/render_stream.mjs   overlapping 4-bar windows with 2 bars before and 2 after, compiled and
        |                            traced on SIDWave's 6502 emulation of its player; windows are spliced where
        |                            the register state matches; each window is checked against an independent
        |                            oracle (tools/render_fidelity.py)
        v
build/cycle.reu          REU register stream, SIDNOEL format v2: per frame the changed SID registers, and
                         `$FD offset value` records for the sampler; the sample bank sits at REU $C00000
        |  native/ uPic player
        v
C64 Ultimate             50.125 Hz, once per frame the writes go to the ten SIDs and the sampler
```

The whole master cannot be compiled as one PRG (SIDWave stops at 255 voice/pattern/effect combinations), which is why
`tools/render_stream.mjs` works in windows. Stream format and player: `docs/TECHNICAL.md` section 2 and `docs/STATE.md`.

`./build.sh render` runs `music/cycle.py` (writes `build/master.yaml`), then `music/cycle.py --export music/sidwave`,
then the render. After any change to a region module, the helpers or the instruments, run

```
python3 music/cycle.py --export music/sidwave
```

and commit the changed files. The export builds the ten regions and the master in parallel, one process each (music/kit.py
keeps the score in module-level state), writes by-products to a scratch directory and leaves `build/` alone. It takes
about 4 s, so the sync test runs in the normal test run. The file header (the first lines, all YAML comments) is
written by `music/cycle.py`. `build/master.yaml` and `music/sidwave/master.yaml` are byte-identical.

## SID layout

Ten SIDs, 30 voices (three per SID), named by role in `voices:`.

| SIDs | Chip | Pan | Voices | Notes |
| --- | --- | --- | --- | --- |
| 1-4 | UltiSID 1 | left | 1-12 | each SID has its own filter |
| 5-8 | UltiSID 2 | right | 13-24 | each SID has its own filter |
| 9-10 | sockets | not panned | 25-30 | optional; the music is complete on SIDs 1-8 |

Voice names say what the voice is for: `keysL1` to `keysL3` (SID 1, left), `pluckL1`, `bellL`, `wind` (SID 2), `pluckL2`,
`percL`, `lead2` (SID 3), `bass`, `kick`, `lead` (SID 4), the same on the right as `keysR1` ... `vib` (SIDs 5-7),
`padL1` to `padL3` (SID 8), `padR1` to `padR3` (SID 9), `echo`, `atmos`, `spare` (SID 10). The table is `ROLES` in
`music/instruments.py`; the `sids:` block of each file has the chip model, pan, volume (15 on every UltiSID for the
whole cycle) and, per SID, the filter owner voice and the voices routed through the filter. A SID has one filter, so
all voices routed through it share cutoff and resonance; the owner voice's filter table drives them.

In `voices:` the sampler voices are `u1` to `u7`. They are not SID voices: SIDWave compiles them to writes to the
Ultimate Audio sampler (`$DF20`...), and `tools/render_stream.mjs` removes them before tracing the SIDs.

## How to read a file

A file has these top-level keys: `sidwave`, `title`, `author`, `tempo`, `mode` (PAL), `meter`, `cpu`, `sids`,
`instruments`, `voices`, `timeline` and, when there are sampler hits, `sampler`.

- **`instruments:`** a named SID sound. `waveform` (triangle, sawtooth, pulse, noise, or combined) and `adsr` (attack,
  decay, sustain, release, each 0-15) are always present. Optional keys, with their counts over all regions:
  - `pulse_width` (start width) and `pulsetable` (pulse-width movement as steps: `set`, `add` over `frames`): the PWM
    that makes a pulse voice move.
  - `vibrato` (`depth`, `rate`, `delay`, `fade`), `portamento` and `legato`.
  - `wavetable`: a per-frame list of waveform and pitch (`wave`, `note` as a name or `+n` semitones, `frames`). This is
    how a noise "chiff" at the start of a note, a trill or an arpeggio inside one note is made.
  - `filtertable`: cutoff, resonance and filter type (`lowpass`, `bandpass`, ...) as a start entry followed by `add`
    steps over `frames`. The table of a voice acts on the filter of its SID, so it is the filter owner's table that moves
    the cutoff for every voice routed through that SID.
  - `hard_restart`: gate-off frames and test bit before a new note, which keeps fast repeated notes clean.
- **Groove and hits.** Rhythm lives in the grooves: a swing is written as unequal note lengths (18 + 10 frames to a beat in
  Embers), percussion is made of short noise and pulse `wavetable` hits on voices such as `kick` and `percL`/`percR`, and sampled accents are
  `sample:<name>` notes on `u1`-`u7`.
- **`sampler:`** the Ultimate Audio sampler: `target: c64u`, the `bank` (`base: 12582912` = `$C00000`, `load: external`) and
  `defs:`, one entry per sample (WAV file under `music/samples/`, bits, rate, root note, gain). The hits themselves are the
  `sample:<name>` notes in the `u1`-`u7` voices, so this one file is enough to know what is sampled and when; no other
  file (such as `build/digi.json`, which only serves the capture checker) is needed. The sample list and provenance:
  `music/samples/PROVENANCE.md`, `docs/RELEASE-NOTES-1.0.2.md`.

## Using the files with the SIDWave CLI

SIDWave must be checked out next to this repository (`../sidwave`, version 0.12.1). Sample paths in the files
(`samples/x.wav`) are resolved from the current directory, so run the commands from `music/`:

```
cd music
SW=../../sidwave/node_modules/.bin/sidwave
$SW validate sidwave/region-03.yaml        # valid SIDWAVE 1.6, 30 voices, 10 SIDs
$SW validate sidwave/master.yaml           # valid SIDWAVE 1.7, 30 voices, 10 SIDs
$SW lint sidwave/region-03.yaml            # warnings about gaps and masked filters
$SW compile sidwave/region-02.yaml -o /tmp/r2.prg      # one region as a C64 program (about 24 kB)
$SW export sidwave/region-03.yaml --format events -o /tmp/r3.json   # all note events as JSON
```

What does not work: `sidwave compile` of `master.yaml` fails (more than 255 voice/pattern/effect combinations), and
SIDWave's `.sid` and WAV output supports at most three SIDs, so the CLI cannot render this ten-SID music to audio. The
PRG from `compile` plays on a C64 Ultimate with the ten SIDs configured.

To trace and hear a region on the host, use this repository's tools from its root (about 11 s each):

```
node tools/render_stream.mjs music/sidwave/region-03.yaml -o /tmp/r3.reu --window-bars 4 --pre-bars 2 --post-bars 2 --stats /tmp/r3.json
.venv/bin/python tools/preview.py /tmp/r3.reu -o /tmp/r3.wav --seconds 20     # ten reSIDfp instances
```

The whole cycle is `./build.sh render` and `./build.sh preview`.

## Where the musical reasoning lives

- `music/regions/rNN_*.py`: the module docstrings give the form, key, tempo and technique per song; comments give the
  reason for individual choices. `music/regions/NOTES-rNN.md` has the working notes of each region.
- `music/ROADMAP.md` (keys and plan per region) and `music/VOCABULARY.md` (shared instrument techniques and the limits of the SIDWave player).
- `docs/DIRECTION.md` (what the listener should hear, the verdicts on each release), `docs/reviews/` (composition
  reviews `composition-r01-r05.md` and `composition-r06-r10.md`, `recompose-*.md`, `reference-1.0.2.md`, `carols-1.0.2-review.md`).
- `docs/TECHNICAL.md` section 2 for the stream format and the player.
