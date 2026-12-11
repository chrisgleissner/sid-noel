; Candle walk: runs in the zero page at cand_zp ($53-$ef, unused by the engine), copied there by resident_init
; (upic.s candles_image). The DMA draw cd_draw is resident (effects.s).
; ---- candles: sway 0-7 and height 0-3; frame = height*8 + sway ----
; A flame in still air stands almost still (realism review item 9, round 3 item 4): a sway step is due on 1 frame
; in 32 (tmp bits 0-2, 6, 7), a height step on 1 in 128 (tmp2 bits 0-6); a due sway step pulls towards the centre
; (3, 4) with probability 3/4 and is a free step otherwise; outside a draught sway stays in 1-6. At the centre a
; flame therefore rests for about 1.4 s on average (1 change in about 70 frames).
; A rare draught (1 frame in 2,048 per candle, about every 41 s; 1 in 1,024 in round 2) lasts 64-95 frames: sway changes on every
; second frame, may reach 0 and 7, and is not pulled back; afterwards the pull brings it back.
candles:
    ldx #2
    stx cd_busy                      ; non-zero: one candle image may still be drawn in this frame
cd_loop:
    jsr rand_fx
    sta tmp                          ; bits 0-2, 6, 7: sway step due; 3-4: pull; 5: direction
    jsr rand_fx
    sta tmp2                         ; bits 0-6: height step due; bit 7: its direction; 0: a draught may start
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
    cmp #$20
    bcs +
    ora #$40
    sta cand_g,x                     ; a draught starts: 64-95 frames
+   lda tmp
    and #$c7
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
    lda tmp2
    and #$7f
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
    jsr cd_draw                      ; resident (effects.s): draws only a changed image, one per frame; keeps X
    dex
    bpl cd_loop
    rts

