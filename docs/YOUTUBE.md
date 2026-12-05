# YouTube upload kit

The video file and thumbnail are produced by the release pipeline (`capture/final_run.sh crt`).
Upload `capture/out/upic/final-20261205-rc8/export-crt/christmas-after-dark-6x.mp4` (CRT edition, 4:30:17,
3840x2160 4K UHD, checksums in `export-crt/SHA256SUMS`).
The user uploads; nothing here is published automatically.

## Title

Commodore 64 Christmas Music & Cozy Fireplace 🎄 4.5 Hours of Carols with Falling Snow (C64, SID)

## Description

🎄 Merry Christmas! Four and a half hours of cozy Christmas carols played by a Commodore 64, with a crackling
fireplace, candles, a decorated tree and snow falling outside the window. 🔥❄️

Put it on while you decorate, wrap presents, work, read, code or simply sit by the fire. It is calm, warm
Christmas music with the unmistakable sound of the SID chip, for everyone who grew up with a C64 and for anyone
discovering it now.

✨ HOW IT WAS MADE
• The music and the picture both come from a Commodore 64 Ultimate, a modern version of the classic C64.
• Instead of one SID sound chip it uses ten, so 30 voices can play together like a small orchestra, choir and
  church organ.
• Every carol was newly arranged for these chips, and each part of the journey has its own style: music boxes,
  bells, gentle canons, a grand choir and a cathedral organ.
• While the music plays, the same machine draws the whole fireside scene: flickering flames, candle light,
  slowly glowing tree lights and snow that drifts with the wind and settles among the firs.
• The sound and picture were recorded straight from the machine, with a soft old-television look added to the
  picture.
• One journey through all the carols lasts 45 minutes. This video plays it six times.

🎶 SONGS
00:00 Embers: Jingle Bells, Deck the Halls
0:02:48 Hearth: Good King Wenceslas, O Tannenbaum
0:07:47 Noel: The First Noel, Hark! The Herald Angels Sing
0:12:59 Window: We Wish You a Merry Christmas, Jolly Old St Nicholas
0:17:52 Bells: Carol of the Bells, Ding Dong Merrily on High
0:22:32 Wassail: God Rest Ye Merry Gentlemen, I Saw Three Ships
0:27:18 Holy Night: O Holy Night
0:32:18 Gloria: Angels We Have Heard on High
0:37:31 Faithful: O Come All Ye Faithful, Away in a Manger
0:42:24 Return: Silent Night, Jingle Bells, Joy to the World
0:45:02 The journey begins again (repeats every 45 minutes)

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
    contiguous 4-row gap at 2048 lines. The other values are the preset's: scanline strength 0.6, pixel width
    and height 1.0, blur 0.5, bloom 0.4, no afterglow, no tint. The picture is point-scaled to 2048 lines with
    the PAL aspect ratio and centred on the 4K frame. Every frame is matched back to its captured frame, and
    the scanline pattern is measured on samples of the output.
  - **Exact edition**: each C64 pixel as a sharp 8x8 block (3072x2048), centred with black bars. Use it where
    a pixel-exact picture is wanted.
- License: standard. The carols are public domain; the arrangements and recording are your own, so no Content ID
  match is expected.
- Thumbnail: `capture/out/upic/final-20261205-rc8/export-crt/thumbnail.png`.
