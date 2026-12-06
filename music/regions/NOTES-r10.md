# Region 10 "Return" (D-flat major)

Module: `music/regions/r10_return.py`. Build: `.venv/bin/python music/cycle.py 10`. 177 beats, 145.1 s (2:25).
Recomposed in revision 5. The earlier pedal-point version, the Jingle Bells reprise and the music-box outro are gone.

## Material

- Silent Night (Franz Gruber, 1818) in Gruber's 6/8, written as 3/4 values halved: 12 bars of 6/8, three beats per bar.
- The first phrase of Joy to the World (Handel, arr. Lowell Mason 1839), the falling scale.

## Form

All blocks are 6/8 with 40 frames per beat (2.4 s per bar, a dotted-quarter pulse of 50).

| Block | Bars | What happens |
| --- | --- | --- |
| r-intro | 4 | The guitar alone: bass on the two pulses of the bar, the chord broken in eighths above it. D-flat, A-flat 7, G-flat. |
| r-silent1 | 12 | Verse 1: the guitar plays the tune on a second plucked string. |
| r-silent2 | 12 | Verse 2: a warm voice sings. A soft string pad enters at "sleep in heavenly peace" (bar 9). |
| r-silent-box | 12 | Verse 3: the music box of Region 1 plays the tune an octave up over the guitar and the strings. |
| r-silent3 | 12 | Verse 4: the voice sings an octave lower, a flute descant floats above it, the strings play throughout. Two colours are added (G-flat 6, B-flat minor 7). The last three bars slow (44, 48, 52 frames per beat). |
| r-goodnight | 6 | The celesta plays the first phrase of Joy to the World over the guitar, slowing to a last D-flat chord. |
| r-rest | 1 | One silent bar so that every voice is released before Region 1 starts again. |

## Instruments and SID techniques

- Guitar: plucked pulse near square (width 0.42); bass strings are a triangle through the SID 4 low-pass. The tune
  string is slightly brighter (width 0.46).
- Voice: soft pulse with slowly breathing width and a vibrato that starts after the note has settled.
- Flute descant: triangle, late vibrato, generated against the low voice by `counter_line`.
- Strings: sawtooth pad on SID 8 (SID 9 detuned by 3 cents) through a low-pass.
- Celesta: the same strike triangle as Region 1.

## Transition

Enters on D-flat from Region 9's A-flat 7. The cycle loop continues with Region 1's D-flat harp chord.
