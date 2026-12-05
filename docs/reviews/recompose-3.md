# Recomposition review 3 (2026-12-05)

Summary: with SIDWave 0.11.1, which fixes the player fault described in `docs/reviews/sidwave-player-bug.md`,
the fuller textures that the workarounds had removed are restored. A flag in music/kit.py (`FULL_TEXTURES`) selects
them. Two further changes are made: Region 2's Tannenbaum gets its own tempo, and Region 9's organ trio gets a
32-foot pedal rank. The metrics show no missing bass or voice-count dip that the region designs do not intend.
Region 3 stays the thinnest region (2.8 voices on average). That is the consort style, and it is listed as later
work. Render: see below.

## Restored textures (`FULL_TEXTURES = True`)

| Region | With SIDWave 0.11.0 (workaround) | Restored |
| --- | --- | --- |
| 4 Window, ladder | one arpeggio (keysR1), a guide-tone line on keysL1, no pad | three arpeggios: keysL1 with an octave sparkle, keysR1 falling, padL1 rising and falling at 16 frames per step with its unison on SID 9, and SID 8's filter curve |
| 5 Bells, slow section | band-pass shimmer on keysL1 (SID 1) | shimmer on padL1 (SID 8's band-pass), as composed |
| 9 Faithful, manual | diapason on lead2, keysR3 and vib (SIDs 3, 5, 7) as an unfiltered square | diapason on padL1-3 through SID 8's low-pass with the detuned unison on SID 9, and SID 8's filter curves in the prelude, refrains and interlude |
| 10 Return, second verse | descant on wind without echoes; choir on keysR1 and brass | descant on the lead with its two echoes; choir on padL1-2 (SID 8) |

The ladder's 3-bar sections and the wood roll that starts after an eighth rest are kept. They do not change the
music materially. With the restored arpeggios, 3 of Region 4's four-section and 5 of its five-section compile
contexts exceed the player's 255-step table limit. The renderer uses shorter contexts there.

## Completeness and metrics

Mean and maximum voices per region (scored voices, without echo and unison copies), after the restoration:
5.0/8, 4.5/7, 2.8/6, 3.3/6, 5.5/9, 4.7/6, 7.4/16, 4.3/6, 8.0/14, 5.4/7. Time with a note at or below C2:
0.46, 0.37, 0.20, 0.07, 0.91, 0.68, 0.60, 0.00, 0.96, 0.89.

- Region 4's ladder has 12 to 14 active voices per section; Region 9's verses and refrains have 9 to 16. Both
  feel complete with the restored textures. With the workarounds they were thinner but still complete: 11 to 13
  voices in the ladder, the same counts in Region 9.
- Region 9's organ trio had three lines for about two minutes with no deep register. The 32-foot rank (kick,
  `r09_ped32`) now doubles the walking 16-foot pedal an octave lower (down to A-flat 0). This is a doubling at the
  octave, so the clash count is unchanged (27).
- Region 8 has nothing below F2 and Region 4 little below C2 (7 % of the time). Both follow the region designs
  (airborne chorale; dry clockwork).
- Repetition: Region 5 (0.17 of bars repeat an earlier bar) and Region 3 (0.16) are the highest. Region 5's
  repetition is the phasing cells. Region 3's comes from four statements of The First Noel in different canons.
  Later work: a fifth texture or a shorter third statement in Region 3.

## Tempo and metre

Region 2's Tannenbaum and coda now run at 52 frames per beat in 3/4 (57.7 BPM, stately). Region 9's trio stays
at 48 in 3/4 (62.5 BPM). No two regions now share a tempo-metre pair. Region 2 is 10 s longer (299 s).

## Render verification

Full-cycle render with SIDWave 0.11.1 (build/cycle.reu, 11:07): 135,476 frames (45.0 minutes), windowsVerified
true, 2 windows needed retries (4 retries in total; 42 windows with 183 retries with 0.11.0), 0 discrepancies,
0 routing problems. build/master.yaml, which was rendered, is byte-identical to the master that the committed
source builds. The harsh-attack scan and the refreshed NOTES low-frequency figures were still running when
this review was committed. They are later work, together with `./build.sh ci` on this state; the last CI run
passed on the previous state (90.35 % coverage).
