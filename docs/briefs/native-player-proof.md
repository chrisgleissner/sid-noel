# Brief: native REU register-stream player, capability proof (Codex)

Repository: `/home/chris/dev/c64/sid-noel` (read `docs/STATE.md` first; it defines the REU image and
stream format). Work only inside `native/`, `tools/test_stream.py`, `capture/` and the
"Native" section of `docs/STATE.md`. Do not edit `music/` or other tools.

## Goal

Prove on the physical C64 Ultimate (`http://c64u`, REST API) that a native PRG can play a ten-SID
register stream from the REU, wrapping seamlessly, at the correct rate, independent of CPU turbo speed.

## Deliverables

1. `tools/test_stream.py`: writes `build/test.reu` in the STATE.md format. Content: a 20-second
   ten-SID test (each SID plays a different sustained triangle/pulse note of a slow chord progression,
   one SID entering per second, with a gate retrigger every 2 s), so a recording proves all ten SIDs,
   and the wrap from the last frame to frame 0 is audible as continuous.
2. `native/player.s` (ca65 or 64tass, your choice; build script `native/build.sh` -> `build/sidnoel.prg`):
   - Starts with `SYS`. Checks REU presence (see `c64://ultimate/reu` recipe, also in
     `/home/chris/dev/c64/c64bridge/data/ultimate/reu.md`), magic `SIDNOEL1`, and UCI (`$DF1D` = `$C9`).
     On failure prints a clear message (which setting is missing) and stops.
   - If the stream is not already in the REU, loads it with UCI DOS LOAD_REU from a file. Read
     `/home/chris/dev/c64/c64bridge/data/ultimate/uci.md` for the protocol and find out how a program
     locates its own directory (or use a documented fixed path and report the limitation). The
     loading path must work for a user who copies the release folder to USB and starts the PRG
     from the file browser.
   - Applies the ten-SID map and mixer with UCI LOAD_CONFIG of a `.cfg` (see
     `/home/chris/dev/c64/c64bridge/data/ultimate/multisid.md`, owner configuration "plus two socket
     SIDs", `Auto Address Mirroring=Disabled`, `UltiSID Range Split=1/4 (A7,A8)`). Mixer pans for now:
     UltiSID 1 `Left 3`, UltiSID 2 `Right 3`, Socket 1 `Center`, Socket 2 `Center`. Also ship the
     same `.cfg` next to the PRG with the same base name. Verify the map with the ENV3 identity test
     over all ten windows before playing; report the result on screen and in memory for REST checks.
   - Frame IRQ from CIA 1 timer A at 50.1245 Hz (latch from the detected clock: PAL 985248 Hz,
     NTSC 1022727 Hz), not the raster. Each tick parses one frame of the stream and writes registers
     using a 250-entry address table. REU fetches: 256-byte pages, 256-aligned, into a RAM ring; the
     IRQ owns the REU. `$FE` wraps to the stream start. Keep the IRQ short and deterministic.
   - At first start only: write the keyframe with all `$x18` volumes at 0, then raise each SID's
     volume to its keyframe value by one step per frame (avoids the start click). Never ramp again
     on wrap.
   - Exposes at a fixed documented address: frame counter (3 bytes), wrap counter (2 bytes),
     max IRQ duration in raster lines or cycles, ENV3 result bitmap. Leave `$0400` screen readable.
   - Works with turbo off and with `C64U Turbo Registers` at the highest stable speed. Note the REU
     turbo rule in reu.md (`sei`, `$DF01` written last, two `nop` after it).
3. Hardware proof (C64U only), recorded in `docs/STATE.md` under "Native" with commands and results:
   - Upload with the c64bridge REST API or `curl` (`POST /v1/runners:run_prg` or the c64bridge
     `c64_program run_prg location host`). Put the `.reu`/`.cfg` where your loader expects them (FTP
     to the Ultimate is available: `ftp://c64u/`, see uci.md / Ultimate docs).
   - Capture 45 s of the Ultimate UDP audio stream (`PUT /v1/streams/audio:start?ip=<host ip>:<port>`;
     192 stereo S16 frames per packet; look at how c64bridge receives it in
     `/home/chris/dev/c64/c64bridge/src` (search `audio:start`)). Write `capture/capture_audio.py`
     (packet sequence-number check, gap report, WAV writer). Verify all ten SIDs sound (spectral
     check of the ten notes), wrap continuity (no gap or click at the wrap), and the tick rate
     (stream duration vs wall clock).
   - Repeat with turbo at the highest stable speed; the musical duration must stay the same.
   - Also write `capture/capture_video.py` for the UDP video stream (`video:start`), saving
     frames losslessly with packet/frame continuity checks. One screenshot from the stream is enough
     for now. If c64stream (`/home/chris/dev/c64/c64stream`, docs in `doc/`) documents the packet
     format, follow it.

## Rules

- Physical hardware: take the lock `/tmp/sid-noel-c64u.lock` (create it with your PID; remove when
  done; if it exists and its PID is alive, wait). Never power cycle, power off, reboot the firmware,
  touch smart outlets, flash anything, or save configuration to flash. Config changes in RAM only.
  Restore the SID addressing and mixer RAM settings you changed when you finish (snapshot first with
  `GET /v1/configs/...`).
- Never read the whole `$D400-$D7FF` area by REST while the split map is active (multisid.md).
- Do not wait on process-name patterns (pgrep -f, ps|grep); wait on a PID or a file.
- Test-first where practical: `tools/test_stream.py` must have a small round-trip test
  (`tools/test_test_stream.py`, pytest or plain asserts) that decodes the image it writes.
- Keep it simple. No framework, no speculative features. Report honestly what was and was not verified.

## Final message

List files, the exact build/run/capture commands, measured results (ENV3 matrix, IRQ cost, tick rate,
wrap check, turbo check), and open problems. Keep it under 60 lines.
