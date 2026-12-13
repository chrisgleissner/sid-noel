# YouTube upload kit

The video file and thumbnail are produced by the release pipeline (`capture/final_run.sh crt`).
Upload `christmas-after-dark-6x.mp4` from `capture/out/upic/candles4/export-crt/`, the calmer-candle run after
1.0.2 (CRT edition, six cycles of 137,292 frames = 823,752 frames; duration 4:33:54 at 50.124542 frames per second;
3840x2160 4K UHD; checksums in `export-crt/SHA256SUMS`). Size 18,787,625,895 bytes,
SHA-256 07ceedf7e52fa61bb1eed6927fcd2f5f92964fd7c543df0daa92ac2e8dca09a5. Thumbnail `export-crt/thumbnail.png`
(SHA-256 5cc876b1...a1fd1f, crop 0,24,384: tree, candles, fireplace, window and both armchairs).

This export replaces the updated 1.0.2 export (`capture/out/upic/final-20261211-103/export-crt/`). The music is
unchanged. The picture changes: the moon is a round disc high in the sky, the moonlit snow no longer reads as a
bright lake, the fire moves more calmly, the room is warmer and more orange, the candle wax glows with the fire,
and the candles sway gently and flicker only when the wind draws air through the window
(`docs/RELEASE-NOTES-1.0.2.md`, "After 1.0.2 (unreleased)"). The user uploads; nothing here is published
automatically.

## Replacing the first upload

YouTube cannot swap the video file of a published video. The new export is a new upload with a new URL, and views,
comments and likes stay with the old video.

1. Upload the new file with the title, description, tags, thumbnail and settings below. Publish it as unlisted first.
2. Wait until the 4K version has finished processing. In YouTube Studio, check that the 2160p quality is offered and
   that the chapters appear. Then make the video public.
3. Move it to the place of the old video in any playlist, and update every link to the old URL (channel trailer,
   pinned comments, end screens and cards on other videos, social posts).
4. Optional: before deleting the old video, pin a comment on it that links to the new one, and leave it for a day or
   so. Deleting removes its comments and view count for good; making it private keeps them hidden but recoverable.
5. Delete the old video (or make it private).

The title, tags and chapters are the same as for the 1.0.2 upload. The description is new (user's request: fun,
festive, in the first person, no name; the AI use is one plain sentence at the end).

## Title

Commodore 64 Christmas Music & Cozy Fireplace 🎄 4.5 Hours of Carols with Falling Snow (C64, SID)

## Description

Paste the text between the fences as it is (3,625 bytes, under YouTube's 5,000-byte limit).

```text
🎄 What does Christmas sound like on a Commodore 64? To me it sounds like a SID chip playing carols while a fire crackles and the snow comes down outside. So I set out to build exactly that, and to see how far the C64 Ultimate can go. 🔥❄️

Four and a half hours of traditional carols, played live by the C64 Ultimate, with a fireplace that lights up the room, candles on the mantel, a twinkling tree and snow drifting past the window. Put it on while you decorate, wrap presents, bake, read, work, code, or just sit by the fire.

🎅 THE MUSIC
I wanted the music to sound like something a C64 composer from the 1980s could have written, if they had been given far more SID voices. A normal C64 has one SID chip. This one plays ten at once: 30 voices. Every carol is newly arranged with the classic tricks: fast chord arpeggios, filter sweeps, shimmering pulse waves, SID drums and melodies passed from chip to chip. No MIDI-style orchestra sound. A handful of tiny real recordings (bells, a tambourine, a harp note, a choir "ooh") add sparkle, played by the C64 Ultimate's own sampler, and only now and then.

Every part of the journey has its own character: a swinging sleigh ride, a Renaissance dance band, a waltz, a toy-shop march, ringing church bells, an Irish jig, a cathedral organ with two choirs, and a lullaby at the end.

🔥 THE SCENE
While the music plays, the same machine draws the whole room in 16 colours at 50 frames per second. The fire lights up the walls and the rug, the candles sway and flicker when a draught comes through the window, and the snow drifts with the wind. The fire is the only light in the room, so everything glows warm and golden except the cool, moonlit window.

It took several weeks and many rounds of listening, watching and fine-tuning to get here.

🎶 SONGS
00:00 Embers: Jingle Bells, Deck the Halls
03:25 Hearth: Good King Wenceslas, O Tannenbaum
07:58 Noel: The First Noel, Hark! The Herald Angels Sing
13:25 Window: We Wish You a Merry Christmas, Jolly Old St Nicholas
18:27 Bells: Carol of the Bells, Ding Dong Merrily on High
23:02 Wassail: God Rest Ye Merry Gentlemen, I Saw Three Ships
27:40 Holy Night: O Holy Night
32:41 Gloria: Angels We Have Heard on High
37:14 Faithful: O Come All Ye Faithful, Away in a Manger
42:10 Return: Silent Night, Joy to the World
45:39 And once more from the start (the journey repeats every 45:39, six times in this video)

All melodies are traditional or in the public domain. The arrangements are new.

💾 FREE DOWNLOAD
Play it on your own C64 Ultimate (PAL, 16 MB REU): https://github.com/chrisgleissner/sid-noel

❤️ THANKS
• Sound recordings for the sampler: University of Iowa Electronic Music Studios, Musical Instrument Samples; Freesound, CC0: HMTSCCSound, brittgym98, PhonosUPF, ShangusBurger; Wikimedia Commons, CC0: gsb1039 and The Midnite Wolf. Details: music/samples/PROVENANCE.md in the repository.
• Music compiler: SIDWave, https://github.com/chrisgleissner/sidwave
• Full-screen picture technique "uPic": Aleksi Eeben
• Old-television look: C64 Stream, https://github.com/chrisgleissner/c64stream

What was under your tree the Christmas you got your C64? Tell me in the comments! 🎁
If you enjoyed this, please like, subscribe and share it with a fellow C64 fan.

Merry Christmas, and keep your SIDs warm! 🎄

Everything in this video is captured straight from a real Commodore 64 Ultimate, with a CRT look added. Modern tools, AI included, helped behind the scenes.

#Commodore64 #ChristmasMusic #Fireplace #C64 #SID #Chiptune #RetroComputing #8bit #Nostalgia #CozyChristmas #C64Ultimate
```

## Tags

commodore 64,c64,christmas music,christmas carols,fireplace,cozy christmas,christmas ambience,sid chip,chiptune,8 bit christmas,retro christmas,commodore 64 music,sid music,instrumental christmas music,snow,yule log,retro computer,c64 ultimate,relaxing christmas music,demoscene

## Settings

- Category: Music. Not made for kids (background music; choose per your preference).
- Verify the uploading account for videos longer than 15 minutes. The published limit is 12 hours or
  256 GB, whichever is reached first. [YouTube upload limits](https://support.google.com/youtube/answer/71673?hl=en)
- The chapter times are the start of each region in the 1.0.2 score (cycle time, computed from the score with
  `tools/seek_table.py` `region_starts`, which sums the frames of every block at 50.124542 frames per second; region start
  frames 0, 10,320, 24,008, 40,352, 55,520, 69,300, 83,256, 98,304, 112,016 and 126,836; cycle 137,292 frames,
  2,739.02 s = 45:39.0). The 12-second title sequence is drawn over the opening of the first copy
  (6 x 137,292 frames = 823,752, no added time), so cycle time is video time and no intro offset applies.
  The exported video has 137,292 frames per cycle with 0 A/V sync problems, so the computed times apply. The chapter
  times were not compared with the played video by ear.
- Only the first pass through the carols is listed; the list starts at 00:00, is chronological, and every chapter exceeds ten seconds.
  [YouTube chapter requirements](https://support.google.com/youtube/answer/9884579?hl=en)
- Video: 3840x2160 (4K UHD) H.264, CRF 16, yuv420p, at the captured PAL rate of 50.1245 frames per second, with
  48 kHz AAC stereo at 320 kbit/s in MP4. A 4K upload gets YouTube's higher-bitrate encodes; the 4K versions can
  take hours longer to appear after the upload than the lower resolutions.
  [YouTube encoding settings](https://support.google.com/youtube/answer/1722171?hl=en)
- Two editions of the same capture, both opening with the 12-second title sequence:
  - **CRT edition** (the upload): every frame passed through C64 Stream 1.2.1's C64 Stream Effects filter in
    OBS Studio (`capture/crt_render.py`). Preset "Classic CRT" with one adjustment: wide scanlines
    (`scan_line_distance` 1.0, against the preset's 0.5), so each C64 pixel row shows as 4 bright rows and one
    contiguous 4-row gap at 2048 lines. Scanline strength 0.2 and blur 0.25 (the preset's 0.6 and 0.5 left
    the picture at 66 % of the C64U's brightness and flattened the pixel art). The other values are the
    preset's: pixel width and height 1.0, bloom 0.4, no afterglow, no tint. The picture is point-scaled to 2048 lines with
    the PAL aspect ratio and centred on the 4K frame. Every frame is matched back to its captured frame, and
    the scanline pattern is measured on samples of the output.
  - **Exact edition**: each C64 pixel as a sharp 8x8 block (3072x2048), centred with black bars. Use it where
    a pixel-exact picture is wanted.
- License: standard. The carols are public domain; the arrangements and recording are your own, and the sampled
  sounds are CC0 or the University of Iowa's unrestricted licence, so no Content ID match is expected.
- Thumbnail: `export-crt/thumbnail.png` of the scene-fix run, the whole scene (tree, candles, fire and the window with the moon; `--thumb-crop 0,16,384`)
  (`capture/out/upic/scenefix-final/export-crt/thumbnail.png`, SHA-256 d098c7588fafb70cc6c1d508be9e1c2a97dbe05d478168e54e9ff1102f94cfcb).
