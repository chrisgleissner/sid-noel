; Candle flames (native/upic/effects.s): runs at $0300, copied there by resident_init (upic.s candles_image).
; ---- candles: sway 0-7 and height 0-3; frame = height*8 + sway ----
; A flame in still air stands almost still (realism review item 9): sway changes on 1 frame in 8, height on 1 in
; 16, and sway is pulled back towards the centre (3, 4) with probability 3/4; outside a draught it stays in 1-6.
; A rare draught (1 frame in 1,024 per candle, about every 20 s) lasts 64-127 frames: sway changes on every
; second frame, may reach 0 and 7, and is not pulled back; afterwards the pull brings it back.
candles:
    ldx #2
cd_loop:
    stx cand_i
    jsr rand_fx
    sta tmp                          ; bits 0-2: sway step due, 3-4: pull, 5: direction, 4-7: height step due
    jsr rand_fx
    sta tmp2                         ; bit 7: height direction; 0: a draught may start
    lda cand_g,x
    beq cd_calm
    dec cand_g,x                     ; draught: a free step on every second frame, sway 0-7
    lda tmp
    and #1
    bne cd_height
    ldy #0
    lda #7
    bne cd_free
cd_calm:
    lda tmp2
    bne +
    jsr rand_fx
    cmp #$40
    bcs +
    ora #$40
    sta cand_g,x                     ; a draught starts: 64-127 frames
+   lda tmp
    and #7
    bne cd_height
    ldy #1
    lda tmp
    and #$18
    beq cd_free6                     ; 1 in 4: a free step, sway 1-6
    lda cand_sway,x                  ; 3 in 4: towards the centre (3, 4)
    cmp #3
    bcc cd_inc
    cmp #5
    bcs cd_dec
    bcc cd_height
cd_free6:
    lda #6
cd_free:                             ; Y = lowest, A = highest sway
    sta pix_y
    sty pix_x
    lda tmp
    and #$20
    beq cd_fdown
    lda cand_sway,x
    cmp pix_y
    bcs cd_height
cd_inc:
    inc cand_sway,x
    bne cd_height
cd_fdown:
    lda cand_sway,x
    cmp pix_x
    beq cd_height
    bcc cd_height
cd_dec:
    dec cand_sway,x
cd_height:
    lda tmp
    and #$f0
    bne cd_draw
    lda tmp2
    bmi cd_down
    lda cand_h,x
    cmp #3
    beq cd_draw
    inc cand_h,x
    bne cd_draw
cd_down:
    lda cand_h,x
    beq cd_draw
    dec cand_h,x
cd_draw:
    ; REU = candle_base + (candle*32 + h*8 + sway) * 128
    lda cand_h,x
    asl a
    asl a
    asl a
    ora cand_sway,x
    sta tmp
    txa
    asl a
    asl a
    asl a
    asl a
    asl a
    ora tmp                          ; frame number 0-95
    sta tmp
    lda #0
    sta tmp2
    lsr tmp                          ; *128 = (n >> 1) pages + (n & 1) * $80
    ror tmp2
    lda tmp2
    sta dma_r
    lda tmp
    clc
    adc #candle_base_mid
    sta dma_r+1
    lda #candle_base_bank
    adc #0
    sta dma_r+2
    php
    sei
    lda dma_r
    sta $df04
    lda dma_r+1
    sta $df05
    lda dma_r+2
    sta $df06
    lda #0
    sta $df08
    lda candle_page,x
    sta pix_c
    ldy #candle_cols
-   lda pix_c
    sta $df03
    lda candle_row,x
    sta $df02
    lda #candle_rows
    sta $df07
    lda #$91
    sta $df01
    inc pix_c
    dey
    bne -
    plp
    ldx cand_i
    dex
    bpl cd_loop
    rts

