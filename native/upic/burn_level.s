; burn_level: copied with the snow drawing B (upic.s drawb_image) to free resident space for the candles (fix C)
burn_level:                          ; A = level byte of the fire frame; returns level + burn - span in 0-63
    and #63
    sta tmp
    lda out_q+1                      ; fire vigour over minutes
    lsr a
    tax
    lda tmp
    clc
    adc fire_burn,x
    sec
    sbc #burn_span
    bcs +
    lda #0
+   cmp #64
    bcc +
    lda #63
+   rts

