# Brief: native cycle 2, loader, static picture, playback/record tool (Codex)

Repository `/home/chris/dev/c64/sid-noel`. Read `docs/STATE.md` (Native section is yours). Work in `native/`,
`capture/`, and the Native section of STATE.md only. Same hardware rules as in docs/briefs/native-player-proof.md
(lock file, no power/flash/outlets, RAM-only config, restore what you change, never wait on process names).

## Changes

1. REU image identity: the renderer (`tools/render_stream.mjs`, owned by Claude) will write a 4-byte build id
   (CRC32 of the stream, little endian) at header offset 25. Implement the player side: `native/build.sh`
   takes the image path (default `build/music.reu`), reads the id from that file and assembles it into the PRG.
   At start the player loads the image when the REU magic is missing OR the id differs. Until the renderer
   writes it, an all-zero id in the header must still work (treat a header id of 0 as "always reload").
   Do not edit tools/render_stream.mjs; put a tiny Python helper in native/ if you need one.
2. Release file name `sidnoel.reu` (and `sidnoel.prg`, `sidnoel.cfg`). Find the image without a fixed USB
   number: try the UCI DOS current directory first if the file browser start makes it the PRG's folder
   (verify on hardware), otherwise search `/USB0..3/sid-noel/` and `/SD/sid-noel/`. Report what works.
3. Static picture: show the multicolour bitmap from `art/out/best/` (bitmap.bin, screen.bin, color.bin,
   background colour: read the files the converter writes) while the music plays. Put the bitmap/screen in a
   VIC bank that does not collide with the player. Border black. No animation yet, but leave the main loop
   free for it (the IRQ keeps owning the REU; main-loop DMA later will go through a request mailbox).
   `native/build.sh` embeds the current files at build time.
4. `capture/play.py`: upload a given image (`--reu build/ref.reu`) + PRG + cfg, run it, record `--seconds N`
   of UDP audio (WAV) and, with `--video`, the video stream (lossless frames or an ffmpeg-encoded MKV with
   FFV1 or PNG frames plus the audio; whatever is simplest and lossless), at `--speed turbo|off`; write a
   JSON report (packet continuity, durations); restore settings. Reuse prove.py code; keep prove.py working.
5. Verify on hardware: run `build/ref.reu` (a 6-minute ten-SID reference, already rendered) for 60 s with
   video at turbo. Report: picture correct, music plays, packet continuity, any glitch.

## Final message

Under 40 lines: files, commands, verified results, open problems.
