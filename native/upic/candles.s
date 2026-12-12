; Candle motion (fix C, after 1.0.2): runs in the zero page at cand_zp ($53-$ee, unused by the engine), copied
; there by resident_init (upic.s candles_image); the lean and height steps are cd_step (effects.s, resident).
; Bit for bit the model art/candle_model.py, which explains the physics. Per frame:
;   src = |wind + eddy / 2| * 4 + 3: the air along the window frame, from last frame's snow state, 1/4 units
;   for stage 3 (the window frame), then candles 2, 1, 0 (from the window into the room):
;     draught += (src - draught) >> 3 (9-bit difference); src = draught - draught >> 3 + 4
;     intensity i = min(2, draught >> 5); quick phase += rate + level >> 4 + draught >> 3
;     lean -> 3 + draught >> 3 + cos >> (4 - i), one step per frame
;     height -> 2 + level >> 4 + sin >> (4 - i) - draught >> 5, one step per frame (cd_step)
cd_frame_point = 2 + 140 / 2         ; art/candle_model.py FRAME_POINT
cd_lean_rest = 3
cd_sh     = kk                       ; 4 - intensity (the flake loop's zero page is free until the snow runs)
candles:
    lda fire_hdr+7
    jsr burn_level                   ; A = smoothed fire level 0-63 (uses X and tmp)
    lsr a
    lsr a
    lsr a
    lsr a
    sta cd_lv                        ; level >> 4
    lda #cd_frame_point              ; the air along the window frame
    sec
    sbc eddy_off+3
    asl a
    clc
    adc eddy_t
    tay
    lda sine,y
    cmp #$80
    ror a                            ; eddy / 2
    clc
    adc wind+1
    bpl +
    eor #$ff
+   asl a
    asl a
    ora #3
    sta cd_src
    ldx #3
cd_loop:
    lda cd_src                       ; draught += (src - draught) >> 3: the 9-bit difference, its sign the borrow
    sec
    sbc cd_dr,x
    ror a
    eor #$80
    cmp #$80
    ror a
    cmp #$80
    ror a
    clc
    adc cd_dr,x
    sta cd_dr,x
    sta cd_half                      ; draught, 1/4 units
    lsr a
    lsr a
    lsr a
    sta cd_h3                        ; draught >> 3
    eor #$ff
    sec
    adc cd_half                      ; carry is set afterwards (draught >= draught >> 3)
    adc #3
    sta cd_src                       ; seven eighths, + 4, go on to the next stage
    cpx #3
    beq cd_next                      ; the window frame has no flame
    lda cd_h3                        ; intensity: draught >> 5
    lsr a
    lsr a
    cmp #3
    bcc +
    lda #2
+   eor #$ff
    clc
    adc #5
    sta cd_sh                        ; 4 - intensity
    lda cd_h3                        ; quick phase
    clc
    adc cd_lv
    adc cd_srate,x
    adc cd_ps,x
    sta cd_ps,x
    clc
    adc #64
    tay
    lda sine,y
    jsr cd_sar                       ; flick: cos >> (4 - i)
    clc
    adc cd_h3
    clc
    adc #cd_lean_rest                ; never below 0
    cmp #16
    bcc +
    lda #15
+   jsr cd_step                      ; resident (effects.s): lean and height steps, image, cd_draw; keeps X
cd_next:
    dex
    bpl cd_loop
    rts
cd_sar:                              ; A >> cd_sh (2-4), arithmetic; also used by cd_step
    ldy cd_sh
-   cmp #$80
    ror a
    dey
    bne -
    rts
