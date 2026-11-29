# Composition review: Regions 1-5 of "Christmas After Dark"

Reviewer stance: adversarial. The bar is the user's: "a very advanced composition skill and an ease at
instrumentation that is evidence of decades of compositional training and a refined ear", "pull the listener in",
"riding along with the reindeers in supreme heights", nothing "trite" or "kitschy", the cycle "must excel in its
contrasts" and be "a showcase of what the C64 SID can accomplish". The character table in `music/ROADMAP.md`
(2026-11-29) is binding.

Material reviewed: `music/regions/r01_embers.py` to `r05_bells.py`, `NOTES-r02..r05.md`, `music/kit.py`,
`music/instruments.py`, `music/ROADMAP.md`, `docs/briefs/regions.md`, `docs/DIRECTION.md`. Audio:
`build/region-02.wav` to `region-05.wav`, and the first 140 s of `build/ref4-preview.wav` for Region 1 (there is no
`build/region-01.wav`). `build/cycle.wav` did not exist and `build/logs/preview-cycle.done` was absent when this
review was written, so the region joins were judged from the score and from the region previews' edges, not from a
continuous render. I cannot hear. Every verdict below comes from the score plus numpy/scipy measurements, and the
measurements are proxies.

Bar numbers are 1-based within the named block. Beat numbers (`b`) are 0-based within the block, as in the code.

## Summary

The regions are competent carol arrangements. They are not yet the work of a master. They also miss the user's new
brief in three structural ways.

1. **All five regions are built from one template and sound alike.** Every block calls the same machinery:
   `arp_keys` + `pads` + `two_feel` bass + a `guide_line` counter-melody + one melody instrument at a time. The SID
   panning, the `LEVELS` and the instrument set are the same. Every block has the same filter shape: `fcurve` on
   sid1/sid5/sid8 rises to about bar 3/4 of the block and falls back. Every block has the same hairpin: `dyn` from
   about 5 to a peak at bar 12 of 16, then back to about 6. The measurements confirm this. Median loudness per
   region is within 1.3 dB (-35.1 to -36.4 dB RMS). Stereo side/mid is -7.5 to -7.7 dB in every region. Energy below
   80 Hz is 5.7 to 7.4 %. Energy above 2.56 kHz is 1.9 to 3.6 %. Neighbouring regions do not contrast in level,
   width, register, bass depth or brilliance. This fails "excel in its contrasts" outright.
2. **None of Regions 2-5 has its assigned character.** Region 2 ("very deep bass line") has the same walking
   `two_feel` bass in G1-F#2 on the decaying `upright` as every other region, and the least sub-80 Hz energy of
   Regions 1-4. Region 3 ("orchestral, antiphonal choirs") is the lounge keyboard arpeggio texture with one wind
   or brass voice on top. Its pads are `pwmpad`, not `strings`. Region 4 ("quiet piano bar, electric piano, walking
   upright bass") never uses the `ep` instrument. The keys are the `shimmer` arpeggio, the bass is a two-feel
   rather than a walk, and music boxes and shakers are layered on top. Region 5 ("spherical and sublime") is the
   busiest region of the five: onset density peaks at 11 per second in bells2. It has 26 % of its energy in
   320-640 Hz, it is no wider than the others, and it has 2.2 % above 2.56 kHz.
3. **The melodies are presented, not composed.** Every carol is quoted in its plain hymnal rhythm. At the fixed
   68.35 BPM that means square quarter notes: Wenceslas, Jolly Old St Nicholas, We Wish, Ding Dong and Hark are
   essentially all quarters. The "second statements" change only the instrument and some chord symbols. The
   rhythm, register, phrasing and key stay the same, and the refrain harmonies are often identical (details per
   region). This is the "MIDI song" symptom the user named in v1, and it is still the dominant impression.

Other systemic findings:

- **Register crowding.** Pads sit in F3-F4, `arp_keys` in Ab3-Eb5, guitars in Db3-Ab4, the `guide_line`
  counter-melodies in Bb3-G4, and most melodies in Ab4-D5. Everything shares two octaves. 37-51 % of all energy
  is in 160-640 Hz, and in Region 2 it is 51 %. The melody is never alone in its register. Nothing lives above C6
  for long, except the Hark refrain on the lead at D6 (Region 3's centroid jumps to 1.05 kHz there, the only
  "height" in five regions). "Supreme heights" needs air above 2 kHz and a floor below 60 Hz with space between
  them. Instead the music sits in a dense middle band.
- **Static level and density.** Excluding the start-up transient and the fade at each edge, the 8 s RMS of each
  region stays inside about 5-7 dB (10th to 90th percentile 4.5 dB in Region 2, 6.7 dB in Region 3). No passage
  drops to a genuine solo (more than 10 dB down), and no climax stands 6 dB above the region's median. Onset
  density follows the same saw-tooth in every region: about 2/s, rising to 7-11/s, falling back to about 2/s once
  per block.
- **Counterpoint is absent** (see the SID map section). `guide_line` produces one note per chord: a chorale of guide tones,
  rhythmically inert and doubling the pads' thirds and sevenths. There is no imitation, no canon, no independent
  rhythm, and except in dingdong2 no two carols sound at the same time. The brief explicitly asked for the latter.
- **Harmony.** The vocabulary is rich on paper (maj9, m9, 13sus4, 6/9, slash chords) but small and static. The
  harmonic rhythm is a constant two beats in nearly every 4/4 block and one bar in 3/4. Voicings come from
  `voice_progression`'s nearest-voicing search, so no inner voice has a line of its own. There is almost no
  chromatic voice leading: the exceptions are Ebm6 and Dbmaj7#11 in jolly2 and Em7b5 in wish2. 6/9 chords end
  nearly every phrase.
- **The SID is under-used.** No instrument in Regions 1-5 uses ring modulation, hard sync, noise textures beyond
  shaker and brush, resonant sweeps (filter resonance is 2-6 everywhere), or multi-step wavetable leads. SIDWave
  supports all of these: `ring: true` / `sync: true` with `source_note`, see
  `../sidwave/sidwave/data/sound/examples/metal_sync.yaml` (`bell`) and `ambient_filter.yaml`. Panning is the
  same for 25 of 30 roles in every region. The two socket SIDs only double. The texture never uses SID width as a
  dramatic resource.
- **Transitions are one formula.** Each of Regions 2-5 ends with a two-bar dominant pivot plus the snow motif on
  the bells. Each of Regions 2-5 then begins with the same intro: `arp_keys(speeds=(3, 4))`, pads entering after
  a rest, the snow motif on bellL/bellR, a bass pedal, and fcurves rising from -250/-300 to 0. Four consecutive
  identical intros are the most audible template in the cycle. Every region preview also fades to about -39 dB at
  both edges, so each join will sound like a chapter break every five minutes rather than a continuous journey.
  This needs confirming on `cycle.wav`.
- **Preview artifact (not musical).** Every region preview, and `ref4-preview.wav`, starts with a 0.5 s burst at
  about -13 dB RMS, about 25 dB above the music that follows. It is probably a start-up transient in
  `tools/preview.py` or the pre-roll. Check that it is absent from the native render and from `cycle.wav`.

Priority: break the template per region to the character table (fixes C1-C4 below) before polishing notes. A
region with the right character and plain melodies will satisfy the user sooner than a perfectly ornamented melody
inside the same lounge texture as its neighbours.

## Measurements

| Region | Median RMS (8 s) | p90-p10 | <80 Hz | 160-640 Hz | >1.28 kHz | >2.56 kHz | Side/mid | Onset/s range | 4 s chroma pairs >0.97 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Embers (v4, 0-140 s) | -36.2 dB | 8.0 dB | 7.4 % | 44.8 % | 6.5 % | 2.1 % | -7.5 dB | 0.1-7.9 | high (music-box intro recurs) |
| 2 Hearth | -35.8 dB | 4.5 dB | 6.2 % | 51.4 % | 5.6 % | 2.0 % | -7.7 dB | 1.0-9.1 | 24 |
| 3 Noel | -35.1 dB | 6.7 dB | 6.3 % | 37.1 % | 10.4 % | 3.6 % | -7.6 dB | 0.6-7.8 | 12 |
| 4 Window | -36.4 dB | 5.3 dB | 6.9 % | 48.3 % | 5.1 % | 1.9 % | -7.7 dB | 0.8-10.0 | 8 |
| 5 Bells | -35.9 dB | 5.8 dB | 5.7 % | 46.6 % | 6.2 % | 2.2 % | -7.6 dB | 0.8-11.1 | 65 |

Method: mono mix, 8 s RMS windows, STFT (4096/1024) band shares, spectral-flux onset peaks, 12-bin chroma per 4 s
compared by cosine similarity for non-adjacent pairs. Region 5's chroma is dominated by B-flat (25 % of all
pitch-class energy; the ostinato), and it has 65 near-identical 4 s pairs against 8-24 in Regions 2-4. That is
measured block repetition. The "lead prominence" proxy (peak over mean in 400-2000 Hz) is 15-18 dB in every window
of every region. The melody neither steps forward nor recedes, and no window shows a solo. This proxy is crude.

Block timings used below (0.878 s per beat):
R2: intro 0-14 s, wenceslas 14-77, tannenbaum 77-122, interlude 122-150, wenceslas2 150-213, tannenbaum2 213-258,
coda 258-300. R3: intro 0-21, noel 21-87, hark 87-157, interlude 157-178, noel2 178-244, hark2 244-286, coda 286-300.
R4: intro 0-21, wish1 21-53, wish2 53-84, interlude 84-119, jolly1 119-176, jolly2 176-232, wish3 232-263, outro
263-291. R5: intro 0-21, bells1 21-63, bells2 63-105, interlude 105-133, dingdong1 133-190, dingdong2 190-246, bells3
246-277, outro 277-291.

## Scores

Scale 0-10, where 10 meets the user's bar. "MIDI symptoms" scores the absence of symptoms (10 = none).

| Criterion | R1 Embers | R2 Hearth | R3 Noel | R4 Window | R5 Bells |
| --- | --- | --- | --- | --- | --- |
| Christmas identity / recognisability | 8 | 7 | 8 | 7 | 6 |
| Melodic shaping and phrasing | 5 | 3 | 4 | 3 | 4 |
| Harmonic sophistication / voice leading | 6 | 5 | 5 | 6 | 5 |
| Counterpoint (independent, singable, correctly led lines) | 2 | 2 | 2 | 2 | 3 |
| Orchestration and SID instrumentation | 6 | 4 | 3 | 3 | 4 |
| Texture and pacing | 6 | 4 | 5 | 4 | 3 |
| Transitions in/out | 4 | 5 | 6 | 5 | 5 |
| MIDI symptoms (10 = none) | 5 | 3 | 4 | 3 | 3 |
| Flight and wonder | 5 | 3 | 5 | 3 | 4 |
| Assigned character (ROADMAP table) | 7 (piano bar) | 2 (deep bass) | 2 (orchestral) | 3 (piano bar) | 2 (sublime) |
| Contrast within region | 5 | 3 | 5 | 4 | 3 |
| Contrast with neighbours | 4 | 2 | 3 | 2 | 2 |
| SID showcase (range of techniques) | 4 | 3 | 3 | 3 | 4 |
| Kitsch / cliché avoidance | 5 | 5 | 4 | 3 | 4 |

## Region 1, Embers (D-flat, approved v4; character: intimate piano bar, keep)

The user approved this region as "much better", so the fixes here are deliberately small. The approval was relative
to v1-v3, however, and the region still carries symptoms that the later verdicts ("too generic") apply to.

Problems:

- **jingle, bars 1-16:** Jingle Bells chorus in plain hymnal rhythm, an octave down (F4) on `chiplead`. At 68 BPM
  this is a slow ballad statement of a tune whose identity is its bounce. The `percR` shaker
  `"z:0.5 z:0.5 r:0.5 z:0.5"` runs unchanged for all 16 bars: the sleigh-bell cliché. It is also the onset peak of
  the region (7.9/s at 64-72 s).
- **deck, bars 1-16:** Deck the Halls is heard once only, which breaks the brief's "each carol at least twice".
  RMS is flat at -34 to -36 dB for 56 s, and the brushes `"r:1 w:1 r:1 w:1"` are a fixed backbeat for 16 bars.
  The `vib` Jingle Bells answers (bars 8 and 16) are the only call and response.
- **End of region:** `OUTRO_PROG` is defined and never used. The region ends at the end of deck on Dbmaj9, at
  medium density (dyn 5-7), and Region 2 begins straight away with another arpeggio intro on Dbmaj7#11. There is
  no breath and no pivot. It is the weakest join of the five.
- **Counterpoint:** `lead2 = guide_line(DECK_PROG)` is a two-beat chorale under the wind. It doubles pads.

Fixes, ranked by impact:

1. Add a 4-bar `embers-outro` on `OUTRO_PROG[:16 beats]`. Keys at dyn 5→3, pads out, bass Db1 sustained
   (octave 1). A solo `vib` plays the Deck cadence `"C5:1 Bb4:1 Ab4:2"`, then rests 2 bars. The last chord is
   Gbmaj7#11/Db, so Region 2's Dbmaj7#11 enters as a colour change, not a restart.
2. jingle: thin the shaker to bars 9-14 only, with the pattern `"r:1 z:0.5 r:0.5 r:1 z:0.5 r:0.5"` (one stroke
   per two beats). Push bars 13-16 of the lead late by an eighth on each "F5:1 F5:1 F5:2" cell (lay-back) to
   break the grid.
3. deck: keep the wind, but in bars 9-12 hand "Fa la la" (the eighth runs `Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5`) to
   `vib` and `bellR` alternately (left/right antiphony), so the second strain answers itself.

## Region 2, Hearth (A-flat; character: comforting, very deep bass line)

Problems:

- **Character missing (score 2).** Bass is `two_feel(...)` in every carol block: G1-F#2, root-fifth-approach, on
  `upright` (ADSR 1,9,6,3, a decaying pluck). That is a jazz two-feel, not a "very deep" comforting floor. Region 2
  has less energy below 80 Hz (6.2 %) than Region 1 (7.4 %) or Region 4 (6.9 %). The pads are the default
  `pwmpad` in F3-F4, mid-register and filtered at 1800 Hz. They warm nothing below middle C.
- **wenceslas, bars 1-17:** the clarinet (`wind`, reed through 1100 Hz) states Wenceslas in Ab4 in square
  quarters for 17 bars. The notes admit it "can feel stately". The `arp_pair` guitars (Eb3-Ab4) and `arp_keys`
  (Ab3-Eb5) sit on top of the clarinet's register, and the region has 51 % of its energy in 160-640 Hz, the most
  crowded of all five regions.
- **wenceslas2, bars 1-17:** the same tune, same key, same octave (Ab4), same rhythm. It is handed lead → brass →
  bells+vib → lead. Bars 25-32 of `GKW_PROG2` (beats 48-64) are identical to `GKW_PROG` except Bbm7 for Bbm9, so
  the cadence line is harmonised the same way both times. The vib+bellL octave doubling of line 3 at b32 is
  another music box.
- **tannenbaum / tannenbaum2:** the A section is heard 5 times in about 90 s (A A B A, then A A B A with A on
  bells, clarinet and lead). The 4 s chroma pair at 84 s / 116 s has 0.997 similarity: the two A phrases in
  tannenbaum are acoustically identical. TB_PROG2 is a reordering of TB_PROG's chords.
- **Counterpoint:** vib `guide_line` in wenceslas bars 9-16 and lead2 `guide_line` in wenceslas2 are one note per
  chord. The interlude dialogue (vib Wenceslas fragment, clarinet Tannenbaum fragment) alternates the carols and
  never combines them.
- **Dynamics:** the narrowest range of the five (p90-p10 4.5 dB). There is no section that is actually quiet, so
  nothing is comforting by contrast.
- **Transition out (hearth-coda, bars 11-12):** Dbmaj7#11 → C9 with the snow motif in F. The modulation is good
  (bVI to V of F), but it is the formula again.

Fixes, ranked by impact:

1. **Deep bass (character).** Add `INSTRUMENTS["r02_sub"] = {"waveform": "triangle", "adsr": [6, 0, 15, 10],
   "legato": True, "hard_restart": {"frames": 0}, "filtertable": [{"cutoff": "700Hz", "resonance": 2,
   "type": "lowpass"}]}`. Replace `two_feel` in wenceslas, tannenbaum and hearth-coda with hand-written
   octave-1 lines of whole and half notes. In wenceslas, for example: `Ab1:8 Db1:4 Eb1:4 | Ab1:8 Db1:8 |
   F1:4 Bb1:4 Eb1:8 | Db1:4 Eb1:4 Ab1:8`, one tone per two bars, moving by step or fourth, with `b.dyn("bass",
   ...)` at 11-13. In tannenbaum use a dotted-half pedal per bar in octave 1 (`Ab1:3`, `F1:3`, `Bb1:3` ...).
   Keep the walking `upright` only for the interlude, as a deliberate lift.
2. **Warm, low pads.** In all carol blocks, `pads(..., lo="Ab2", hi="Ab3")` with `b.line(PADS[k], ..., inst=
   "strings")`, or a new `r02_warm` pulse pad (pulse_width 0.5, PWM ±2 over 200 frames, cutoff 900 Hz). Drop
   `arp_pair` in wenceslas entirely and keep `arp_keys` at n=3 with `lo="Ab4", hi="Eb6"`, speeds (3, 4). That
   clears 160-640 Hz for the clarinet.
3. **Recompose wenceslas2 instead of re-dressing it.** Put the tune in 3/4 as a lilting waltz (meter="3/4"; each
   quarter pair becomes dotted-quarter + eighth: `Ab4:1.5 Ab4:0.5 Ab4:1 Bb4:1.5 Ab4:0.5 Ab4:1 Eb4:3` ...). Give it
   to `lead2` (vox) in its warm lower octave with portamento. Reharmonise the last line differently from
   wenceslas: `Db/Eb:2 Eb7b9:2 Fm9:2 Bbm7/Eb:2 Gbmaj9:2 Fm7:2 Bbm9:2 Eb7sus4:2 Ab:4`. That way the second
   statement is a different piece of music, not the same piece with new instruments.
4. **Real counterpoint in wenceslas bars 9-16.** Replace the vib `guide_line` with a written line in eighths and
   quarters moving against the tune: when the clarinet holds (Eb4:2, Ab4:2) the vib moves in eighths, and when the
   clarinet moves the vib holds. Imitate the head "Ab Ab Ab Bb" two beats late a fifth above (`Eb5 Eb5 Eb5 F5`) in
   bars 9-10. That is a canon at the fifth and the half bar, and it fits the Ab69 / Fm9 harmony.
5. **One true quiet section.** In tannenbaum bars 1-8 (first A A), reduce to bass sub-pedal + `lead2` + one slow
   `arp_keys` voice (n=2) at dyn 4-5. Bring pads and sparkle in only at the B section (bar 10). This adds about
   8 dB of contrast.
6. Cut the bells octave doubling in wenceslas2 (b32-48). Let `vib` alone take line 3 with `bellL` silent.

## Region 3, Noel (F; character: orchestral, string/brass/woodwind choirs, antiphonal)

Problems:

- **Character missing (score 2).** The texture is `arp_pair` guitars + `arp_keys` shimmer + `pwmpad` + one solo
  melody. The `strings` instrument in `instruments.py` is never used. There is never more than one brass voice and
  one wind voice, so there are no choirs. The left/right antiphony is accidental: `wind` and `lead2` are left,
  `brass` and `vib` are right, but they never answer each other phrase by phrase in the same register.
- **noel, bars 1-25 and noel2, bars 1-25:** the verse phrase (7 bars) is stated plainly four times (flute, voice,
  music box, flugelhorn) and the refrain twice (lead, lead). That is six plain statements of nearly the same 8-bar
  phrase in about 130 s. All are in the same octave and rhythm. In noel2 the refrain harmony (`Gm9 F69 Bbmaj9 C9
  Dm7 Bbmaj7#11 C9sus4 F69`) shares its last five chords with noel's `NOEL_R`.
- **noel2, bars 1-8:** "music box" (bells and vib in octaves over a high arpeggio). This is the third music box in
  three regions.
- **hark, bars 1-8:** flugelhorn alone on Hark's opening in the low register: a fanfare softened by register.
  **hark2, bars 5-12:** lead and flugelhorn in octaves on "Hark! the herald angels sing", plus brushes, ostinato
  and sparkle, with keys at dyn 10. This is the obvious fanfare climax the user calls kitsch.
- **Melodic shaping:** Hark is quarter notes throughout. The `guide_line` on the clarinet (hark bars 9-20) and the
  voice (hark2) are again one note per two beats.
- **Positives:** Region 3 is the only region that reaches upward. The lead an octave up in hark bars 13-20 lifts
  the centroid to about 1.05 kHz at 128-152 s, and 10.4 % of energy is above 1.28 kHz. The C9 → F intro and the
  F13 coda are the best-voiced transitions of the five.

Fixes, ranked by impact:

1. **Make it an orchestra.** Remove `arp_pair` and `arp_keys` from noel and hark entirely (keep `sparkle` only,
   n=3, Db5-Ab6, as "harp"). Set `pads(..., lo="C3", hi="C5")` with `inst="strings"` on padL1-3 so padR1-3 (socket
   SID 9) give a detuned second desk. Write the string inner voices by hand in noel bars 18-25 (refrain): a
   descending alto line `A4:3 G4:3 F4:3 E4:3 D4:3 D4:3 E4:3 F4:3` against the rising tune, instead of
   `voice_progression` voicings.
2. **Antiphonal choirs in hark.** Left choir: `wind` (inst `brass`), `lead2` (inst `brass`), `pluckL2` (inst
   `strings`). Right choir: `brass`, `vib` (inst `brass`), `pluckR2` (inst `strings`). Hark bars 1-4 go to the left
   choir in three-part close harmony (tune, a third below, root below). Bars 5-8 go to the right choir. Bars 9-12
   ("Joyful all ye nations") alternate bar by bar L/R. Bars 13-20 have both choirs plus strings. Use real
   harmony parts, not doublings: e.g. under `C5 C5 C5 F4` the inner voices are `A4 A4 Bb4 C4` / `F4 F4 D4 A3`.
3. **Kill the fanfare climax in hark2.** Drop the lead+brass octave doubling. Put the tune in the strings (padL3,
   legato, dyn 11), with flugelhorn and clarinet answering the ends of phrases with a two-note sigh ("Bb4 A4") on
   the left and right. Raise the climax by register (sparkle to Ab6, pads opening to `fcurve sid8 (8, 400)`), not
   by doubling. Remove the brushes from hark2 (orchestras do not brush).
4. **Refrain reharmonisation in noel2.** Use a descending chromatic bass under "Noel, Noel": `Fmaj7:3 Fmaj7/E:3 Dm9:3 Dm9/C:3 Bbmaj7:3 Bbm6:3 F/C:3 C7sus4:2 C7:1`, with the iv-minor Bbm6 under
   "born is the King". Keep the verse 1 statement thin (flute + strings only) and rescore verse 2 for horn (brass)
   with `strings` sustaining, so the four verse statements get four different textures and not one texture with
   four different soloists.
5. **Replace the noel2 music box** with a solo `flute` (inst flute on `wind`) over sustained divisi strings
   (pads in C4-A4, dyn 4). The flute's breath chiff is a better "intimate orchestral" colour than a third bell
   texture.

## Region 4, Window (B-flat; character: quiet piano bar, electric piano, brushes, walking upright bass, jazz voicings)

Problems:

- **Character missing (score 3).** The `ep` instrument exists in `instruments.py` and is never used. The keys are
  `arp_keys` (`shimmer`) in every block. The bass is `two_feel`, which is never a walking bass. Brushes appear in
  wish2 as `"r:1 w:1 w:1"` (every beat 2 and 3 for 12 bars), and in jolly2 `percL` brushes are layered with a
  `percR` shaker in continuous eighths for 16 bars. On top of that come guitars (`arp_pair`, `ostinato`), bells and
  a music box. That is not a quiet piano bar. It is the same Christmas-pop texture as Regions 2, 3 and 5.
- **Melody:** We Wish at 68 BPM is "a slow waltz" (notes). Jolly Old St Nicholas is the squarest melody in the
  cycle: 48 quarter notes and 4 whole notes in 16 bars. Lines 1 and 3 are identical, so line 1 is heard 4 times
  across jolly1/jolly2 plus once more in w-outro bars 1-2. The transcription of line 2 ("Don't you tell a single
  soul, what I'm going to say") has 12 notes for a 13-syllable line, and lines 2/4 are a transposed copy of line 1's
  rhythm. Verify it against a published lead sheet before keeping it.
- **jolly2:** the tune is an octave lower on reed then brass (D4-G4), which puts it inside the pads (Bb3-Bb4) and
  the `arp_pair` guitars (Db3-Ab4). The region's 160-640 Hz share is 48 %. The `bellL` answers in the long notes
  are the best idea in the region, but they are another bell layer.
- **wish3:** WISH_PROG is used again unchanged (it is wish1's harmony). Bells in octaves (music box), then the lead
  with `lead2` doubling an octave below. This is the third plain statement of the same 8 bars.
- **Onset peaks** at 72-96 s (wish2) and 152-176 s (jolly1 second half), at 9-10 onsets/s. A quiet piano bar should
  peak around 4.
- **Harmony:** the strongest of the five on paper. JOLLY_PROG2 has a descending bass Bb-A-G-F, Ebm6 (iv) and
  Dbmaj7#11 (bVI). It is voiced by the nearest-voicing search and drowned by the arpeggios, so the jazz voicings
  never sound as voicings.
- **Transition out:** D9sus4 → D7sus4 for G minor. A sus chord into a minor tonic without the F# leading tone gives
  a weak pull. That may be intended, but D7b9 (F#, Eb) on the last two beats would make the arrival in G minor
  dark and inevitable.

Fixes, ranked by impact:

1. **Make it a piano trio.** In wish1, jolly1 and jolly2, remove `arp_keys`, `arp_pair`, `ostinato`, `sparkle` and
   the bells. Comp with `rolled_keys` directly (it is imported in kit) and `inst="ep"`:
   `lines, _ = rolled_keys(P, prog, rhythms, 4, "D3", "A4", roll=1, spread=1, unit=F(1))`, then
   `b.line(KEYS[k], ln, inst="ep")`. Use Charleston and anticipated comping rhythms per chord, e.g. `"x:1.5 x:2.5"`
   or `"r:0.5 x:1 r:1 x:1.5"`, varied every 2 bars. Use rootless voicings (3-7-9-13; leave the root to the bass).
2. **Walking upright bass.** Write quarter-note walks in octave 1-2 for jolly1/jolly2 (chord tone on 1, scale or
   chromatic approach on 4), e.g. over `Bbmaj9:4 F9sus4:4`: `Bb1 D2 F2 E2 | F1 A1 C2 B1`. Keep `upright`. Bars
   1-4 of jolly1 in two-feel, walking from bar 5: the band "settles in".
3. **Brushes only.** `percL` "w" swish patterns `"w:1 r:1 w:1 r:1"` at dyn 2-3 plus `percR` as a soft "t" rim on
   beat 4 every second bar. Delete the shaker eighths in jolly1 and jolly2.
4. **Rephrase Jolly as a jazz ballad melody.** Keep the pitches, but swing and displace them. Line 1:
   `D5:0.75 D5:0.25 D5:1 D5:0.5 C5:1.5 r:0.5 C5:0.5 C5:3` (anticipations, a held note, a breath). Give it to the
   `vib` (the piano-bar vibraphone) with the EP comping. In jolly2 give line 3 to the EP's top voice alone (a piano
   solo chorus, the bar pianist playing the tune) while the bass walks and the vib rests. Use the `lead` only for
   line 4.
5. **wish3:** use a new harmony and no music box. Play it as a solo EP chorus (keysL1+keysR1 in octaves with
   `inst="ep"`), tune in the top voice, with stride left hand on `pluckL1` (inst `ep`) octave 2-3 on beat 1 and
   chords on 2-3. Reharm: `Bb6:3 Bdim7:3 Cm7:3 Ebm6:3 Bb/D:3 Db7:3 Cm7:2 F7b9:1 Bb6:3`.
6. Verify and correct the Jolly line 2 transcription. If it is uncertain, replace Jolly with Up on the Housetop
   or Jingle Bells' verse, which the region already alludes to.

## Region 5, Bells (G minor to B-flat; character: spherical and sublime)

Problems:

- **Character inverted (score 2).** This is the busiest region of the five. bells2 runs `arp_keys` at speeds (1, 2)
  (50 Hz and 25 Hz chord buzz), `sparkle`, the ostinato on nylon, the ostinato again on bells an octave up, the
  vib upper voice, the lead, a guide-tone `lead2`, pads, roots in the bass and a shaker. That gives 10.8-11.1
  onsets/s at 88-104 s. dingdong1 and dingdong2 add guitars and brushes. Only 2.2 % of energy is above 2.56 kHz,
  and the stereo width is the same as everywhere else. "Spherical and sublime" means space, height, slow motion
  and echo. This region is a dense middle-register ostinato.
- **Repetition:** the 4-note cell `OST` runs on `pluckL1` for 16 + 16 + 8 bars and on `bellL` for 7 + 8 + 16 + 12
  bars, plus 10 bars on vib and 10 on bellR. The chroma confirms it: B-flat holds 25 % of pitch energy, the region
  has 65 near-identical 4 s pairs, and the intro (16 s) matches bells3 (268 s) at 0.995. The ostinato is the
  carol's identity, but at 68 BPM on the same instrument in the same octave for minutes it becomes wallpaper.
- **Carol of the Bells is only half quoted.** The notes admit the later lines were left out. Without the
  descending answer phrase and the "ding dong" low bell figure, many listeners will hear an ostinato, not the
  carol. Its recognisability is 6 at best.
- **bells2, bars 9-16:** the lead "D5:3 C5:3 D5:3 Bb4:3 G5:3 F5:3 Eb5:3 D5:3" is the upper voice in augmentation.
  It is good in principle, but it is in the same register as the bells' ostinato (Bb5 A5 Bb5 G5 one octave above,
  vib at D5).
- **Ding Dong:** in dingdong1 and dingdong2 the verse is stated four times plainly, in quarters and eighths, at
  the same pitch level. The Gloria melisma is twice identical (lead in both blocks; voice doubling an octave
  below in dingdong2). `DD2_R` is `DDR_PROG` with two slash chords changed. The Gloria transcription is
  "from memory" according to the notes; check it.
- **Transition in (b-intro):** after Region 4's D7sus4, the snow motif plays in B-flat (`C6 G5 A5`) over a G minor
  context. The A against Gm7 is harmless, but the motif's key contradicts the region's opening key for no
  musical reason.
- **Positives:** the 3-against-4 interlude (ostinato over 4/4 bars on the vib) and the ostinato under the Ding
  Dong verse in dingdong2 are the most intricate ideas in Regions 2-5. The minor-to-major opening in bells2
  (same four notes heard over Ebmaj9 / Bb69 / Cm9) is a real compositional idea.

Fixes, ranked by impact:

1. **Make it sublime: space, height, echo.** In bells1 and bells2, take the ostinato off `pluckL1` and the
   bells. Put it on the `lead` role in octave 6 (`octave(OST, 2)`), with a soft new instrument
   (`r05_glass`: triangle, ADSR [0, 9, 4, 11], vibrato depth 0.03), so the existing ping-pong echoes on keysL2
   (22 frames, left) and keysR2 (44 frames, right) turn every ostinato note into a three-point stereo halo. Pads
   `lo="D4", hi="D5"`, `inst="pwmpad"` with attack 11 and release 12, dyn 4-5, with a 16-bar `fcurve` on sid8 from
   -300 to +450 and back (one slow swell per block, not per 4 bars). Bass on octave-1 dotted-half pedals only
   (G1, then Eb1, then C1), dyn 8. Delete the shaker in bells2, `arp_pair`/`ostinato` and brushes in both Ding Dong
   blocks, and use `arp_keys` speeds of at least (3, 4), never (1, 2).
2. **Ring-modulated bells (SID showcase).** Add `INSTRUMENTS["r05_ringbell"] = {"waveform": "triangle",
   "adsr": [0, 10, 0, 11], "hard_restart": {"frames": 0}, "ring": True, "wavetable": [{"wave": "tri", "ring": True,
   "note": "+12"}, {"wave": "tri", "ring": True}], "source_note": "+15"}` (try "+15" or "+3" for the minor-third
   hum colour of real church bells, and "+12" for a clean harmonic bell; this needs listening). Use it on `bellL`
   and `bellR` for the Carol of the Bells upper voice and the snow motif. The source oscillator is the preceding
   voice on the same SID: `pluckL1` for bellL (sid2) and `pluckR1` for bellR (sid6). Those roles must rest while
   the ring bell sounds, which fix 1 already does.
3. **Quote the whole carol.** After bells1 bar 8, add the descending answer phrase over the ostinato (in G minor,
   descending stepwise from D5 in quarter notes over 4 bars, then the "ding dong" low bell figure in octave 3 on
   the brass, `G3:1.5 D3:1.5` per bar). Check it note by note against a published score first. Without it the
   region's identity rests on four notes.
4. **Ding Dong as a sublime chorale, not a march.** dingdong1: the verse on `lead2` (vox) in octave 5 at dyn 9,
   with long portamento; the vib echoes each half-phrase two beats later an octave higher (canon at two beats).
   dingdong2: the Gloria melisma passed note-group by note-group L→R→L (wind → brass → wind → brass, one bar each)
   so it circles the stereo field: that is the "spherical" gesture. Then the final "Hosanna in excelsis" alone on
   the ring bells over a held Ebmaj9/Bb pad. Remove the lead+voice octave doubling.
5. **Thin the ostinato's presence.** Over the whole region, let the ostinato drop out for at least 2 bars in every
   8 (rests in `rep()`), and change its octave and instrument per block: octave 6 glass (bells1), ring bell octave 5
   (bells2), vib octave 4 against 4/4 (interlude), pizzicato `nylon` octave 3 under dingdong2's verse only, and
   high ring bell alone (bells3). That is five colours instead of one.
6. b-intro: play the snow motif in G minor (`Bb5:0.5 F5:0.5 G5`), matching the region's first chord.

## Contrast between neighbouring regions

Measured contrast today is close to zero: ±0.7 dB median loudness, ±0.2 dB stereo width, and 5.7-7.4 % sub-bass
and 1.9-3.6 % top band in every region. The table below is the contrast plan the character brief implies, in
kit terms.

| Join | Now | Required change |
| --- | --- | --- |
| R1 → R2 | piano-bar arps → piano-bar arps | R1 thins to EP + bass; R2 opens with an octave-1 sub pedal and low strings, no arpeggio for the first 4 bars. Density down, register down. |
| R2 → R3 | same template | R2 ends low and warm (Db1 → C1 pedal); R3 opens with high divisi strings and harp sparkle, no bass for 2 bars. Register up, width up (padR doubling on). |
| R3 → R4 | orchestral climax (hark2) → arps | R3's coda reduces from tutti to solo flute; R4 opens with the EP trio alone, dry, mono-ish (EP left and right in octaves, no echo). Space down, timbre change from bowed to struck. |
| R4 → R5 | trio → busy bells | R4 ends dry and intimate on the EP; R5 opens with the ring bell and echoes alone in octave 6, pads swelling from silence. Width and height at maximum. |
| R5 → R6 | sublime → (R6, deep bass) | R5 must end high and floating, so R6's deep bass arrives as a floor. |

Within each region, plan one passage at least 10 dB under the region's median and one passage about 6 dB above
it, and at least one 8-bar span with no arpeggio layer.

## Kitsch and cliché list (with the tasteful alternative)

| Cliché | Where | Alternative |
| --- | --- | --- |
| Sleigh-bell shaker on every beat / eighth | R1 jingle bars 1-16 (`percR` eighths); R4 jolly1 bars 9-16 and jolly2 bars 1-16 (`percR` eighths with brushes); R5 bells2 bars 9-16 and dingdong2 bars 9-16 | Shaker only as a 2-4 bar gesture at phrase joins (e.g. a `z:0.25` roll over the last beat of a phrase), or a single filtered noise swish (`w`) per 2 bars. Never under a whole block. |
| Sugary parallel octaves/thirds doubling the tune | R3 hark2 bars 5-12 (lead+brass octaves); R4 wish3 bars 7-12 (lead + lead2 octave below); R5 dingdong2 bars 9-14 (lead + lead2 octave below); R2 wenceslas2 b32 and R3 noel2 bars 1-8 (bells+vib octaves) | One voice on the tune; the second voice in contrary motion or in canon (two beats late, a fifth or octave away). |
| Predictable lifts | No truck-driver key changes. But every region ends on a two-bar V pivot with the snow motif on the bells (R2 coda, R3 coda, R4 outro, R5 outro). | Vary the mechanism: common-tone pivot held over a bass move (R2 → R3: hold C in the strings while the bass goes Db1 → C1, no snow motif); a deceptive move (R3 → R4: F13 → Gm9 → Bb/D); a dissolve into the next region's first sound (R4 → R5: EP fades, ring bell already sounding). Use the snow motif at two joins of the five, not four. |
| Music-box overuse | R1 intro; R2 wenceslas2 b32-48, tannenbaum2 bars 1-4; R3 noel2 bars 1-8; R4 w-interlude (JB on vib), wish3 bars 1-6; R5 bells3 "glowing music box"; bells doubling the ostinato throughout R5. Bell-class timbres appear in every block of Regions 2-5. | Keep the music box as R1's and R10's frame only. In R2-R5 use bells only for specific events (the snow motif at the two chosen joins, the ring-bell upper voice in R5). |
| A carol stated plainly twice in the same dress | Wenceslas (R2 wenceslas, wenceslas2: same key, octave, rhythm; last line same harmony); Tannenbaum A x5; First Noel verse x4 and refrain x2 (R3); We Wish x3 with wish1 = wish3 harmony (R4); Jolly line 1 x5; Ding Dong verse x4 and Gloria x2 (R5) | Each second statement changes at least two of: meter (4/4 ↔ 3/4), rhythm (lilt, anticipation, augmentation), register (an octave or more), key (a third away), texture (solo vs tutti), and is harmonised differently in its cadence bars. |
| Obvious fanfares | R3 hark bars 1-8 (solo flugelhorn), hark2 bars 5-12 (octave brass climax); R5 dingdong2 bars 1-4 (brass verse) | Hark in strings with horn answers, climax by register and filter opening; Ding Dong verse on the voice. |
| Greeting-card cadences | Nearly every phrase ends on a held 6/9 (Ab69:4 in GKW_PROG/GKW_PROG2/CODA_PROG, F69:3 at every Noel phrase end, Bb69:3 in WISH_PROG, Bb69:4 in JOLLY_PROG, Bb69:2 in DDR_PROG), preceded by V13sus4 → V9: the smooth-jazz formula, about 30 times in Regions 2-5. | Vary the arrivals: plain major triad with an added 9 only in the melody voice; I over the 5th (Ab/Eb) to keep moving; deceptive vi; plagal iv-minor → I (Dbm6 → Ab, already present once in R4); and let some cadences land on a unison melody note with the harmony arriving a beat later. |

## SID showcase: what is unused and where it belongs

None of the techniques below appears in Regions 1-5 today. Each proposal fits the calm Christmas mood.

1. **Ring-modulated church bells** (R5, also R3's coda): `r05_ringbell` as above. This is the signature sound for
   Carol of the Bells and Ding Dong.
2. **Hard-sync "silver" lead** for a single climactic phrase (R3, the last Noel refrain; or R5's final "Hosanna"):
   an instrument with `sync: True` and `source_note: "-12"` (see `metal_sync.yaml` lead), with the source pitch
   gliding slowly (vibrato depth 0.3, delay 30) so the formant sweeps. Use it once per region at most: it is a
   spotlight, not a texture.
3. **Resonant filter swells** (R5 pads, R3 strings): `filtertable` resonance 10-12 on a low-pass pad, with a
   16-bar `fcurve` sweep of ±400. That gives the slow "breathing" vowel sweep of classic SID ambience. Resonance is
   2-6 everywhere today.
4. **Noise textures** (R5 intro and the R4 → R5 join): a "snowfall / wind" layer on `atmos` (socket SID 10, so it
   is optional), noise through a band-pass with slowly moving cutoff, dyn 2-3, 8-16 bars. This matches the picture
   (snow in the window) without kitsch.
5. **Wavetable leads with articulation** (R2 voice, R4 vib): a 2-3 step wavetable attack (pulse 1 frame, triangle
   body, slight `note: "+12"` for 1 frame) and pulse-table widening on long notes, so held melody notes evolve
   instead of sitting.
6. **Hard-restart percussion that is musical** (R4 only): a soft rim / brush built from `hard_restart` + noise at
   very low level as the piano-bar drummer. It is already in the kit (`rim`, `brush`) and unused in R4.
7. **Multi-SID stereo as a gesture** (R5): the Gloria melisma circling L-R across sid2 / sid6 (fix R5-4); the
   echo SID 10 at 0.3 volume on the voice is already set but under-exploited. Turn the echo volume up in R5 (an
   override in the region module via `S.voice_opts("echo", echo={..., "volume": 0.5, "delay": 66})`, if per-region
   overrides are possible; otherwise request a kit hook).
8. **The classic 50 Hz chord arpeggio** (speeds 1, 2) is a SID trademark. Use it once, deliberately, as a single
   bright 4-bar moment (e.g. R4's last chord before the R5 join, or a single bell-like "sparkle burst"), not as the
   constant bed of bells2, bells3 and wish3.

## What each SID does, and whether the counterpoint is real

The user requires that all ten SIDs serve a purpose ("harmonies, a huge stereo orchestra, or many intricate,
independent contrasting or complementary layers", with mastery "attributed to the likes of Bach, Beethoven,
Mendelssohn"). The map below comes from building each region and measuring each role's sounding time (non-rest
beats as a share of the region). Roles marked "auto" are generated by `kit.py`'s `voice_opts`: keysL2/keysR2 echo
the `lead`, sid9 (padR1-3) is a detuned unison of the pads, and `echo` on sid10 echoes `lead2`.

| SID (pan) | Voices | R1 | R2 | R3 | R4 | R5 | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (L) | keysL1 arp, keysL2 auto echo of lead, keysL3 sparkle | 100 / echo / 40 | 100 / echo / 56 | 100 / echo / 66 | 100 / echo / 30 | 89 / echo / 41 | Arpeggio bed. keysL1 plays the same voicing as keysR1, in reversed note order at a different speed. |
| 5 (R) | keysR1, keysR2 auto echo, keysR3 | mirror of SID 1 | mirror | mirror | mirror | mirror | **Doubling.** SIDs 1 and 5 are one chord split into two speeds. This gives width, but no independent musical content. |
| 2 (L) | pluckL1, bellL, wind | 20 / 10 / 40 | 11 / 12 / 29 | 14 / 15 / 25 | 15 / 14 / 17 | 46 / 41 / 4 | Melody relay (wind) and bells. Mostly idle. |
| 3 (L) | pluckL2, percL, lead2 | 0 / brushes / 40 | 19 / few / 44 | 18 / few / 33 | 26 / few / 61 | 14 / few / 35 | lead2 is either the melody relay or a `guide_line` chorale. |
| 4 (C) | bass, kick, lead | 80 / 0 / 40 | 99 / 0 / 14 | 100 / 0 / 36 | 95 / 0 / 17 | 96 / 0 / 22 | The kick voice is never used in any region. The lead plays 14-40 % of the time. |
| 6 (R) | pluckR1, bellR, brass | 0 / 13 / 0 | 19 / 4 / 5 | 18 / 6 / 26 | 26 / 8 / 14 | 14 / 13 / 4 | **The most idle essential SID:** silent most of the time in every region, and completely silent apart from bellR (13 %) in R1. |
| 7 (R) | pluckR2, percR, vib | 20 / shaker / 5 | 10 / few / 25 | 14 / few / 21 | 15 / shaker / 19 | 9 / shaker / 33 | Answers and doubles (vib doubles bells or the tune). |
| 8 (C) | padL1-3 | 95 | 91 | 87 | 99 | 99 | Constant block-chord pad, 87-99 % of every region. It is the static layer the user hears as "MIDI". |
| 9 (C, socket) | padR1-3 auto unison | = SID 8 | = SID 8 | = SID 8 | = SID 8 | = SID 8 | **Pure doubling** throughout. |
| 10 (C, socket) | echo auto (lead2), atmos, spare | echo, - , - | echo, - , - | echo, - , - | echo, 5 %, - | echo, 5 %, - | **Echo only.** `atmos` sounds 5 % in R4/R5 and `spare` never sounds. |

Of 30 voices, about 12 carry independent material at any moment, and usually far fewer. The essential SIDs 2, 3,
6 and 7 are silent more than half the time. Typically the texture is one melody (passed from instrument to
instrument), one `guide_line` chorale, one mirrored arpeggio pair, one arpeggio-pair guitar line, a constant pad
and a bass. That is a pop arrangement with doublings, not a ten-SID orchestra.

**Counterpoint verdict: not real, in any region.**

- `guide_line` picks, for each chord, the third or seventh nearest the previous note. It changes note only when
  the chord changes (every 2-3 beats), so its rhythm is the harmonic rhythm. It has no melodic shape of its own
  (no climax, no direction, no cadence) and doubles the pads' guide tones. Nothing checks it for parallel fifths
  or octaves against the bass or the tune: `against=` only avoids unisons and semitones. It is not a singable line.
- Melodies are passed from one instrument to the next and almost never overlap. The few simultaneous lines
  (R5 dingdong2 ostinato under the Ding Dong verse; the R2 and R3 interlude fragments, which alternate) are
  juxtaposition, not counterpoint.
- No passage has two independent rhythmic lines in imitation. There is no canon, fugato, cantus firmus, invertible
  counterpoint or stretto in Regions 1-5.

**Every SID needs a defined job.** Proposed allocation, using the existing roles:

- SIDs 1 and 5: give them different material. Left: slow arpeggio in octave 4. Right: fast sparkle in octave 6,
  or the EP comping in R4. Never the same voicing mirrored.
- SIDs 2 and 6: the left and right wind/brass choirs (wind + bell + pluck on the left, brass + bell + pluck on
  the right), each with independent contrapuntal lines. These are the antiphonal partners.
- SIDs 3 and 7: the two inner contrapuntal voices (lead2 on the left, vib on the right), written lines with their
  own rhythm.
- SID 4: the bass plus the principal melody. Use the kick voice as a sub pedal (octave 1, triangle, sustained),
  so the bass voice can walk or move above it in R2 and R6.
- SID 8: strings written as three real voices with hand-led inner parts, not `voice_progression` block chords.
- SID 9: instead of the unison doubling, a second string desk an octave above playing a different inversion. If
  the doubling stays, it is acceptable only because the socket SIDs must stay optional.
- SID 10: the echo plus a real `atmos` layer (noise snowfall, high drone harmonics) in the sublime regions.

### Fugato, canon and cantus firmus on the carol subjects

These passages would turn the "relay of quotations" into composition. Each one names the block, voices and
subject. Every one must pass `tools/analyze_score.py` with no strong-beat clashes.

1. **R3, Mendelssohnian fugato on "Hark! the herald angels sing"** (Mendelssohn wrote the tune). Replace hark
   bars 1-8 with an 8-bar fugal exposition. The subject is HARK_1's first two bars `C4 F4 F4:1.5 E4:0.5 F4 A4 A4
   G4`, entering on SID 8 strings in octave 3. The tonal answer in C (`G4 C5 C5:1.5 B4:0.5 C5 E5 E5 D5`) follows
   on wind (SID 2, left) at bar 3. The subject returns on brass (SID 6, right) at bar 5, and the answer on lead2
   (SID 3) at bar 7. Each finished voice continues with a countersubject in eighths built from the descending
   "F E D C" figure. The tutti tune enters at hark bar 9 as the goal of the fugato. This is the single most
   astonishing change available in Regions 1-5, and it replaces the solo-flugelhorn fanfare.
2. **R2, canon on Good King Wenceslas.** GKW line 1 works as a canon at one bar, an octave below: `vib` (SID 7,
   right) leads in octave 5, and `lead2` (SID 3, left) follows one bar later in octave 4. The vertical intervals
   are mostly thirds, fourths and fifths over Ab | Ab(Eb) | Fm/Db | Eb-Ab. Use it in wenceslas2 lines 1-2 (b0-32)
   in place of the plain lead/brass relay, over the octave-1 sub bass. Line 3 moves to the strings while the two
   canonic voices continue with free counterpoint.
3. **R2, chorale prelude on O Tannenbaum (cantus firmus, after Bach's "Wachet auf").** In tannenbaum2, put the
   tune in augmentation (every value doubled, 22 beats per A phrase) as a cantus firmus on the strings (padL3,
   octave 4). Above it, two independent obbligato lines in eighths: vox (SID 3) and vib (SID 7), left and right,
   built from the Tannenbaum pickup figure `Eb Ab Ab Bb`. Below it, the octave-1 sub bass. A calm, warm, deep
   texture of exactly the kind the character brief describes.
4. **R4, the bar pianist plays a two-part invention on Jolly Old St Nicholas.** EP right hand (keysR1, `inst="ep"`)
   takes line 1. The EP left hand (keysL1, `inst="ep"`) imitates it one bar later two octaves lower, then both
   continue in free invertible counterpoint for line 2 and swap registers for line 3. Bass and brushes are tacet
   for those 8 bars. It is a private, witty Bach moment inside the piano-bar character.
5. **R4, quodlibet: Jolly Old St Nicholas against Jingle Bells.** Both are in B-flat and both open on D5
   repeated. JB chorus (`D5 D5 D5:2 | D5 D5 D5:2 | D5 F5 Bb4:1.5 C5:0.5 | D5:4`) fits against Jolly line 1
   (`D5 D5 D5 D5 | C5 C5 C5:2 | Bb4 Bb4 Bb4 Bb4 | D5:4`) over JOLLY_PROG bars 1-4 (Bbmaj9, F9sus4, Gm9-Ebmaj9,
   Bbmaj9/D-Bb13). The intervals are unison, a sixth/thirteenth, then thirds and sixths. Put Jolly on the vib
   (right) and Jingle Bells on the EP top voice (left), an octave apart, in jolly2. The cycle's leitmotif then
   becomes a contrapuntal partner rather than a decoration.
6. **R5, canon on the Ding Dong Gloria.** The melisma is a sequence that descends by a step per bar, so a canon
   one bar later at the lower fourth sounds in thirds and sixths with no parallel fifths. Leader: lead2 (SID 3,
   left), octave 5. Follower: brass (SID 6, right), a fourth lower and one bar later, in a contrasting timbre so the
   thirds do not turn sugary. Then hand the leader role to the right side for the second Gloria: a canon that
   circles the stereo field, which is the "spherical" gesture the character asks for.
7. **R5, Leontovych's own layering as the region's climax.** The original Shchedryk builds by stacking the ostinato
   at new pitch levels. In bells2 bars 9-16, stack four entries two bars apart: ostinato at G4 (SID 7 vib), at
   Bb4 (SID 3, its upper voice `D5 C5 D5 Bb4`), the descending answer phrase on SID 2, and the ring bell (SID 6) in
   octave 6. Each enters on a different SID and pan position, over the octave-1 pedal. This is the textbook use of
   all essential SIDs as independent layers, and it replaces the current stack of doubled ostinati.
8. **R3, cantus firmus combination.** In noel2's refrain, set the First Noel refrain (3/4) on the strings as the
   cantus firmus while the flute (SID 2) and vib (SID 7) play a two-voice imitation on the incipit `A4 G4 F4`
   (descending third), entering one bar apart. A quiet, intricate refrain instead of the third plain statement on
   the lead.

## Cross-region fixes, ranked by impact on the listener

| # | Fix | Regions | Kit terms |
| --- | --- | --- | --- |
| C1 | Implement the character per region: R2 octave-1 sustained sub bass + low warm pads; R3 strings/brass/wind choirs without keyboard arps; R4 EP trio with walking bass and brushes; R5 high ring bells, echoes and slow swells with a sparse texture. | 2-5 | `INSTRUMENTS["r02_sub"]`, `inst="strings"`, `rolled_keys(...)` + `inst="ep"`, `r05_ringbell`, hand-written octave-1 bass lines; remove `arp_pair`/`ostinato`/`arp_keys` where named. |
| C2 | Rewrite the four region intros so no two share a recipe. R2: sub pedal + low strings, no arps. R3: high strings + harp sparkle, no bass. R4: dry EP solo pickup. R5: ring bell and echo alone. | 2-5 | intro blocks |
| C3 | Every second statement of a carol changes meter or rhythm, register, texture and cadence harmony (list above). | 2-5 | wenceslas2, tannenbaum2, noel2, jolly2, wish3, dingdong2 |
| C4 | Clear the 160-640 Hz band: one accompaniment layer in the melody's octave at most; arps and sparkle above C5, pads below C4 or above the tune. | 2-5 | `lo=`/`hi=` on `arp_keys`, `pads`, `arp_pair` |
| C5 | Replace `guide_line` counter-melodies in at least one block per region with written lines: rhythmically complementary, with imitation (canon at two beats, a fifth up). | 2-5 | `b.line("vib"/"lead2", ...)` |
| C6 | Per-region dynamic plan: one ≥10 dB quiet passage and one climax by register/width rather than doubling. Vary the hairpin shape and peak position per block, not always bar 12 of 16. | 1-5 | `b.dyn`, `b.fcurve` |
| C7 | Cut sleigh-shaker carpets, music boxes, melodic octave doublings and the 6/9 cadence formula as listed. | 1-5 | `percR`, `bellL/R`, `lead2` doublings, cadence chords |
| C8 | Vary region joins; snow motif at two joins of five; R1 gets an outro. | 1-5 | coda/outro blocks, `OUTRO_PROG` in R1 |
| C9 | SID showcase moments: ring bells (R5), one sync lead spotlight (R3 or R5), resonant swells (R5), noise snowfall (R4 → R5), one deliberate 50 Hz arp burst. | 3-5 | instruments above |
| C10 | Verify the uncertain transcriptions (Jolly line 2, the Ding Dong Gloria and verse bar 4) and complete Carol of the Bells beyond the ostinato. | 4-5 | constants `JOLLY_L2`, `DDR`, `DDV`, new `COTB_ANSWER` |
| C11 | Give all ten SIDs independent jobs: un-mirror SIDs 1/5, use the idle SID 6 and the kick voice (sub pedal), write SID 8's string parts by hand, and add the fugato (R3), canons (R2, R5), chorale prelude (R2), invention and quodlibet (R4) listed above. | 2-5 | role allocation above |

Verification note: after these changes, rerun the same measurements on `build/cycle.wav`. A successful revision
shows neighbouring regions differing by at least 3 dB median RMS or 2 dB stereo width; R2 with clearly the most
sub-80 Hz energy; R5 with clearly the most above 2.56 kHz and the lowest onset density; and fewer than 20
near-identical 4 s chroma pairs in R5.
