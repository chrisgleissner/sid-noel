# Region 10 "Return" (D-flat)

Module: `music/regions/r10_return.py`. Build: `.venv/bin/python music/cycle.py 10`. 200 beats (about 176 s).
The region is the approved v4 material. Only the fixes from `docs/reviews/composition-r06-r10.md` (section 8)
were made; character, carols and block lengths are unchanged.

## Form

| Block | Bars | Beats | What happens |
| --- | --- | --- | --- |
| silent-night | 24 (3/4) | 72 | Silent Night on the voice (unchanged). The snow motif is now played once (beat 9), not twice. SID 10 adds a slow line of held notes above the voice from bar 9. |
| jingle2 | 16 | 64 | Jingle Bells, brass then lead (unchanged). The shaker plays two of every four eighths at a lower level, and the brushes start in bar 9. |
| joy | 8 | 32 | Joy to the World (unchanged). The descending scale moved from `bellL` in octave 6 to `bellR` in octave 5. |
| outro | 8 | 32 | New progression, no music box. The bass plays the Joy to the World scale (Db C Bb Ab Gb F Eb) at four beats per note and stops on Ab, the dominant. SID 10 plays "Joy to the world" once, far away. |

## Changes and the review findings they answer

- **Loop seam (problem 1, fix 1).** The previous outro used Region 1's intro progression and the same
  music-box Jingle Bells figure, so every loop played 16 bars of one progression and one bell phrase twice.
  The outro now uses `Dbmaj9 - Ab/C - Bbm9 - Dbmaj9/Ab - Gbmaj9 - Fm9 - Ebm9 - Gbmaj9/Ab`. The last four chords
  are the ones the review proposed. The `bellL` figure is removed. The only bell is the existing rising
  `bellR` figure that ends on a held C6. Region 1's music box is therefore the first statement after the seam.
- **Bass.** The outro bass is the Joy to the World scale that the bell plays at the end of `joy`, eight
  times slower (one note per bar), on a sustained triangle (`r10_deep`). The line ends on Ab1, so the loop
  closes with a dominant into Region 1's D-flat.
- **Music-box overuse (problem 4, K4).** Region 9's outro no longer has a music box (see NOTES-r09.md), the
  second snow motif in `silent-night` is removed, and the outro has no bell melody. The seam from Region 9
  keeps one snow motif, in Region 10.
- **Jingle Bells shaker (problem 2, fix 3).** The review allows halving the shaker and dropping the brushes
  in bars 1-8. This was done because a shaker on every beat for 16 bars is the "sleigh bells on every beat"
  pattern that `docs/briefs/refine.md` bans. The Jingle Bells heads in Regions 8 and 9 are removed as well.
- **Joy scale (K10).** Moved to `bellR`, octave 5, as proposed. Bells have sustain 0, so their level cannot
  be lowered with `dyn`; the lower octave makes the figure less prominent.

## SIDs 9 and 10

- SID 10, `atmos` (`r10_halo`, a thin pulse with slow attack): held notes above Silent Night from bar 9
  (`SN_HALO`), and a held Ab6 over the outro.
- SID 10, `spare` (`r10_air`, a triangle with vibrato): the first phrase of Joy to the World (Db6 C6 Bb5 Ab5)
  once in the outro, over Gbmaj9 and Fm9.
- SID 10, `echo`: the automatic echo of the voice, unchanged.
- SID 9 doubles the three pad voices of SID 8 with a small detune. `kit.py` defines these three voices as
  followers, and a follower cannot carry its own notes. Changing that is a `kit.py` change that would affect
  every region, so it was not done here. The pads sound in all four blocks, so SID 9 widens the whole region.
- All parts on SIDs 9 and 10 are additions. The region is complete on SIDs 1-8.

## Not changed

`silent-night`, `jingle2` and `joy` keep their melodies, harmony, instruments and dynamics. Finding 3 of the
review (lead and voice in octaves in `joy`) is not changed, because the block is approved.

## Build detail

`build()` now forgets the voicing state of the previous region at its start, so the region has the same
voicings when it is built alone and inside the cycle.
