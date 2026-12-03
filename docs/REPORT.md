# Christmas After Dark: final report (draft)

Status: draft written 2026-11-29. Every place that needs final numbers is marked `TODO(final)`.

## Composition review of the current score

Symbolic review on 2026-12-03 used the ten region modules and the generated score, which has 348 sections,
3,034 beats and 9,932 explicit notes. The previous independent reviews informed the region rewrites.
The verdicts below cover the written arrangement. The recorded-cycle listening and sound checks are pending.

| Criterion | Verdict and evidence |
| --- | --- |
| Expressiveness | The written phrasing varies. Holy Night opens with a sparse recital, adds bass under “A thrill of hope,” then opens the filters and expands the register at the tutti. Gloria pairs two frost figures with different subdivisions and opposite filter motion. |
| Composition | The score develops its source motifs over multiple settings. Faithful passes the Adeste subject from cello to horn, reed and lead, then tightens the entries to a two-beat stretto. Wassail combines I Saw Three Ships in compound metre with the God Rest Ye chorus in quarters and a bass cantus firmus. |
| Mood | The quiet piano-bar writing in Window, the recitals in Holy Night and Faithful, and the sparse opening of Gloria support the winter-evening brief on paper. Timbre warmth and fatigue need a listening verdict. |
| Christmas identity | Recognisable carols anchor all ten regions. The First Noel moves through solo flute, horn with counter-line, violin and canon. The score includes altered statements and overlaps, so the 20–30% target still needs a timed annotation of audible quotations. |
| Stylistic evolution | The score makes room for contrast through changes in metre, density and orchestration. Faithful uses Ab13sus4 to hand off to the D-flat opening of Silent Night. The audible pacing across all ten transitions is pending. |
| Ensemble | The score assigns the eight UltiSIDs the melody, bass and primary accompaniment. SID 9 follows the strings with detuned unison and SID 10 adds echo and colour. Stereo balance and melody audibility still need the hardware capture. |
| Sound | Pending. The stream fidelity and audio signal checks must precede recorded listening. |
| Circularity | The Return leads to Embers through the D-flat material and the recurring Jingle Bells motif. The loop still needs a captured wrap with timing and audio checks. |

## Summary

Christmas After Dark is a circular Christmas composition of about 45 minutes for ten SID chips, with a full-screen
animated fireplace, running from a 16 MB REU image on a C64 Ultimate. A PRG loads the image into the REU and
then plays the music and draws the picture with no host computer. The music is a cycle of ten regions built on
public-domain carols. The picture is a 384x256, 16-colour uPic frame with simulated flames, candles, snow and
tree lights, drawn at 50 Hz PAL.

Built and verified on the C64U so far:

- the render pipeline from a score to a per-frame SID register stream, with a spliced, seamless wrap;
- a native REU stream player that holds 50.125 Hz, identically at 1 MHz and at 64 MHz;
- the uPic engine and scene, checked frame by frame against the captured video: 120 s runs with 0 missing frames,
  0 late music interrupts and 0 render overruns;
- hardware audio and video capture with packet-continuity checks.

Open items:

- The full 45-minute cycle has been assembled and a full render was running when this draft was written. It has
  not yet been played on hardware end to end. `TODO(final)`
- The composition review gate (`docs/PROGRESS.md`) has not been passed. The user has approved only the v4
  reference passage, not the full cycle.
- The fire has been rejected twice and revised four times. A glitch roughly every 3-5 s was reported and is with
  the fire work. The latest round has not been confirmed by the user.
- The REU layout must be proven for the full-length stream on hardware (fire frame count against music size).
- Per-SID level calibration between UltiSID and ARMSID has not been done.
- The Ultimate 64 Elite has not been tested with the uPic build.
- The 4 h 30 min YouTube video has not been captured. The user uploads it after the review gate. `TODO(final)`
- Independent reviews 2 and 3 are open.

The music was judged by reasoning and analysis only. The assistant cannot hear audio. Statements about mood and
beauty are not measurements.

## What was built

### Music pipeline

- **Source.** Scores are Python modules in `music/` (instrument library `music/instruments.py`, expression layer
  `music/expr.py`, arranger `tools/arrange.py`). Each of the ten regions is one module in `music/regions/`
  and `music/cycle.py` assembles them. The tempo is fixed at 44 frames per beat (68.35 BPM).
- **Compilation.** The arranger writes SIDWave YAML. A 45-minute score does not fit in C64 RAM, so it is rendered
  offline.
- **Render.** `tools/render_stream.mjs` cuts the timeline into overlapping windows, compiles each with the
  unmodified SIDWave compiler and traces it with a 6502 emulation of the real player. Windows are spliced at a
  frame where the register state of both traces is identical. Each window is traced in a child process with a
  time limit, and a runaway is retried with a shorter pre-roll. The first window's pre-roll is taken from the end
  of the cycle, so the wrap is ordinary musical continuation.
- **Stream.** Per frame, a list of changed SID registers (index 0-249, value), ended by `$FF`. `$FE` after the last
  frame restarts at frame 0 in the same tick. The REU image has a 256-byte header (magic, frame count, offsets,
  checksum, build id) and the stream at `$100000` for the multicolour engine or after the graphics for uPic.
  Format details are in `docs/STATE.md`.
- **SID layout.** Ten SIDs on `$D400 $D480 $D500 $D580 $D420 $D4A0 $D520 $D5A0 $D440 $D460`: two UltiSIDs split
  into eight SIDs, plus two socket SIDs. All essential parts are on the eight UltiSIDs.
- **Checks.** `tools/preview.py` renders an emulated preview, `tools/analyze_score.py` gives symbolic analysis,
  `tools/test_stream.py` tests the stream encoder.

### uPic engine

Documented in `native/upic/README.md`. Summary:

- The VIC display is off, so the visible area is all border. The CPU at 64 MHz writes the border colour once per
  pixel in step with the raster beam. The technique is Aleksi Eeben's. `native/upic/resident.s` is an
  independent implementation from the published timing description, with no GPLv3 code copied.
- Frame schedule: the raster IRQ draws rows 0-255, then one music frame runs in the hook after the picture. The main
  loop uses the blank for the fire frame, one palette push (UCI `$04 $52`), REU fetches, snow, tree lamps and candles.
  A picture that interrupts effect work is counted.
- Scene (`art/upic_scene.py`, `art/upic_fire.py`, `art/upic_build.py`): a photographic dark cabin, a procedural
  fire (`FlameModel`, then `HearthFire`) stored as a video texture in the REU, played as segments between
  keyframe states with a PRNG choosing the successor, so the sequence does not repeat. Candles, three snow
  depths with wind, 28 tree lamps and outdoor light drift run in the effects code.
- Image build: `art/upic_build.py` writes the REU and the generated tables. It chooses the largest fire-frame count that
  fits beside the music and fails with a message if none does.
- Loader: checks REU, UCI and build id, loads `sidnoel.reu` and `sidnoel.cfg` from the DOS directory, `/USB0-3/sid-noel/`
  or `/SD/sid-noel/`, runs the ENV3 test for all ten SIDs, and saves and restores the palette.

### Capture and verification

- `capture/prove.py`, `capture/play.py`, `capture/upic_play.py`: upload the release files, set the 64 MHz and PAL
  settings with a snapshot of the original RAM settings, run the PRG, record, and restore and read back the settings.
- `capture/capture_audio.py`, `capture/capture_video.py`: UDP audio and video streams from the C64U with packet
  continuity checks. Video frames are lossless indexed PNGs.
- `capture/upic_check.py`: exact per-frame pixel check, palette reconstruction and replay of the fire PRNG.
- `capture/analyze_audio.py` and the envelope-correlation script: compare the captured audio with `tools/preview.py`.
- Telemetry (state, played frames, wraps, IRQ peaks, late music IRQs, video ticks, missed frames, render overruns)
  is read by REST only before and after a recording, because REST memory reads stall the CPU and disturb the picture.

## User feedback and how it changed the work

| Verdict | Change |
| --- | --- |
| Reference v1 sounded trite, like a MIDI song. | Added an expression layer: phrase dynamics, rolled and laid-back timing of a few frames. Wrote a new reference (v2). |
| v2 first half had very strange parts. | Two causes found: a renderer bug at window joins, and bop sounds from bass and piano attack transients. Both fixed. |
| v2 after the fixes sounded much better, but still too MIDI and too "on the nose". Wanted more C64 character and better use of ten SIDs. | v3: chord arpeggios, PWM pads, delayed vibrato, filtered ping-pong echoes from extra voices, cross-rhythm ostinati, independent filter motion per SID. |
| No Christmas vibes. Wanted traditional carol references. | v4: carol-driven rewrite. Public-domain carols quoted clearly, reharmonised and combined. Copyrighted modern songs (for example Last Christmas) are evoked by sound only, to avoid Content ID claims. |
| v4: "much better, let's use that." The user asked to continue to the end without stopping. | `music/kit.py`, `music/regions/` and `music/cycle.py`. Regions 1 and 10 are v4 unchanged. Regions 2-9 composed against `docs/briefs/regions.md`. |
| Multicolour bitmap conversions were not good enough. | Stopped after four cycles. FLI was unstable with turbo plus the music IRQ. The user chose full-frame uPic. |
| uPic still is good, but the fire looks distorted and does not burn naturally. | Dropped the warped-painting fire. Wrote a procedural flame model (tongues, white-yellow core, orange body, red tips). |
| Fire should be centred and tapered, logs natural, fire inside the firebox. Capture played clicks, no music. | Round 3: procedural logs, ember bed, tapered flames, firebox ends at the hearth floor. The audio fault was a music ring on an odd page that overwrote the register table at `$ED00`; it was moved and an assembly-time check added. |
| Fire glitch every 3-5 s. | With the fire work. Round 4 changes are in `docs/STATE.md`. Not yet confirmed by the user. `TODO(final)` |
| Hardware rule: playback only on the C64U; Ultimate 64 counts as nine SIDs; complete on eight UltiSIDs. | Essential parts moved to SIDs 1-8; sockets 9-10 only add width and echo. |

## Measured hardware results

All on a C64 Ultimate, firmware 1.2.1, FPGA 126, core 1.50, PAL, 16 MB REU, two ARMSIDs in the sockets.

- **Ten-SID map.** ENV3 identity test returns `$03FF`, with `$FF` on the diagonal and `$00` elsewhere, in both turbo modes.
- **Native player (cycle 1, 1,000-frame test stream).**

  | Measurement | Turbo Off | 64 MHz |
  | --- | ---: | ---: |
  | Tick rate | 50.125 Hz | 50.114 Hz |
  | Loop period (designed 19.950307 s) | 19.950404 s | 19.950467 s |
  | Max IRQ body after 200 frames | 15,545 cycles | 426 cycles |
  | UDP audio loss, late, malformed packets in 45 s | 0, 0, 0 | 0, 0, 0 |

- **Reference capture, multicolour engine (60 s, turbo).** 14,996 audio packets and 204,517 video packets, none
  missing. All 3,007 complete frames identical and equal to the embedded picture. Maximum settled IRQ body 132 cycles.
- **uPic U1 (30 s).** 1,504 frames, 0 missing, 0 wrong pixels. Picture IRQ about 16,316 of 19,656 PHI2 ticks per frame,
  leaving about 3,340. Music frame 105-123 ticks.
- **uPic U4b, final tested build (120 s).** 6,015 frames captured, 0 missing, 0 bad frames in the exact check, fire order
  matches the PRNG replay (0 mismatches). 29,991 audio packets, 0 missing. 6,294 engine frames, 0 late IRQs, 0 overruns,
  6,294 of 6,294 palettes applied (one reply past the deadline). Peaks: picture IRQ 16,401, music 136, effects 2,904 ticks.
- **Audio against emulation (U4b).** Envelope correlation with `tools/preview.py`: whole run 0.873 (20 ms frames) and 0.917
  (100 ms). The multicolour player on the same stream gives 0.886 and 0.899. The 45-75 s window is lower (0.648) for
  uPic and 0.792 for multicolour. Run-to-run differences between two multicolour captures are of the same size, so
  this is attributed to emulation-versus-hardware difference and not to an engine fault. This is an inference.
- **Current scene image.** `build/upic/scene.reu` is 5,501,111 bytes with a 848,055-byte stream (15,840 frames,
  316 s). It is a reference-length build, not the 45-minute cycle.
- **Full-cycle results.** Cycle length, wrap check, missed frames over the whole run, build id, audio correlation: `TODO(final)`
- **Long run (45 min and longer) on the C64U.** `TODO(final)`
- **Ultimate 64 Elite (firmware 3.15a, one 6581 in socket 1).** Not tested with uPic. `TODO(final)`

## Known limitations

- PAL only. uPic has no NTSC version.
- Verified on the C64U only. The Ultimate 64 and Elite are untested for this release.
- The scene needs 64 MHz turbo registers. Without them the picture is not drawn.
- Two of 6,294 palette replies in the 120 s run arrived after the deadline, so a colour change may land inside the
  next frame. The pixel indices stay exact.
- REST memory reads during playback disturb the picture, so captures read telemetry only before and after.
- The music REU capacity depends on the fire frame count: with worst-case fire frames, 1,024 frames leave 9,764,864 bytes
  for music, 768 frames 11,468,800, 512 frames 13,172,736. A 2,690 s stream is about 7.2 MB if it matches the density of the 316 s reference (848,055 bytes)
  (to be confirmed from the final render). `TODO(final)`
- SIDWave issue #37 (hard-restart minimum checked before ties) and a context-dependent trace crash are worked
  around, not fixed. SID 1 uses constant filter offsets per section because cutoff ramps hang the SIDWave player.
- UltiSID and ARMSID levels are not calibrated against each other.
- Musical quality is judged without listening by the assistant.

## How to rebuild everything

Prerequisites: Python 3 with the `.venv` of this repository (numpy, scipy), Node.js, 64tass, SIDWave (`../sidwave`),
and for capture a reachable C64U. Hardware steps need the device lock (`/tmp/sid-noel-c64u.lock`), take one agent at a time,
and must be authorised separately.

```sh
# 1. Assemble the cycle and render the register stream (see music/cycle.py and tools/render_stream.mjs)
#    -> build/<cycle>.reu   TODO(final): record the final command and file name

# 2. Build the uPic scene image from the music image, then the PRG that matches it
.venv/bin/python art/upic_build.py build/<cycle>.reu build/upic/scene.reu
native/upic/build.sh build/upic/scene.reu build/upic/scene.prg

# 3. Host checks
python3 tools/test_stream.py
python3 tools/preview.py build/<cycle>.reu          # emulated audio preview

# 4. Package (PRG, REU, cfg, README, SHA256SUMS, zip)
tools/package_release.sh build/upic/scene.reu build/upic/scene.prg capture/out/release/package

# 5. Hardware capture (C64U, authorised use only)
.venv/bin/python capture/upic_play.py --reu build/upic/scene.reu --prg build/upic/scene.prg --seconds 20 --video --output capture/out/upic/<run>
.venv/bin/python capture/upic_check.py capture/out/upic/<run>/frames --palettes capture/out/upic/<run>/palettes.npy
```

The PRG must be built after the image, because the loader checks the image's build and graphics ids.
The YouTube master (6 repeats of the 45-minute cycle, 4 h 30 min) and its upload kit are described in `docs/YOUTUBE.md`.
Capture command, encoding settings, file size and checksum: `TODO(final)`.
