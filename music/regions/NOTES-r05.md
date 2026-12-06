# Region 5 "Bells" (G minor, then B-flat major)

Module: `music/regions/r05_bells.py`. Build: `.venv/bin/python music/cycle.py 5`. 460 beats, 286.4 s (4:46).
Recomposed in revision 5. The earlier lead used ring-modulated triangle bells with non-harmonic modulators; the
timbre lab measured 7 % of the energy on the harmonics of the written note (`docs/reviews/timbre-lab.md`). The user
heard it as off-key, grating and hollow.

## Material

- Carol of the Bells (Shchedryk, Leontovych 1916), G minor, 3/4.
- Ding Dong Merrily on High (Arbeau 1589, harmonised by Charles Wood 1924), B-flat, 4/4, four stanzas.

## Form

| Block | Bars | Tempo | What happens |
| --- | --- | --- | --- |
| b-cell | 4 (3/4) | 107 BPM (28 frames per beat) | The four-note ostinato alone over G. |
| b-bass | 8 | 107 | The descending bass G, F, E-flat, D enters. The filter cutoff opens. |
| b-upper | 8 | 107 | The upper bell (right) joins in sixths, then the tenor viol. |
| b-climax | 8 | 107 | "Gaily they ring" twice on a singing lead with a soft choir. |
| b-low | 8 | 107 | The viol sings the climax an octave lower over the bells alone. |
| b-climax2 | 8 | 107 | The singing lead again, one dynamic step louder. |
| b-fade | 8 | 107, slows in the last two bars | The bells alone, high, dying away, with "ding, dong" octaves. |
| b-ding1, b-ding2 | 16 each (4/4) | 94 BPM (32 frames per beat) | Ding Dong in Wood's four parts on a recorder consort: soprano recorder (tune), alto and tenor squares, bassoon-like bass. Stanza 2 adds bell strokes at the verse ends. |
| b-inter | 8 | 94 | The carillon rings the B-flat cell alone with a few high bells. |
| b-ding3 | 16 | 94 | Quiet stanza: the viol has the tune, the recorders play below it. |
| b-ding4 | 16 | 94, broadens in the last three bars (36 to 44 frames per beat) | Everything, with bell strokes. |
| b-coda | 4 | slows | The bells and low voices end on G7, the dominant of Region 6's C minor. |

## Instruments and SID techniques

- Carillon ostinato: struck square through the SID 2 low-pass. The cutoff sweeps open and closed over the phrases
  (`fcurve("sid2", ...)`), so the same four notes grow brighter and darker.
- All bells are pure triangles with a one-frame octave strike. No ring modulation anywhere in the region.
- Deep bass: soft triangle with a long release (G1 and below).
- Singing lead: soft pulse (width 0.42 to 0.5) with vibrato after the note settles. Choir pad: breathing pulse on
  SID 8 with SID 9 detuned by 3 cents.
- Recorder consort: triangle soprano with a quick light vibrato, square alto and tenor, bassoon-like bass with a
  low-pass.

## Transition

Enters on G from Region 4's D7. Leaves on G7 for Region 6's C minor.
