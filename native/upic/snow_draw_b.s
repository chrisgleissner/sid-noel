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
