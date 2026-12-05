# Timbre lab: the sound faults the user heard in the 1.0.0 video (2026-12-05)

## Summary

The user heard five faults in the CRT video `capture/out/upic/final-20261205-rc8`. Video time equals cycle time
there, within 0.3 s; this was checked by envelope correlation with the host reference. Each fault has a measured cause in
the score's sound design. None comes from UltiSID or from SIDWave: an isolated hardware test of the Region 7
lead on the C64U matches the reSIDfp emulation within 1 dB on every note.

| Time | Region | Fault heard | Measured cause |
| --- | --- | --- | --- |
| 18:00-21:15 | 5 Bells | lead "seriously off-key", grating, hollow | ring-modulated triangle bells whose modulators sit at non-harmonic ratios (an octave and a bit): only 7 % of the bell's energy lies on the harmonics of the written note |
| 24:00 | 6 Wassail | high, flute-like, grating, repeats the same progression | hard-sync fiddle: the audible slave climbs from a fourth to a twelfth above each note (up to MIDI 98-103, 2.3-3 kHz); the sweep repeats on every note |
| 27:45, 28:35 | 7 Holy Night | "drizzling rain drops on a metal foil" on the lower and middle lead notes | beating between the vibrato lead and steady partials at the same pitch from the harp arpeggio (same register G3-C5, pulse wave, same SID) and from the lead's own delayed, detuned echoes |
| 33:00 | 8 Gloria | the lead rises to full level at once and wears out | a breath instrument in octaves 6-7 (up to MIDI 103) with attack 7 (80 ms) to sustain 12 on every note: each note jumps to its full level |
| 0:00-2:48 | 1 Embers | arpeggios | rootless three-frame shimmer chords that run through the whole region (not measured further; the region is rewritten) |

## The isolated hardware test (Region 7 lead)

`tools/sid_lab.py` writes a stream that plays thirteen voice configurations, one at a time, on seven notes from G3
to G5. The configurations are the Region 7 aria exactly (pulse 0.40 breathing 0.36-0.48, delayed 5 Hz vibrato,
one sawtooth frame at the attack), each of its features alone, square, narrow pulse, triangle, sawtooth, the aria
through the SID 4 filter, the echo path on SID 1 (cutoff register 85, volume 5), and the aria, pulse and triangle
on socket SID 10 (ARMSID). `capture/play.py` recorded it on the C64U (firmware 1.2.1, 0 lost packets, RAM
settings restored), and `tools/lab_compare.py` compares the recording with `tools/preview.py` note by note:

- inter-harmonic floor (energy outside the note's harmonics, relative to the harmonics): hardware minus emulation
  within +-0.8 dB for every UltiSID configuration and note; the socket SID within +-3 dB;
- burst measure (kurtosis of 2 ms energies above 2 kHz): equal within the measurement noise.

So the aria voice is clean on UltiSID and on the ARMSID, at every pitch. Moving the lead to a socket SID would not
change the sound. Per-note data: `timbre-lab/lab-notes.json`; spectrograms: `timbre-lab/*.png`.

## The Region 7 roughness in the mix

At 28:33-28:39 only six voices sound: the lead (SID 4, voice 12), its two echoes (SIDs 1 and 5, 22 and 44 frames
later, detuned by -4 and +4 cents, through a nearly closed low-pass), the harp arpeggio (SID 4, voice 10, pulse
through a resonant low-pass), and two quiet triangles. Rendering subsets of these voices (`r7-combination.png`):

- lead alone: clean harmonic lines;
- lead with harp and echoes: rows of beads between 1 and 3 kHz, a beat of 5-25 Hz. The lead's vibrato moves
  each harmonic by +-1 % (+-20 Hz at 2 kHz) through the steady partials of the harp, which plays the same pitch
  classes in the same octave, and through the echoes, whose vibrato is out of phase by 22 or 44 frames;
- amplitude-modulation depth at 20-200 Hz in the 0.5-1.5 kHz band: 0.08 for the lead alone, 0.24 for the mix.

The harp's range ends at C5, which is why only the lead's lower and middle notes are rough.

## Rules for the recomposition

1. No ring modulation on melodic voices unless the modulator is at an exact harmonic ratio (1:1, 2:1).
2. No swept hard sync on a lead.
3. A vibrato lead is never doubled at the unison, and never accompanied in the same octave by a steady voice
   that plays its pitches. Accompaniment sits below the lead, or above it with triangles.
4. Echo voices of a vibrato lead: no detune; or the lead has no vibrato; or the echo only sounds in the lead's
   rests (short phrase-end echoes).
5. Arpeggios accompany: below or around the tune, quieter than it, at a moderate speed, and complete chords with
   roots, not rootless shimmers.
6. Leads stay below about MIDI 88. A swell grows over a phrase through `dyn`, not through a fast attack to full
   sustain on every note.
