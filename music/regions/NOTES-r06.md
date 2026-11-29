# Region 6 "Wassail" (E-flat major)

Module: `music/regions/r06_wassail.py`. Build: `.venv/bin/python music/cycle.py 6`.
Length: 340 beats (about 298 s). Render: exit 0. Preview (8 s windows, normalised): median RMS 0.017 (v4 0.016), min 0.008, peak 0.865, no silent stretch. Clashes reported by `tools/analyze_score.py`: 11 pairs, all
passing notes of one beat or less (melody passing tones against an approach note in the bass or a guitar).

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| snow6 | 4 (4/4) | 16 | Eb6/9, Abmaj9/Eb | Entry from Region 5's Bb13. Snow motif Eb6 Bb5 C6 on bellL then bellR, slow arpeggios, pads, Eb pedal. |
| rest-ye | 20 (4/4) | 80 | Eb; Abmaj9, Fm9, Bb13sus4, Ebmaj9/G, Eb6/9 | God Rest Ye on the voice (lead2), pickup bar first. Clarinet guide tones from bar 8, interlocking guitars for the chorus, Jingle Bells head (G G G) on vib over the final Eb6/9. |
| ships | 17 (4/4) | 68 | Eb | One bar of dotted guitar ostinato, then four verses of I Saw Three Ships: vib (thin), lead + voice in parallel diatonic thirds with soft shaker, flugelhorn on the reharmonisation (TS_PROG_B) with bell answers, bells + clarinet an octave apart over the sparkle layer. |
| tidings | 8 (4/4) | 32 | Abmaj7#11, Ebmaj9/G, Fm9, Bb13sus4 | Interlude: "O tidings of comfort and joy" in fragments, vib and clarinet in alternation with space; snow motif before the reprise. |
| rest-ye2 | 20 (4/4) | 80 | Eb, reharmonised (GRY_PROG_B) | Tune passed: flugelhorn (phrase 1), vib (phrase 2), lead (phrase 3), lead + voice an octave below (chorus). Three Ships head on bells during the held G's of bars 4 and 8 (the two carols combined). Clarinet guide tones, dotted-eighth ostinato, sparkle, brushes in the chorus. |
| ships2 | 8 (4/4) | 32 | Eb | Three Ships: lead + voice in thirds; then bells alone with the clarinet playing the God Rest Ye chorus line against it. |
| home6 | 8 (4/4) | 32 | Eb -> Abmaj9 -> G13sus4 | Last God Rest Ye phrase slowly on the voice, Three Ships head on bells, snow motif on vib, snow motif in C (C6 G5 A5) over G13sus4. Last two bars Abmaj9 -> G13sus4 = pivot to C (bVI -> V of C). |

## Transcriptions (E-flat, quarter = 1 beat)

God Rest Ye Merry, Gentlemen, checked against the LilyPond score on the English Wikipedia page (E minor:
`e | e b b a | g fis e d | e fis g a | b2. | b | c a b c | d e b a | g e fis g a2 | g(a) | b2 c b | b(a) g fis |
e2 g8 fis e4 | a2 g(a) | b(c) d e | b(a) g fis | e2.`), transposed so E minor becomes C aeolian (all notes in
E-flat major; the B phrase endings become G, the third of E-flat):

    pickup C5 | C G G F | Eb D C Bb4 | C D Eb F | G(3) C (repeat) | ... G(3) G |
    Ab F G Ab | Bb C6 G F | Eb C D Eb | F(2) Eb F | G(2) Ab G | G F Eb D | C(2) Eb/2 D/2 C | F(2) Eb F |
    G Ab Bb C6 | G F Eb D | C(3)

I Saw Three Ships, checked against the LilyPond score on the English Wikipedia page (6/8 in A-flat:
`es8 | as4 as8 bes4 c8 | es4 c8 bes4 des8 | c4 as8 [as4 c8 | bes4 g8 es4] [as8 bes c | bes4. as4]`), in E-flat
with one dotted-quarter pulse = 1 beat and "quarter + eighth" -> 0.75 + 0.25 (dotted, no triplets):

    pickup Bb4 | Eb5 Eb F G | Bb5 G F Ab | G Eb Eb G | F D Bb4 (pickup Bb4)
               | Eb5 Eb F G | Bb5 G F Ab | G Eb | Eb/2 F/4 G/4 | F(1) Eb(3/4)

## Decisions

- Major-mode reharmonisation: the God Rest Ye tune is kept note for note (it is aeolian), but every phrase is
  harmonised from E-flat major (Abmaj9, Fm9, Bb13sus4, Ebmaj9) and ends on Ebmaj9 or Eb6/9, so the minor tune
  sounds major and warm. Minor chords (Cm9, Fm9, Gm7) appear only as passing colours.
- Three Ships in 4/4 with a dotted-sixteenth lilt (dotted quarter = 68 BPM). Chords on the tonic use Eb6/9, not
  Ebmaj9, because the melody sits on Eb (a maj7 D against it clashed).
- Combination of the two carols: Three Ships head in the bells against the held notes of God Rest Ye
  (rest-ye2), God Rest Ye chorus line against Three Ships (ships2).
- Local helper `mute()` silences arp_pair guitars for the first 12 bars of rest-ye (the kit helper cannot take
  rests). `third_below()` makes diatonic thirds in E-flat.

## Known weaknesses

- God Rest Ye's quarter-note tune is somewhat square at 68 BPM; it relies on the voicings and the passing of the
  melody for interest.
- The wind guide-tone line changes on every chord (2 beats) and may sound mechanical.
- Not heard (Claude cannot hear); balance of the parallel thirds (lead2 under lead) is a guess.
