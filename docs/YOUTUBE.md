# YouTube upload kit

The video file and thumbnail are produced by the release pipeline (`capture/final_run.sh crt`).
Upload `capture/out/upic/final-20261205-rc8/export-crt/christmas-after-dark-6x.mp4` (CRT edition, 4:30:17,
3840x2160 4K UHD, checksums in `export-crt/SHA256SUMS`).
The user uploads; nothing here is published automatically.

## Title

Christmas After Dark: 4.5 Hours of Cozy Commodore 64 Christmas Music by the Fireplace (10 SIDs, C64 Ultimate)

## Description

A calm, warm Christmas evening by the fire, played live on a real Commodore 64 Ultimate: a 45-minute cycle of
carols arranged for ten SID sound chips, each part in its own style, from glass arpeggios and canons to cathedral
organ, repeated six times for 4 hours, 30 minutes and 17 seconds. The fireplace, candles, falling snow and gently
fading tree lights are a full-screen uPic picture, animated at 50 Hz on the same machine while it plays the music.
Picture and sound are captured from the C64 Ultimate.

Chapters (six complete cycles):
00:00 Embers: Jingle Bells, Deck the Halls (cycle 1)
0:02:48 Hearth: Good King Wenceslas, O Tannenbaum
0:07:47 Noel: The First Noel, Hark! The Herald Angels Sing
0:12:59 Window: We Wish You a Merry Christmas, Jolly Old St Nicholas
0:17:52 Bells: Carol of the Bells, Ding Dong Merrily on High
0:22:32 Wassail: God Rest Ye Merry Gentlemen, I Saw Three Ships
0:27:18 Holy Night: O Holy Night
0:32:18 Gloria: Angels We Have Heard on High
0:37:31 Faithful: O Come All Ye Faithful, Away in a Manger
0:42:24 Return: Silent Night, Jingle Bells, Joy to the World
0:45:02 Embers (cycle 2)
0:47:51 Hearth
0:52:50 Noel
0:58:01 Window
1:02:55 Bells
1:07:35 Wassail
1:12:20 Holy Night
1:17:21 Gloria
1:22:33 Faithful
1:27:27 Return
1:30:05 Embers (cycle 3)
1:32:54 Hearth
1:37:53 Noel
1:43:04 Window
1:47:58 Bells
1:52:38 Wassail
1:57:23 Holy Night
2:02:23 Gloria
2:07:36 Faithful
2:12:30 Return
2:15:08 Embers (cycle 4)
2:17:56 Hearth
2:22:56 Noel
2:28:07 Window
2:33:01 Bells
2:37:41 Wassail
2:42:26 Holy Night
2:47:26 Gloria
2:52:39 Faithful
2:57:33 Return
3:00:11 Embers (cycle 5)
3:02:59 Hearth
3:07:58 Noel
3:13:10 Window
3:18:03 Bells
3:22:43 Wassail
3:27:29 Holy Night
3:32:29 Gloria
3:37:42 Faithful
3:42:35 Return
3:45:13 Embers (cycle 6)
3:48:02 Hearth
3:53:01 Noel
3:58:12 Window
4:03:06 Bells
4:07:46 Wassail
4:12:32 Holy Night
4:17:32 Gloria
4:22:45 Faithful
4:27:38 Return

Carols (all traditional or public domain): Jingle Bells (J. Pierpont), Deck the Halls, Good King Wenceslas,
O Tannenbaum, The First Noel, Hark! The Herald Angels Sing (Mendelssohn), We Wish You a Merry Christmas, Jolly
Old St Nicholas, Carol of the Bells / Shchedryk (Leontovych), Ding Dong Merrily on High, God Rest Ye Merry
Gentlemen, I Saw Three Ships, O Holy Night (Adam), Angels We Have Heard on High,
O Come All Ye Faithful, Away in a Manger (Kirkpatrick), Silent Night (Gruber), Joy to the World.

Credits:
- Arrangements, composition and C64 programming: <your name>
- uPic full-screen picture technique: Aleksi Eeben
- SIDWave music toolchain
- Hardware: Commodore 64 Ultimate, 8 UltiSIDs plus 2 socket SIDs; the music is complete on the 8 UltiSIDs alone.
- CRT look (scanlines, blur, bloom): C64 Stream, the OBS plugin for streaming the C64 Ultimate, with its C64 Stream
  Effects filter (Classic CRT, wide scanlines): https://github.com/chrisgleissner/c64stream

#commodore64 #c64 #sid #chiptune #christmas #fireplace #christmasmusic

## Settings

- Category: Music. Not made for kids (background music; choose per your preference).
- Verify the uploading account for videos longer than 15 minutes. The published limit is 12 hours or
  256 GB, whichever is reached first. [YouTube upload limits](https://support.google.com/youtube/answer/71673?hl=en)
- The chapter list starts at 00:00, is chronological, and every chapter exceeds ten seconds.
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
