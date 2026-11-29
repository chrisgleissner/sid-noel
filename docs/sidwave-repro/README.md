# SIDWave player runaway (not yet filed)

`region01-sid1-ramps-hang.yaml` is Region 1 built with section cutoff ramps on SID 1
(`SIDNOEL_SID1_RAMPS=1 music/cycle.py 1`). Tracing sections 0-2 never finishes: the player loops until the
emulator's 20M-cycle limit on each call.

    node docs/sidwave-repro/trace-subset.mjs 0 2 asis x       # (reads build/master.yaml; copy the yaml there)

Findings:
- With voices v1 (SID 1, chord arpeggio, filter owner) and v22 (SID 8, PWM pad, filter owner) kept, the trace
  hangs. With v1 alone, or v1 and v13, it completes.
- Replacing the SID 1 ramps with constant offsets avoids the hang. That is the workaround in `music/expr.py`.
- A standalone file reduced to v1 and v22 (other filter owners removed) does not hang, so the trigger also
  depends on the rest of the document (probably the generated player layout).

A separate variant, an illegal opcode depending on which sections a window starts with, is worked around in
`tools/render_stream.mjs` by retrying with a different pre-roll or post-roll.
