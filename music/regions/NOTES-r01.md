# Region 1 "Embers" (D-flat major)

Module: `music/regions/r01_embers.py`. Approved by the user as reference v4, so the refinement pass changed only
what the review (docs/reviews/composition-r01-r05.md) names as clear defects. Length: 176 beats (was 160).

## Changes in the refinement pass

| Finding | Status |
| --- | --- |
| No outro: the region stopped on D-flat maj9 at medium density and Region 2 started at once (finding "End of region", fix 1, cross-region fix C8) | Fixed. New block `embers-outro`, 4 bars: D-flat maj9, G-flat maj7#11/B-flat, D-flat maj9/A-flat, G-flat maj7#11/D-flat. The arpeggio thins and darkens (dyn 6 to 2, filters -250), the pads and the percussion stop, the bass sinks D-flat 2, B-flat 1, A-flat 1, D-flat 1. A solo vibraphone plays Deck the Halls' half cadence (D-flat 5, C5, B-flat 4, A-flat 4) and stops two bars before the end. Its last note, A-flat, is Region 2's tonic, and Region 2 opens on the same D-flat 1 in the sub bass. |
| jingle: shaker in eighths under all 16 bars (the sleigh-bell carpet banned in docs/DIRECTION.md) | Fixed. The shaker plays in bars 9-14 only, one stroke per two beats. |
| jingle: lay the lead back by an eighth in bars 13-16 | Rejected. It changes the phrasing of approved material; not a defect. |
| deck: hand "Fa la la" to vibraphone and bells in alternation; brushes on a fixed backbeat | Rejected for this pass, for the same reason. Deck the Halls is still heard once in full; the outro quotes its half cadence. |
| deck: `guide_line` chorale on lead2 | Not changed (approved material). |

`OUTRO_PROG` is unchanged (Region 10 uses it for its own outro). The new block uses `EMBERS_OUT_PROG`.

`tools/analyze_score.py` reports the same clashes in `deck` as before this pass; the outro adds none.
