# Region 8 "Gloria" (F major)

Module: `music/regions/r08_gloria.py`. Build: `.venv/bin/python music/cycle.py 8`. 400 beats, 285.0 s (4:45).
Recomposed in revision 5. The earlier lead was a breath instrument in octaves 6-7 (up to MIDI 103) whose attack
(80 ms) went to full sustain on every note, so each note jumped to full level. The user heard it as a lead that
"quickly rises to maximum volume" and wears out (`docs/reviews/timbre-lab.md`). That instrument is removed.

## Material

Angels We Have Heard on High ("Les anges dans nos campagnes", French traditional), F major, 4/4. One stanza is
21 bars: a verse of 12 bars, the "Gloria" melisma (8 bars, passed between two instruments) and "in excelsis Deo".

## Form

83 BPM (36 frames per beat). Each stanza slows slightly in its last bar.

| Block | Bars | What happens |
| --- | --- | --- |
| g-intro | 4 | Plucked harps and pizzicato bass. |
| g-s1 | 21 | Stanza 1: the trumpet sings the verse over harps, pizzicato bass and a string pad. In the Gloria the melisma is passed bar by bar between a left and a right violin, as two choirs answering each other. The trumpet returns for "in excelsis Deo" with the violins a third below. |
| g-s2 | 21 | Stanza 2: the left violin has the verse with a flute descant above it. Timpani are added. |
| g-inter | 8 | The flute plays the melisma once over the harps, then the violins answer. |
| g-s3 | 21 | Stanza 3, quiet: the flute has the verse over harps and pizzicato only. No pad. |
| g-s4 | 21 | Stanza 4, everything, faster (32 frames per beat, 94 BPM). Timpani. The last Gloria broadens (36, 40, 44 frames per beat). |
| g-coda | 4 | F, B-flat, C minor, E-flat 7 (the dominant of Region 9's A-flat). |

## Instruments and SID techniques

- Trumpet: nearly square pulse (width 0.46 to 0.5), attack 2 and sustain 11, narrow late vibrato on held notes.
  Written in octaves 4-5.
- Violins: sawtooth through the low-pass of SID 2 (left) and SID 6 (right), light vibrato.
- Flute descant: triangle with a late vibrato (SID 3). The descant is generated against the verse by `counter_line`.
- Harps: plucked triangles. Bass: pizzicato triangle through the SID 4 low-pass. Strings: sawtooth pad on SID 8
  (SID 9 detuned by 3 cents), cutoff swelling over each stanza (`fcurve("sid8", ...)`).
- Timpani: triangle strike with a noise first frame, F2 and C2.
- Dynamics: each lead rises one or two steps over a phrase (`dyn`) and never jumps to full level within a beat.
  Stanza 4 is one step louder than stanza 1.
- All leads stay below about MIDI 88.

## Transition

Enters on F from Region 7's C7b9. Leaves on E-flat 7 for Region 9.
