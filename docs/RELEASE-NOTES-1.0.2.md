# Release 1.0.2: the C64 sound multiplied

## After 1.0.2 (unreleased)

These changes are on the branch `scene-fix-after-1.0.2` and are not yet released. The music and the cycle length
are unchanged; only the picture and the animation change.

- Window, fir: a lone 2 x 2 dot of moonlight on the fir top nearest the moon is gone (fix A). Detached black
  specks of up to 4 pixels in the window sky become sky.
- Window, moon: the moon is the rasterised ideal disc, round on the display (9 x 9 pixels, mirror-symmetric), on
  plain sky instead of a 15 x 12 pixel blob (fix B). It sits high in the sky, on the golden section of the
  window's width, above the line of the mantel (the user chose the highest of three heights).
- Window, snow: the ground under the moon no longer reads as a bright lake (fix B2). It is dark snow with a sparse
  sprinkle of moonlit glints, denser towards the horizon, and fir shadows that radiate from the point on the
  horizon below the moon.
- Candles: each candle changes its image on most frames instead of 2.6-6.8 % of them, and the three flames lean
  together towards the window in windy spells (fix C). Only the snow's slow mean wind moves them; its gusts and
  eddies do not, so the link to the weather is not a fixed reply to each gust. All three can be redrawn in one
  frame, at most 180 REU bytes.
- Fire: calmer motion (F0). The rise speed changes smoothly within each 2.56 s segment (by at most 0.5 rows per
  frame), and the turbulence keeps the same strength throughout each segment instead of swelling in the middle,
  so the flicker no longer speeds up and slows down every few seconds.
- Candles after the review of the scene-fix video: each flame sways slowly and gently on its own (one sway in
  about 5 s, the three a third of a turn apart) and stands still otherwise; it flickers faster and harder, leans
  towards the window and gets shorter only when the wind outside draws air through the window frame. One lean
  step moves the tip 0.5 px (0.3 px before), from -2.5 to +2.9 px. A first version flickered on every frame even in
  still air, which the user found too hectic ("as though the candles are standing in extremely turbulent air");
  on the C64U the candle images now change on 11-16 % of frames (that version: 99.5 %). The candle bodies are
  flame orange on the lit side and the firelight colour across the body, so they brighten and dim with the fire
  like the rug (on the C64U: body brightness standard deviation 4.1, scene-fix video 1.1, 1.0.1 2.4), with a larger
  warm glow on the wall round each flame.
- Colour after the same review: the room is lit more brightly (its dark share had grown to 40 % against 25 % in
  1.0.1) and the lit tones are orange again instead of beige (entry 6 at a middle fire level (183, 101, 33); 1.0.1
  (155, 79, 34), scene-fix video (184, 117, 69)). Room lightness on the C64U: OKLab L 0.328 (1.0.1: 0.327,
  scene-fix video: 0.318).

## Summary

Release 1.0.2 is an artistic revision of 1.0.1. It changes the music, adds an optional digitised-sound layer and
regrades the picture. The program, the file names, the keys and the 16 MB REU requirement are the same.

- All 18 carols are re-arranged in C64 idiom spread over ten SIDs. The melodies are unchanged.
- The Ultimate Audio sampler plays 12 short recordings (15 hits in the cycle) from a bank in the REU at `$C00000`.
  Without the sampler the music plays unchanged.
- The picture is regraded so that the fireplace is the room's only light and the colours stay warm.
- The cycle is 137,292 frames (2,739.02 s, 45:39) long, against 134,052 frames (44:34) in 1.0.1.
- The C64U recording and the video exports are summarised under Verification.

This release was updated after the user reviewed the first 1.0.2 export. That update recomposes Hark! The Herald
Angels Sing, makes the We Wish You arpeggios lighter, and makes three rounds of picture and animation changes. They
are listed under "Update after the first export".

The user listened to the first 1.0.2 export and to a host render of the recomposed Hark! ("much better"). The
statements about sound quality below come from the score, the render oracle and measurements. The judgements that
still need a person are listed at the end.

## Update after the first export

The user reported these problems in the first 1.0.2 export. Each one has a fix:

- **Hark! sounded menacing.** It now plays as a festive town band. The old version had a Leslie organ playing a
  one-frame arpeggio chord, with diminished passing chords. We Wish You a Merry Christmas keeps its 5/4 hocket, and
  its arpeggios are lighter. Details are in the Music table.
- **The candles looked flat.** The wax is now drawn as a lit cylinder:
  - Lambert shading across the body, turned towards the fire;
  - a dark limb and a highlight stripe;
  - a terminator with reflected light;
  - a lit top rim and lip, a darker foot, and a molten pool under the wick.

  The candle flames are pale yellow, with the core in the middle and a dark wick.
- **The candle flicker showed its bounding box.** A candle frame now differs from the still image only inside a
  feathered flame mask. The patch border and the wax are identical in every frame; the build asserts this and a test
  checks it. The halo is a solid 2 px aura with no dotted ring.
- **A dark brown patch behind the low fire came and went with the flames.** The back wall of the firebox is now
  steady in every rendered fire frame.
- **Candle and fire motion.** Candles rest most of the time:
  - the sway moves on 1 frame in 32 and the height on 1 in 128;
  - a draught comes on 1 in 2,048 frames per candle;
  - the engine copies at most one candle per frame.

  The fire has 2,048 frames, played as 16 segments on 8 keyframes with steps k+2 and k+3. In a simulation, the share
  of segments that return within 15 s fell from 26 % to 3 %. The flames are taller and narrower, the white core stays
  in the lower third of a tongue, and the fire's light falls on the tops of the front logs.
- **Room light.** The room tones follow a smoothed fire level from a table in the REU, so the walls brighten and dim
  with the fire.
- **Tree LEDs.** A round of changes made the LEDs brighter and faster: a 5.1 s glow per colour, 2 px wide, with a
  longer lit phase. The user approved them as they are now.

The grades and measurements are in `docs/reviews/picture-1.0.2/realism-review.md` and `realism-review-2.md`, with
before and after images. The C64U frame time stays within budget: `effects_peak` was 2,204 cycles in the master
recording (the first 1.0.2 master: 2,365).

## Why the 1.0.1 music sounded thin

The measurements are in `docs/reviews/multisid-1.0.1.md` (1.0.1 build, host analysis, nobody listened). Ranked causes:

1. Few independent lines at once: median 3.5 per carol, and 45 % of the busy time had three or fewer.
2. One SID carried the mix: the loudest SID held a median 50 % of the signal (SID 4 in 12 of 18 excerpts); the
   effective number of SIDs had a median of 2.9 and was 1.0 in Away in a Manger.
3. SID 10 never sounded and SID 9 was a detuned copy of SID 8.
4. The pan setting is per UltiSID, not per SID, so SID 4 sat on the left and the left channel was a median 2.9 dB louder.
5. Static timbres: 49 % of notes used a plain waveform with an envelope, no instrument used a looping wave table and
   the only filter mode used was low-pass.
6. Orchestral instrument names and block-chord hymn harmony instead of arpeggios, wave sequences, filter sweeps per
   note and drum programs.

## Music

Direction: multiply the C64 sound instead of replacing it (`docs/DIRECTION.md`, "Release 1.0.2"). Tunes stay
traditional. Verses develop instead of only changing instruments. Every carol has its own palette. Region 7 (O Holy
Night) keeps its form. The reference carols were written first and reviewed (`docs/reviews/reference-1.0.2.md`), then
the other 14 (`docs/reviews/carols-1.0.2-review.md`, an independent review that was applied carol by carol).

| Carol | Region (start) | Arrangement |
| --- | --- | --- |
| Jingle Bells | 1 (0:00) | Gently swinging sleigh ride at 107 BPM (swing 18 + 10 frames), quarter-note walking bass, tune in the canon an octave below, two sleigh-bell samples |
| Deck the Halls | 1 (0:00) | Renaissance dance band at 125 BPM: PWM shawm, recorder with a trill wave table, lute, sackbut, tabor, fifth-flipping drone, tambourine sample |
| Good King Wenceslas | 2 (3:25) | Folk band at 83 BPM: fiddle, then concertina and whistle in octaves with one-frame glint arpeggios, then a 19-bar canon; guitar sample |
| O Tannenbaum | 2 (3:25) | Chamber waltz at 94 BPM: written dulcimer tremolo, legato cello with a glide, violin |
| The First Noel | 3 (7:58) | Canons and stretto kept; viols with their own low-pass and a bow bite, sackbut blat |
| Hark! The Herald Angels Sing | 3 (7:58) | Festive town band at 94 BPM (recomposed after the first 1.0.2 export): cornet tune, two-horn chorale, tuba oom-pah, glockenspiel broken chords, flute descant in the last eight bars, sleigh bells; plain diatonic harmony. The 1.0.2 export had a Leslie organ as a one-frame (50 Hz) arpeggio chord in F3-D4 with diminished passing chords, which the user found menacing |
| We Wish You a Merry Christmas | 4 (13:25) | 5/4 clockwork hocket kept and rebalanced; arpeggios across SIDs 1, 5 and 8, made lighter after the first export (PWM pulse, open low-pass with resonance 2 instead of 9 and 11, dominant ninths instead of b9s) |
| Jolly Old Saint Nicholas | 4 (13:25) | Toy-shop 4/4 at 83 BPM: toy piano, whispered lines through a high-pass, bassoon glides, tick-tock; wood block sample |
| Carol of the Bells | 5 (18:27) | Carillon in 3/4 at 125 BPM, bells and a hocket panned between the sides; three bell hits and a handbell as samples |
| Ding Dong Merrily on High | 5 (18:27) | Change ringing: Plain Hunt peal panned odd and even, clarion with slurred Gloria, Gloria canon a bar later |
| God Rest Ye Merry, Gentlemen | 6 (23:02) | March over the very deep plucked bass, hard-synced reed, band-pass noise wind, interlocking off-beat chords; chime sample |
| I Saw Three Ships | 6 (23:02) | 6/8 jig three times: fiddle, bodhran, PWM accordion, tin whistle, Irish cuts; tambourine sample |
| O Holy Night | 7 (27:40) | Aria that grows into a choir (form kept): the harp answers from SID 8 while the aria sings on SID 4, refrain 2 has six lines instead of eleven |
| Angels We Have Heard on High | 8 (32:41) | Radiant counterpoint at 83 then 94 BPM: breathing square, band-pass viola, Gloria passed between instruments and run in canon, timpani falling a fifth; crotale sample |
| O Come, All Ye Faithful | 9 (37:14) | Majestic organ with two choirs, terraced over three verses (small first, trumpets and upper ranks from verse 2, verse 3 the climax); choir "ooh" afterglow |
| Away in a Manger | 9 (37:14) | Chamber trio at 75 BPM in 3/4: flute, clarinet with its own alto line, legato cello, plucked harp; harp sample |
| Silent Night | 10 (42:10) | Lullaby in 6/8 at 2.4 s per bar: every harp string plucked, legato slurs on the dotted turns, tune never decorated |
| Joy to the World | 10 (42:10) | New after Silent Night: restrained 2/4 hymn at 83 BPM in D-flat, flugelhorn with a swelling low-pass, glass bell echo, music-box goodnight; glockenspiel sample |

Region start times are exact to the frame (start frames 0, 10,320, 24,008, 40,352, 55,520, 69,300, 83,256, 98,304,
112,016 and 126,836 at 50.124542 frames per second). The second carol of a region starts later within the region; its
start time was not measured and is not listed.

Region 3 lost the 1.0.1 solo opening of The First Noel so that Hark! fits in its length. Region 10 grew from 151.8 s to
209.1 s because Joy to the World is a full carol.

### Multi-SID orchestration

All eight UltiSIDs play at chip volume 15 for the whole cycle and each has its own filter. SIDs 1 to 4 are panned
left and SIDs 5 to 8 right, with the loud roles spread over both sides. The socket SIDs 9 and 10 carry only optional
lines (nothing essential), so a machine without socket chips plays the whole music.

Measured with `tools/multisid_report.py` on 30 s excerpts (reference carols; 1.0.1 against 1.0.2):

| Carol | Excerpt | Loudest SID share | Effective SIDs | Left minus right (dB) |
| --- | --- | --- | --- | --- |
| Jingle Bells | chorus 1 | 61 % (SID 4) to 44 % (SID 7) | 2.0 to 3.3 | +5.9 to +0.6 |
| Carol of the Bells | upper bell | 34 % to 28 % | 4.1 to 5.1 | +2.0 to -2.2 |
| O Holy Night | refrain 2 | 59 % to 31 % | 2.6 to 4.6 | +4.8 to -1.6 |
| Silent Night | verse 2 | 61 % to 54 % | 2.1 to 2.8 | +6.6 to -1.9 |

Plain instruments (no filter, pulse-width modulation, wave table or vibrato) fell from 59 % to 35 % of the notes in
Jingle Bells, 78 % to 20 % in Silent Night and 43 % to 39 % in Carol of the Bells; in O Holy Night they rose from 7 % to
11 %. The left and right differences use the preview's model of the pan gains. They have not been compared with a
recording of the 1.0.2 cycle. `tools/multisid_report.py` was not run on the C64U recording.

Techniques now in the foreground: one-frame arpeggios and chord flips, wave-table trills and sequences, per-note
filter envelopes, high-pass and band-pass voices, pulse-width sweeps, delayed vibrato, portamento and slurs, SID
drums, and interlocking figures between the left and right SIDs.

### Full-cycle verification of the render (host)

From `build/cycle-stats.json`: 137,292 frames, stream 1,635,416 bytes (1.0.1: 1,377,543), 0 discrepancies between the
score and the traced registers, 0 routing problems, 0 sustain retriggers, no window retries.

## Samples

12 recordings are in the bank and 15 hits occur in the cycle. The library holds 28 recordings (2.86 MB) in
`music/samples/`; only those the score uses are packed into the bank.

| Recording | Hits | Where |
| --- | --- | --- |
| sleigh_shake1, sleigh_shake2 | 1 each | Jingle Bells |
| tambourine | 2 | Deck the Halls, I Saw Three Ships |
| guitar_g3 | 1 | Good King Wenceslas |
| woodblock | 1 | Jolly Old Saint Nicholas |
| bell_f3 | 3 | Carol of the Bells |
| handbell_g6 | 1 | Ding Dong Merrily on High |
| chime_b2 | 1 | God Rest Ye Merry, Gentlemen |
| crotale_c6 | 1 | Angels We Have Heard on High |
| choir_ooh | 1 | O Come, All Ye Faithful (afterglow) |
| harp_ds4 | 1 | Away in a Manger |
| glock_c6 | 1 | Joy to the World |

Rules: a sample never carries a melody, bass or harmony; some carols (The First Noel, Hark!, We Wish You, O Holy Night,
Silent Night) use none; no sample sounds across a song boundary.

Licences (`music/samples/PROVENANCE.md` lists the source URL, author, licence, download date and every edit):

- University of Iowa Electronic Music Studios, Musical Instrument Samples: crotale, glockenspiel, guitar, tambourine,
  wood block (of the 28 files, 11 are from Iowa). The project page allows use "for any projects, without
  restrictions". This is a permission, not a Creative Commons licence.
- Freesound uploads under CC0 1.0: HMTSCCSound, brittgym98, PhonosUPF, ShangusBurger and others. Only the lossy
  preview (about 128 kbit/s MP3) was available without a login, so these files carry low-level codec artefacts.
- Wikimedia Commons files under CC0 1.0: gsb1039 (clock chime) and The Midnite Wolf (sleigh bells).
- No attribution is required by any of these licences. Credit is given anyway in the README and the video description.
- Excluded: Philharmonia Orchestra samples (the licence forbids distributing them as is) and CC BY-SA recordings
  (share-alike).

Memory: the bank is 1,262,286 bytes at REU `$C00000` (limit 4 MB). The music stream (1,635,416 bytes) and the fire
frames end below `$C00000`; the build asserts this. The sampler reads its samples from `$1000000 + REU offset`.

Playback: the register stream carries a record `$FD offset value` (stream version 2) that writes to `$DF20 + offset`.
The player runs it only if the sampler was detected at start and otherwise skips it. A version 1 stream still plays.

Level: `sidnoel.cfg` sets `Vol Sampler L/R = -6 dB` and pans the sampler pair like the UltiSIDs. Hit volumes are 30 to 36
of 63 (32 is unity). The levels were calibrated on the C64U on 2026-12-07 (`docs/STATE.md`, "Calibration").

## SIDWave 0.12 integration

SIDWave 0.12 (language 1.7) compiles the Ultimate Audio sampler. The score's `sampler:` block defines the samples and
SIDWave produces the hit events and the bank file. `music/digi.py` `digi()` only writes the hits into the score. The
SID register writes of a score with its sampler voices removed are the same as the SID-only score, so the SID fidelity
checks are unchanged (Region 7 renders to the same image with SIDWave 0.11 and 0.12). SIDWave 0.12.0 limited a sampler definition to
98,304 samples, which blocked the choir recording (108,800 samples before conversion). The cycle, including that
recording, renders with SIDWave 0.12.1.

## Picture

Root causes of the orange cast of 1.0.1 (`docs/reviews/picture-1.0.2/README.md`; none was a single global setting):

1. The area within 120 px of the fire could use the orange flame palette entries, so 4,024 room pixels and the candle
   wax used flame colours.
2. Palette entry 7, the firelight, had been overwritten with the near-white flame core.
3. All room entries lay on one orange hue line, with no light material colour.
4. The flame entries were fitted to the painted flames and clipped.
5. A global chroma gain of 1.15 was applied to every palette.

Changes in `art/upic_build.py` and `art/upic_scene.py`:

- The painting's light is divided out and each pixel is lit again by the fire: amber near the opening, the painting's
  own warm light farther away, with brightness falling off with distance and the luminance of each pixel kept.
- One palette entry per material role (shadow, dark and mid tones, needle green, light fabric and wax, firelight).
  Flame entries are limited to the fire, the candle flames and the bauble glints.
- Flame entries lie on the fire simulation's colour ramp. Low fire is redder and dimmer, high fire whiter.
- The tree's whole silhouette is drawn from black, the warm dark, the warm mid tone and a dark needle green, which gives
  dark gaps and lit tips. Single static pixels that are much lighter than all their neighbours are removed in the far
  room, the left chair and the tree.
- The chroma gain is 1.0.

Measured on the still at mid fire (1.0.1 to 1.0.2, 1.0.2 is iteration 5): pixels in the strong orange band 15.9 % to about
4.6 % of the room; flame entries outside the fire 4,162 to 0; snow grey in the room 551 to 0; bright isolated pixels
on furniture 54 to 19 (6 on the left chair, all of them the fabric's own dither). Material lightness and chroma stay
within 0.004 of iteration 3, which kept the 1.0.1 hue. In the first 1.0.2 export the fire frames were unchanged from
1.0.1. The update after that export renders them again (see "Update after the first export").

The CRT export is lighter than in 1.0.1; the settings are in `docs/YOUTUBE.md`.

## Engineering fixes found on the way

- **Song skip and filter mode.** The seek record for a song start restored the volume register with the stream's last
  value, which could drop a filter-mode bit that the music had set. `skip_land` now takes only the volume nibble from
  `vol_target`, and `tools/seek_table.py` allows filter-mode writes after the ramp. The scene was rebuilt with the
  1.0.2 cycle.
- **Sampler detection and telemetry location.** The first version kept the sampler variables in `$0280-$029F`, which
  `effects_init` clears, and detection silently failed on hardware. They now live at `$02A0-$02E2`, with a regression test.
  Sampler detection runs at 1 MHz before the turbo is enabled.
- **Loader.** The loader accepted only stream version 1. It now accepts versions 1 and 2, with a regression test.
- **Sampler start sequence.** A hit writes control 0 first, then start address, length, repeat points and divider, then
  control, volume and pan, which follows the FPGA source. Without the first write a repeated hit on a finished voice was silent.
- **Mixer value.** The C64U writes a one-digit dB value with a leading space (" 0 dB"). `capture/prove.py` now does the same.
- **Test hang guards.** A per-test time limit (`SIDNOEL_TEST_TIMEOUT`, default 900 s) and cycle caps on the emulated
  6502 call loops.
- **Preview determinism.** The sampler preview test uses absolute units and the difference to a sampler-free render,
  because the random SID power-on transient changed the peak normalisation.
- **Preview.** The host preview models the sampler with the calibration measured on the C64U.

## Verification

Host: render of the whole cycle with 0 discrepancies, score checks, stream checks and `./build.sh ci` (526 tests passed, coverage 93.38%).
Reference checks of the full cycle (`tools/check_preview.py`): peak 0.89, 0 clipped samples, 0 clicks, no silences,
largest step at the loop seam 0.0047.

C64U probe of the first 1.0.2 build (60 s): all 13 checks pass. The 180 s probe of the updated build passed every check
except the packet check: 1 video packet was lost on the network, so 1 frame was missing from the capture. Probe of the
first build: `late_irq` 0, `overruns` 0, work, fire and snow skipped 0, `pal_late` 0.
The sampler is detected (`$02A0` = `$80`, 128/128) and 21 sampler records executed. Envelope correlation 0.86 and
0.82; 0 bad frames; 0 missing or late packets.

The numbers below are from the updated build (run `final-20261211-103`, build id 6d3223fd, recorded on
2026-12-11). The first 1.0.2 build (run `final-20261210-102`) had the same results, except where noted.

C64U full-cycle recording (277,873 engine frames, 92 min):
- **Player:** `late_irq` 0, `overruns` 0, work, fire and snow skipped 0, `render_late` 19, 715 sampler records.
- **Frame time:** `effects_peak` 2,204 cycles (first 1.0.2 build: 2,365); `work_peak` 2,699, which includes the wait
  for a missed palette reply (25 missed).
- **Audio:** 0 missing or late audio packets.
- **Network loss:** 19 video packets were lost on the way to the host, so 19 frames are missing from the capture.
  Each missing frame was concealed by repeating the frame before it (`capture/repair_capture.py`).
- **Bad frame:** 1 frame (capture frame 204580) is a one-frame on-screen glitch of the kind described under Known
  limitations, and was replaced the same way.
- **Alignment:** 0 mismatches.

The first 1.0.2 build had 0 lost packets, `render_late` 22 and 2 bad frames.

Export (OBS 33.0.2, C64 Stream 1.2.1, Classic CRT with `scan_line_distance` 1.0, strength 0.2, blur 0.25):
- **Frames:** 137,292 of 137,292 frames matched. OBS skipped 8 of 138,392 render frames. The frame map skipped 3
  duplicated recorded frames (1938, 1972, 1983) and 4 source frames that OBS showed as a repeat of the previous frame
  (limits: 8 each).
- **Scanlines:** peak 72.9; 733 of 15,006 line samples without a contiguous gap (limit 1,500).
- **Title sequence:** 0 problems in 601 frames.
- **Audio:** checks of the single cycle pass (silence, clipping and DC, loudness range, envelope correlation, clicks,
  A/V sync).
- **6x file:** 6 x 137,292 = 823,752 frames, video duration error 0.0006 ms. The worst audio join differs from its
  source by 2.5 % RMS over 10 ms (limit 45 %).
- **Files:** `christmas-after-dark-6x.mp4` is 4:33:54, 823,752 frames, 16,405,694,934 bytes.
  `christmas-after-dark-single-cycle.mp4` is 2,739.02 s, 137,292 frames, 2,726,005,456 bytes.

During the export, most of the run directory (the capture and the OBS recording) was deleted by accident. This
happened after the frame matching and both 4K encodes had finished. The 6x video track and both encoded cycle
segments survived. The 6x audio was therefore rebuilt from the AAC track (320 kbit/s) of the encoded cycle, not from
the capture's PCM: decoded, trimmed to the exact cycle length of 131,472,842 samples, and encoded once more. The
single-cycle file is the original encode.

The A/V check gives the same result as the first 1.0.2 export: the envelope residual is −14.2 ms at the start and
+1.5 ms at the end (first export: −14.3 and +0.9 ms).

Already measured on the C64U on 2026-12-07 with test scenes (`docs/STATE.md`): all hits sound, onset errors of 0.74 to
2.07 ms against a limit of one frame, 484 records in 80 s with `late_irq 0`, `overruns 0`, pitch within 3 ppm of the
prediction, linear volume law, and silence after the last hit.

## Known limitations

- PAL and the C64U only. The Ultimate 64 may work but is untested for this release. A sampler needs firmware 1.2.1; on
  older firmware avoid voice 5 (`$DFC0`), which broke USB (GideonZ/1541ultimate issue #1032).
- The Freesound recordings are lossy previews. They are short accents, so the artefacts are masked.
- The panning of the sampler has a one-third crosstalk between channels, which is the mixer's Left 3 and Right 3 setting.
- The host preview and the level measurements use the reSIDfp 8580 render as the reference for the UltiSIDs. Socket SIDs
  are louder than UltiSIDs on hardware and are not level-calibrated.
- A filter keeps its last setting while its owner voice is silent, so a region starts with the filter of the previous one
  until its own filter owner plays.
- The 1.0.2 chapter times for the second carol of each region are approximate (see above).
- One-frame picture glitches: in rare frames the picture is drawn one raster line late from some row on. The first
  1.0.2 recording had 2 such frames in 92 minutes and the updated build had 1. Each was replaced by a repeat of the
  previous frame in the video. The cause is not established. The suspect is an external bus stall of about 12 us,
  for example from a REST memory read, or firmware or FPGA behaviour. The player code and the sampler records are not
  involved.

## Subjective judgements still requiring human listening or viewing

None of these has been judged by a person.

1. Jingle Bells: does the 18 + 10 frame swing feel gentle; are the noise kicks on 1 and 3 heard as a kick or a click;
   does the high-pass "chick" sound like a comp?
2. Carol of the Bells: does the band-pass square read as a bell and not as a wood block; is the pause at the second
   cadence effective?
3. O Holy Night: does refrain 2 with six lines instead of eleven still have the grandeur of 1.0.1; is the 0.9 s of
   vibrato beating against counter B audible?
4. Silent Night: do the legato turns sound sung or smeared; is the plucked harp too busy?
5. All carols: does each have its own character; is there real happiness in Deck the Halls, Hark!, Jolly Old Saint
   Nicholas and the jig; is any carol too busy, too loud or too sleepy?
6. The samples: are they audible without standing out at volume 30 to 36; is any hit placed unmusically?
7. Balance of ten SIDs at volume 15: is the stereo picture natural; is anything too loud?
8. Picture: is the room warm enough with the fireplace as its only light; are wood, stone, fabric and wax
   distinguishable; is the tree dense enough with dark inner shadow; is any bright pixel visible on the chairs; does the
   CRT export look right and not too dark?
9. Whether the music is acceptable as a whole at video length (about 4.5 hours) without fatigue.
