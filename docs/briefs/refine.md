# Brief: refine the cycle into exceptional Christmas music for the SID

The user's goal for this pass, verbatim:

> "the best, most sophisticated Christmas music ever composed for the C64 - truly out of this world, truly
> exceptional in terms of sophistication, mastery of instruments, deeply familiar with the SID music history as
> well as the entirety of musical expression, but also approachable and immediately haunting"

Further user requirements:
- "the composition must excel in its contrasts and be truly a showcase of what the C64 SID can accomplish whilst
  being truly immersive and Christmassy"
- "truly astonishing, almost breathtakingly beautiful contrasts and truly innovative combinations"
- "ensure nothing is trite, nothing is kitschy"
- "they must be able to dream of Christmas and feel like they are riding along with the reindeers in supreme
  heights"
- Assigned characters: `music/ROADMAP.md`, the table "Character of each region".

The user is away and cannot answer questions. Decide yourself and record your decisions.

## Read first

- `docs/DIRECTION.md`: binding. It covers the user verdicts, the anti-kitsch rule and the copyright rule
  (public-domain melodies only).
- `docs/reviews/composition-r01-r05.md`, `docs/reviews/composition-r06-r10.md` and
  `docs/reviews/render-fidelity.md`: the adversarial reviews. Each finding must be fixed, or rejected with a
  reason in your notes.
- `docs/briefs/regions.md`: the technical rules for building, rendering and checking. They still apply.
- Your region modules, their `NOTES-rNN.md`, `music/kit.py` and `music/instruments.py`.

## Standard

**Approachable and immediately haunting.** Every region has at least one moment a listener remembers after one
hearing: a turn of harmony, a timbre, a counter-line, a silence. Carol melodies stay recognisable. The surprise
lies in how they are set, never in mangling them.

**Lessons from SID history, as principles, not imitation:**
- The great SID composers made one chip sound like an orchestra by multiplexing: fast arpeggios that imply
  chords, wavetable leads that change timbre within a note, and hard-restart percussion. Use this inside lines,
  not as decoration.
- Long-form development: a few motifs transformed over minutes, with bass lines that are melodies in their own
  right.
- Expressive leads: delayed vibrato, slides, pulse-width breathing and filter sweeps that shape a phrase.
- Ring modulation and sync for bell and glass timbres. Resonant filter swells for awe. Noise for breath, wind
  and brushes.
- Ten SIDs allow what one SID never could: true stereo choirs, antiphonal groups, echoes that answer from the
  other side, and doublings at slightly different pulse widths for chorus width.

**Lessons from the wider tradition, as principles:**
- impressionist harmony (added-note, planing, modal colour);
- English carol arranging (descants, last-verse reharmonisations that open the sky);
- jazz voice leading (inner voices that move by step, rootless voicings, reharmonisation under a held melody
  note);
- minimalist patience (slow-evolving ostinati);
- film-score lift (orchestration crescendo by register and density, not volume).

**All ten SIDs serve a meaningful purpose** (user): "harmonies, ... the impact of a huge stereo orchestra, but
it also could be an extremely sophisticated composition with many different layers all playing slightly
different contrasting or complementing parts in the most intricate way, showing mastery normally attributed to
the likes of Bach, Beethoven, Mendelssohn or other greats of music history." So:
- No voice is a mere doubling unless the doubling is the point (stereo width, chorus, octave weight).
- In each region, write at least one passage of true multi-voice counterpoint: four or more independent lines
  (fugato or canon on a carol subject, invertible counterpoint, a cantus firmus carol with florid
  counter-voices, augmentation or diminution of the subject in the bass). Each line must be singable on its own
  and the lines must combine with correct voice leading.
- In each region, also write a passage where all ten SIDs act as one orchestra: antiphonal left/right choirs,
  layered registers, an orchestration crescendo.
- Plan SID usage per section in your notes: what each of the 10 SIDs does and why.
- SIDs 9 and 10 (sockets) stay optional; the music must be complete on SIDs 1-8, so their parts add width,
  echo and extra layers, not essential lines.

**Contrast:** neighbouring regions and sections differ strongly in density, register, timbre, space and
dynamics. Silence and solo textures make the full textures astonishing. Every region also needs a moment of
absolute intimacy and a moment of flight.

**Banned:**
- sleigh bells on every beat;
- sugary parallel thirds on a melody;
- predictable key-change "lifts";
- music-box overuse;
- a carol stated plainly twice in the same dress;
- obvious fanfares;
- greeting-card cadences;
- constant density;
- static dynamics;
- grid-locked block repetition.

## Process per region

1. List what you will change, starting from the review findings and the character target.
2. Rewrite the module. You may restructure it completely, but keep these:
   - the region's key at the entry and exit pivots (the cycle flows through them);
   - the length between 320 and 360 beats;
   - the carols assigned in the roadmap.

   Regions 1 and 10 were approved by the user. Change them only for clear fixes from the reviews, and keep
   their character.
3. Build, check, render and preview as in `docs/briefs/regions.md`. Clean renders, clashes only as passing tones.
4. If the tests in `tests/` exist, run them. Golden carol interval tests protect the melodies: if a melody
   change is intended, it must still be the standard tune, so update the golden data with a reason.
5. Update `NOTES-rNN.md` with what changed and why, and which review findings were fixed or rejected.
6. Commit and push often, own paths only:
   `git commit -m "..." -- <paths> && git pull --rebase --autostash && git push`. No attribution lines.

## Rules

- No hardware.
- No process-name waits (no `pgrep -f`, no `ps | grep`).
- No sleep-polling.
- Do not edit `music/kit.py`, `music/instruments.py`, `music/expr.py`, `tools/` or other agents' regions.
  Add region-local instruments as `INSTRUMENTS["rNN_name"]` inside your module.
- If you need a toolkit feature, implement it locally in your module and describe it in your notes.

## Report

Under 30 lines:
- per region: the most important changes;
- the haunting moment;
- the flight moment;
- the SID showcase moment;
- render result, length and clash count;
- your honest assessment against the standard above.
