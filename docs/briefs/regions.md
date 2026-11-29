# Brief: compose cycle regions (carol-driven, v4 style)

You compose two regions of "Christmas After Dark", a 45-minute circular Christmas composition for ten SIDs on the
C64 Ultimate. The user approved reference v4 ("that song is much better. let's use that.") after rejecting earlier
versions as "trite, like some kind of MIDI song", "too generic" and lacking "Christmas vibes". The user is away;
nobody can answer questions. Decide yourself and record the decisions in your notes file.

## Read first

- `docs/DIRECTION.md`: mood, sound, copyright rule, user verdicts. Binding.
- `music/ROADMAP.md`: region table (your regions, keys, carols, target lengths).
- `music/kit.py`: the toolkit (helpers, instruments per role, emit).
- `music/regions/r01_embers.py` and `music/regions/r10_return.py`: the approved v4 material. **This is your model**
  for the level of detail: every part has phrase dynamics (`b.dyn`), filter motion (`b.fcurve`), chords voiced
  against the melody (`against=`), counter-melodies (`guide_line` or written lines), human timing (`human=1`).
- `music/instruments.py`: roles, SIDs, instruments. `tools/arrange.py`: chord symbols supported by
  `parse_chord` (check before using an unusual symbol).

## What to write

One module per region: `music/regions/rNN_<name>.py` with `from kit import *` (and explicit imports as in
r01) and a `build()` function that adds blocks with `P.block(name, bars, meter=..., seg=...)`. Material constants
at module level.

Musical requirements:

- **Christmas identity is the top priority.** Each region states its two carols clearly and recognisably
  (correct public-domain melodies, checked note by note against your knowledge of the standard version;
  write the transcription first in the key of the region). Each carol appears at least twice in different
  arrangements: melody passed between instruments (lead, wind, brass, vib, lead2, bells), reharmonised second
  statement, counter-melody, combined fragments of both carols where the harmony fits.
- **Mood:** calm, warm, reflective, relaxing, positive. Major, Lydian and bright Dorian colours; minor only as a
  passing shade (Region 5 may begin in G minor but must open into major). No busy drums: brushes (`w`) and
  shaker (`z`) only, soft, absent for long stretches.
- **Smart and intricate, not generic:** jazz-informed reharmonisation (maj9, m9, 13sus4, slash chords, moving inner
  voices), counter-melodies, cross rhythms (`ostinato`), arpeggio layers at different speeds (`arp_keys`,
  `sparkle`), interlocking guitars (`arp_pair`), call and response, use of all ten SIDs (but everything essential
  on SIDs 1-8; roles on SIDs 9/10 — padR*, echo, atmos — only double or decorate).
- **C64 idiom:** chord arpeggios instead of block chords, PWM pads, filter sweeps, echoes. Avoid MIDI-like
  block-chord accompaniment and grid-locked repetition. Vary textures across a region (thin, solo-like passages
  and fuller ones, space between phrases).
- **Form per region:** a short introduction or transition from the previous region's key, the carols with
  development and an interlude, and an ending that pivots into the next region's key (dominant or a shared
  chord) in the last two bars. Use the snow motif (bells `Eb6 Bb5 C6` transposed to the key) at the transition.
- **Length:** each region 330-350 beats (about 5 minutes; 3/4 bars count 3 beats). Check with the build output.
- Tempo is fixed (44 frames per beat, 68.35 BPM). **No triplets** (durations must be multiples of 1/4 beat;
  1/2 and 1/4 are fine). Melodies can live in octaves 4-6, bass in octaves 1-2.

Technical rules:

- Do not edit `music/kit.py`, `music/instruments.py`, `music/expr.py`, `tools/`, or other agents' regions.
  If you need a new instrument, add it from your module before your blocks:
  `INSTRUMENTS["rNN_name"] = {...}` (SIDWave instrument format, see existing ones) and use `inst="rNN_name"`
  in `b.line`. If you need a kit change, describe it in your notes instead.
- Build your region alone: `.venv/bin/python music/cycle.py NN` (writes `build/region-NN.yaml`).
- Check harmony: `.venv/bin/python tools/analyze_score.py build/region-NN.yaml`. Clashes (minor seconds and
  minor ninths between sustained notes) should be passing tones only; fix any on strong beats.
- Render (host only, no hardware):
  `TRACE_TIMEOUT_MS=15000 node tools/render_stream.mjs build/region-NN.yaml -o build/region-NN.reu --window-bars 4 --pre-bars 2 --post-bars 2 --voice-delay $(cat build/voice-delay.txt) --stats build/region-NN-stats.json`
  It must exit 0. If a window fails, the cause is usually SIDWave's limit of 63 voice/pattern/effect combinations
  in a window (simplify a passage, merge short chords with `min_beats`), or a player runaway (see notes in
  `docs/STATE.md`; known trigger: section cutoff ramps on SID 1, already worked around in expr.py).
- Preview: `.venv/bin/python tools/preview.py build/region-NN.reu -o build/region-NN.wav --seconds <length>`,
  then check loudness per 8 s window (no long silent stretches, no part much louder than v4's level, peak below
  0.95).
- Never use the C64 Ultimate or any hardware. Never wait on process-name patterns (no `pgrep -f`, no
  `ps | grep`); wait on a PID. No sleep-polling. Do not commit.

## Deliverables

- `music/regions/rNN_<name>.py` for each of your regions, building and rendering cleanly.
- `music/regions/NOTES-rNN.md` per region: form table (block, bars, beats, key, what happens), the carol
  transcriptions you used, decisions, and known weaknesses.
- Report (under 40 lines): files, lengths in beats and seconds, render result, clash count, and an honest
  assessment of how recognisable and how Christmassy each region is.
