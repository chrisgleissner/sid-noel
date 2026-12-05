# SIDWave player bug: root cause

Follow-up to `sidwave-player-bug.md`. SIDWave 0.11.0 at commit `57fa484`; all references are to
`sidwave/src/sidwaveCompiler.ts`. The SIDWave repository was not modified; the fix was tried on a copy of `dist/`.

## Root cause (confirmed)

The filter-owner variant of the player runs the filter table code with voice index X = $FF on a SID that has a
filter table but no `filter.owner`. The indexed writes then land 255 bytes past the per-voice state arrays, which is
inside the voice streams, because `stream0` starts at `vars_end`.

- `ownerFilterCode` (3213) replaces the whole `ft_globals` routine as soon as any chip has an owner and any
  instrument has a filter table (2947). The replacement starts with `ldy chip_index` / `ldx chip_owner,y` (3244-3246)
  and has no path for a chip without an owner.
- The owner column is emitted as `chip.owner ?? 255` (4418), so an unowned chip gives X = $FF.
- `ft_start` sets `g_fthold` when a note with a filter table starts (3320), and `globals` then enters `ft_globals`
  for that chip (3321). `lda vbit,x` reads `vbit+255` (unrelated data); if it shares a bit with `g_ftactive`,
  `ft_tick` runs with X = $FF.
- The source path strips filter tables from non-owner voices of an owned chip (1978-1980), and `followNotes` does the
  same (1693). `arrangeDoubles` (1555-1620, unison and echo) copies the source instrument unchanged (1613), and nothing
  handles a chip that has no owner at all.

In the fixtures, padL1 (v22) owns SID 8 and its instruments carry a filter table. Its unison padR1 (v25) is on SID 9,
which has no owner. Generated tables for `r04-ladder-fails.yaml`, entries 3-5:
`chip_has_filter: 1,0,0,1,1,0,0,1,1,0` and `chip_owner: 0,5,255,9,12,17,255,21,255,255`.

## Evidence (confirmed by tracing the compiled player in SIDWave's emulator)

- Entries [3,4,5] of `r04-ladder-fails.yaml` fault at frame 1024 (`call $813 did not return (pc=$0)`), with and
  without stream compression. Voice 0 (keysL1) fetched `$FF` from its own stream, which is not a command; `v_cmd`
  indexed past `cmd_tab` and jumped to zero page. The assembled `stream0` contains no `$FF`.
- A bus watch on writes at or above `vars_end` shows, from frame 32 on, every frame, all with X = 255:
  `ft_running+3` decrementing `stream0+69` (`v_ftleft+255`), `ft_keep_res` writing `stream3+4`, and `ft_write`
  writing `stream0+99` and `stream1+0`. A decremented stream byte explains wrong notes, wrong ADSR and shifted
  onsets on voices that are not padL1; the hit addresses move with the data layout.
- `r09-organ-fails.yaml`, entries [3,4,5], faults the same way at frame 80.
- With the fix below applied to the copy, both traces have no write outside `vars` and no fault, and the report's
  full `render_stream.mjs` command exits 0 for `r04-ladder-fails.yaml` and `r09-organ-fails.yaml`.

Inferred, not traced: the R5 and R10 cases (wrong voice is the lead's echo) have the same cause through an echo or
unison voice on an unowned SID. The R7 dropped echo note is a separate behaviour.

## Proposed fix

In `ownerFilterCode`, keep the original newest-voice routine for unowned chips instead of discarding it:

    ft_globals:
      ldy chip_index
      ldx chip_owner,y
      cpx #$FF
      bne ft_owned
      lda g_ftactive
      bne ft_shared_go
      jmp gl_regular
    ft_shared_go:
      jmp ft_shared
    ft_owned:
      lda vbit,x ...

and change the final replacement to
`code.replace(next, (m) => owner + m.replace("ft_globals:", "ft_shared:"))`, so `multiplexSids` still rewrites the
`ft_voice` loop bounds. `estimatePlayerCycles` (2821-2822) needs the few extra cycles. Alternative with less player
code: strip the filter table in `arrangeDoubles` when the target chip has no owner and report `FILTER-IGNORED`; that
silences the follower's filter movement, so the first option is preferred. Not checked: the `filter_mod` ramp
(`ft_ramp`) on an unowned chip in the shared path.

## Regression test for SIDWave

A 1.6 document with two SIDs: SID 1 `filter.owner: v1`, v1 playing an instrument with a `filtertable`; SID 2 with no
owner, v4 `unison: {voice: 1, detune: 7}`; a third voice with notes. Compile, run init and 500 play calls on
`Cpu6502` with a bus callback, and assert (1) no write to an address in `[vars_end, prg_end)` and (2) every call
returns. The test fails on `57fa484`. Add a second assertion that SID 2's `$D416` changes over time, so the
follower's table still runs.
