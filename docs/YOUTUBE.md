# YouTube upload kit

The video file and thumbnail are produced by the release pipeline (`capture/final_run.sh crt`).
Upload `christmas-after-dark-6x.mp4` from the `export-crt/` folder of the revision 5 run (CRT edition, duration
4:27:26 (804,312 frames), 3840x2160 4K UHD, checksums in `export-crt/SHA256SUMS`). The earlier 1.0.0 export
(`capture/out/upic/final-20261205-rc8`, 4:30:17) is obsolete: the music was recomposed in revision 5.
The user uploads; nothing here is published automatically.

## Title

Commodore 64 Christmas Music & Cozy Fireplace 🎄 4.5 Hours of Carols with Falling Snow (C64, SID)

## Description

🎄 Merry Christmas! Four and a half hours of quiet, traditional Christmas carols played by a Commodore 64, with a crackling
fireplace, candles, a decorated tree and snow falling outside the window. 🔥❄️

Put it on while you decorate, wrap presents, work, read, code or simply sit by the fire. It is calm, warm
Christmas music with the unmistakable sound of the SID chip, for everyone who grew up with a C64 and for anyone
discovering it now.

✨ HOW IT WAS MADE
• The music and the picture both come from a Commodore 64 Ultimate, a modern version of the classic C64.
• Instead of one SID sound chip it uses ten, so 30 voices can play together like a small orchestra, choir and
  church organ.
• Every carol was newly arranged for these chips, as a traditional, singable setting. Each part of the journey has
  its own style: a music box, a harmonium chorale and a waltz, gentle canons, bells and recorders, a march over a
  very deep bass, a trumpet with answering violins, a cathedral organ and a guitar lullaby.
• While the music plays, the same machine draws the whole fireside scene: flickering flames, candle light,
  softly glowing tree lights and snow that drifts with the wind and settles among the firs.
• The sound and picture were recorded straight from the machine, with a soft old-television look added to the
  picture.
• One journey through all the carols lasts about 45 minutes (44:34). This video plays it six times.

🎶 SONGS
00:00 Embers: Jingle Bells, Deck the Halls
03:17 Hearth: Good King Wenceslas, O Tannenbaum
08:02 Noel: The First Noel, Hark! The Herald Angels Sing
13:13 Window: We Wish You a Merry Christmas, Jolly Old St Nicholas
18:07 Bells: Carol of the Bells, Ding Dong Merrily on High
22:53 Wassail: God Rest Ye Merry Gentlemen, I Saw Three Ships
27:32 Holy Night: O Holy Night
32:32 Gloria: Angels We Have Heard on High
37:17 Faithful: O Come All Ye Faithful, Away in a Manger
42:11 Return: Silent Night, Joy to the World
44:34 The journey begins again (repeats every 44:34)

Jingle Bells • Deck the Halls • Good King Wenceslas • O Tannenbaum (O Christmas Tree) • The First Noel •
Hark! The Herald Angels Sing • We Wish You a Merry Christmas • Jolly Old Saint Nicholas • Carol of the Bells •
Ding Dong Merrily on High • God Rest Ye Merry Gentlemen • I Saw Three Ships • O Holy Night •
Angels We Have Heard on High (Gloria) • O Come, All Ye Faithful • Away in a Manger • Silent Night •
Joy to the World

All melodies are traditional or in the public domain. The arrangements are new.

❤️ THANKS
• Arrangements and production: [your name]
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
- The chapter times are the start of each region in the revision 5 score (cycle time, computed from the score
  with `tools/score_checks.py` `build_cycle`, accurate to about 1 s; cycle 134,052 frames, 44 min 34.4 s). The intro is drawn over
  the opening of the first copy (6 x 134,052 frames = 804,312, no added time), so cycle time is video time.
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
- License: standard. The carols are public domain; the arrangements and recording are your own, so no Content ID
  match is expected.
- Thumbnail: `capture/out/upic/final-20261205-rc8/export-crt/thumbnail.png`.
