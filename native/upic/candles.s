; Candle walk: runs in the zero page at cand_zp ($53-$ef, unused by the engine), copied there by resident_init
; (upic.s candles_image). The DMA draw cd_draw is resident (effects.s).
; ---- candles: sway 0-7 and height 0-3; frame = height*8 + sway ----
; A flame in still air stands almost still (realism review item 9): sway changes on 1 frame in 8, height on 1 in
; 16, and sway is pulled back towards the centre (3, 4) with probability 3/4; outside a draught it stays in 1-6.
; A rare draught (1 frame in 1,024 per candle, about every 20 s) lasts 64-127 frames: sway changes on every
; second frame, may reach 0 and 7, and is not pulled back; afterwards the pull brings it back.
candles:
    ldx #2
cd_loop:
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
    bne cd_next
    lda tmp2
    bmi cd_down
    lda cand_h,x
    cmp #3
    beq cd_next
    inc cand_h,x
    bne cd_next
cd_down:
    lda cand_h,x
    beq cd_next
    dec cand_h,x
cd_next:
    jsr cd_draw                      ; resident (effects.s); keeps X
    dex
    bpl cd_loop
    rts

