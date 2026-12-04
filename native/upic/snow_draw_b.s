; Snow drawing, part B: run from $0966-$09ff, after the snow variables.
; In all snow drawing code: Y = picture row of the flake, ptr = $00 / column page, X = save list index.
; The pixel tests follow art/snow_model.py MAY: haze only over the sky (14), far over sky and snow light
; (14, 15), front over those and the firs (0), the near flakes' dim tail over the sky and the firs.
; One block of code per pixel, unrolled for speed.

draw_far_e:
    lda (ptr),y
    sta save_val,x
    and #$0f
    cmp #14
    bcc s3
d3:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s3:
    stx save_n
    jmp sn_next
draw_far_o:
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcc s4
d4:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s4:
    stx save_n
    jmp sn_next
draw_mid_e:
    jsr front_lo
    stx save_n
    jmp sn_next
draw_mid_o:
    jsr front_hi
    stx save_n
    jmp sn_next

; Per-layer tables (haze, far, mid, near), kept here because the helper block is full.
layer_first: .byte 0, layer1, layer2, layer3
layer_half:  .byte $80, $80, 0, 0
land_base: .byte 100, 106, 122, 148
land_low:  .byte 15, 15, 15, 0
land_high: .byte 0, 0, 7, 0
flake_speed_lo:   .byte $40,$80,$80,$00  ; 1/256 px per step: haze, far, mid, near (art/snow_model.py)
layer_vh:         .byte $00,$00,$00,$01  ; fall speed high byte (never carries: base + mask < 256)
flake_speed_mask: .byte $1f,$3f,$3f,$7f
hi4: .byte 0, 1, $fe, $ff             ; high byte of 4 A, by the top two bits of A
