# Recomposition plan (2026-12-05)

Answers `docs/briefs/recompose.md` (with its addition: every region its own style and instruments) and weighs
`docs/briefs/recompose-consult.md`. Written before any region is recomposed.

## Research notes

**SIDWave 0.11.0 / language 1.6** (`../sidwave/sidwave/data/sound/sidwave.md`, chapters 1.5 and 1.6, CHANGELOG).
What the pipeline can use safely:

- Chord arpeggio entries `{chord, arp, speed, inst}`: up to 32 offsets from -48 to +48 semitones, any number of
  calls per step. With 1 call per step a chord becomes one timbre; with 2-4 calls it shimmers; with a quarter of
  the frames per beat (e.g. 11 at 44 frames per beat) the same entry is a sixteenth-note broken-chord figure on one
  gate, and with half a beat an eighth-note accompaniment. An entry restarts at every chord, so the figure always
  starts on the beat. The `inst` key lets every arpeggio choose its timbre (added to `tools/arrange.py` today).
- Instrument wavetables: noise/pulse/saw/triangle attack programs, drum programs on melodic voices, octave or
  fifth flips, mordents and trills (looping note offsets), ring and sync bits per step. The fidelity oracle
  (`tools/render_fidelity.py`) now accepts the pitches and waveforms a wavetable selects; before, any table step
  that lasted longer than 8 frames counted as a wrong note.
- Pulse tables with loops (PWM as breath), filter tables with `add` steps (per-note filter envelopes) on the eight
  filter owners: SID 1 (all three channels, owner keysL1), SID 5 (all, keysR1), SID 8 (all, padL1), SID 2 channel
  3 (wind), SID 6 channel 3 (brass), SID 4 channel 1 (bass). Section cutoff ramps per SID (`fcurve`).
- Vibrato with delay and fade (depth at most 0.3 semitone: the oracle allows 0.6), portamento and `slide` fx of at
  most 6-8 calls (longer glides read as wrong pitches in the oracle).
- Echo and unison voices (global per voice): the lead (SID 4) has ping-pong echoes on SID 1 and SID 5 channel 2,
  lead2 an echo on socket SID 10, the SID 8 trio a detuned unison on socket SID 9.
- Per-section tempo. Grid tempos with a whole number of frames per sixteenth (frames per beat a multiple of 4).
  `music/expr.py` blocks now take `fpb`, so each region has its own tempo; the length tests now measure seconds.
- Declared `sidwave: 1.6` (255 instrument variants instead of 63; the bytes of 1.5 constructs are unchanged).
  Not used: mid-note `set`, named tables, `tracks` (the oracle and renderer do not model them, and Python already
  builds shared tables by composition).
- Harsh starts: attack 0 with saw, noise or a pulse narrower than 0x500 on an unfiltered voice of a loud SID.
  `tools/check_attacks.py` (from the draft, with tests) must report 0. Rule used everywhere: unfiltered voices
  start with attack >= 1 unless the first frame is triangle or a square-ish pulse.

**c64bridge examples** (`git show origin/main:data/sound/examples/*.yaml`): useful recipes, not copied: harp with a
+12 pluck frame and a pulse drift that runs across notes (`reset: false`); ballad lead with one saw frame into a
breathing pulse and grace-note variants (`vgr`, `vmo`: a +1/+2 step before the note); ring bell with
`source_note`; flute colours with a noise breath frame, mordent and trill variants; drone pulse sweeping 50 % to
21 % over 5 s (the fifth harmonic surfaces); wind as band-pass noise; timpani as noise, +12, then triangle; kick
and power-chord programs in one wavetable (metal_sync). The best-practices file covers only basic register use.

## What changes from today

Today's regions imitate instruments (electric piano, brushes, upright bass, strings, harps) and state carols
straight in four- and eight-bar blocks. Measured (old, `tools/region_metrics.py`, per region): 20-55 distinct
beat chords, but sync/ring almost absent (0-7 % of time except Region 5), arpeggios in 0-38 % (Regions 1 and 10
all the time), the same PWM pad and filter in every region, one tempo (68.35 BPM) for all 45 minutes.

Kept: the carols (public domain), the key plan (with small changes below), the SID layout and pan, the region
lengths (about 5 minutes inner, 3 outer), the circular seam idea, the snow motif as a transition marker in a few
places only. Dropped: every old instrument definition (each region now defines its own), the piano-bar trio, the
walking bass, the brushes, the "Jingle Bells in most regions" relation (now only Regions 1, 5 and 10, as the
consultant advises), the single tempo.

## Shared vocabulary (what is shared, and what is not)

Shared are construction tools, not sounds. `music/instruments.py` gets instrument builders (pulse tables, filter
envelopes, vibrato shapes, attack programs, drum programs, ring/sync programs) that each region calls with its
own parameters, so no two regions share an instrument definition. `music/kit.py` gets idiom helpers: voice-led
arpeggio lines (slots keep common tones, one step changes), sixteenth/eighth figures as single-gate arpeggios,
delayed doubles and canons across the stereo pair, hocket, augmentation, sequence, pedal points, phrase placement.
Instrument names carry the region prefix (`r07_aria`); the role defaults are a neutral triangle that no region
relies on.

## Distinctness matrix

| Region | Style | Featured SID technique | Instrument set | Tempo / metre feel | Texture | Key / mode |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Embers | nocturne on a cantus firmus | slowly morphing rootless arp (3-call shimmer, one slot changes per chord) | glass triangle arp, hollow-pulse cantus with late vibrato, ring-bell answer | 62.7 BPM (48 f/b), free-floating 4/4, no pulse audible | sparse: two SIDs, growing to four | Db Lydian/major |
| 2 Hearth | passacaglia (ground bass, unequal variations) | resonant low-pass bass whose filter opens per phrase; portamento ground | bourdon bass (tri+pulse program), reedy PWM consort, glassy 1-frame arp for the inversion | 68.35 BPM (44), 4/4 ground then 3/4 | low, warm, three-part counterpoint over the ground | Ab Mixolydian, plagal |
| 3 Noel | consort canon (Renaissance polyphony) | real canons with stereo delayed doubles; detuned unison landing; no arps | plain viols (wide pulse, very slow PWM, no vibrato), sackbut (filtered saw), unison pair | 75.2 BPM (40), flowing 3/4, stretto | linear, wide, four or five independent lines | F major / D Dorian |
| 4 Window | clockwork hocket (minimalist) | sixteenth arps as single-gate figures, hocket across stereo, drum programs on melodic voices | dry plinks (test-bit attack), noise ticks, square sixteenth arp, wood-block triangle | 94 BPM (32), 5/4 (3+2), crisp | dry, close, pointillist | Bb, then the whole circle of fifths |
| 5 Bells | phasing bell minimalism | ring-modulated bells, phase copies (3-, 4-, 5-beat cells), arp acceleration to a 1-frame timbre | ring bells, band-pass shimmer, triangle cell, sub drone | 83.5 BPM (36), 3/4 against 4 and 5 | high, shimmering, wide | G Aeolian to Bb |
| 6 Wassail | dark drone ballad / folk procession | hard-sync lead; deep resonant filter sweeps over whole phrases; open-fifth drones | sync fiddle, drone pulse (50 % to 20 %), deep saw bass, frame drum programs | 57.8 BPM (52), heavy 4/4, then 6/8 | dark, heavy, low | C Aeolian to Eb |
| 7 Holy Night | aria to massed-choir climax | eighth-note arp accompaniment on one gate (12/8); a massed choir across all eight UltiSIDs in antiphony and overlapping entries over a sub-octave pedal; cut to one triangle at the peak | aria lead (pulse, delayed vibrato, glides), harp-arp, choir voices (pulse/saw pairs, left and right choirs), 32-foot pedal, timpani program | 68.35 BPM (44), 12/8 (6/8 bars) | one SID growing to all ten | C to Db |
| 8 Gloria | still, airborne chorale / prolation canon | PWM breath and slow filter swells only; suspension chains; no arps; nothing below F2 | air voices (triangle with noise breath), glass pulses, band-pass swell on SID 8 | 53.7 BPM (56), slow 4/4, no attacks on the beat | motionless, high, four-part | F major |
| 9 Faithful | cathedral organ hymn, then lullaby duet | church organ: 32- and 16-foot pedal ranks near the SID's lowest notes, octave/fifth ranks stacked across SIDs, mixtures as 1-frame arps; the congregation as a massed choir answering left and right | pedal (triangle sub, low-passed pulse 16'), manual flues and mixtures, reed (filtered saw), lullaby lead, dyad pulses | 75.2 BPM (40), broad 4/4, then 3/4 | massive, then two lines | Ab, Fb at the peak |
| 10 Return | pedal-point lullaby and music box | tonic pedal with added tones; augmented scale bass; ring music box | music box (ring triangle), sub pedal, soft pulse choir | 68.35 BPM (44), 3/4 lilt | thin | Db, ends on Ab sus |

Deep organ and massed voices (user, 2026-12-05: "excessively deep organs in a church and a huge orchestra of
voices, interacting with each other"): Region 9 is the church organ (pedal ranks at 16 and 32 feet, C0-C2, on
triangle and low-passed pulse so they stay warm; manual ranks stacked an octave and a twelfth above on other
SIDs; slow pedal points), with the congregation answering as a choir. Region 7 is the massed choir: two choirs
left and right (SIDs 2, 3 and 6, 7) and a centre choir (SID 8), entering in canon and call and response with voice
crossing, over a 32-foot pedal that arrives only for the climax. Region 6 has the deepest moving bass line, but no
organ or choir. Measured in the NOTES: time with a note at or below C2, the lowest note, low-frequency energy share
of the preview, and voices sounding.

No two rows share a style, a featured technique, an instrument set, a tempo-and-metre pair or a texture. Tempo
pairs that coincide (2, 7 and 10 at 44 frames per beat; 3 and 9 at 40) differ in metre and surface rhythm.

## Per region

Lengths are in seconds (about 5 minutes inner, 3 outer, total about 45 minutes).

### 1 Embers (Db, ~170 s, 48 f/b)
Form: through-composed, decaying (not an arch). Jingle Bells chorus as a cantus firmus at 4x augmentation in a
hollow pulse voice; the repeated F is held while the chords move under it (Db, Bbm9, Gbmaj7, Ebm9, Ab13sus;
common-tone reharmonisation). Arp: rootless 3-7-9 shapes on SID 1 and SID 5 at 3 calls, voice-led one slot at a
time. Deck the Halls only as its "fa la la" tail in an inner voice. Look-up moment: a second voice answers the
cantus at normal speed, so the tune is recognised late. Ends on Eb9sus4 -> Ab (Region 2's tonic, plagal-ward).
Consultant: followed.

### 2 Hearth (Ab, ~295 s, 44 f/b)
Form: passacaglia. Ground = the first phrase of Good King Wenceslas in the bass (8 bars), variations of 8, 8, 6,
10, 8 bars with plagal, modal harmony (bVII, IV, ii; no dominant sevenths), then O Tannenbaum in 3/4 over the
ground re-barred (6 bars of 3/4 = the same 18 beats... the ground is re-cut to fit). SID idiom: the bass is the
voice (filtered tri/pulse program with portamento, resonant low-pass opening over each variation). Look-up: the
ground jumps to the top as a glassy 1-frame arp while the bass falls silent. Exit: Db -> C7 (V of F).
Consultant: followed; the variation lengths as suggested.

### 3 Noel (F, ~295 s, 40 f/b)
Form: three canons of growing density. The First Noel at the octave after one bar, then at the fifth, then a
four-voice stretto that tightens to one beat over a long dominant pedal; voices land on a detuned unison (the
look-up). Hark only as its closing phrase ("glory to the newborn King"), sequenced upwards three times. No
arpeggios at all. Exit: F7 (V of Bb). Consultant: followed.

### 4 Window (Bb, ~295 s, 32 f/b)
Form: additive process (minimalist): material is added and removed one voice at a time. We Wish You a Merry
Christmas as a hocket, one note per voice across the stereo field, re-barred in 5/4 so its accents shift. The
tune's built-in fifths sequence is the engine: the look-up moment is that it does not stop and runs around the
whole circle of fifths before returning to Bb. Jolly Old Saint Nicholas only as a repeated-note rhythmic cell.
SID idiom: sixteenth arps as single-gate figures (8 frames per step), wavetable clicks instead of drums,
test-bit staccato. Exit: D7 (V of G minor). Consultant: followed, with 5/4 instead of 3/4 so that Regions 3 and 4
do not share a metre.

### 5 Bells (G minor to Bb, ~295 s, 36 f/b)
Form: phase process. The Shchedryk four-note cell in 3-, 4- and 5-beat copies on different SIDs over a descending
bass (G, F, Eb, D, then chromatic). Ring-modulated bells for partials. Look-up: the cell accelerates from melody to
sixteenths to a 1-frame arpeggio, rhythm becoming timbre, then slows back out in Bb. Ding Dong only as falling
cascades; the Jingle Bells head once, in the cascade. Exit: Bb -> G7 (V of C minor). Consultant: followed.

### 6 Wassail (C minor to Eb, ~295 s, 52 f/b)
Form: procession with a drone (strophic but every verse re-orchestrated and reharmonised). God Rest Ye stays
Aeolian (bVII, v, iv); the deepest bass of the cycle, resonant low-pass opening over whole phrases, one hard-sync
lead. Eb arrives only at "tidings of comfort and joy". I Saw Three Ships in 6/8 as a dance on frame-drum
programs. Look-up: a deceptive turn to Cb (bVI of Eb) where the cadence is due. Exit: Eb -> G7 (V of C).
Consultant: followed, except the frame-grid tempo: 6/8 at the region's own grid tempo does the same job without
a new tempo mechanism.

### 7 Holy Night (C to Db, ~295 s, 44 f/b) - the climax
Form: one long crescendo (the only one of the cycle), ending in a massed choir. Verse 1: one aria voice and one arpeggio voice on one SID
(eighth-note broken chords as single-gate arps). Verse 2: the accompaniment grows by detuned unisons and octave
echoes, not new instruments; a counter-melody. "Fall on your knees" over vi-iii with a 4-3 suspension; the high
note over IV -> iv(add6) -> I6/4. Db is reached through Ab (bVI of C becomes V of Db), prepared over 16 bars.
Look-up: at the peak everything cuts to one unfiltered triangle voice for one phrase, then the full ensemble in Db.
Exit: Db -> C7 (V of F, Region 8). Consultant: followed.

### 8 Gloria (F, ~295 s, 56 f/b)
Form: static, terraced. Four-part chorale for air voices high above the staff (triangles with a noise breath,
glass pulses, PWM and filter swells only, no arps, no bass below F2: the cycle's weightless region between the
choir of Region 7 and the organ of Region 9). The Gloria melisma as a chain of 7-6 suspensions; It Came Upon the Midnight Clear as a lilting
inner voice. Look-up: the melisma in three speeds at once (prolation canon 1x, 2x, 4x). Exit: F -> Db -> Eb7
(V of Ab). Consultant: followed.

### 9 Faithful (Ab, ~295 s, 40 f/b)
Form: two parts. Adeste as a cathedral hymn: organ pedal at 32 and 16 feet over a tonic pedal, manuals stacked
across SIDs, the congregation (a choir left and right) answering the organ line by line; the three "O come, let us adore Him" grow by reharmonisation (I, vi,
then bVI-bVII-I), not by volume; the third lands on Fb major (the look-up). Organ mixture chords as 1-frame arps.
Then Away in a Manger as a lullaby duet: one lead with delayed vibrato over two-note dyads, a Lydian D natural
once. Exit: Ab7 (V of Db). Consultant: followed.

### 10 Return (Db, ~180 s, 44 f/b)
Form: one long pedal. Silent Night over a Db pedal with added tones (6, 9, maj7); Joy to the World's descending
scale augmented as the bass under Silent Night (kept if clashes stay low). The Jingle Bells head in the music box
at the end, handing over mid-thought on Ab sus, which Region 1's first chord resolves. Consultant: followed.

## Process and checks

Order: tooling (done: `tools/check_attacks.py`, `tools/region_metrics.py`, oracle support for wavetable pitches,
per-block tempo), vocabulary, Region 7, Region 4, then 1, 2, 3, 5, 6, 8, 9, 10. Each region: build alone
(`music/cycle.py N`), `tools/analyze_score.py` clashes, metrics, a render of the region with verification and the
attack scan, NOTES-rNN.md with old/new numbers, commit. Then the full render, review 1 (per region, severity,
distinctness matrix), rework, review 2, final rework, CI.

I cannot listen. Verdicts on beauty are reasoned from the score and the measurements, and are labelled so.
