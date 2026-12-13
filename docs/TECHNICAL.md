# How Christmas After Dark works

This document explains the whole production: how a real Commodore 64 plays 45 minutes of ten-SID music while
drawing a full-screen animated fireplace, how every byte fits into memory, and how the video was made and checked.
It assumes some curiosity about computers, but no knowledge of C64 programming. Terms are explained where they first
appear, and there is a glossary at the end.

## Summary

- **The machine.** A [C64 Ultimate](https://www.commodore.net) (C64U): a modern, FPGA-based Commodore 64. It has the original 6502-family CPU
  design, a CPU turbo of up to 64 MHz, a 16 MB RAM Expansion Unit (REU), and eight emulated SID sound chips (the
  "UltiSIDs") besides two real SID sockets.
- **The music** is written as Python scores, rendered offline into a list of SID register writes per video frame
  (50.12 per second), and stored in the REU. On the C64 a small player copies one frame of register writes to the
  sound chips every frame. Nothing is synthesised on a PC: the C64's own sound chips make every sound. Since
  release 1.0.2 a few records in the same stream also trigger short recordings that the C64U's Ultimate Audio
  sampler plays from a bank in the REU.
- **The picture** is 384 x 256 pixels in 16 colours, drawn with Aleksi Eeben's [uPic](https://csdb.dk/release/?id=263889) technique: the normal display is
  switched off, and the CPU, at 64 MHz, changes the screen border colour once per pixel, in step with the TV beam.
- **The animation** (fire, candles, falling snow, tree lights, the light outside) is computed on the C64 in the
  short pause between two pictures, the vertical blank. The fire is a pre-rendered "video texture" streamed from
  the REU. The snow is a small physics simulation with changing weather.
- **The video** is captured from the C64U's digital video and audio streams, checked frame by frame against what the
  program must have drawn, and turned into a 4K video with a short title sequence. A second edition passes the
  frames through a CRT (tube TV) look.

```mermaid
flowchart LR
  S["Python scores<br>music/"] --> W["SIDWave compiler<br>and 6502 trace"]
  W --> R["Register stream<br>cycle.reu"]
  A["Scene art<br>art/"] --> B["upic_build.py"]
  R --> B
  B --> REU["scene.reu<br>16 MB image"]
  N["6502 source<br>native/upic/"] --> P["64tass"] --> PRG["scene.prg"]
  REU --> C["C64 Ultimate"]
  PRG --> C
  C --> V["Video and audio<br>network streams"]
  V --> X["Checks, intro,<br>4K and CRT export"] --> Y["YouTube video"]
```

## 1. The machine

| Part | What it is | How this project uses it |
| --- | --- | --- |
| CPU | 6510 (a 6502 variant), normally about 1 MHz | 64 MHz turbo: fast enough to draw pixels by hand |
| VIC-II | the video chip | Display switched off; only the border colour is used |
| SID | the sound chip: 3 voices each | 10 SIDs: 8 UltiSIDs (emulated in the FPGA) + 2 sockets |
| REU | RAM Expansion Unit, 16 MB here | Music stream, fire frames, palettes, candles, the picture |
| UCI | Ultimate Command Interface | Loads files from USB/SD; sets the 16 palette colours every frame |
| RAM | 64 KB | Code, state, the 48 KB picture |

The C64 has 64 KB of RAM, and the picture alone takes 48 KB, so almost everything else lives in the REU and is
copied into RAM in small pieces when it is needed. The REU copies by DMA (direct memory access): the CPU names
a source, a destination and a length, and the REU moves the bytes on its own.

The eight UltiSIDs carry all essential parts. The two socket SIDs only add width and echo, so the piece is complete
without physical SID chips.

## 2. The music

1. **Scores.** Each of the ten regions of the cycle is a Python module in `music/regions/`; `music/cycle.py` joins
   them. Carols are traditional and in the public domain; the arrangements are original. Each region has its own
   style, instruments, SID technique and tempo (table below). Tempos are whole numbers of video frames per beat, so
   every note falls on a frame.
2. **Compile and trace.** `tools/render_stream.mjs` compiles windows of the score with the [SIDWave](https://github.com/chrisgleissner/sidwave) compiler ([npm package](https://www.npmjs.com/package/sidwave)) and runs
   each in a 6502 emulation of the real player. The output is, for every frame, the list of SID registers that
   changed.
3. **Splice.** Windows overlap and are joined at a frame where both traces have the same register state, so the
   joins are inaudible. The first window starts with the end of the cycle, so the loop from the end back to the
   start is ordinary musical continuation.
4. **Stream format.** Per frame: pairs of (register index 0-249, value), ended by `$FF`. `$FE` means "restart at
   frame 0". Version 2 adds the record `$FD offset value`, which writes `value` to the Ultimate Audio sampler
   register `$DF20 + offset`; the records come from SIDWave's sampler events (`sidwaveSamplerEvents`) for the score's
   `sampler:` block, written by `tools/render_stream.mjs`, and the header is version 2 only when there are any. The REU
   image starts with a 256-byte header (magic, frame count, offsets, checksum,
   build id). SIDWave's sample bank (`<stream>.ua.bin`, `.ua.json`) sits in the REU at `$C00000`, packed by `art/upic.py`. Details: `docs/STATE.md`, section "Ultimate Audio sampler".
5. **Playback.** Once per frame, after the picture is drawn, the player reads the next frame of writes from a
   512-byte ring buffer in RAM and writes them to the ten SIDs. The ring is refilled from the REU one page
   (256 bytes) at a time.

| Region | Style | Featured SID technique | Tempo and metre |
| --- | --- | --- | --- |
| 1 Embers | sleigh ride; Renaissance dance band | shawm with fast PWM and a grace frame, trill wave table, pulse drone flipping a fifth, sackbut walk | 107 BPM swing; 125 BPM, 4/4 |
| 2 Hearth | folk band; chamber waltz | concertina and whistle in octaves, 19-bar canon, one-frame glint arpeggios, written dulcimer tremolo, legato cello with glide | 83 BPM 4/4; 94 BPM 3/4 |
| 3 Noel | consort of canons; chorale with a gospel lilt | bow-bite filter envelopes, late vibrato; Leslie organ as a one-frame chord with fast vibrato, scooped singer | 75 BPM 3/4; 94 BPM 4/4 |
| 4 Window | clockwork hocket; toy shop | hocket across 8 SIDs, resonant arpeggios; toy piano hammer frame, whisper through a high-pass, bassoon glides | 94 BPM 5/4; 83 BPM 4/4 |
| 5 Bells | carillon; change ringing | bells and arpeggio machine panned left and right; Plain Hunt peal panned odd and even, triangle-sawtooth clang, slurred clarion | 125 BPM 3/4; 94 BPM 4/4 |
| 6 Wassail | march over a very deep bass; Irish jig | hard-synced reed with fixed formant, band-pass noise wind, interlocking one-frame off-beat chords, resonant plucked bass; grace-note cuts, PWM accordion | 94-125 BPM; 6/8 jig |
| 7 Holy Night | aria to massed choir | harp arpeggio, 8-SID choir over a very deep (32-foot) organ pedal | 68 BPM, 6/8 |
| 8 Gloria | radiant counterpoint and dialogue | breathing square through a high-pass, band-pass viola, narrowing cornett, Gloria canon, one-frame halo chords, timpani | 83 then 94 BPM, 4/4 |
| 9 Faithful | organ and two choirs; chamber trio with harp | organ ranks (32-foot triangle to mixture arpeggio), trumpets with a rip, low-pass that opens on every note; legato cello, harp | 75 BPM 4/4; 75 BPM 3/4 |
| 10 Return | lullaby; restrained hymn | reed pipe with opening low-pass, flugelhorn with swelling low-pass, glass bell canon, one-frame shining chord | 2.4 s per 6/8 bar; 83 BPM 2/4 |

All eight UltiSIDs play at chip volume 15 and each has its own filter. SIDs 1-4 are panned left and SIDs 5-8 right (the
mixer pans per UltiSID). The sockets (SIDs 9 and 10) carry optional lines only. Samples are used for 15 accents in the
cycle (list in `docs/RELEASE-NOTES-1.0.2.md`), never for a melody, bass or harmony.

The Python score in `music/regions/` is the source of truth. `music/cycle.py` generates the SIDWave score from it at
build time (`build/master.yaml`); the generated YAML is not kept in the repository.

`music/ROADMAP.md` has keys and details; `music/VOCABULARY.md` lists the shared instrument techniques and the
limits of the SIDWave player. The scores use SIDWave 0.12 or later (language 1.7, with Ultimate Audio sampler support; the cycle is rendered with
0.12.1). SIDWave 0.11.1 fixed a player timing bug found in this project (`docs/reviews/sidwave-player-bug.md`).
The sampler hits are compiled by SIDWave from the score's `sampler:` block; the SID writes are the same as for the
score without them.

The SID chips sit at `$D400 $D480 $D500 $D580 $D420 $D4A0 $D520 $D5A0` (UltiSIDs) and `$D440 $D460` (sockets).

## 3. The picture: drawing with the border

On a normal C64 the VIC chip reads a bitmap and draws it. That allows at most 320 x 200 pixels and strict colour
limits. uPic, a technique by Aleksi Eeben, takes another route:

- The VIC display is switched off. The whole screen then shows the border, in one colour.
- The border colour register (`$D020`) can be changed at any time, and the change appears where the TV beam is at
  that moment.
- At 64 MHz the CPU is fast enough to write `$D020` once per pixel, exactly in step with the beam. Writing
  16 pixels takes 126 CPU cycles, which is 2 cycles of the C64's 1 MHz system clock.
- The 16 border colours are not fixed: the C64U lets a program set the 16-colour palette through the UCI, so each
  of the 16 colour numbers can be any RGB colour, and can change every frame.

The line drawing code is generated at start-up (`build_renderer` in `native/upic/resident.s`) at `$E000`: for each
of the 192 byte columns it loads a byte of the picture (two pixels of 4 bits each), looks up the two colour
numbers, and stores them to `$D020` at the right moments. A raster interrupt starts it at the same line in every
frame. Our implementation (`native/upic/resident.s`) was written from the published timing description; no
code was copied from other uPic projects.

Because the colour numbers are only references into the palette, a whole area can change colour by changing one
palette entry. The fire light on the walls, the fading tree lamps and the dusk outside the window all work
this way, without touching a single pixel.

| Palette entry | Used for | Changes per frame? |
| --- | --- | --- |
| 0-6 | Black; shadow, dark and mid tones of wood and stone (1, 2, 4); needle green (5); light colour of fabrics and wax (6) | No |
| 7 | Firelight on the surfaces near the fire | Yes: fire level and slow burn |
| 8-11 | Flames: dark red, orange, amber, yellow-white core | Yes: fire level and slow burn |
| 12-13 | Tree LED string (two channels fading in turn, two colours each) | Yes |
| 14 | Sky and shadowed snow outside | Slow drift towards night and back |
| 15 | Moonlit snow and falling flakes | Slow drift |

The dim haze snowflakes use entry 3, a dusky blue-grey of the room, which never changes.

Each entry has one role, and each part of the picture may use only the entries that belong there: the flame
entries appear only in the fire, the candle flames and the glints on the baubles; the firelight entry only on
the surfaces near the fire; the needle green only on the needles; the cool grey 3 only in the snow. The tree's whole
silhouette draws from black, the warm dark, the warm mid tone and a dark needle green, so the boughs layer from black
gaps through dark olive-green shade to warm-lit tips. The left chair takes no firelight entry and no LEDs, and single static pixels much lighter than all their
neighbours are removed in the far room, the chair and the tree. The flame entries are
points on the fire simulation's own colour ramp, and the fire level moves them along it, so a low fire is dimmer
and redder and a high fire brighter and whiter.

## 4. One frame: what happens in 1/50 second

A PAL frame is 312 lines of 63 cycles (19,656 cycles at about 1 MHz). The picture occupies 256 of those lines.

```mermaid
flowchart LR
  I["Raster interrupt<br>draw 256 rows"] --> M["Play one<br>music frame"]
  M --> F["Fire frame and<br>palette"] --> SN["Snow"] --> L["Lamps"]
  L --> Wt["Wait for the<br>next interrupt"] --> I
```

1. **Line `$17`: raster interrupt.** The CPU draws picture rows 0-255 (lines `$19` to `$118`).
2. **After the picture:** one frame of music is played, and counters are updated.
3. **Vertical blank (the remaining ~56 lines):** the main loop does the animation work:
   - choose the next fire frame and send the 16-colour palette to the UCI;
   - copy the changed columns of the fire frame and the candle images from the REU into the picture;
   - snow: put back the pixels under last frame's flakes, move every flake, draw them again;
   - switch the colour of the tree's LEDs when a channel is dark; collect the UCI's reply;
   - scan the keyboard for the song-skip keys.
4. Work must end at line `$0C`, before the next picture. If too little time is left when the fire or the snow is
   due, that part is skipped for one frame and counted; work still running when the picture starts is counted as
   an overrun. The previous master recording (4.5 hours) had no skipped snow.

The longest frame of the previous master used 2,461 of the 2,770 available system-clock cycles of the vertical
blank. The snow's cost is measured in an emulator for every change (section 7).

Two telemetry values measure the frame time. `effects_peak` is the frame work itself: palette, fire, candles and
snow. `work_peak` adds the wait for the palette reply from the UCI. When a reply does not arrive in the frame
(`pal_missed`), the wait ends at the deadline, raster line `$0C`, about 2,690-2,700 cycles after the work began;
the palette update of that frame is then skipped, and nothing overruns. So a single missed reply sets
`work_peak` near 2,700 whatever the frame work is. The 92-minute 1.0.2 master shows `work_peak` 2,699 with 22
missed replies and `effects_peak` 2,365; the picture round 3 probe (180 s) shows 2,693 with 1 missed reply and
`effects_peak` 2,144. `tests/test_frame_budget.py` bounds the REU bytes of a frame (all three candles may change
in one frame since fix C, after 1.0.2) and runs the candle code in py65 against `art/candle_model.py`.

## 5. The scene

The still image is a photographic dark cabin with a fireplace, a Christmas tree, candles and a window into a snowy
night (`art/upic_scene.py`). It is reduced to 16 colours with dithering that keeps the soft gradients of the
lamplight.

### Fire

The fire is a procedural flame simulation (`art/upic_fire.py`, `HearthFire`), rendered on a PC into 2,048 frames
(1,024 until picture round 3) and stored in the REU as a "video texture". Only the 83 picture columns that change are stored for each frame.

- The frames form 16 segments of 128 frames (about 2.5 s, 41 s of material). Segments start and end at one of 8
  "keyframe" flame states, so any segment that starts at the state where another ends can follow it seamlessly.
  From keyframe k the two segments lead to keyframes k + 2 and k + 3. In a simulation of the engine's choice a
  segment comes back within 15 s in 3 % of its showings (round 2, 4 keyframes with steps 1 and 2: 26 %).
- Each segment varies the rise speed of the flame turbulence in its own way (amplitude, sign and 1-3 half waves),
  so the segments do not swell and slow down together.
- The engine copies the same rows of the same 83 byte columns in every frame. The build fixes the rarest end rows
  of a column to one value until the copy is at most 4,037 bytes per frame, the size of picture round 2
  (`trim_fire_columns`).
- At the end of each segment a random number chooses one of two possible next segments. The flames therefore never
  play in a fixed loop.
- Each frame also stores its brightness ("fire level", 0-63). The level picks the colours of the flame entries
  8-11. A second level, smoothed over three frames, picks the room's firelight (entry 7) and the room's mid tones
  (entries 4 and 6, gain 0.94-1.06), so about a quarter of the room breathes softly with the fire.
- A segment is not followed by the segment played two or three segments earlier (`seg_avoid`).
- **Slow burn.** On top of the flicker, a 128-step table shifts the fire level by up to 14 steps (20 in picture round 2, which
  flat-topped the room light at the top of the burn table) over periods of
  7 to 22 minutes, so the fire settles and revives as a real fire does. It is independent of the music.

### Candles, tree lights, outside light

- Three candle flames are small images in the REU (drawn pale yellow teardrops with a white core in the middle, a
  dark wick and an orange tip): 128 images per candle, 16 leans by 8 heights, each 10 x 12 pixels (the rows and
  columns any image changes). Since fix C (after 1.0.2) the flames lean with the wind the snow shows
  (`art/candle_model.py` describes the physics; `native/upic/candles.s` and `cd_step` in `effects.s` match it frame
  for frame). Wind along the facade draws room air out through the window frame at a speed that follows the
  snow's mean wind; its gusts and eddies do not reach the candles, so no visible gust is answered by a flame a
  fixed moment later. The draught passes a stage for the frame and then the candles from the nearest to the
  window inwards, a first-order lag of 8 frames per stage and seven eighths as strong at each: in windy spells
  the flames lean slowly towards the window, the nearest most. The faster the draught, the more and the faster
  the flame flickers: a quick phase of about 1 s in still air, faster with the fire level and the draught,
  scaled by a shift from the table `cd_shtab` (`$0f75`) by draught >> 5 (4, 3, 2, ...: at most one step now and
  then in still air, +-1 at 8 units of draught, +-3 from 16). A bent flame is shorter. Each flame also sways on
  its own slow phase (rate from `cd_swtab`, `$0f7d`: one sway in 5.1 s, start phases a third of a turn apart),
  sin >> 2 = +-3 lean steps. The height is 4 + flicker - draught >> 5 and does not follow the fire level. One
  lean step moves the tip 0.5 px up to three steps from rest and 0.2 px beyond (-2.5 to +2.9 px); each height
  step is 5 % of the flame. The wax bodies are shaded in flame entry 9 (lit), the firelight
  entry 7 (body) and the warm mid 4 (shade), with a dark outline, so they follow the fire level like the rug.
  Lean and height move one step per frame at most. The engine copies a candle image when it changed, all three
  in one frame if need be (`cd_draw`), at most 3 x 60 = 180 bytes per frame.
- The wax bodies are drawn as lit cylinders in the static tones 6, 4 and 2: a lit top rim with a small molten pool
  of flame tones under the wick, a lip, bands across the body that are lighter on the side facing the fire, a
  highlight stripe, a dark terminator with reflected light inside the shadow edge, a darker foot and a dark
  outline. Round each flame the wall has a small solid aura of entry 4, a ring of 4 and 2, and a dim pool of
  entry 2 that falls off into the darkest warm tone (`candle_halos`).
- The tree carries a string of 56 LEDs (2 pixels wide since 1.0.2), at least 5 pixels apart on the lit needles and clear of
  the baubles and straw stars. They form two channels, as on a real controller's slow-fade mode: palette
  entries 12 and 13 fade in turn, one step every frame, from
  the darkest warm tone (entry 1) to the lit colour. A glow lasts 256 frames (5.1 s); each entry repeats after
  512 frames (10.2 s, the period measured on the C64U), one glow for each of its two colours, so a single LED
  glows once every 10.2 s (glows of 10.2 s and a 20.5 s period before 1.0.2). Each channel holds
  LEDs of two colours. While a channel is fully dark, the engine (`effects.s` `led_switch`) gives the channel's
  palette entry to its LEDs of the other colour and the unlit colour to the rest, so red, yellow, warm white and
  orange glow in turn, two at a time, and no change is ever visible as a jump.
- The three baubles mirror the fire: five pixels each in the flame palette entries (a hot point, a yellow and an
  orange rim), so the reflection flickers with the fire.
- The light outside the window drifts very slowly towards deep night and back.

### Song skip

- Keys: SPACE, F7 or CRSR RIGHT for the next song; F1, the left arrow or SHIFT + CRSR for the previous one. The
  main loop scans five keyboard columns after the frame work (`native/upic/keys.s`, kept in the stack page at
  `$0100`). A key acts once per press, on the second frame that reads it; a joystick signal blocks the frame.
- A skip fetches its code (`native/upic/skip.s`) from the REU into the music ring and runs in place of the music
  for nine frames. The first frame sets every voice to decay and release 3 with sustain 0; at the eighth the gates
  go off. The volume registers are left alone: on the UltiSID they shift a DC offset more than they scale the
  voices, so a volume fade would thump. The ninth frame writes the new song's register snapshot (a seek record
  built by `tools/seek_table.py`), its stream position and frame count, and hands back to the music.
- The snow takes new weather targets 12 snow steps after the key press, from the new song's mood.

### Snow

The snow outside the window is a small physics simulation. Its design goal is that it looks natural for hours.

- **Flakes follow the air.** Real snowflakes reach their final fall speed within a fraction of a second and are so
  light that they move with the air. So each flake falls at its own constant speed, and moves sideways with the
  wind, the local eddies and its own flutter (tumbling flakes swing from side to side).
- **Wind.** A slowly changing mean wind, with a new target every 2 to 4.5 s ("gusts"), plus eddies: a wavy field
  that the wind carries across the window and that also changes on its own, at a speed that changes with every
  gust. The motion therefore has no period: it never repeats.
- **Depth.** 104 flakes in four layers (44 haze, 32 far, 16 middle, 12 near), so most of the snow is in the distance. Apparent motion shrinks with distance, so speed, drift and flutter are
  scaled by 1/8, 1/4, 1/2 and 1. Far flakes and the dim haze fall behind the fir trees; nearer flakes pass in front
  of them. The nearest flakes are 2 x 2 pixels with a faint trail above them, like motion blur in a film camera.
- **Landing.** Each flake gets its own landing height when it appears. The ground behind the firs lies higher in
  the picture than the ground in front of them, so distant flakes land among the trees and never show up below the
  trunks, while middle and near flakes land anywhere on the visible ground in front.
- **Weather.** Every 1.5 to 4 minutes the weather picks new targets for how heavy the snowfall is (25-92 % of the
  flakes), the steady breeze, and how gusty it is. The values drift towards their targets over about 80 s, and
  flakes only join or leave at the top and bottom of the window, so heavier and lighter spells come and go without
  a visible step. In gusty weather the eddies also lift and drop the flakes a little; in calm weather they are
  softer.
- **The music's influence is deliberately small.** `art/snow_weather.py` measures the music's loudness and
  activity, smoothed over 75 s, so it follows sections, not beats. When the weather picks a new density target,
  this "mood" adds up to 60 (of 256) while chance adds up to 111. Quiet passages lean towards light snow and full
  passages towards heavier snow, but the snow never pulses with the music.

The reference model is `art/snow_model.py`. The 6502 code in `native/upic/effects.s` and the `snow_*.s` files
does exactly the same integer arithmetic, and a test proves that both produce identical flakes and pixels frame
by frame (section 7).

**Making it fast enough.** Up to 104 flakes must be moved and drawn in the time left in the vertical blank. In the emulator the snow takes
about 24,000 CPU cycles per frame in typical weather and 39,000 at most in dense, gusty weather. The main tricks:

- Haze and far flakes move less than half a pixel per frame, so they are moved every other frame by two
  frames' worth (alternating flakes on alternating frames). They are still drawn every frame.
- Per-layer values (the number of shifts for perspective, the drawing routine) are patched into the code once per
  layer instead of being looked up for every flake ("self-modifying code").
- Every pixel test is written out in full for each layer and each half of the picture byte, so no time is spent
  in loops or table lookups.
- Only pixels that were actually drawn are remembered, and only those are restored in the next frame.
- **A deadline.** Before each layer the program checks the time left. If the next picture is too close, the
  remaining layers wait one frame and the event is counted, so snow can never disturb the picture or the music.

## 6. Memory map

### C64 RAM while the picture runs

| Address | Size | Content |
| --- | --- | --- |
| `$0002-$0052` | 81 | Zero page: fast variables (wind, pointers, snow loop state at `$43-$50`, lamp phase) |
| `$0053-$00EE` | 156 | Zero page: candle motion code (`candles.s`, 154 bytes, copied by `resident_init`) |
| `$00EF` | 1 | Zero page: spare (`cd_busy` until 1.0.2; since fix C the candle draw needs no flag) |
| `$00F0-$00FF` | 16 | Zero page: copy pointers `zp_a`-`zp_d`, player pointers `$FB-$FE` |
| `$0100-$01BF` | 192 | Song skip key scan (`keys.s`) |
| `$01C0-$01FF` | 64 | CPU stack (SP starts at `$FF`) |
| `$0200-$023F` | 64 | Copy of the REU image header |
| `$0240-$02FF` | 192 | Engine variables (frames left in the cycle, music pointers) |
| `$0280-$029F` | 32 | Effect counters (late palette, skipped fire/snow, peak work time) |
| `$02A0-$02E6` | 71 | Sampler: detection flag (`$02A0`), executed-record count, 68 bytes of detection and silencing code (`sampler.s`) |
| `$0300-$033F` | 64 | Reserved: KERNAL vectors (`$0314-$0319` IRQ, BRK, NMI) and the start of the cassette buffer, used by the loader while the KERNAL is on |
| `$0340-$03FF` | 192 | Telemetry, read and written by the host over REST (`capture/upic_play.py` `TELEMETRY`, stop flag at `$034A`) |
| `$0400-$061B` | 540 | Snow save list: row, column page and old byte of every pixel drawn (up to 180) |
| `$061C-$08F3` | 728 | Snow flakes: x, y, fall speed, flutter phase and step (104 each) |
| `$0900-$0951` | 82 | LED column bytes (56, copied from the REU at start), fire segment history, palette request flag (`$0938-$093A` and `$093E-$094F` free since fix C) |
| `$0952-$0965` | 20 | Snow wind, eddies and weather |
| `$0966-$09FF` | 154 | Snow drawing code, part B (far and mid flakes) and per-layer tables |
| `$0A00-$0BFF` | 512 | Snow helper code: new flakes, weather, near-flake drawing |
| `$0C00-$0FFF` | 1 KB | "Low block" loaded from the REU: base palette, UCI command buffers, sine table (`$0D00`), music mood (`$0E00`), candle lean, height and last image (`$0E87-$0E8F`), flake ranks (`$0E90`), landing rows (`$0F00`, set at run time), candle draughts, flicker rates and phases (`$0F68-$0F71`, start values from `art/candle_model.py` `low_tables`), fire burn table (`$0F80`) |
| `$1000-$CFFF` | 48 KB | The picture: byte column c (two pixels) at `$1000 + 256 c`, one byte per row |
| `$D000-$DFFF` | 4 KB | I/O: VIC, SIDs, REU and UCI registers |
| `$E000-$E985` | 2,437 | Generated line renderer |
| `$E990-$E9FF` | 112 | Snow drawing code, part A (haze and near flakes) |
| `$EA00-$EBFF` | 512 | Music ring buffer (must start on an even page) |
| `$EC00-$ECFF` | 256 | Nybble table for the renderer |
| `$ED00-$FFF9` | ~4.8 KB | Resident code: interrupt, music player, effects, snow main loop |
| `$FFFA-$FFFF` | 6 | CPU vectors |

The sampler's registers are at `$DF20-$DFFF` (7 voices of 32 bytes), mapped by `Map Ultimate Audio $DF20-DFFF`. The
player reads sample data itself from the REU at address `$1000000 + REU offset`, so the bank never passes through C64 RAM.
The `$FD offset value` stream record writes one such register; the player skips the record when detection at start
found no sampler (`$02A0`).

The KERNAL and BASIC ROMs are switched off while the picture runs, so the RAM under them (`$E000-$FFFF`) holds
code. The loader at `$0801` runs first with the KERNAL on: it checks the REU and UCI, loads the files, tests all
ten SIDs, and then copies the resident code and the snow code to their places before the picture data
overwrites the loader. Assembly-time checks (`.cerror` in `native/upic/upic.s`) stop the build if any two of
these areas would overlap. `tests/test_memory_map.py` assembles the engine and checks that every copied block of
code (resident, renderer, snow parts A and B, snow helpers, song skip, keys, sampler, candle walk) stays in its own
area and clear of the reserved areas in the table: zero-page variables, stack, header copy, engine variables, the
KERNAL vectors, the telemetry, the snow and LED buffers, the low block, the picture, I/O, the nybble table and the
CPU vectors.

The 1.0.2 round-2 build placed the candle code at `$0300-$03FD`. It covered the telemetry, so the engine's state
writes landed in the candle code and the host read code as telemetry; the C64U probe failed at startup. The py65
tests did not catch it: they copy only the blocks they exercise (resident, keys, sampler, snow) into RAM themselves
instead of running the loader's copy loops, and none of them compared a block's range with the telemetry. The
candle walk now runs in the zero page and its DMA draw (`cd_draw`) is resident.

### REU (16 MB)

| Address | Content |
| --- | --- |
| `$000000` | 256-byte header |
| `$010000` | The still picture (48 KB), loaded to `$1000` |
| `$01C000` | Low block (1 KB), loaded to `$0C00` |
| `$01D000` | Fire palette table: 64 levels x 16 bytes (entries 7-11; the engine uses 8-11) |
| `$01D400` | LED palette table: 512 phases x 8 bytes (entries 12-13) |
| `$01E400` | Outdoor palette table: 256 steps x 8 bytes (entries 14-15) |
| `$01EC00` | Song skip: one 256-byte seek record per song (`tools/seek_table.py`) |
| `$01F800` | Song skip: the skip code, two pages, fetched into the music ring during a skip |
| `$01FA00` | LED column and colour bytes, copied to `$0900` at start |
| `$01FC00` | Room light table: 64 smoothed levels x 16 bytes (entries 4-7) |
| `$020000` | Fire frames, 2,048 frames of `$1000` bytes (16 pages): level, next-segment links, room level, changed columns |
| after the fire | Candle images, 128 bytes each: candle c, image n (height x 16 + lean) at `(c x 128 + n) x 128` |
| after the graphics | Music stream, 64 KB aligned (picture round 3: from `$830000`, 1,635,416 bytes); the build asserts that it ends below `$C00000` |
| `$C00000` | Sampler bank (1.0.2: 1,262,286 bytes, 12 recordings, limit 4 MB up to `$FFFFFF`), packed by `art/upic.py` from SIDWave's `<stream>.ua.bin`; 8 or 16 bit signed PCM, each sample aligned to 256 bytes |

## 7. How we know it is right

- **Snow engine equals its model.** `tests/test_snow_model.py` assembles the real program, runs the snow code in a
  6502 emulator ([py65](https://github.com/mnaberez/py65)) in normal, heavy-and-gusty, calm and suddenly changing weather, and compares every
  flake and every pixel with `art/snow_model.py`. It also measures the cost of every frame.
- **Every captured frame is checked.** `capture/upic_check.py` rebuilds what the picture must be from the recorded
  frame counter: it replays the fire's random choices, the palette for that frame, the lamps and the light outside,
  and compares the captured pixels. The snow area is checked for valid snow colours only.
- **Music.** The register stream is compared with the score (`tools/render_fidelity.py`), and
  `tools/check_attacks.py` searches it for harsh note starts.
- **Audio.** The captured sound is compared with an emulation of the same music, which also places it exactly
  against the picture.
- **Telemetry.** The engine counts late interrupts, overruns, skipped snow and missed palette replies. The host
  reads the counters before and after a recording, never during it, because reading memory over the network
  briefly stalls the C64 and would disturb the picture.

## 8. Making the video

1. **Record.** The C64U sends its picture and sound as network streams. `capture/upic_play.py` starts the program and
   records every frame as a lossless PNG plus the audio, long enough to contain one full cycle (2,703 s) after the
   first wrap.
2. **Check.** The checks in section 7 run on the whole recording. Rare network losses are repaired from a second
   recording of the same frames.
3. **Intro.** `capture/intro.py` adds a 12-second opening on the 384 x 256 C64 pixel grid: the title "SID Noël"
   in gilt on black with a few distant snowflakes, then the room's light coming up from the hearth outward. It uses
   only colours of the scene's own palette.
4. **Scale.** Each C64 pixel becomes an 8 x 8 block (3072 x 2048), centred in a 3840 x 2160 (4K) frame, at the
   true PAL rate of 50.1245 frames per second.
5. **CRT edition.** The frames also run through the C64 Stream Effects of the [c64stream](https://github.com/chrisgleissner/c64stream) plugin for [OBS Studio](https://obsproject.com) for a tube-TV
   look with scanlines. Every output frame is matched back to its source frame.
6. **Repeat.** The cycle is joined to itself six times (4 h 30 min 17 s). The music and the snow repeat only
   with the cycle.

## 9. Related projects and references

- [C64 Ultimate](https://www.commodore.net) (Commodore) and the [Ultimate 64](https://ultimate64.com) family by
  Gideon's Logic; [Ultimate documentation](https://1541u-documentation.readthedocs.io), including the command
  interface (UCI).
- [uPic](https://csdb.dk/release/?id=263889) by Aleksi Eeben: the picture technique.
- [SIDWave](https://github.com/chrisgleissner/sidwave) ([npm](https://www.npmjs.com/package/sidwave)): the SID
  music compiler used to render the score.
- [c64stream](https://github.com/chrisgleissner/c64stream): OBS plugin for C64 Ultimate streams; its C64 Stream
  Effects give the CRT edition its look. [OBS Studio](https://obsproject.com) runs it.
- [c64bridge](https://github.com/chrisgleissner/c64bridge): tools for controlling a C64 Ultimate or the VICE
  emulator from an AI agent.
- [64tass](https://tass64.sourceforge.net): the 6502 assembler. [py65](https://github.com/mnaberez/py65): the
  6502 emulator used by the tests.

## 10. Where things are

| Path | What |
| --- | --- |
| `music/`, `tools/` | Scores, the stream renderer, previews, checks, packaging |
| `art/` | Scene builder (`upic_build.py`), fire, snow model, intro title |
| `native/upic/` | The C64 program: loader, resident engine, effects, snow |
| `capture/` | Recording, checking, intro, CRT rendering, export |
| `tests/` | Test suite (run by `./build.sh ci` and on GitHub) |
| `docs/` | Report, progress log, handover notes, YouTube kit |

## Glossary

- **6502 / 6510:** the C64's 8-bit processor.
- **DMA:** direct memory access; a device copies memory without the CPU.
- **FPGA:** a reprogrammable chip that the C64U uses to recreate the C64's hardware.
- **Nybble:** half a byte (4 bits), here one pixel's colour number 0-15.
- **Palette entry:** one of the 16 colour numbers; its actual RGB colour can be changed at any time.
- **PHI2:** the C64's original system clock, about 0.985 MHz on PAL.
- **Raster interrupt:** the video chip interrupts the CPU when the beam reaches a chosen line.
- **REU:** RAM Expansion Unit, extra memory reached by DMA.
- **SID:** the C64's sound chip, with three voices and an analogue filter.
- **UCI:** the Ultimate Command Interface, the C64U's channel for file access and settings.
- **Vertical blank:** the lines between two pictures, when nothing visible is drawn.
- **Zero page:** the first 256 bytes of RAM, which the 6502 can reach faster.
