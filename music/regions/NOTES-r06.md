# Region 6 "Wassail" (C minor, then E-flat major)

Module: `music/regions/r06_wassail.py`. Build: `.venv/bin/python music/cycle.py 6`. 512 beats, 278.4 s (4:38).
Recomposed in revision 5. The user liked the contrast of a very low bass under a melody and asked for more tempo
variation and drive. The earlier hard-sync fiddle was rejected as grating: its audible slave climbed from a fourth to
a twelfth above each note (up to 2.3-3 kHz) and the sweep repeated on every note.

## Material

- God Rest Ye Merry, Gentlemen (traditional English), C minor, pickup plus 19 bars (80 beats).
- I Saw Three Ships (traditional English), E-flat, 6/8, 16 bars played as a double statement.

## Form and tempo

The march changes tempo from one verse to the next: 94 BPM (32 frames per beat), then 107 (28), then up to 125 (24).

| Block | Bars | Tempo | What happens |
| --- | --- | --- | --- |
| w-intro | 4 | 94 | Plucked bass, frame drum and snare on the beat, drone fifth. |
| w-v1 | 20 | 94, slows in the last bar | The reed sings the tune over the march. |
| w-v2 | 20 | 107 | A viol adds a counter-line. A tambourine joins. |
| w-link | 4 | 107 | Drums alone, then the chords turn to E-flat. |
| w-ships1-3 | 16 each (6/8) | 1.2 s per bar (20 frames per beat, three beats per bar) | The jig: fiddle, bass on the dotted beats, after-beat chords, frame drum, tambourine. A viol counter-line is added from the second pass. |
| w-v3 | 20 | 107 | The tune is in the deep bass (octave 0-1). The reed answers an octave above it with a slow counter-line. Drums only, no drone. |
| w-v4 | 20 | 107, pushes to 125 (24 frames per beat) in bars 5-16, then eases through 107 and 94 to 75 in the last four bars | Everything: reed, viol, march, tambourine, drone. |
| w-coda | 4 | slows from 94 to 62 | "Comfort and joy" once more on the reed. C minor to G7. |

## Instruments and SID techniques

- Deep bass: plucked sawtooth in octaves 1 and 2. Its resonant low-pass (cutoff 240 Hz, resonance 11) opens briefly
  on every note. In w-v3 a held version carries the tune.
- Reed: a silent triangle master (carries the pitch and a narrow vibrato) on SID 6 voice 2, and an audible sawtooth on
  voice 3 hard-synced to it one octave up. The slave pitch is fixed relative to the master, so the formant does not
  sweep.
- Frame drum: triangle falling two octaves in four frames. Snare and tambourine: noise programs.
- Fiddle (jig): sawtooth through the SID 6 low-pass, vibrato on held notes only. Viol: sawtooth through the SID 2
  low-pass with a light vibrato.
- Drone fifth (C2 and G2): pulse on the quiet SIDs 1 and 5. Omitted in w-v3 because it would rub against the moving bass.

## Transition

Enters on C minor from Region 5's G7. Leaves on G7, the dominant of Region 7's C.
