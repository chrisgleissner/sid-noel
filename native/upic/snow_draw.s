; Snow drawing, part A: run from $e990-$e9ff, between the renderer and the music ring.
; In all snow drawing code: Y = picture row of the flake, ptr = $00 / column page, X = save list index.
; The pixel tests follow art/snow_model.py MAY: haze only over the sky (14), far over sky and snow light
; (14, 15), front over those and the firs (0), the near flakes' dim tail over the sky and the firs.
; One block of code per pixel, unrolled for speed.

draw_haze_e:
    lda (ptr),y
    sta save_val,x
    and #$0f
    cmp #14
    bne s1
d1:
    lda save_val,x
    and #$f0
    ora #haze_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s1:
    stx save_n
    jmp sn_next
draw_haze_o:
    lda (ptr),y
    sta save_val,x
    and #$f0
    cmp #$e0
    bne s2
d2:
    lda save_val,x
    and #$0f
    ora #haze_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s2:
    stx save_n
    jmp sn_next
draw_near_e:
    jsr near_lo
    jsr near_hi
    stx save_n
    jmp sn_next
draw_near_o:
    jsr near_hi
    lda ptr+1
    cmp #$90+(win_x0-256+win_w-1)/2
    beq +
    inc ptr+1
    jsr near_lo
+
    stx save_n
    jmp sn_next
