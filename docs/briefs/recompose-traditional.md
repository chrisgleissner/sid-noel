# Brief: traditional recomposition (2026-12-05, evening)

## What the user said

The user listened to the 1.0.0 CRT video (`capture/out/upic/final-20261205-rc8`) and asked for every region to be
recomposed. Their points, in their words where quoted:

- "They are too weird - I want them to be more traditional. This affects almost all songs."
- "Almost all songs sound like trying too hard. As though we intentionally tried to make them more complicated and
  confusing than they need to be."
- "All songs need recomposing to fit more into the idea of a quiet Christmas evening with traditional songs that are
  not boring but also not confusing."
- "I want you to excel through excellent use of the C64 music capabilities, not through trying to be overly smart and
  creating music that is very challenging to listen to."
- 18:00 to 21:15 (Region 5, Bells): the lead is "seriously off-key", "grating and hollow". Needs a complete rewrite.
- Region 1 (Embers): the arpeggios are too ... (the sentence was cut off; read as too fast and too prominent).
- 24:00 (Region 6, Wassail): "some high pitched flute like instrument that keeps repeating the same tone progression
  sounds very grating".
- 23:45 (Region 6): "really really like ... great contrast of super low bass and nice melody above. May have
  benefited from a few more tempo variations and more drive in general as it right now sounds a bit like dragging on."
- 28:00 (Region 7, Holy Night): the favourite in style and composition, but the trumpet-like lead has a roughness
  "like quickly drizzling rain drops on a metal foil", only on its lower and middle notes (27:45, 28:35). "Almost a
  show stopper."
- 33:00 (Region 8, Gloria): the lead "quickly rises to maximum volume", "like an effect that is worn out quickly".
- After the recomposition: a new YouTube video, and README.md and the related documents updated.

## Direction

- **Traditional arrangements of the carols.** The melody is stated clearly, in its normal rhythm and metre, at a
  natural tempo, and can be sung along. Harmony is functional and warm (I, IV, V, vi, ii, secondary dominants,
  passing and suspension chords, a pedal point at a cadence). Colour chords (add9, maj7, sus4) are seasoning, not
  the main dish. No cantus firmus in augmentation, no phasing, no prolation canons, no 5/4 hockets, no rootless
  shimmer chords.
- **Variety comes from arrangement, not from structure.** Each carol gets two or three verses with a different
  dress each time: solo with soft accompaniment, then a counter-melody, then the full ensemble; a key change only
  where it is earned (between carols, a prepared modulation). Intros and links are short and use the carols'
  own phrases.
- **The SID craft is the showcase.** Warm, expressive instruments: pulse-width breathing, delayed vibrato,
  filter envelopes that open on each note, soft arpeggio chords at moderate speed (one chord per beat or half
  bar, 3-4 frames per step, under the melody, never louder than it), echo voices made from extra SIDs, a
  deep and clean bass, a real drum kit made from noise and triangle programs where the music moves, detuned
  unison pads on SIDs 8 and 9.
- **Sound rules from the listening and the timbre lab** (docs/reviews/timbre-lab.md):
  - no ring modulation on melodic voices (the Region 5 bells' modulators were not at harmonic ratios: off-key);
  - no hard sync with a swept slave pitch on a lead (Region 6 fiddle: grating);
  - no narrow pulses (below about 0.3) on leads in octave 5 and above;
  - leads never share a pitch range with an accompaniment voice of the same waveform in unison; the lead's
    echoes are not detuned against a lead with vibrato (see the timbre lab for the measured cause of the
    Region 7 roughness);
  - dynamics: a lead swells over a phrase, never to full level within a beat or two.
- **Tempo and drive.** 60-100 BPM across the cycle, with rubato at phrase ends (ritardando through a longer
  frames-per-beat in the last bar of a section) and livelier regions (Region 4, Region 6's dance, Region 10's
  Jingle Bells) with a steady pulse in bass and drums.
- **Keep:** the carol list and region order (the YouTube song list), the ten-region circular form, Region 6's
  deep bass under a melody, Region 7's aria-to-choir form, the 8-UltiSID completeness rule, public-domain melodies.
