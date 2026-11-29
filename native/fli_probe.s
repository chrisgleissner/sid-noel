; Diagnostic build only. Eight screen pages select eight visible colors.
; Keep the actual CIA music IRQ enabled and sample the VIC write cadence.
.if fli_probe == 2
    fli_stride = 2
.else
    fli_stride = 1
.endif
fli_palette = [$02,$05,$06,$07,$08,$0a,$0e,$01]
fli_frames = $c098
fli_writes = $c09a
fli_skipped = $c09d
fli_peak_gap = $c0a0
fli_gap_count = $c0a1

fli_init:
    lda #0
    ldx #fli_gap_count+2-fli_frames
fli_clear:
    sta fli_frames,x
    dex
    bpl fli_clear
    ; Four repeated pixels of multicolor code 01, with contrasting 10
    ; in the last pair so the screen row pattern has a visible boundary.
    ldx #0
fli_chart:
    .for page in range(32)
        lda #$56
        sta $6000 + page*$100,x
        lda #(fli_palette[page / 4] << 4) | 11
        sta $4000 + page*$100,x
    .endfor
    inx
    bne fli_chart
    rts

fli_frame:
    lda warmed
    beq fli_return
    ; Start during top border. The first badline at 51 already matches
    ; the normal scroll bits, so DEN is latched at raster 48.
    lda $d012
    cmp #42
    bcs fli_return
    bit $d011
    bmi fli_return
    lda #$3b
    sta $d011
    lda #$08
    sta $d018
    lda #50
    sta fli_line
    ldy #0
fli_wait:
    lda $d012
    cmp fli_line
    beq fli_wait
    cmp #51
    bcc fli_wait
    cmp #251
    bcs fli_end
    sta fli_line
    tax
.if fli_probe == 2
    and #1
    beq fli_wait
.endif
    txa
    and #7
    ora #$38
    tay
.if fli_probe == 2
    txa
    sec
    sbc #51
    lsr a
    and #7
    tax
    lda fli_screen,x
    ldx fli_line
.else
    lda fli_screen-$38,y
.endif
    sty $d011
    sta $d018
    lda $dd06
    sta fli_time
    ; CIA2 timer B decrements at VIC/PHI2 speed. Keep the elapsed gap
    ; modulo 256 for the timing summary; the skipped raster count is separate.
    txa
    sec
    sbc fli_previous_line
    cmp #fli_stride
    bcc fli_gap
    sbc #fli_stride
.if fli_probe == 2
    lsr a
.endif
    clc
    adc fli_skipped
    sta fli_skipped
    bcc fli_gap
    inc fli_skipped+1
    bne fli_gap
    inc fli_skipped+2
fli_gap:
    lda fli_previous_line
    cmp #51
    bcc fli_count
    lda fli_previous_time
    sec
    sbc fli_time
    cmp fli_peak_gap
    bcc fli_check_gap
    sta fli_peak_gap
fli_check_gap:
    ldy latch+1
    cpy #$4c
    bne fli_ntsc_gap
    cmp #63*fli_stride
    beq fli_count
    bne fli_gap_changed
fli_ntsc_gap:
    cmp #65*fli_stride
    beq fli_count
fli_gap_changed:
    inc fli_gap_count
    bne fli_count
    inc fli_gap_count+1
    bne fli_count
    inc fli_gap_count+2
fli_count:
    stx fli_previous_line
    lda fli_time
    sta fli_previous_time
    inc fli_writes
    bne fli_wait
    inc fli_writes+1
    bne fli_wait
    inc fli_writes+2
    jmp fli_wait
fli_end:
    lda #51-fli_stride
    sta fli_previous_line
    inc fli_frames
    bne fli_return
    inc fli_frames+1
fli_return:
    rts
fli_screen: .byte range(8)*16+8
fli_line: .byte 0
fli_previous_line: .byte 51-fli_stride
fli_previous_time: .byte 0
fli_time: .byte 0
