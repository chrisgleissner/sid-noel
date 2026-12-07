# Brief: release 1.0.2, "the C64 sound multiplied"

Summary: 1.0.2 is an artistic revision of 1.0.1 on branch `release-1.0.2` (PR to main; the user merges after watching
the video). Three workstreams run in parallel and meet in one full-cycle render, recording and export:

1. Music: all 18 carols re-arranged in authentic, multiplied C64 idiom, starting from four reference carols.
2. Digitised audio: the Ultimate Audio sampler plays a small REU-resident sample library, triggered by records in
   the existing register stream. Samples are optional enhancement; the SID-only music stays complete.
3. Picture: a photographic regrade of the fireside scene and a lighter CRT export.

The user's full brief is the source of the requirements below; `docs/DIRECTION.md` holds the binding verdicts.
Hardware rules in `AGENTS.md` apply without exception (C64U only, never the outlet Mickey, no power cycle, RAM-only
configuration, lock `/tmp/sid-noel-c64u.lock`).

## Shared decisions (coordinator, 2026-12-07)

### Sample storage: REU-resident library

Measured on 1.0.1: music stream 1,377,543 bytes; fire frames end near `$830000`; so about 6 MB of the 16 MB REU is
unused. Decision: one sample bank at the fixed REU offset `$C00000` (up to 4 MB, `$C00000-$FFFFFF`), built into the
scene REU image by `art/upic_build.py`. The build asserts that the music stream ends below `$C00000`. No filesystem
loading and no streaming (the user's preference order, option 1). Sampler start address = `$1000000 + REU offset`.

### Stream record for sampler writes

The stream format gains one record: `$FD, offset, value` writes `value` to `$DF20 + offset` (offset `$00-$DF`, voices
0-6 at `32 * n`). It may appear anywhere among the `(index, value)` pairs of a frame. The player executes it only when
the sampler was detected at start; otherwise it skips the two bytes. The header version becomes `2`; a version-1
stream still plays. Sampler records are merged into the stream after SIDWave rendering and splicing, so the splice
logic and the SID fidelity checks are untouched.

### Score interface for samples

`music/digi.py` (owned by the sampler engineer) provides:

- `SAMPLES`: the library. Each entry: source file in `music/samples/`, bits (8 or 16), playback rate, optional loop
  points, the pitch it was recorded at (for pitched use), a gain.
- A block method or helper `digi(block, beat, sample, *, vol=0-63, pan=0-15, note=None, fade=None, voice=None)`:
  schedules one hit at a beat of a block. `note` repitches through the rate divider; `fade` ramps the voice volume
  to 0 over n frames; `voice` pins a sampler voice, otherwise voices are allocated round-robin per frame.
- At emit time the events go to `build/digi.json` (absolute frame, voice, register writes) next to `master.yaml`.

Rules for the composer: no sample may carry an essential part (melody, bass, harmony); every sample hit must be
musically intended (no loops of identical hits); some carols use no samples at all. A sample may not sound across a
song boundary (song skip). The fireplace crackle, if used, is sparse, irregular and deterministic.

### Sample provenance

Only recordings with a documented redistributable licence: CC0 or public domain with source evidence, or recordings
whose licence explicitly allows redistribution in derived works (for example the University of Iowa Musical
Instrument Samples). Every file is listed in `music/samples/PROVENANCE.md` with source URL, author, licence,
download date and every modification. A public-domain composition does not make a recording public domain.

### Model allocation

Opus 5.5: composition and orchestration (one agent), picture grading (one agent). Sonnet 5.5: sampler engineering,
diagnostics, sample sourcing, rendering, integration. Fable 5.2: short adversarial reviews only. Haiku: routine docs.
Every agent reads spans, not whole files, keeps its report short, and commits its own paths only.

## Phases

1. Baseline and diagnostics: why ten SIDs sound like one (`docs/reviews/multisid-1.0.1.md`); picture root causes.
2. Sampler proof on the C64U: detection, playback, SID + sampler + uPic concurrently, zero missed frames.
3. Reference carols: Jingle Bells, Carol of the Bells, O Holy Night, Silent Night; scene regrade. Short renders only.
4. Review against the baseline (score analysis, signal analysis, visual comparison, one Fable review).
5. Apply to all 18 carols; full render; CI; scene rebuild; hardware probe; full recording; exports; package.
6. Version 1.0.2, docs, release notes, PR. Never publish.
