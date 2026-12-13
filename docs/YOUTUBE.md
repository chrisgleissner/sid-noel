# YouTube upload kit

The video file and thumbnail are produced by the release pipeline (`capture/final_run.sh crt`).
Upload `christmas-after-dark-6x.mp4` from `capture/out/upic/scenefix-final/export-crt/`, the remastered run after
1.0.2 (CRT edition, six cycles of 137,292 frames = 823,752 frames; duration 4:33:54 at 50.124542 frames per second;
3840x2160 4K UHD; checksums in `export-crt/SHA256SUMS`). Size 16,115,144,053 bytes,
SHA-256 ad2aefe09b09e9e04435ca6228771ae1928ce73814a777a7c4eb832ae9006fb7.

This export replaces the updated 1.0.2 export (`capture/out/upic/final-20261211-103/export-crt/`, SHA-256
026bb085...ba7365). The music is unchanged. The picture changes: the moon is a round disc high in the sky, the
moonlit snow no longer reads as a bright lake, the candles lean together towards the window when the wind outside
picks up, and the fire moves more calmly (`docs/RELEASE-NOTES-1.0.2.md`, "After 1.0.2 (unreleased)").
The user uploads; nothing here is published automatically.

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

Compared with the 1.0.2 upload, the title ends in "(Remastered)" instead of "(C64, SID)" (98 of YouTube's 100
characters), the description opens with a line that says what the remaster changes, and the scene sentences in
"HOW IT WAS MADE" describe the calmer fire, the candles in the wind and the moon. Tags and chapters are unchanged.
Before removing the old video, pin a comment on it such as "A remastered version is now here: <link>".

## Title

Commodore 64 Christmas Music & Cozy Fireplace 🎄 4.5 Hours of Carols with Falling Snow (Remastered)

## Description

✨ Remastered (December 2026): a calmer fire, candles that sway with the wind outside, and a round moon high above
the snowy firs. Same music, same 4.5 hours.

🎄 Merry Christmas! Four and a half hours of traditional Christmas carols played by a Commodore 64, with a crackling
fireplace, candles, a decorated tree and snow falling outside the window. 🔥❄️

Put it on while you decorate, wrap presents, work, read, code or simply sit by the fire. It is calm, warm
Christmas music with the unmistakable sound of the SID chip, for everyone who grew up with a C64 and for anyone
discovering it now.

✨ HOW IT WAS MADE
• The music and the picture both come from a Commodore 64 Ultimate, a modern version of the classic C64.
• Instead of one SID sound chip it uses ten, so 30 voices can play together like a small orchestra, choir and
  church organ.
• Every carol was newly arranged for these chips in the style of classic C64 music: fast chord arpeggios, sweeping
  filters, pulse-width and vibrato, SID drums and phrases passed from chip to chip. The tunes stay traditional and
  singable. Each part of the journey has its own style: a swinging sleigh ride and a Renaissance dance band, a folk
  band and a waltz, canons and a festive town band, a 5/4 clockwork and a toy-shop march, a carillon and change
  ringing, a march over a very deep bass and an Irish jig, an aria, radiant counterpoint, a cathedral organ with
  two choirs, and a lullaby.
• A few short recordings (bells, a tambourine, a wood block, a guitar and a harp note, a choir "ooh") are played by
  the C64 Ultimate's own sampler from its memory, as sparse accents. Nothing is added on a computer.
• While the music plays, the same machine draws the whole fireside scene: calm, flickering flames that light up
  the room, candles whose flames dance quietly and lean together when the wind picks up outside, softly glowing
  tree lights, and snow that drifts with the wind and settles among the firs under a high, round moon.
• The picture is lit only by the fire: warm everywhere, darker the farther it is from the flames, with the snowy,
  moonlit window as the only cool part.
• The sound and picture were recorded straight from the machine, with a soft old-television look added to the
  picture.
• One journey through all the carols lasts about 45 minutes (45:39). This video plays it six times.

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
45:39 The journey begins again (repeats every 45:39)

Jingle Bells • Deck the Halls • Good King Wenceslas • O Tannenbaum (O Christmas Tree) • The First Noel •
Hark! The Herald Angels Sing • We Wish You a Merry Christmas • Jolly Old Saint Nicholas • Carol of the Bells •
Ding Dong Merrily on High • God Rest Ye Merry Gentlemen • I Saw Three Ships • O Holy Night •
Angels We Have Heard on High (Gloria) • O Come, All Ye Faithful • Away in a Manger • Silent Night •
Joy to the World

All melodies are traditional or in the public domain. The arrangements are new.

❤️ THANKS
• Arrangements and production: [your name]
• Sound recordings played by the sampler: University of Iowa Electronic Music Studios, Musical Instrument Samples
  (crotale, glockenspiel, guitar, tambourine, wood block); Freesound, CC0: HMTSCCSound, brittgym98, PhonosUPF,
  ShangusBurger; Wikimedia Commons, CC0: gsb1039 and The Midnite Wolf. Details: music/samples/PROVENANCE.md in the
  repository.
• Music compiler: SIDWave, https://github.com/chrisgleissner/sidwave
• Full-screen picture technique "uPic": Aleksi Eeben
• Old-television look: C64 Stream, https://github.com/chrisgleissner/c64stream
• How it all works: https://github.com/chrisgleissner/sid-noel

Wishing you a peaceful and happy Christmas, and a cozy evening with your favourite 8-bit computer. 🎅
If it brings you some Christmas cheer, say hello in the comments: what was your first Commodore 64 memory?

#Commodore64 #ChristmasMusic #Fireplace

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
- Thumbnail: `export-crt/thumbnail.png` of the remastered run
  (`capture/out/upic/scenefix-final/export-crt/thumbnail.png`, SHA-256 a1b7c6ae79bd717174c3c7f0ef96a88c4a259318c51a11977ea4f797912bd9d9).
