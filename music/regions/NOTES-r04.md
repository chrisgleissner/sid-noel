# Region 4 "Window" (B-flat major): notes

Module: `music/regions/r04_window.py`. Build: `.venv/bin/python music/cycle.py 4` (332 beats, about 291 s).

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| w-intro | 6 x 4/4 | 24 | F13sus4 -> F13 -> Bbmaj9 | Resolves Region 3's F dominant into B-flat. Snow motif (C6 G5 A5) on bellR, a far "We wish you a merry" on the vib, atmos pad (SID 10). |
| wish1 | 12 x 3/4 | 36 | Bb, Ebmaj7#11, Cm7, F9 | We Wish, statement 1: melody on the reed, guitars share a broken chord (arp_pair), slow high arpeggio, strings. Thin. |
| wish2 | 12 x 3/4 | 36 | Bb69, Em7b5, Ebmaj9, Dm9 | Statement 2, reharmonised: melody passed brass -> lead, guide-tone counter-melody on the voice, dotted-eighth guitar cross rhythm, sparkle, brushes. |
| w-interlude | 10 x 4/4 | 40 | Gm9, Ebmaj9, Cm9, F13sus4 | Space. Jingle Bells head on the vib (cycle leitmotif), voice line, Jolly head foreshadowed on the bells. |
| jolly1 | 16 x 4/4 | 64 | Bbmaj9, F9sus4, Edim7, C9 | Jolly Old St Nicholas: first half vib, second half lead; voice counter-melody, cross rhythm, shaker. |
| jolly2 | 16 x 4/4 | 64 | Dm7/A, Ebm6, Dbmaj7#11, Gm7/F | Statement 2, reharmonised (descending bass, borrowed iv minor, bVI): reed then brass an octave lower, bells answer in the long notes (Jingle Bells and We Wish figures), brushes and shaker. |
| wish3 | 12 x 3/4 | 36 | as wish1 | We Wish, statement 3: first half a music box (bells in octaves, no bass), second half lead + voice an octave below, bass returns. |
| w-outro | 8 x 4/4 | 32 | ... Ebmaj7#11 -> D9sus4 -> D7sus4 | Both carols combined: Jolly on the vib, the We Wish head on the bells, Jolly line 2 on the voice, snow motif; ends on the dominant of G minor for Region 5. |

## Transcriptions (B-flat, quarter = 1 beat)

- We Wish You a Merry Christmas, first strain, 3/4 with pickup:
  `F4 | Bb4 Bb4/8 C5/8 Bb4/8 A4/8 | G4 G4 G4 | C5 C5/8 D5/8 C5/8 Bb4/8 | A4 F4 F4 | D5 D5/8 Eb5/8 D5/8 C5/8 | Bb4 G4 F4/8 F4/8 | G4 C5 A4 | Bb4`
- Jolly Old Saint Nicholas, 4/4, lines 1 2 1 4:
  `D5 D5 D5 D5 | C5 C5 C5/2 | Bb4 Bb4 Bb4 Bb4 | D5/1 || G5 G5 G5 G5 | F5 F5 F5/2 | C5 C5 D5 C5 | F5/1 || (line 1) || G5 G5 G5 G5 | F5 F5 F5/2 | C5 C5 D5 C5 | Bb4/1`
- Jingle Bells head (Bb): `D5 D5 D5/2 | D5 D5 D5/2 | D5 F5 Bb4. C5/8 | D5/1`.

## Decisions

- Up on the Housetop is not used: the brief allows "and/or", and I was less sure of its melody note by note than of
  Jolly Old St Nicholas. Region 4 uses We Wish three times and Jolly twice.
- Only the first strain of We Wish ("...and a happy new year") is quoted. I was not sure enough of the "Good tidings"
  refrain.
- Where the melody holds B-flat, the chord is Bb69 and not Bbmaj9, so the A (maj7) does not sound a minor ninth
  against the tune. In the second Jolly the minor chords are m7 rather than m9: the voicer placed the 9th a semitone
  from the minor third in close position, and the analyser flagged them.
- Bass under the music-box half of wish3 is silent on purpose (texture contrast).

## Verification

- Clashes (analyze_score): 4, all passing eighths (Eb5 of the tune over a D bass, D4 melody over an F9 voicing).
- Render: exit 0 (`build/region-04.reu`). Preview: 291.5 s, peak 0.89, RMS per 8 s window -33 to -41 dB (v4: -33 to -46), no silent stretch.

## Known weaknesses

- The melody of We Wish is a 19th-century folk tune with variant readings; bar 2 is written `G G G` ("Christmas,
  we"), some editions have a lower middle note.
- Jolly Old St Nicholas line 2 ("what I'm going to say") is set syllabically to five notes, as most simple editions do.
- The tempo is fixed at 68 BPM, so We Wish sounds like a slow waltz, not the usual brisk carol.
