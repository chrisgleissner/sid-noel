# Christmas After Dark: final report

Release 1.0.3 (picture and animation after 1.0.2) is described in the last section, "Release 1.0.3"; release 1.0.2 (music re-arranged, sampler, regraded picture) in the section before it. The
sections before it describe release 1.0.0 and are kept as written.

Status 2026-12-04: done. The full cycle was recorded on the C64U and exported as the 4 h 26 min 20 s 4K UHD
YouTube master and a single-cycle edition, both verified frame by frame (results under "Measured hardware
results" and "Video master"). The files are in `capture/out/release/`. The hardware-verified release files are
the draft GitHub pre-release `1.0.0-rc2`; the user publishes it and uploads the video. The user skipped the
composition review (listening) gate. Open items: the user has not confirmed the fire glitch fix, and UltiSID and
ARMSID levels are not calibrated against each other.

## Host verification of the release candidate (2026-12-03)

- **Reproducible build.** `music/cycle.py` rebuilds `build/master.yaml` bit for bit. The committed renderer
  (`tools/render_stream.mjs`, command below) rebuilds `build/cycle.reu` bit for bit (SHA-256 `1b4ca20f…`,
  1,162 s on this host). `art/upic_build.py` and `native/upic/build.sh` rebuild the scene image and PRG bit
  for bit from that stream (`scene.reu` `4c924059…`, `scene.prg` `9025ed7b…`, as in `build/final/candidate.sha256`).
- **Stream.** 133,496 frames (2,663.29 s at 50.124542 Hz), 3,661,585 stream bytes in 165 render windows.
  `tools/stream_checks.py` passes.
- **Render fidelity.** Every window is traced and compared with the score. Zero discrepancies remain after the
  allowlist. The 8 allowlisted cases are 7 held gates with sustain 0 (inaudible) and 1 one-frame retrigger
  that the renderer writes in place of a sustain raise under a held gate. Zero sustain raises under held
  gates, zero routing errors. The renderer added 12 such one-frame retriggers in total. They follow the
  scored phrasing and are part of the hardware listening check.
- **Release files.** The draft pre-release `1.0.0-rc1` holds `sidnoel.prg`, `sidnoel.reu`, `sidnoel.cfg`,
  `README.md`, `SHA256SUMS` and the zip of the folder. The downloaded assets match the candidate checksums.
  `tools/github_release.sh` creates such a draft. Tags follow the c64stream scheme (X.Y.Z, X.Y.Z-rcN), and
  no tag exists until the release is published.
- **Full-cycle audio preview.** Clean. See "Host audio preview" below.

### Host audio preview

`tools/preview.py build/cycle.reu --loop --seconds 2680` emulates the full cycle and 17 s past the wrap
(`build/final/full-cycle-reference.wav`). `tools/check_preview.py` results:

- No silence gaps, no clipped samples, no DC problem. Peak 0.890 after the preview gain of 0.34.
- Loudness range 7.5 dB (-39.9 to -32.4 dBFS over 3 s windows), inside the limit.
- Loop seam at 2,663.29 s: the largest sample step within ±0.5 s is 0.0004, against 0.025 for the 99.9th
  percentile of the whole run. RMS is -44.04 dB before and -44.02 dB after the wrap. No click at the seam.
- After the wrap, the release tails of Region 10 continue for about 6 s into the opening, as designed (the first
  render window takes its pre-roll from the end of the cycle). From 7 s on, the levels match the opening within
  about 3 dB. A cold start at engine frame 0 begins with a louder first second (-17 dB). The video cycle starts at
  the wrap, so the video does not contain it.
- The click detector flags 25 places. None is a render fault. 12 are at 273.9-289.3 s, one per beat
  (0.878 s apart): SID 7 voice 1 plays the instrument with a one-frame pulse strike and a triangle body
  (`music/instruments.py:84`), scored that way. The others have no register change near them and are the
  hard edges of steady low pulse notes. The hardware check compares the click rate with this emulation.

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

- The full cycle was recorded on the C64U on 2026-12-03 (results below). The user skipped the composition
  review (listening) gate on 2026-12-03, so the verdicts in the table above remain symbolic.
- The composition review gate (`docs/PROGRESS.md`) needs the recorded cycle for its listening verdicts.
- The fire glitch fix (round 4) has not been confirmed by the user. The strict check found no fire replay
  gap in 270,008 recorded frames.
- Per-SID level calibration between UltiSID and ARMSID has not been done.
- The 4 h 26 min 20 s YouTube video and the single-cycle edition are exported and verified
  (`capture/out/release/`). The user uploads the video.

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
| Fire glitch every 3-5 s. | Round 4 changes are in `docs/STATE.md`. The strict check replays the fire PRNG on every captured frame; the 120 s reference probe on 2026-12-03 had no replay gaps. Not yet confirmed by the user. |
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
- **Release candidate scene image.** `build/final/scene.reu` is 8,314,641 bytes and holds the full 133,496-frame
  cycle (3,661,585 stream bytes).
- **Release candidate probe (2026-12-03, 60 s).** C64U firmware 1.2.1, FPGA 126, core 1.50. 3,012 frames, all
  pixel-exact, fire replay without a gap, no lost packet, all audio checks passed. A two-repeat export of 2,000
  frames had 0 PAL clock ticks of timestamp error and passed the audio join and A/V sync checks.
- **Master recording (2026-12-03, 5,387 s, `capture/out/upic/final-20261203-1751-b/master`).** Build id
  `5280e5d7`, engine frames 270 to 270,302, two wraps. 270,008 complete frames, every one pixel-exact against
  the scene (static picture, fire, candles, lamps, window), and the fire sequence matches the engine replay
  for all of them. 0 late music IRQs, 0 overruns, 0 skipped work. One late picture between the start and
  end telemetry snapshots: each REST telemetry read stalls the CPU and makes about one picture late (6 reads
  gave 6 late pictures in a test run), and the strict pixel check shows no late picture inside the recording.
  SID and mixer settings were applied in RAM and restored.
- **Packet loss.** 11 video packets and 1 audio packet were lost on the way to the host (the socket's own
  drop counter stayed at 0 in a follow-up test). The recorder discards an incomplete frame, so 11 frames were
  missing, 6 of them inside the selected cycle. `capture/repair_capture.py` restores the timeline the way
  c64stream does: each missing frame repeats the previous frame exactly, with its palette, and the 4 ms audio
  gap is bridged by a crossfade. The video therefore shows 6 single-frame (20 ms) repeats in 44 minutes.
- **Audio against the emulation (whole recording).** Envelope correlation 0.831 (gate 0.8), peak 0.89, no
  clipping, loudness range 10.0 dB, click rate within the emulation's. Two silences of about 1.3 s per cycle
  (223.7 s and 1,912.1 s into the recording, and one cycle later) are scored general pauses: no voice of
  the 30 is gated for about 1.1 s, and the release tails decay to silence on the hardware, while the
  emulation keeps a noise floor of about -45 dB there. They fail the generic 1 s dropout check by design.
- **Palette deadlines.** 9 of 8,158 palette updates (0.11%) missed their frame, above the 0.10% check limit.
  The exported video takes each frame's palette from the engine model (`capture/upic_check.py` palettes from
  the work counters), so these late hardware updates are not in the video.
- **Ultimate 64 Elite.** Not tested. The user restricted playback and recording to the C64U (2026-11-29).

## Known limitations

- PAL only. uPic has no NTSC version.
- Verified on the C64U only. The Ultimate 64 and Elite are untested for this release.
- The scene needs 64 MHz turbo registers. Without them the picture is not drawn.
- Two of 6,294 palette replies in the 120 s run arrived after the deadline, so a colour change may land inside the
  next frame. The pixel indices stay exact.
- REST memory reads during playback disturb the picture, so captures read telemetry only before and after.
- The music REU capacity depends on the fire frame count: with worst-case fire frames, 1,024 frames leave 9,764,864 bytes
  for music, 768 frames 11,468,800, 512 frames 13,172,736. The final 2,663 s stream is 3,661,585 bytes, well inside every case.
- SIDWave issue #37 (hard-restart minimum checked before ties) and a context-dependent trace crash are worked
  around, not fixed. SID 1 uses constant filter offsets per section because cutoff ramps hang the SIDWave player.
- UltiSID and ARMSID levels are not calibrated against each other.
- Musical quality is judged without listening by the assistant.

## How to rebuild everything

Prerequisites: Python 3 with the `.venv` of this repository (numpy, scipy), Node.js, 64tass, SIDWave (`../sidwave`),
and for capture a reachable C64U. Hardware steps need the device lock (`/tmp/sid-noel-c64u.lock`), take one agent at a time,
and must be authorised separately.

```sh
# 1. Assemble the cycle and render the register stream (about 20 minutes)
.venv/bin/python music/cycle.py                      # -> build/master.yaml
TRACE_TIMEOUT_MS=15000 node tools/render_stream.mjs build/master.yaml -o build/cycle.reu \
    --window-bars 4 --pre-bars 2 --post-bars 2 --voice-delay $(cat build/voice-delay.txt) \
    --stats build/cycle-stats.json

# 2. Build the uPic scene image from the music image, then the PRG that matches it
.venv/bin/python art/upic_build.py build/cycle.reu build/upic/scene.reu
native/upic/build.sh build/upic/scene.reu build/upic/scene.prg

# 3. Host checks
.venv/bin/python tools/stream_checks.py build/cycle.reu --stats build/cycle-stats.json
.venv/bin/python tools/preview.py build/cycle.reu --loop --seconds 2680 -o build/cycle.wav   # emulated audio

# 4. Package (PRG, REU, cfg, README, SHA256SUMS, zip)
tools/package_release.sh build/upic/scene.reu build/upic/scene.prg capture/out/release/package

# 5. Draft GitHub release (never published by the tooling)
tools/github_release.sh 1.0.0-rc1

# 6. Hardware run on the C64U (authorised use only): probe, master recording, exports, package
capture/final_run.sh probe
capture/final_run.sh master
capture/final_run.sh export
capture/final_run.sh package
```

The PRG must be built after the image, because the loader checks the image's build and graphics ids.
The YouTube master (six complete cycles, 4 h 26 min 20 s) and its upload kit are described in `docs/YOUTUBE.md`.
## Video master

Recording: `capture/final_run.sh probe` and `master` on 2026-12-03 (run directory
`capture/out/upic/final-20261203-1751-b`), repaired with `capture/repair_capture.py` (11 lost frames repeat
the previous frame; one 4 ms audio packet crossfaded). The selected cycle starts at recorded frame 133,215,
where the engine reaches frame 133,496, the cycle's opening (`capture/select_cycle.py`, engine frame of video
frame 0 = 281 from the strict fire replay).

Export: `capture/release_export.py ... --start-frame 133215 --frames 133496 --repeat 6 --verify
--single-output ...`. One encode of the cycle: the 384x256 picture scaled x8 with nearest neighbour to
3072x2048, centred in 3840x2160 with black bars, H.264 yuv420p CRF 16 preset slow, AAC 320 kbit/s 48 kHz
stereo, 985248/19656 fps (50.1245). The audio rate was measured from the envelope slope over 5,367 s
(47,982.919 Hz).

| File (`capture/out/release/`) | Frames | Duration | Size | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `christmas-after-dark-6x.mp4` | 800,976 | 4:26:19.717 | 5,040,646,895 B | `a440d9c1e5e20afe6cb20332e85bcf26df05faaedc4f40d118e1827bfa050604` |
| `christmas-after-dark-single-cycle.mp4` | 133,496 | 44:23.286 | 838,902,969 B | `d567fa8a2f6ed0d01a042ea4bfe7c8bbff76f9d71ead7bd3d1262fbaf999778f` |
| `thumbnail.png` (1280x720) | | | 32,773 B | `f64a1f078b511ac0332ed0d149cfc148821caeeb83bb42165511f079d32bda19` |

Verification (`christmas-after-dark-6x.sync.json`, `verify` and `verify_single`):

- Video and audio durations within 0.002 ms of 800,976 and 133,496 frames at the PAL rate; ffprobe counts
  exactly those frames at 3840x2160.
- Frame timestamps: 0 PAL clock ticks of error in the single cycle, at most 2 ticks (2 µs) at the joins
  of the six-repeat master.
- The five audio joins of the master match the source PCM (largest relative RMS error 0.032).
- A/V offset change across the cycle 2.4 ms; the A/V sync check passes on both files.
- The exported cycle's audio correlates 0.950 with the recorded cycle it was cut from and 0.943 with the
  first recorded cycle. Its envelope correlation with the emulation is 0.789, below the 0.8 gate that the whole
  recording passes (0.831; the first recorded cycle alone 0.830). The two hardware passes agree with each other
  more closely than either agrees with the emulation, so this is hardware-to-emulation variation between
  passes, not an export fault. The silences at the two scored general pauses fail the 1 s dropout check, as
  described above.

Release package: `capture/out/release/package/` (`christmas-after-dark.zip`, SHA-256
`effcc85ef41a104c23c4b91a6229fe01131b3e200f8fcdb0c0cda06f4440d1bb`), with the PRG, REU and configuration that
were recorded (`sidnoel.prg` `9025ed7b…`, `sidnoel.reu` `4c924059…`, `sidnoel.cfg` `d270574b…`).

## Second release round (2026-12-04): snow, opening title, CRT look

User feedback on the first master: the larger snowflakes vanished behind the firs outside the window, the
snowfall looked repetitive, the video should open with an understated title, and the picture should be shown
through C64 Stream's CRT effects. All of this needs a new hardware recording; the master above stays the
archival pixel-exact edition until the new one is verified.

- **Snow in front of the firs.** The engine drew flakes only over the sky entries (14, 15). Mid and near flakes
  are now also drawn over black inside the window area; far flakes stay behind the firs. The scene build keeps
  black off the glass out of that area (one sill pixel changed), so black there always means a fir.
- **Snow physics.** `art/snow_model.py` is the reference model in the engine's integer arithmetic and documents
  the physics: constant terminal velocity per flake, horizontal motion = mean wind + drifting eddies + per-flake
  flutter, perspective scaling of all motion per depth layer, wrap across the window. `tests/test_snow_model.py`
  assembles the engine and runs it in py65 for 400 frames; positions, flutter phases, wind and the window pixels
  equal the model in every frame. The routine costs at most 36,225 cycles per frame against 36,950 before.
- **Opening title.** `capture/intro.py` scripts the first 12 s on the C64 grid: snow in the dark, "SID Noël" /
  "CHRISTMAS AFTER DARK" in EB Garamond with one candle-light glint, then the room's light rising from the
  hearth outward as the music enters at 7.02 s, the moonlit window last. All colours are entries of the
  scene palette; fades run in linear light. It is post-production on the captured frames, the same in both
  editions; from 12 s on the picture is the unaltered capture. `release_export.py --intro` encodes the intro
  copy (single-cycle edition and the master's first copy) and the plain copy (the other five), with a 0.5 s
  audio fade-in on the first copy only.
- **CRT look.** `capture/crt_render.py` plays the cycle through OBS with C64 Stream 1.2.1's C64 Stream Effects
  filter (Classic CRT, wide scanlines: 4 bright and 4 gap rows per C64 line at 2048 lines, point scaling,
  PAL aspect), records it with NVENC, and proves every cycle frame against the capture. The intro head is
  checked window by window at C64 resolution, because black frames and the held title cannot be told apart
  frame by frame. On a 30 s 4K test: 1,500/1,500 cycle frames matched, intro head 0 problems, 0 of 13,936
  scanline samples without one contiguous gap. C64 Stream 1.2.1 crashes OBS when its filter sits directly on
  a Media Source (async source without a video_render callback), so the filter is applied to a group that
  holds the Media Source.

Hardware verification of the new engine is pending: on 2026-12-04 the C64U's SID addressing and mixer settings
differed from the playback baseline, so `upic_play.py` refused to start.


## Release 1.0.2

Status: finished on the C64U (run `final-20261211-103`, the update after the first export: Hark! recomposed and picture rounds 1 to 3; first run `final-20261210-102`); the user watches the video and merges. Full notes: `docs/RELEASE-NOTES-1.0.2.md`. Briefs and verdicts: `docs/briefs/release-1.0.2.md`,
`docs/DIRECTION.md` ("Release 1.0.2"). Branch `release-1.0.2`; the user merges after watching the video.

### Root causes found in 1.0.1

Music (`docs/reviews/multisid-1.0.1.md`, measured on the 1.0.1 build, nobody listened): few independent lines (median
3.5 per carol); one SID carrying a median 50 % of the mix (SID 4); SID 10 never sounding and SID 9 a detuned copy of SID 8;
pan applied per UltiSID so the loud SID 4 sat left (left channel median 2.9 dB louder); static timbres (49 % of notes plain,
no looping wave table in 92 instruments, only low-pass filtering); orchestral imitation and hymn harmony instead of C64
idiom.

Picture (`docs/reviews/picture-1.0.2/README.md`): flame palette entries usable in the room (4,024 pixels), the firelight
entry overwritten with the flame core, all room entries on one orange hue line, flame entries fitted to painted flames
and clipped, and a global chroma gain of 1.15.

### Musical improvements per carol

| Carol | Change |
| --- | --- |
| Jingle Bells | Swinging sleigh ride at 107 BPM, quarter-note walking bass, IV on "sleigh", two sleigh-bell samples |
| Deck the Halls | Renaissance dance band at 125 BPM, PWM shawm, trill wave table, drone flipping a fifth, tambourine sample |
| Good King Wenceslas | Folk band; verse 2 dialogue in octaves, verse 3 a 19-bar canon; guitar sample |
| O Tannenbaum | Chamber waltz; written dulcimer tremolo, legato cello with glide |
| The First Noel | Canons and stretto kept; bow-bite viols, own filters |
| Hark! The Herald Angels Sing | Festive town band (recomposed after the first export): cornet, two horns, tuba oom-pah, glockenspiel broken chords, flute descant, sleigh bells |
| We Wish You a Merry Christmas | 5/4 hocket kept, rebalanced for volume 15; lighter arpeggios after the first export |
| Jolly Old Saint Nicholas | Toy-shop 4/4, toy piano, whispered lines, bassoon glides; wood block sample |
| Carol of the Bells | Bell tower with a left-right hocket and one continuous build; bell and handbell samples |
| Ding Dong Merrily on High | Change ringing (Plain Hunt panned odd and even), slurred clarion Gloria |
| God Rest Ye Merry, Gentlemen | Deep plucked bass and hard-synced reed kept; noise wind, interlocking off-beat chords; chime sample |
| I Saw Three Ships | 6/8 jig, PWM accordion, tin whistle, Irish cuts; tambourine sample |
| O Holy Night | Form kept; harp on SID 8, six lines in refrain 2 |
| Angels We Have Heard on High | Radiant counterpoint, Gloria canon, timpani following the harmony; crotale sample |
| O Come, All Ye Faithful | Terraced organ and two choirs, trumpets, choir "ooh" afterglow |
| Away in a Manger | Chamber trio with harp; voices exchanged in the second half; harp sample |
| Silent Night | Lullaby with legato turns and plucked harp strings, no decoration of the tune |
| Joy to the World | New: restrained 2/4 hymn after Silent Night, ends in the music-box goodnight; glockenspiel sample |

### Multi-SID orchestration

All eight UltiSIDs at volume 15 with one filter each; SIDs 1-4 left and 5-8 right; sockets optional. Measured on the
reference carols (1.0.1 to 1.0.2): loudest SID share 61 % to 44 % (Jingle Bells), 34 % to 28 % (Carol of the Bells), 59 % to
31 % (O Holy Night), 61 % to 54 % (Silent Night); effective number of SIDs 2.0 to 3.3, 4.1 to 5.1, 2.6 to 4.6 and 2.1 to 2.8; left
minus right +5.9, +2.0, +4.8, +6.6 dB to +0.6, -2.2, -1.6, -1.9 dB. The other 14 carols were verified per region (0
discrepancies, 0 routing problems, 0 harsh starts, at most 32 harmony clashes) but not measured with the balance tool. The balance numbers of the 14 non-reference carols were not measured.

### Samples: provenance and memory

28 recordings are in `music/samples/` (CC0 from Freesound and Wikimedia Commons, and the University of Iowa Musical
Instrument Samples, whose page allows use "for any projects, without restrictions"); `music/samples/PROVENANCE.md` lists source,
author, licence, date and edits of each. Excluded: Philharmonia (no redistribution as is) and CC BY-SA. 12
recordings and 15 hits are used. The bank is 1,262,286 bytes at REU `$C00000`; the music stream is 1,602,890 bytes and ends
below it (asserted by the build). Hit volumes are 30-36 of 63 with `Vol Sampler L/R = -6 dB`.

### Architecture decisions

- The samples live in the REU, not on the file system and not streamed (the user's first preference), at the fixed offset
  `$C00000`, so that the music stream's size does not move the bank.
- Sampler writes are stream records `$FD offset value` in stream version 2, executed by the existing player. A hit
  costs under 100 us at 64 MHz, and the stream already gives frame-exact timing.
- The sampler is optional: detection at start, and the player skips the records when it is absent. Every carol is
  complete on the SIDs alone.
- SIDWave 0.12 (language 1.7) compiles the sampler hits and the bank, so the score is the single source (user decision,
  2026-12-07). `music/digi.py` writes hits into the score; the earlier separate merge step was removed from the build.
- The picture is a relighting of the painting by the fire, with one palette entry per material (`art/upic_build.py`).

### Visual comparison references

`docs/reviews/picture-1.0.2/` holds side-by-side images of 1.0.1 and 1.0.2 at the same fire frame, level, LED phase and
outdoor step: `low-fire.png`, `mid-fire.png`, `high-fire.png`, `dusk-window.png`, `night-window.png`, the zooms of
fireplace, tree and window, `crt-model-mid-fire.png`, `tree-versions.png` and `left-chair-versions.png`, with
`numbers.json` and `leaks.py`. They were not compared with frames of the C64U recording; the recording passed the frame-by-frame picture check.

### Regression and hardware results

Host: the render of the whole cycle (137,292 frames, 2,739.02 s) has 0 score discrepancies, 0 routing problems and 0
sustain retriggers. `./build.sh ci`: 526 tests passed, coverage 93.38%. Scene and package checksums are under Artefact locations.

Hardware, test scenes (2026-12-07): all sampler hits sounded; onset errors 0.74-2.07 ms; `late_irq 0`, `overruns 0`
with 484 records in 80 s; the mixer calibration is in `docs/STATE.md`. C64U probe, 60 s: 13 of 13 checks pass, `late_irq` 0, `overruns` 0, sampler detected, 21 records. Full-cycle
recording (277,875 frames): `late_irq` 0, `overruns` 0, skipped 0, `render_late` 22, 715 sampler records, 0 missing or late
packets, 0 alignment mismatches. Two one-frame glitches (frames 115901 and 168684): the CPU stalled about 12 us during the
picture, so one row was drawn 96 dots late and the rest of that frame shifted one line. The player code and the sampler
records are not involved (no hit nearby). Suspected cause: an external bus stall (a REST memory read by a client, or
firmware or FPGA behaviour such as the newly enabled Ultimate Audio mapping); not established without hardware.
`capture/repair_capture.py` replaced each bad frame by a repeat of the previous frame (`master-repaired`); only 168684
lies in the exported cycle. Export: 4:33:54, 823,752 frames; details in `docs/RELEASE-NOTES-1.0.2.md`.

The updated build (`build/final103`, build id 6d3223fd) was recorded again on 2026-12-11. Its master has 277,873
engine frames with `late_irq` 0, `overruns` 0, skipped 0, `render_late` 19, 715 sampler records, `effects_peak`
2,204 and 0 missing audio packets. 19 video packets were lost on the network and 1 frame (204580) is a one-frame
glitch; all 20 were replaced by a repeat of the previous frame. The CRT export matched 137,292 of 137,292 frames
(3 duplicated and 4 substituted OBS frames). Most of that run directory was deleted by accident after both 4K
encodes had finished, so the 6x audio was rebuilt from the AAC track of the encoded cycle (decoded, trimmed to
131,472,842 samples, encoded again); the A/V and join checks give the same results as the first export.

### Artefact locations

Run directory `capture/out/upic/final-20261211-103/` (`export-crt`, `package`; the capture directories were deleted
by accident, see above). CRT export: `christmas-after-dark-6x.mp4` (16,405,694,934 bytes, sha256 026bb085e9662abbda0b56479afc5873085bbf0c3fa2f7419129623b65ba7365),
`christmas-after-dark-single-cycle.mp4` (2,726,005,456 bytes, sha256 cab544dc27b64db7c04ba90bb797ff5575e2764cca6bca1c06e12c0c517c8965), `thumbnail.png` (sha256 170de32b7158da46874cf2745b537d72a4b9f1d450150e4b63a71c229dddd4e8).
Package `package/christmas-after-dark.zip` (3,014,505 bytes, sha256
0b0a6b4f168bc6d56c66dbfa90f332c8ab134fd359622142ea9074d35c094af2). Candidate: `scene.reu`
6b9040fa607da58c977f19ce77fe89cc5a3a7d7461dbd5a58135d1977970cba5, `scene.prg`
55166df85e01f24c0d32a47a4289689ec666fd76bf44a67b8703b0d7097a616f, `sidnoel.cfg`
9bb5d33ed655ba292a6d5422b40fc1aa12d9e54c33e6be994929c9b1410ac26b, build id 6d3223fd. Candidate files: `build/final103/`.

The first 1.0.2 run (`capture/out/upic/final-20261210-102/`, build id db83fd15, `build/final102/`) is superseded:
6x video sha256 f69c5b1a6f458abbfab51b9f4b3025101d41bcba01898d76fde03a37f2c2fe84, package
ffecba75119e904dc573e6f1d98e196b7f1f6ef9b09f880192d8ff9348700759.

### Limitations

C64U and PAL only. Freesound samples are lossy previews. Socket SIDs are not level-calibrated against the UltiSIDs.
Firmware 1.2.1 or later is needed for voice 5 of the sampler. Sampler detection can fail if an earlier program left an
interrupt pending (not verified). Details in `docs/RELEASE-NOTES-1.0.2.md`.

### Items needing human judgement

Nobody has listened to the 1.0.2 music or seen the 1.0.2 picture on the C64U. The open questions (swing, kicks and
comping in Jingle Bells; bell character in Carol of the Bells; grandeur of O Holy Night's refrain 2; slurs in Silent
Night; character and happiness of each carol; audibility of the samples; ten-SID balance; warmth, material separation and
tree density in the picture; the CRT export; fatigue over 4.5 hours) are listed in `docs/RELEASE-NOTES-1.0.2.md`.

## Release 1.0.3

Picture and animation changes after 1.0.2 (`docs/RELEASE-NOTES-1.0.3.md`); the music is unchanged. Candidate
`build/final103/candles4/hw6` (scene.reu, scene.prg, sidnoel.cfg), recorded on the C64U on 13 December 2026.

Artefact locations:

- Recording: `capture/out/upic/candles4/master` (repaired: `master-repaired`).
- Video: `capture/out/upic/candles4/export-crt/christmas-after-dark-6x.mp4`, SHA-256
  07ceedf7e52fa61bb1eed6927fcd2f5f92964fd7c543df0daa92ac2e8dca09a5; single cycle SHA-256
  8f455d4142ea0f2b9e192efd48100b4debf02aa7382e3cb42236bc61906210d6; checksums in `export-crt/SHA256SUMS`.
- Package: `capture/out/upic/candles4/package/christmas-after-dark.zip`, SHA-256
  0067567e73ff5a026d07e3fcb45e4d343219db3db923233e21aa51bca2e7ed22, attached to the GitHub release 1.0.3.
