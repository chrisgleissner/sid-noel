; Resident part, assembled at $ed00 and copied there by the loader.
; Runs with $01 = $35. Only the raster IRQ is enabled.

; ---- register tables (page aligned) ----
reg_tables:
    .cerror reg_tables != reg_lo, "reg_lo must be at $ed00"
.for slot in range(10)
    .byte <(sid_bases[slot]+range(24))
    .byte <(vol_target+slot)
.endfor
    .fill reg_lo+256-*, 0
.for slot in range(10)
    .byte >(sid_bases[slot]+range(24))
    .byte >(vol_target+slot)
.endfor
    .fill reg_hi+256-*, 0

; ---- variables in $0240-$02ff ----
vars = $0240
cursor       = vars+$00
reu_mid      = vars+$01
reu_bank     = vars+$02
page_final   = vars+$03
frames_left  = vars+$04          ; 3
volume_limit = vars+$07
ramp_level   = vars+$08
frame_flag   = vars+$09
t_entry      = vars+$0a          ; 2
t_render     = vars+$0c          ; 2
t_tmp        = vars+$0e          ; 2
sm_state     = vars+$10
sm_req_len   = vars+$11
sm_rx        = vars+$12
sm_push_lo   = vars+$13
sm_push_hi   = vars+$14
sm_reply     = vars+$15
blk_prev     = vars+$16          ; 2
blk_total    = vars+$18          ; 3
blk_len      = vars+$1b
blk_reply    = vars+$1c
res_end_mid  = vars+$1d
res_end_bank = vars+$1e
work_start   = vars+$1f          ; 2
probe_count  = vars+$21          ; 2
probe_line   = vars+$23
test_phase   = vars+$24
test_level   = vars+$25
dma_t        = vars+$26          ; 2
vol_applied  = vars+$28          ; 10
vol_target   = vars+$32          ; 10
warmed       = vars+$3c
fire_frame   = vars+$3d          ; 2
render_late  = vars+$50          ; 24-bit count of unexpected final raster lines
sampler_ok   = vars+$60          ; $80 when the Ultimate Audio sampler was detected at start, else 0 ($0280-$029f is effects.s telemetry)
sampler_n    = vars+$61          ; 16-bit count of $FD records executed (telemetry)
sampler_code = vars+$63          ; detect_sampler and sampler_off (sampler.s), copied here by resident_init;
                                 ; free up to skip_dir (vars+$b0)
skip_dir     = vars+$b0          ; song skip (keys.s, skip.s): $08 next, $10 previous, 0 none running
skip_phase   = vars+$b2
skip_level   = vars+$b3
skip_target  = vars+$b4
key_rows     = vars+$b5          ; 5
key_now      = vars+$ba
key_prev     = vars+$bb
key_armed    = vars+$bc
key_inject   = vars+$bd          ; hardware test build only (build.sh SIDNOEL_KEY_INJECT=1)
base_palette = $0c00             ; 48 bytes initial palette (REU low block, 1 KiB at $0c00)
sm_cmd       = $0c80             ; 64-byte UCI command buffer (palette updates)
blk_cmd      = $0cc0             ; 64-byte UCI command buffer (blocking)
scratch      = $0e00             ; 512 bytes, U1 hook fetch target

; ---- code ----
resident_init:
    ldx #$bf
    lda #0
-   sta vars,x
    dex
    bpl -
.if upic_test == 0
    ldx #sampler_size-1              ; detection and silencing code, into the variables page (sampler.s)
-   lda sampler_image,x
    sta sampler_code,x
    dex
    bpl -
    ldx #0                           ; snow code while the PRG image is still intact (upic.s)
-   lda low_image,x
    sta low_start,x
    lda low_image+$100,x
    sta low_start+$100,x
    inx
    bne -
    ldx #draw_size-1
-   lda draw_image,x
    sta draw_start,x
    dex
    cpx #$ff
    bne -
    ldx #drawb_size-1
-   lda drawb_image,x
    sta drawb_start,x
    dex
    cpx #$ff
    bne -
    ldx #candles_size-1
-   lda candles_image,x
    sta candles_start,x
    dex
    cpx #$ff
    bne -
.endif
    ; picture: REU $010000 -> $1000, 48 KiB; low block: REU $01c000 -> $0c00, 1 KiB
    lda #$00
    sta $df02
    lda #$10
    sta $df03
    lda #$00
    sta $df04
    sta $df05
    lda #$01
    sta $df06
    lda #$00
    sta $df07
    lda #$c0
    sta $df08
    lda #0
    sta $df09
    sta $df0a
    lda #$91
    sta $df01
    nop
    nop
    lda #$00
    sta $df02
    lda #$0c
    sta $df03
    lda #$00
    sta $df04
    lda #$c0
    sta $df05
    lda #$01
    sta $df06
    lda #$00
    sta $df07
    lda #$04
    sta $df08
    lda #$91
    sta $df01
    nop
    nop
    jsr build_renderer
    lda #0
    sta $d011                        ; display off: the whole screen is border
    sta $d020
    sta $d015

.if upic_test == 0
    jsr detect_sampler               ; at 1 MHz, with the display off as it stays; silences the voices if found
.endif
    jsr wait_turbo
.if upic_test != 0
    jsr measure_blocking
.endif
    ; initial palette, blocking
    ldx #47
-   lda base_palette,x
    sta blk_cmd+2,x
    dex
    bpl -
    lda #4
    sta blk_cmd
    lda #$52
    sta blk_cmd+1
    lda #50
    jsr uci_block
    jsr effects_init

    jsr restart_stream
    ; raster IRQ one line above the picture
    lda #<irq
    sta $fffe
    lda #>irq
    sta $ffff
    lda #<nmi
    sta $fffa
    lda #>nmi
    sta $fffb
    lda #raster_irq_line
    sta $d012
    lda #0
    sta $d011
    lda #1
    sta $d01a
    sta $d019
    lda #2
    sta state
    cli

main_loop:
    lda frame_flag
    beq check_stop
    lda #0
    sta frame_flag
    jsr read_timer
    sta work_start
    stx work_start+1
    jsr frame_work
    bcc +
    inc overruns
    bne +
    inc overruns+1
+   jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda work_start
    sbc t_tmp
    tay
    lda work_start+1
    sbc t_tmp+1
    ldx warmed
    beq work_done
    cmp work_peak+1
    bcc work_done
    bne +
    cpy work_peak
    bcc work_done
+   sty work_peak
    sta work_peak+1
work_done:
.if upic_test == 0
    jsr keys                         ; song skip keys, after the measured work (keys.s)
.endif
check_stop:
    lda stop
    beq main_loop
    sei
    lda #0
    sta $d01a
    lda #1
    sta $d019
    jsr res_mute
    ; restore the startup palette, blocking
    ldx #47
-   lda pal_saved,x
    sta blk_cmd+2,x
    dex
    bpl -
    lda #4
    sta blk_cmd
    lda #$52
    sta blk_cmd+1
    lda #50
    jsr uci_block
    lda uci_status
    sta pal_restore_status
    lda uci_status+1
    sta pal_restore_status+1
    bcs +
    lda #1
    sta restore_ok
+   lda #0
    sta $d020
    lda #$1b
    sta $d011
    lda state
    bmi halted
    lda #3
    sta state
halted:
    jmp halted

; A = low byte, X = high byte of CIA2 timer B (counts down at PHI2).
read_timer:
    ldx $dd07
    lda $dd06
    cpx $dd07
    bne read_timer
    rts

; Wait until the CPU really runs at 64 MHz (the Ultimate holds 1 MHz after a reset).
; Count loop passes during one raster line; 1 MHz gives about 6, 64 MHz several hundred.
wait_turbo:
    lda #3
    sta test_phase
wt_again:
    lda #turbo_value
    sta $d031
    lda $d031
    sta turbo
    lda $d012
-   cmp $d012
    beq -
    lda $d012
    sta probe_line
    lda #0
    sta probe_count
    sta probe_count+1
-   inc probe_count
    bne +
    inc probe_count+1
+   lda $d012
    cmp probe_line
    beq -
    lda probe_count+1
    bne +
    lda probe_count
    cmp #64                          ; about 3 at 1 MHz, about 189 at 64 MHz
    bcc wait_turbo
+   dec test_phase
    bne wt_again
    rts

; ---- generated line renderer (Aleksi Eeben's 64 MHz uPic timing) ----
; Layout: 24 x (lda col,y / sta site) patch list, ldx #d / dex / bne,
; then per byte column ldx col,y / stx $d020 / lda nyb,x / sta $d020
; (16 cycles), with ldx #imm (14 cycles) in every 8th column, so 16 pixels
; take 126 CPU cycles = 2 PHI2 cycles = 16 dots. Ends black.
build_renderer:
    ldx #0
-   txa
    lsr a
    lsr a
    lsr a
    lsr a
    sta nyb,x
    inx
    bne -
    lda #<renderer
    sta zp_a                         ; patch list pointer
    lda #>renderer
    sta zp_a+1
    lda #<(renderer+144)
    sta zp_b                         ; code pointer
    lda #>(renderer+144)
    sta zp_b+1
    lda #$a2
    jsr emit
    lda #delay_count
    jsr emit
    lda #$ca
    jsr emit
    lda #$d0
    jsr emit
    lda #$fd
    jsr emit
    lda #0
    sta zp_c                         ; column
br_column:
    lda zp_c
    and #7
    cmp #7
    beq br_patched
    lda #$be                         ; ldx col,y
    jsr emit
    lda #0
    jsr emit
    lda zp_c
    clc
    adc #$10
    jsr emit
    jmp br_tail
br_patched:
    lda #$a2                         ; ldx #imm
    jsr emit
    ; patch list: lda col,y / sta site
    ldy #0
    lda #$b9
    sta (zp_a),y
    iny
    lda #0
    sta (zp_a),y
    iny
    lda zp_c
    clc
    adc #$10
    sta (zp_a),y
    iny
    lda #$8d
    sta (zp_a),y
    iny
    lda zp_b
    sta (zp_a),y
    iny
    lda zp_b+1
    sta (zp_a),y
    lda zp_a
    clc
    adc #6
    sta zp_a
    bcc +
    inc zp_a+1
+   lda #0
    jsr emit
br_tail:
    lda #$8e                         ; stx $d020
    jsr emit
    lda #$20
    jsr emit
    lda #$d0
    jsr emit
    lda #$bd                         ; lda nyb,x
    jsr emit
    lda #<nyb
    jsr emit
    lda #>nyb
    jsr emit
    lda #$8d                         ; sta $d020
    jsr emit
    lda #$20
    jsr emit
    lda #$d0
    jsr emit
    inc zp_c
    lda zp_c
    cmp #192
    bne br_column
    ldx #0
-   lda line_end,x
    jsr emit
    inx
    cpx #size(line_end)
    bne -
    rts
emit:
    ldy #0
    sta (zp_b),y
    inc zp_b
    bne +
    inc zp_b+1
+   rts
line_end: .byte $ea,$ea,$a9,$00,$8d,$20,$d0,$60

; ---- raster IRQ: picture, then music, UCI step and telemetry ----
irq:
    pha
    txa
    pha
    tya
    pha
    lda $d012
    sta entry_line
    jsr read_timer
    sta t_entry
    stx t_entry+1
    lda entry_line
    cmp #raster_irq_line
    beq +
    inc late_irq
    bne +
    inc late_irq+1
+   lda #first_line
-   cmp $d012
    bne -
    ldy #0
irq_line:
    lda $d012
-   cmp $d012
    beq -
    lda #$80
    ldx #turbo_value
    sta $d031
    stx $d031
    jsr renderer
    iny
    bne irq_line
    lda #0
    sta $d020
    lda $d012
    sta render_end
    cmp #first_line             ; 256 lines later, the low byte must match
    bne picture_late
    bit $d011
    bmi picture_done
picture_late:
    inc render_late
    bne picture_done
    inc render_late+1
    bne picture_done
    inc render_late+2
picture_done:
    lda #1
    sta $d019
    jsr read_timer
    sta t_render
    stx t_render+1
music_call:
    jsr music_frame                  ; skip_entry while a song skip runs (keys.s, skip.s)
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda t_render
    sbc t_tmp
    tay
    lda t_render+1
    sbc t_tmp+1
    ldx warmed
    beq +
    cmp music_peak+1
    bcc +
    bne mp_set
    cpy music_peak
    bcc +
mp_set:
    sty music_peak
    sta music_peak+1
+
.if upic_test != 0
    jsr hook_fetch_test
    jsr pal_hook_test
    jsr uci_step
.endif
    inc vframes
    bne +
    inc vframes+1
    bne +
    inc vframes+2
+   lda warmed
    bne +
    lda vframes
    cmp #200
    bne +
    inc warmed
+   lda #1
    sta frame_flag
    ; hook and IRQ durations
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    ldx warmed
    beq irq_exit
    sec
    lda t_render
    sbc t_tmp
    tay
    lda t_render+1
    sbc t_tmp+1
    cmp hook_peak+1
    bcc ++
    bne +
    cpy hook_peak
    bcc ++
+   sty hook_peak
    sta hook_peak+1
+   sec
    lda t_entry
    sbc t_tmp
    tay
    lda t_entry+1
    sbc t_tmp+1
    cmp irq_peak+1
    bcc irq_exit
    bne +
    cpy irq_peak
    bcc irq_exit
+   sty irq_peak
    sta irq_peak+1
irq_exit:
    pla
    tay
    pla
    tax
    pla
nmi:
    rti

; ---- music: one stream frame per video frame ----
music_frame:
    ldy cursor
    jsr stream_frame
    bcs bad_stream
    sty cursor
    lda volume_limit
    cmp #16
    beq count_frame
    jsr ramp_volumes
    inc volume_limit
    lda volume_limit
    cmp #16
    bne count_frame
    jsr route_live_volume
count_frame:
    inc frames
    bne +
    inc frames+1
    bne +
    inc frames+2
+   rts
bad_stream:
    lda #$88
    sta state
    sta stop
    rts

restart_stream:
    lda #>(ring+$100)
    sta index_read+2
    sta value_read+2
    ldy #0
    sty cursor
    sty index_limit+1
    sty value_limit+1
    sty page_final
    lda res_header+13
    sta reu_mid
    lda res_header+14
    sta reu_bank
    ldx #2
-   lda res_header+9,x
    sta frames_left,x
    dex
    bpl -
    rts

res_dma_page:                        ; A = REU middle, X = bank, Y = RAM page
    sta $df05
    stx $df06
    sty $df03
    lda #0
    sta $df02
    sta $df04
    sta $df07
    sta $df09
    sta $df0a
    lda #1
    sta $df08
    lda #$91
    sta $df01
    nop
    nop
    rts

next_page:
    bit page_final
    bmi no_page
    txa
    pha
    lda index_read+2
    eor #1
    sta index_read+2
    sta value_read+2
    tay
    lda reu_mid
    ldx reu_bank
    jsr res_dma_page
    lda reu_bank
    cmp res_end_bank
    bne page_advance
    lda reu_mid
    cmp res_end_mid
    bne page_advance
    lda #$80
    sta page_final
    lda res_header+15
    sta index_limit+1
    sta value_limit+1
page_advance:
    inc reu_mid
    bne page_loaded
    inc reu_bank
page_loaded:
    pla
    tax
    ldy #0
    clc
    rts
no_page:
    sec
    rts

stream_frame:
    lda #0
    sta write_count
    lda #2
    sta write_pages
frame_index:
index_limit:
    cpy #0
    beq index_boundary
index_read:
    lda ring,y
    iny
    tax
    cpx #250
    bcs frame_token
    lda reg_lo,x
    sta write_sid+1
    lda reg_hi,x
    sta write_sid+2
value_limit:
    cpy #0
    beq value_boundary
value_read:
    lda ring,y
write_sid:
    sta $ffff
    iny
count_write:
    inc write_count
    bne frame_index
    dec write_pages
    bne frame_index
bad_frame:
    sec
    rts
index_boundary:
    jsr next_page
    bcc index_read
    bcs bad_frame
value_boundary:
    jsr next_page
    bcc value_read
    bcs bad_frame
frame_token:
    cpx #$fe
    beq loop_stream
    cpx #$fd
    beq sampler_record
    cpx #$ff
    bne bad_frame
    lda frames_left
    bne frame_low
    lda frames_left+1
    bne frame_mid
    lda frames_left+2
    beq bad_frame
    dec frames_left+2
frame_mid:
    dec frames_left+1
frame_low:
    dec frames_left
    clc
    rts
; $fd offset value: write value to $df20 + offset. Executed only when the sampler was detected, else the two
; bytes are skipped. X and Y are kept (Y is the stream cursor); the record counts as one write of the frame.
sampler_record:
    jsr fd_byte
    bcs sr_bad
    tax                              ; offset
    jsr fd_byte
    bcs sr_bad
    bit sampler_ok
    bpl count_write                  ; no sampler: the record is skipped
    sta $df20,x
    inc sampler_n
    bne +
    inc sampler_n+1
+   jmp count_write
sr_bad:
    jmp bad_frame

; The next stream byte in A, carry clear; carry set at the end of the stream. Keeps X. Same page logic as the
; index read in stream_frame (its operands are copied, they change at every page).
fd_byte:
    lda index_limit+1
    sta fd_limit+1
    lda index_read+2
    sta fd_page+2
fd_limit:
    cpy #0
    beq fd_boundary
fd_page:
    lda ring,y
    iny
    clc
    rts
fd_boundary:
    jsr next_page
    bcs fd_end
    lda index_read+2
    sta fd_page+2
    jmp fd_page
fd_end:
    rts

loop_stream:
    bit page_final
    bpl bad_frame
    cpy res_header+15
    bne bad_frame
    lda frames_left
    ora frames_left+1
    ora frames_left+2
    bne bad_frame
    inc wraps
    bne +
    inc wraps+1
+   jsr restart_stream
    ldy #0
    jmp frame_index

ramp_volumes:
    ldx #9
ramp_sid:
    lda vol_target,x
    and #$0f
    cmp volume_limit
    bcc limit_ready
    lda volume_limit
limit_ready:
    sta ramp_level
    lda vol_target,x
    and #$f0
    ora ramp_level
    cmp vol_applied,x
    beq ramp_next
    sta vol_applied,x
    pha
    lda res_vol_lo,x
    sta ramp_store+1
    lda res_sid_hi,x
    sta ramp_store+2
    pla
ramp_store:
    sta $ffff
ramp_next:
    dex
    bpl ramp_sid
    rts

route_live_volume:
    ldx #9
    ldy #249
-   lda res_vol_lo,x
    sta reg_lo,y
    lda res_sid_hi,x
    sta reg_hi,y
    tya
    sec
    sbc #25
    tay
    dex
    bpl -
    rts

res_mute:
.if upic_test == 0
    jsr sampler_off
.endif
    ldx #9
-   lda res_sid_lo,x
    sta zp_a
    lda res_sid_hi,x
    sta zp_a+1
    ldy #24
    lda #0
-   sta (zp_a),y
    dey
    bpl -
    dex
    bpl --
    rts

res_sid_lo: .byte <sid_bases
res_sid_hi: .byte >sid_bases
res_vol_lo: .byte <(sid_bases+24)

; ---- UCI, non-blocking: at most one command in flight, one step per frame ----
; The main loop fills sm_cmd and sets sm_req_len while sm_req_len = 0.
uci_step:
    lda sm_state
    bne sm_waiting
    lda sm_req_len
    beq sm_done
    lda $df1c
    and #$37
    beq sm_push
    cmp #$20
    bcc sm_done
    lda #2                           ; a stale reply: acknowledge it
    sta $df1c
sm_done:
    rts
sm_push:
    ldx #0
-   lda sm_cmd,x
    sta $df1d
    inx
    cpx sm_req_len
    bne -
    lda #1
    sta $df1c
    lda vframes
    sta sm_push_lo
    lda vframes+1
    sta sm_push_hi
    lda #0
    sta sm_req_len
    sta sm_rx
    lda #1
    sta sm_state
    inc pal_sent
    bne +
    inc pal_sent+1
+   rts
sm_waiting:
    lda $df1c
    and #$34
    cmp #$20
    bcc sm_done
    and #$30
    sta sm_reply
-   bit $df1c
    bpl sm_status
    lda $df1e
    ldx sm_rx
    cpx #48
    bcs +
    sta pal_read,x
    inc sm_rx
+   jmp -
sm_status:
    ldx #0
-   bit $df1c
    bvc sm_ack
    lda $df1f
    cpx #2
    bcs +
    sta pal_last_status,x
+   inx
    bne -
sm_ack:
    lda #2
    sta $df1c
    lda sm_reply
    cmp #$30
    beq sm_done                      ; more data follows
    lda #0
    sta sm_state
    ; latency in frames, counted from the push
    sec
    lda vframes
    sbc sm_push_lo
    tax
    lda vframes+1
    sbc sm_push_hi
    bne sm_long
    cpx #8
    bcc +
sm_long:
    ldx #8
+   dex
    bmi +                            ; zero frames cannot happen; ignore
    inc pal_hist,x
    bne +
    dec pal_hist,x                   ; saturate
+   lda pal_last_status
    cmp #'0'
    bne sm_bad
    lda pal_last_status+1
    cmp #'0'
    bne sm_bad
    inc pal_ok
    bne +
    inc pal_ok+1
+   rts
sm_bad:
    inc pal_err
    bne +
    inc pal_err+1
+   rts

; ---- UCI, blocking (interrupts off): blk_cmd, A = length ----
; Measures PHI2 ticks from push to reply in blk_total (24-bit).
; Times out after about 1 second. Carry set on error.
uci_block:
    sta blk_len
    lda #0
    sta blk_total
    sta blk_total+1
    sta blk_total+2
    jsr read_timer
    sta blk_prev
    stx blk_prev+1
-   jsr blk_elapsed
    bcs ub_fail
    lda $df1c
    and #$37
    beq ub_send
    cmp #$20
    bcc -
    lda #2
    sta $df1c
    bne -
ub_send:
    lda #0
    sta uci_status
    sta uci_status+1
    sta blk_reply
    sta blk_total
    sta blk_total+1
    sta blk_total+2
    ldx #0
-   lda blk_cmd,x
    sta $df1d
    inx
    cpx blk_len
    bne -
    jsr read_timer
    sta blk_prev
    stx blk_prev+1
    lda #1
    sta $df1c
ub_wait:
    jsr blk_elapsed
    bcs ub_fail
    lda $df1c
    and #$34
    cmp #$20
    bcc ub_wait
    and #$30
    sta sm_reply
-   bit $df1c
    bpl ub_status
    lda $df1e
    ldx blk_reply
    cpx #48
    bcs +
    sta pal_read,x
    inc blk_reply
+   jmp -
ub_status:
    ldx #0
-   bit $df1c
    bvc ub_ack
    lda $df1f
    cpx #2
    bcs +
    sta uci_status,x
+   inx
    bne -
ub_ack:
    lda #2
    sta $df1c
    lda sm_reply
    cmp #$30
    beq ub_wait
    lda uci_status
    cmp #'0'
    bne ub_fail
    lda uci_status+1
    cmp #'0'
    bne ub_fail
    clc
    rts
ub_fail:
    sec
    rts
blk_elapsed:                         ; accumulate CIA2 timer B; carry set after ~1 s
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda blk_prev
    sbc t_tmp
    tay
    lda blk_prev+1
    sbc t_tmp+1
    tax
    lda t_tmp
    sta blk_prev
    lda t_tmp+1
    sta blk_prev+1
    clc
    tya
    adc blk_total
    sta blk_total
    txa
    adc blk_total+1
    sta blk_total+1
    lda blk_total+2
    adc #0
    sta blk_total+2
    cmp #$10
    rts

.if upic_test != 0
    .include "u1test.s"
.else
    .include "effects.s"
.endif
