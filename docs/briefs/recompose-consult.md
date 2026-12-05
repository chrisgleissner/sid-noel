# Composition consultation for the recomposition (2026-12-05)

Advice to the composer, read next to `recompose.md`. Opinionated on purpose; deviate where the music says so.
Harmonic claims here are from the desk, not from a render: verify with `tools/analyze_score.py`.

## 1. The aesthetic

Write for ten small three-voice consorts, not for an orchestra with SID patches. The model is closer to a
viol consort or a positive organ than to a synthesizer: plain, slightly reedy voices whose life comes from
counterpoint, tuning beats and slow timbral change. Every SID trick must do a musical job: the arpeggio is the
chord, PWM is the breath of a held note, the filter is the dynamic, hard sync is the one sharp colour, the
stereo delay is the room. Calm comes from slow harmonic rhythm on the surface with constant small motion
underneath (pulse width, vibrato onset, one arp step changing); awe comes from long preparation and a single
well-placed event, never from loudness or density alone. Avoid kitsch by under-stating the tunes: present a
carol late, in fragments, augmented, or in an inner voice, and only once plainly. Avoid synth-pop by leaving
out the drum-and-bass grid: no backbeat, no eighth-note bass pump, no four-bar pad loops.

## 2. Regions

1. **Embers (Db).** Jingle Bells as a cantus firmus at 4x augmentation under a slowly morphing arp; the
   chorus's repeated third (F) is held while the chords change beneath it (Db, Bbm, Gbmaj7, Ebm9, Ab13). One SID
   pair at first. Look up: the tune is recognised only when a second voice answers at normal speed.
2. **Hearth (Ab).** Good King Wenceslas as a passacaglia: an 8-bar ground in a filtered triangle-plus-pulse bass
   with portamento, five variations of unequal length (8, 8, 6, 10, 8). Modal, plagal harmony (bVII, IV, ii), no
   dominant sevenths. O Tannenbaum in 3/4 over the same ground re-barred. Look up: the ground jumps to the top as
   a glassy 50 Hz arp and the bass falls silent.
3. **Noel (F).** The First Noel is nearly all scale steps, so write it as a canon (try the octave at one bar,
   then the fifth) using the left/right delayed double as a real second voice. Long dominant pedal. Hark enters
   only as its closing phrase, sequenced upwards. Look up: stretto tightens to one beat, then all voices land on
   a detuned unison.
4. **Window (Bb).** Drop the piano bar. Dry, close and pointillist: We Wish You a Merry Christmas as a hocket,
   one note per voice across the stereo field, with rootless 3-7-9 arps and wavetable clicks instead of brushes.
   The tune's built-in fifths sequence (I-IV, II-V, III-vi) is the subject. Look up: the sequence does not stop
   and travels the whole circle of fifths before returning to Bb. Up on the Housetop only as a rhythmic cell.
5. **Bells (G minor to Bb).** The Shchedryk four-note cell is the arp table. Phase it: 3-beat cell against
   4-beat and 5-beat copies on other SIDs, over a descending bass (G, F, Eb, D, then chromatic). Ring-mod and
   band-pass for bell partials, sparingly. Look up: the cell accelerates from melody through sixteenths to a
   1-frame arp, so rhythm becomes timbre, then slows back out in Bb. Ding Dong as falling cascades only.
6. **Wassail (C minor to Eb).** Keep God Rest Ye in its minor/Aeolian mode; the major reharmonisation is the
   bland choice. Deepest bass of the cycle, resonant low-pass opening over whole phrases, one sync lead. Arrive in
   Eb only at "tidings of comfort and joy". I Saw Three Ships needs compound metre: use the frame-grid tempo
   (48 frames per dotted quarter) for this region. Look up: a deceptive turn to Cb (bVI) where the cadence is due.
7. **Holy Night (C to Db).** The 12/8 broken-chord accompaniment is native arp material: start with one lead
   and one arp voice on a single SID, add SIDs as detuned unisons and octave echoes, not as new instruments.
   "Fall on your knees" on vi-iii with a 4-3 suspension; the high note over IV to iv(add6) to I6/4. Reach Db
   through Ab (bVI of C becomes V of Db), prepared over 16 bars, never as a lift. Look up: at the peak everything
   cuts to a single unfiltered triangle voice for one phrase.
8. **Gloria (F).** Stillness after the climax: a four-part chorale, almost no arps, PWM and filter swells only.
   The Gloria melisma is a descending fifths sequence; write it as a chain of 7-6 suspensions. Look up: the
   melisma in three speeds at once (prolation canon: 1x, 2x, 4x). It Came Upon the Midnight Clear as a lilting
   inner voice, not a lead.
9. **Faithful (Ab).** Adeste over a tonic pedal; the three "O come, let us adore Him" statements grow by
   reharmonisation (I, then vi, then bVI-bVII-I), not by volume. Away in a Manger as one lead with delayed
   vibrato over two-note dyads, with a Lydian D natural once. Look up: the third "adore" lands on Fb major.
10. **Return (Db).** Silent Night is harmonically static, so colour it with a tonic pedal and added tones
    (6, 9, maj7). Try Joy to the World's opening, a descending major scale, augmented as the bass under Silent
    Night; keep it if the analysis is clean. Look up: that recognition. End on an unresolved Absus that Region 1's
    first chord resolves, so the loop has no ending.

Contrast plan: 1 sparse, 2 low and warm, 3 linear and wide, 4 dry and rhythmic, 5 high and shimmering, 6 dark and
heavy, 7 the one real crescendo, 8 motionless, 9 broad, 10 thin. No two neighbours share a texture or a metre.

## 3. Harmony toolkit

- **Common-tone reharmonisation** for repeated-note tunes (Jingle Bells, Good King Wenceslas, Up on the
  Housetop): hold the note, move the chord so it becomes third, fifth, seventh, ninth in turn.
- **Scale-step tunes** (First Noel, Joy to the World, Gloria melisma): contrary-motion bass, parallel tenths,
  suspension chains (7-6, 4-3, 9-8), canon.
- **Modal tunes** (God Rest Ye, Wenceslas, Shchedryk): stay modal. Use bVII, IV in minor (Dorian), v instead of
  V; reserve the leading tone for one cadence per section.
- **Static tunes** (Silent Night, Away in a Manger, O Tannenbaum): pedal points with moving inner voices,
  line cliches (8-maj7-b7-6), borrowed iv and bVI, secondary dominants only at phrase ends.
- **Big tunes** (O Holy Night, Adeste, Hark): chromatic mediants and deceptive cadences at the peaks; ii-V
  preparation is too ordinary there.
- **Modulations** between regions: pivot by common tone or enharmonic bVI/V, spread over at least eight bars.

Arpeggios without cheese: do not use the root-third-fifth-octave major arp at 50 Hz as a default. Leave the root
to the bass; arp thirds, sevenths, ninths and open tenths (0-7-16). Use three rates deliberately: 1 frame (a
timbre), 2-4 frames (a shimmer), 11 frames (a sixteenth-note figure). Voice-lead the table: between chords
change one step and keep common tones in the same slot. Keep arps quiet, triangle or filtered pulse, above C3.
Give at least three regions long passages with no arp at all, so its return means something.

## 4. Ten pitfalls

1. A trick per bar: an effects demo is as tiring as General MIDI. One featured technique per region.
2. All ten SIDs busy. Thirty voices should mostly rest; unison doubling and silence are the luxury.
3. Stating both carols in full, back to back, in every region: that is the medley feel.
4. Four- and eight-bar phrases throughout; write 5-, 6- and 10-bar phrases and elide cadences.
5. Every region as an arch (quiet, build, quiet). Vary: terraced, decaying, static, one sudden event.
6. The Jingle Bells motif in "most regions": a tic by the third hour. Keep it in 1, 5 and 10 only.
7. Bright loops: constant high arps and resonance fatigue over hours. Keep energy mainly below 4 kHz, and
   brightness as an event.
8. Perfect cadences everywhere; prefer plagal, deceptive and elided ones, with full V7-I closes rare.
9. Returning harsh attacks: narrow pulse or saw at attack 0 unfiltered, and high-resonance sweeps that whistle.
10. Sleigh-bell noise patterns, glockenspiel "twinkle" fills, and a seam at the loop: Region 10 must hand
    over mid-thought.
