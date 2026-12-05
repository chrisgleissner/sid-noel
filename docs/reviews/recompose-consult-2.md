# Second composition consultation (2026-12-05)

Basis: `docs/briefs/recompose-plan.md`, `docs/reviews/recompose-1.md`, and the code of the two regions judged
weakest, `music/regions/r10_return.py` and `music/regions/r01_embers.py`. Nothing was listened to. Ranked by value.

1. **Cross-cycle: the quiet tail is about nine minutes long.** Region 9's lullaby (`FPB9_LULL`, 3/4, lead with
   delayed vibrato over dyads), Region 10 (3/4, vibrato voice over a pedal) and Region 1 (no audible pulse) are
   three slow, thin, D-flat/A-flat stretches in a row, across the loop seam. Recast Region 9's second part so it
   is not a lullaby: keep Away in a Manger, but give it to the organ as a quiet trio (8-foot flue, 4-foot flute,
   moving 16-foot pedal line). That also keeps the organ present for the whole of Region 9.

2. **Region 10 and Region 1 share their instruments.** `r10_box` and `r01_bell` are the same recipe (ring("tri"),
   attack 0, long decay, silent modulator); `r10_sub` and `r01_low` are both a triangle through a closed low-pass;
   both regions play the Jingle Bells head on the ring bell (`r-box`, `e-answer`). This breaks "every region
   entirely distinct" at the seam. Give Region 10 a real comb: a pulse pluck with a wavetable (one noise frame,
   +12 frame, narrow pulse sweeping to 50 %) and hard sync for the metallic edge; keep ring for Regions 1 and 5.

3. **Region 10 `r-silent2` repeats `r-silent1`.** Same tune (`SN`), same instrument (`r10_voice`), same chords
   (`SN_PROG`); only the bass moves, and `keysR1` holds `Ab3:72`. Take the tune away from the singer: the comb
   plays it in broken thirds as a single-gate eighth arp while `r10_voice` sings a new descant, and reharmonise
   the falling bass (Db, Db/C, Bbm, Ab, Gbmaj7, Db/F, Ebm7, Db) rather than putting old chords over new bass notes.

4. **Region 10 has no filter or pulse event.** `r10_voice` is unfiltered with one PWM rate for 180 s. Put the
   scale descent on a filter owner and open the low-pass one step per bass note (`fcurve("sid4")` already rises;
   make it the audible event, with resonance), so the deep D-flat 1 arrives bright, then closes into `r-box`.

5. **Region 9 pedal: 26 Hz triangle is felt on few systems.** Add a resultant rank: A-flat 1 plus E-flat 2
   (quint) on two SIDs, detuned by about 0.3 Hz for a slow beat, and a 16-foot reed (filtered saw) for the last
   "adore". Let the pedal walk in `f-adore2`/`f-adore3` (stepwise to F-flat) instead of holding the tonic; "very
   deep organ bass" needs a line, not only a drone.

6. **Regions 7 and 9 use the same choir idea** (left and right choirs, antiphony, canon, crossed parts over a
   32-foot pedal). Separate them: Region 7 stays polyphonic and vocal (vibrato, band-pass formants on the filter
   owners). Region 9's congregation sings in plain octaves and parallel sixths without vibrato, one line late
   and slightly flat, splitting into parts only at F-flat.

7. **Region 1 arps never change rate before `e-embers`.** `speed=3` left and `speed=4` right, shapes fixed
   up/down, for 36 bars; `r01_cantus` is `pw=0.5` with no sweep. Make the plan's "morphing" literal: in
   `e-cantus` slow the right arp 4, 5, 6 calls over the long F and widen to four slots at Cbmaj7#11; give the
   cantus a pulse sweep 50 % to 25 % per held note so the F changes colour while it holds.

8. **Region 1 `e-answer`: the recognition is thrown away.** `JB_HEAD` enters at beat 0 at dynamic 11, twice,
   identically. Start it as a two-note fragment, complete it on the second entry in canon at the fifth with
   `r01_air`, and move the chord under the second entry (Gbm(maj7) first, D-flat only at the end).

9. **Region 4 ladder (`w-ladder-*`) lost `padL1` and the second arpeggio** to the player fault, at the region's
   look-up moment. Restore density without those voices: add the socket SIDs or the pluck voices as offbeat
   hocket partners, and accelerate the harmonic rhythm in the second half of the circle (one root per bar, then
   per half bar) so the circle of fifths does not run at one predictable speed twelve times.

10. **Cross-cycle: Regions 3 and 8 are both four-part, arp-free, slow-PWM polyphony** with Region 3 the least
    SID-native (review: repeated-bar share 0.16, four statements). In Region 3's stretto give the sackbut a
    per-note filter envelope and let the detuned-unison landing sweep pulse width across the pair in opposite
    directions; reserve motionless PWM for Region 8.
