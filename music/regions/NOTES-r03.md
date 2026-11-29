# Region 3 "Noel" (F major)

Module: `music/regions/r03_noel.py` (imports `place`, `ev_str`, `arp_pair_at` from `r02_hearth.py`).
Build: `.venv/bin/python music/cycle.py 3`. Length: 342 beats (about 300 s).
Clashes reported by `tools/analyze_score.py`: 4, all the passing B-flat eighth in The First Noel's opening
("A Bb | C") on the off-beat against the A of the chord. They are accepted as passing tones.

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| r03-intro | 8 (3/4) | 24 | Fmaj9 -> Bbmaj7#11/F -> C13sus4 | Enters from Region 2's C9 (V of F). Snow motif in F (G5 D5 E5) on bells, answered on the right; arpeggios, sparkle, pads entering, bass F pedal then rising G-A-Bb-C. |
| noel | 25 (3/4) | 75 | F | The First Noel: verse phrase 1 on flute (wind with the `flute` instrument), phrase 2 on the voice with a guide-tone vibraphone counter-line, refrain on the lead with bells an octave above. Guitars (arp_pair), 3-voice arpeggio, pads. |
| hark | 20 (4/4) | 80 | F | Hark! The Herald Angels Sing: flugelhorn (brass) for bars 1-8, voice for "Joyful all ye nations rise", lead an octave up for bars 13-20. Guide-tone counter-melody on clarinet from bar 9, dotted-eighth guitar ostinato (3 against 4) from bar 9, sparkle, very soft brushes in the last 8 bars. |
| noel-interlude | 6 (4/4) | 24 | Dm9 -> C13sus4 | Thin: Hark's head on vibraphone, the Noel incipit on flute, Noel's "F E D C" on vibraphone and a "D C Bb" cadence on clarinet; snow motif on the right bells, pads enter at bar 4. |
| noel2 | 25 (3/4) | 75 | F, reharmonised | Verse phrase 1 as a music box (bells and vibraphone in octaves over a high arpeggio and bass only), phrase 2 on the flugelhorn with guitars and pads entering, refrain on the lead with a guide-tone counter-melody on the voice and soft shaker. |
| hark2 | 12 (4/4) | 48 | F, reharmonised (Ebmaj9 as a bVII colour) | Hark bars 9-20: lead, vibraphone echo of "Joyful all ye nations", then lead and flugelhorn in octaves for the last 8 bars; counter-melody on the voice, ostinato, sparkle, brushes. The climax of the region. |
| noel-coda | 4 (4/4) | 16 | F -> Ebmaj9/F -> F13sus4 -> F13 | Jingle Bells head on bells over F, a "Bb A Bb" vibraphone sigh, snow motif in B-flat (C6 G5 A5) on the final F13. Last two bars = dominant of B-flat (Region 4). |

## Transcriptions (F, quarter = 1 beat)

The First Noel (standard hymn version; hymnary.org incipit 3 2 1 2 3 4 5 6 7 1 7 6 5 6 7 in D, transposed +3):

    pickup A4(1/2) G4(1/2) | F4(3/2) G4(1/2) A4(1/2) Bb4(1/2) | C5(2) D5(1/2) E5(1/2) | F5 E5 D5 | C5(2) D5(1/2) E5(1/2) |
    F5 E5 D5 | C5 D5 E5 | F5 C5 Bb4 | A4(2) + pickup            (verse phrase, sung twice)
    Refrain: F4(3/2) G4(1/2) A4(1/2) Bb4(1/2) | C5(2) F5(1/2) E5(1/2) | D5(2) D5 | C5(2) D5(1/2) E5(1/2) |
    F5 E5 D5 | C5 D5 E5 | F5 C5 Bb4 | A4(3)

Hark! The Herald Angels Sing (from the LilyPond score on the English Wikipedia page, F major, 20 bars):

    C4 F4 F4(3/2) E4(1/2) | F4 A4 A4 G4 | C5 C5 C5(3/2) Bb4(1/2) | A4 G4 A4(2) |
    C4 F4 F4(3/2) E4(1/2) | F4 A4 A4 G4 | C5 G4 G4(3/2) E4(1/2) | E4 D4 C4(2) |
    C5 C5 C5 F4 | Bb4 A4 A4 G4 | (twice)
    D5 D5 D5 C5 | Bb4 A4 Bb4(2) | G4 A4(1/2) Bb4(1/2) C5(3/2) F4(1/2) | F4 G4 A4(2) |
    D5(3/2) D5(1/2) D5 C5 | Bb4 A4 Bb4(2) | G4 A4(1/2) Bb4(1/2) C5(3/2) F4(1/2) | F4 G4 F4(2)

## Decisions

- F6/9, Bb6/9 and Dm7 replace Fmaj9, Bbmaj9 and Dm9 where the guitars and ostinato (no `against=` in kit's
  arp_pair) would put the major seventh or ninth a semitone from the melody or the pads.
- C9sus4 instead of C13sus4 in The First Noel (the 13th A clashed with the guitars' B-flat); C9sus4 also replaces
  the triad `Bb/C`, which `voice_progression` cannot voice on four guitar voices.
- Hark is kept calm: brass in its low register first, the full octave doubling only in hark2.

## Known weaknesses

- Render: exit 0 (one window needed the renderer's automatic player-fault avoidance). Preview: 300 s, peak 0.86
  after normalisation, -33.6 dB overall (v4 -35 dB), 8 s windows between -32 and -40 dB; the quietest windows
  are the intro and the music-box start of noel2, by design.
- Hark is a fanfare by nature; it is calmed by register and dynamics, not by changing the tune.
- The intro and coda have no melody of their own beyond the motifs; the coda is short (4 bars) to keep the region
  at 342 beats.
