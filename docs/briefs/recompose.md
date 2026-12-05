# Brief: recompose the cycle around the SID (2026-12-05)

## What the user said (verbatim)

> I have a major issue with how boring and predictable the songs are. Additionally, there are not enough
> harmonies, and I truly lack the character of the SID - i.e. the kind of effects that truly made the SID chip
> renowned, such as arpeggio, but also other tricks. I need you to review what is possible in the latest SIDWave
> version, also look at compositions that come with the latest c64 bridge mcp server, then drastically improve the
> compositions. I want them approachable, awe-inspiring, but not trite or kitschy. I also do NOT want them to sound
> like typical synthesizer compositions at all.

> Once done, and all songs are reviewed, reworked, then reviewed again, and if necessary reworked some more, I
> want the full Youtube recording to be done.

Earlier, still valid (memory): the music was "trite/MIDI-like"; it needs expression, calm, warmth and intricacy.
The video is meant for long, meditative listening next to the fireplace scene.

## Diagnosis to start from

The current regions imitate real instruments (electric piano bar, orchestra, harps, brushes, upright bass) and
quote carols mostly straight, phrase after phrase, with predictable four- and eight-bar blocks. That is the
"typical synthesizer composition" sound the user rejects: General-MIDI thinking played on a SID. The SID's own
idiom is missing or token.

## Direction

- **SID-native, not instrument imitation.** Think of the classic and modern C64 scene composers' craft (Hubbard,
  Galway, Daglish, Tel, Huelsbeck, Laxity, Jammer, LMan, Linus and others): style and technique only, never their
  melodies or recognisable riffs. The sound should be unmistakably SID, and good on its own terms.
- **The idiom, used musically, not as a demo of tricks:** fast chord arpeggios (including changing arp shapes
  that carry the harmony, and 50 Hz / multi-step arps that imply full chords on one voice); pulse-width
  modulation with shaped tables; filter sweeps and resonance as expression (per-note filter envelopes, slow
  swells, band-pass voices); hard sync and ring modulation as colours; wavetable instruments (noise/pulse/tri
  attack programs, drum programs on melodic voices); vibrato with delay and depth shaping; portamento and slides;
  octave/fifth "echo" voices and delayed doubles across the stereo pair; detuned unisons; hard-restart-clean
  articulation; test-bit and gate tricks where they sound good. SIDWave 1.6 adds mid-note `set`, named tables
  with `jump`, filter-table `route`/`voice3_off`, register-unit modulation, `slide: { add, wrap }` and a frame-grid
  tempo: use what serves the music.
- **Harmony.** Much richer: reharmonise the carols (secondary dominants, borrowed chords, modal mixture, chromatic
  mediants, pedal points, suspensions, real inner voices and counter-melodies, voice-leading). Harmony should be
  heard, not only implied by a bass and a tune. Arpeggios are one of the SID's main tools for this.
- **Not predictable.** Develop the material: variation, fragmentation, sequence, canon, augmentation, modulation,
  changes of texture, register and pulse, metric surprise, unexpected but earned turns, real climaxes and
  releases. Avoid four-square repetition, verse-chorus-verse, and every region having the same shape. Each region
  needs at least one moment that makes the listener look up.
- **Approachable and awe-inspiring, not trite or kitschy.** Melodies remain singable and recognisable; no sugary
  sleigh-bell clichés, no cheesy key-change-up-a-semitone, no "Christmas medley" feel. Calm and warm overall
  (long listening), with intricate detail that rewards attention.
- **Mix.** The 404 harsh note starts fixed on 2026-12-05 (narrow pulse or saw at attack 0 on unfiltered voices)
  must not come back. Bright attacks are fine when filtered or quiet; check with the scan described below.

## Constraints

- Playback is the C64U only: the piece must be complete on the 8 UltiSIDs (SIDs 1-8); socket SIDs 9-10 are
  optional extras (memory `project_sid_noel_sid_budget`). Layout and pan as in `build/master.yaml` today unless you
  have a reason to change them.
- Public-domain carols only, as material; the arrangements and any new themes are original.
- Keep a seamless loop of about 45 minutes (the video is six cycles plus intro). The length may change by a
  minute or two; the rest of the pipeline reads it from the stream.
- Render pipeline: `music/cycle.py` writes `build/master.yaml`; `node tools/render_stream.mjs` (see
  `docs/HANDOVER.md`, "Pipeline") renders it with the SIDWave in `../sidwave/sidwave` (updated to 0.11.0 and built
  on 2026-12-05) and verifies every window. The render must finish with `windowsVerified: True` and 0 unallowed
  fidelity discrepancies, and the stream must play on the native player (tick budget, tools/stream_checks.py).
- Tests: `./build.sh ci` must pass (lint, pytest, coverage at least 90%). Carol fixtures in
  `tests/fixtures/carols.json` protect melodies; if you change which carols appear, update tests honestly.
- Run renders with `nice`. Never wait on process-name patterns (no `pgrep -f`, no `ps | grep` to wait); wait on a
  PID or a file. No sleep-polling loops.
- Do not touch `art/`, `native/`, `capture/`, the release or the hardware. Do not run anything on the C64U.
- Commit your own files often: `git commit -m "..." -- <paths>` then `git pull --rebase --autostash && git push`.
  Never `git add -A`; `git add` only new files. No attribution lines. Commit messages in plain engineering prose.

## Research first (short, written down)

1. SIDWave: `../sidwave/sidwave/data/sound/sidwave.md` (the specification, chapters 1.5 and 1.6),
   `../sidwave/sidwave/doc/authoring.md`, `CHANGELOG.md` (0.10.0, 0.11.0).
2. c64bridge compositions: `../c64bridge/data/sound/examples/*.yaml` (read from `git -C ../c64bridge show
   origin/main:data/sound/examples/<file>` if the checkout is on another branch; do not change that checkout),
   and `../c64bridge/data/sound/sid-programming-best-practices.md`, `sidwave.md`.
3. Write `docs/briefs/recompose-plan.md`: what techniques you will use where, a per-region plan (form, harmony,
   SID idioms, the "look up" moment, how it differs from its neighbours), and what you keep or drop from today.
   Keep the long-range relations in `music/ROADMAP.md` only where they still serve; update ROADMAP.

## Checks you can run (you cannot listen)

- `tools/analyze_score.py build/master.yaml` (harmony), `tools/check_preview.py` on a preview WAV,
  `tools/preview.py` to render WAVs (per region: `music/cycle.py N`, then render that YAML).
- Harsh-attack scan: ``tools/check_attacks_draft.py <reu>`` (copy it to
  `tools/check_attacks.py`, make it a proper tool with a test, and keep it at 0 findings).
- Measure, per region: number of distinct chords, chord changes per minute, voices sounding, share of time with
  arpeggio/PWM/filter motion/sync/ring, repetition (bars that repeat exactly), and compare with the old cycle.
  Put the numbers in each `music/regions/NOTES-rNN.md`.

## Process

Plan, then a shared SID instrument and effect vocabulary in `music/instruments.py` / `music/kit.py`, then the
regions. Do Region 7 (climax) and Region 4 first as exemplars, then the rest. After all regions, review the whole
cycle against this brief (write `docs/reviews/recompose-1.md`: findings per region, severity), rework, and review
again. Report when the cycle renders, verifies and passes CI.

## Addition (user, 2026-12-05)

> Additionally I want each composition to sound entirely different - i.e. make it truly standout. Give it
> character distinctive from all others - both in terms of musical style, instruments, etc.

Every region has its own style, instrument set, featured SID techniques, tempo feel and metre, texture and form.
The plan carries a distinctness matrix (one row per region), checked in both reviews.

> I also want you to experiment with very deep base and other things. Think excessively deep organs in a church
> and a huge orchestrate of voices, interacting with each other. At least some songs must play with this.

At least two regions feature a very deep organ foundation (sub-octave pedals, stacked ranks across SIDs, pedal
points, warm low-pass) and a massed ensemble of many SID voices across all eight UltiSIDs that interact
(antiphony, canon, call and response, overlapping entries), not unison blocks.
