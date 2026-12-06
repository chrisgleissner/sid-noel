# Region 9 "Faithful" (A-flat): orchestral Adeste, then a chamber Away in a Manger

Module: `music/regions/r09_faithful.py`. Build: `.venv/bin/python music/cycle.py 9`. 320 beats (about 281 s).
Rewritten for the refinement pass (`docs/briefs/refine.md`) from the review `docs/reviews/composition-r06-r10.md`.
Render and measurements: see "Render and measurements" at the end.

## Form

| Block | Bars | Beats | What happens |
| --- | --- | --- | --- |
| r09-toll | 6 | 24 | Region 8 left on Eb13. Two ring-modulated bells toll on Eb4 (left) and Bb3 (right) over a deep E-flat. A distant horn plays the fugue answer (Eb Bb Eb F Bb). The left string choir swells in, then the right one. |
| r09-adeste | 13 | 52 | O come, all ye faithful, verse and "come and behold him". Tune on the flute in octave 5-6, a written horn counter-melody, a cello bass, and two string choirs (SID 1 left, SID 5 right) that answer each other chord by chord; centre strings (SID 8 and 9) join for the cadence in E-flat. The verse stops on the dominant; the refrain does not follow. |
| r09-manger | 19 (3/4) | 57 | Away in a Manger as a duo: two bars of guitar alone, then the vibraphone with one nylon guitar (low note on 1, chord tones on 2 and 3) and a plucked bass note on each downbeat. Three roles sound. |
| r09-manger2 | 21 (3/4) | 63 | Away in a Manger again: the voice sings it; the flute follows one bar later an octave higher in phrases 1 and 3 (a canon); a celesta (left on beat 2, right on beat 3) joins from bar 5 and soft strings from bar 9. Reharmonised with G-flat (the flat seventh degree). The verse ends deceptively on F minor and the flute alone repeats the last line as a codetta. |
| r09-fugato | 10 | 40 | Four-part fugato on the Adeste head. Entries two bars apart: cello (subject, A-flat), horn (tonal answer, E-flat), reed (subject), lead (answer, up to F6). Then lead and cello in stretto two beats apart. No pads, no arpeggios, no chords. |
| r09-adore | 13 | 52 | "O come let us adore him" as a terrace. Line 1: reed over the cello. Line 2: the horn joins in contrary motion, soft strings enter. Line 3: a four-part chorale (lead, reed, horn, cello) that ends deceptively on F minor. Line 3 again with all ten SIDs, through Dbm/Fb and a 4-3 suspension over the dominant, to the only full cadence in A-flat of the region. |
| r09-outro | 8 | 32 | The shimmer returns. The horn says the fugue subject once more at half speed. Gbmaj9/Ab and Ab13sus4 (dominant of D-flat) lead into Silent Night. No music box. |

The assigned character is "orchestral (Adeste), then a chamber-recital Away in a Manger". The region follows
that order (orchestral verse, then two chamber verses) and then returns to the Adeste for the fugato and the
chorale, so that the refrain is the goal of the whole region and the region ends with a contrast to Region 10's
Silent Night. "O come let us adore him" is heard four times in total (the three lines of the tune and the
repeat of the third), each on a higher terrace. The previous version played it six times in two dresses.

## Carol transcriptions (as used, in A-flat; quarter = 1 beat)

Unchanged from the first version (`ADESTE`, `MANGER`). O Come, All Ye Faithful (J. F. Wade), from G up a
semitone. Away in a Manger (W. J. Kirkpatrick, "Cradle Song"), from F up a minor third, 3/4.

Derived constants: `A_VERSE`, `A_BEHOLD`, `A_REF1`, `A_REF3` are slices of `ADESTE`. `VERSE_TUNE` is the verse
and "come and behold him" an octave higher without the two pickup notes of the refrain. `M_PHRASE` and `M_LAST`
are the first and last phrase of `MANGER`. `CH_TUNE` is the refrain with the third line repeated.

## Counterpoint

Every passage below was checked with a small interval checker (seconds, sevenths, tritones on the beat, parallel
fifths and octaves) and with `tools/analyze_score.py`; the lines were corrected until only passing tones and
dominant-seventh tritones were left.

1. **Fugato** (`FUGA_*`). Subject: `Ab:2 Eb:1 Ab:1 Bb:2 Eb:2`. Tonal answer: `Eb:2 Ab:1 Eb:1 F:2 Bb:2` (the
   opening tonic-dominant leap becomes dominant-tonic). Countersubject: `C Db-Eb F Eb-Db | Db C-Bb G Ab-Bb`
   (eighths; the rising tetrachord is the shape of "joyful and triumphant"). The cello has it under the horn's
   answer and the reed has the same line two octaves higher under the lead's answer; the horn has an adapted
   form under the reed's subject. In bars 9-10 the lead plays the subject and the cello enters two beats later
   with the subject; the reed plays the tune's own continuation (`C Bb C Db | C Bb`) against it. The cello's
   last subject note is the E-flat on the first beat of the next block, under the refrain's pickup.
2. **Chorale** (`CH_SOP`, `CH_ALTO`, `CH_TENOR`, `CH_BASS`). Soprano = lead (octave 5-6), alto = reed, tenor =
   horn, bass = cello. First time: `Db/F - Ab - Bbm - Ab/C | Eb - Fm - Bbm | Ab/Eb - Eb7 | Fm` (bass in contrary
   motion to the descending tune; deceptive cadence). Second time: `Db - Ab - Bbm - Ab/C | Cm - Db/F - Dbm/Fb |
   Ab/Eb - Eb7sus4 - Eb7 | Ab`. The bass moves F - Fb - Eb under the minor subdominant. The tenor holds A-flat
   over the dominant and resolves to G (4-3), then rises to A-flat with the soprano's anticipation.
3. **Verse** (`VERSE_TUNE`, `VERSE_HORN`, `VERSE_BASS`). Three written lines. Secondary dominants: C7/E to F
   minor (bar 5), F minor 7 - B-flat 7 over a B-flat pedal to E-flat (bars 6-8, with the horn's D natural),
   B-flat 7/D to E-flat (bar 11).
4. **Manger canon** (`r09-manger2`): voice and flute at the octave, one bar apart, in phrases 1 and 3. The only
   finding is a passing C against D-flat (half a beat, twice).
5. **Terrace line 2**: the horn moves `Ab Bb Ab F` against the tune's `C Bb C Db` (contrary motion on every
   beat).

## Harmony

- Functional harmony with real dominants in the Adeste (Eb7, Eb9, Bb7, C7), no sus4-to-6/9 cadences there.
- Cadences: half cadence that the next section answers (end of `r09-adeste`), deceptive (end of the second
  Manger verse; end of the first chorale), minor subdominant in first inversion to the dominant (Dbm/Fb - Ab/Eb -
  Eb7), 4-3 suspension that resolves, authentic cadence (once, at the end of `r09-adore`).
- Modal mixture: Gbmaj9 in the second Manger verse; Dbm in the chorale.

## SID plan

| SID | Verse (orchestral) | Manger duo / canon | Fugato | Last chorale line (all ten SIDs) |
| --- | --- | --- | --- | --- |
| 1 (L) | left string choir | - | - | left string choir: inner parts an octave higher, beats 1-2 of each bar; echo of the lead |
| 2 (L) | flute (tune) | flute (canon follower); celesta, beat 2 | reed (alto) | reed (alto) |
| 3 (L) | - | guitar; voice (canon leader) | - | harp figure, left |
| 4 (C) | cello | plucked bass | cello; lead (soprano) | lead (soprano); cello |
| 5 (R) | right string choir | - | - | right string choir: beats 3-4 of each bar; echo of the lead |
| 6 (R) | horn (counter-melody) | celesta, beat 3 | horn (tenor) | horn (tenor) |
| 7 (R) | - | vibraphone (tune, duo) | - | harp figure, right |
| 8 (C) | centre strings at the cadence | soft strings (second verse) | - | strings double tenor, alto and the tune an octave below the lead |
| 9 (C) | detuned double of SID 8 | detuned double | - | detuned double: the string section's width |
| 10 (C) | - | echo of the voice | - | descant on `spare` (Ab6 Eb6 Ab6 Eb6), which exists only with the socket SIDs |

The music is complete on SIDs 1-8. SID 9 can only double SID 8 (its voices are followers in `kit.py`); in the
last chorale line the SID 8 strings double the choir parts, so the doubling is orchestral weight, and SID 9
widens it. The descant on SID 10 is an extra layer in the English last-verse manner.

SID techniques: ring-modulated bells (`r09_toll`, modulator a major tenth above the note, scored on the
neighbour voice with the silent instrument `r08_mute`; see NOTES-r08.md), a wavetable celesta (`r09_celesta`:
octave, note, octave on the first three frames), a hard-restart pizzicato bass (`r09_pizz`), a sawtooth cello
through the bass SID's low-pass (`r09_cello`), and two sawtooth string choirs through the low-pass filters of
SIDs 1 and 5.

## Review findings

| Finding (review section 7) | Result |
| --- | --- |
| 1. Adeste is one melody voice over arpeggios | Fixed. No arpeggios in any Adeste block. Verse: three written lines and string choirs. Refrain: two, three and four written parts. |
| 2. "Orchestral" means octave doubling | Fixed. The five-octave doubling is gone. The only doublings are the strings on the choir parts in the last line. |
| 3. "O come let us adore him" six times; second verse a colour change | Fixed. Four times, as a terrace. The verse is stated once; the fugato develops its head. |
| 4. Manger is not chamber music | Fixed. Three roles in the first verse (target: at most four). |
| 5. Quodlibet distorts Away in a Manger | Fixed. Removed; the 4/4 version of the tune is gone. |
| 6. Form identical to Region 8 | Fixed. See "Form" and NOTES-r08.md. |
| 7. Jingle Bells heads | Fixed. Removed. |
| Fix 1 (four-part chorale), fix 2 (terrace), fix 3 (duo), fix 5 (flute verse with horn counter-melody and secondary dominants) | Done. The terrace dynamics are 8, 9 and 10-11 on the melody voices, not 8-10-12, to keep the region below Region 7. |
| Fix 4 (replace the interlude) | Done: the interlude is cut. |
| Section 11, items 1, 7, 9 (ring bells, wavetable celesta, pizzicato bass) | Done. |
| Section 12, fugato 1 | Done, with the entries ordered cello, horn, reed, lead. |
| Section 12, Manger canon 8 | Done, in phrases 1 and 3. |
| Section 12, written parts on SID 9 | Rejected: needs a global `kit.py` change (see above). |
| K4 (music box three times in a row at the seam) | Fixed. The outro has no music box and no snow motif; Region 10 keeps one snow motif. |

## Known weaknesses

- The tolling bells have inharmonic partials by design. Their level cannot be shaped by `dyn` below sustain 1.
- The vibraphone and the guitar have sustain 0, so `dyn` does not change their level; the duo's dynamics come
  from the writing only.
- The verse is stated once in full. A listener who wants the Adeste verse a second time gets the fugato instead.
- The second Manger verse and Region 10's Silent Night are both 3/4 lullabies on the voice. The fugato and the
  chorale stand between them.
- Claude cannot hear. Voice leading was checked by rule, not by ear.
