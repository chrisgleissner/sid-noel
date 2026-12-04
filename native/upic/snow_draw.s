; Snow drawing, run from $e990-$ebff, after the renderer (copied there by resident_init). One block of
; code per pixel, unrolled for speed.
; In: Y = picture row of the flake, ptr = $00 / column page, X = save list index. The pixel tests follow
; art/snow_model.py MAY: haze only over the sky (14), far over sky and snow light (14, 15), front over those
; and the firs (0), the near flakes' dim tail over the sky and the firs.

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
draw_far_e:
    lda (ptr),y
    sta save_val,x
    and #$0f
    cmp #14
    bcc s2
d2:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s2:
    stx save_n
    jmp sn_next
draw_mid_e:
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d3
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
    cpy #win_y0+win_h-1
    beq +
    iny
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d4
    cmp #14
    bcc s4
d4:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s4:
+   stx save_n
    jmp sn_next
draw_haze_o:
    lda (ptr),y
    sta save_val,x
    and #$f0
    cmp #$e0
    bne s5
d5:
    lda save_val,x
    and #$0f
    ora #haze_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s5:
    stx save_n
    jmp sn_next
draw_far_o:
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcc s6
d6:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s6:
    stx save_n
    jmp sn_next
draw_mid_o:
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcs d7
    cmp #$10
    bcs s7
d7:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s7:
    cpy #win_y0+win_h-1
    beq +
    iny
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcs d8
    cmp #$10
    bcs s8
d8:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s8:
+   stx save_n
    jmp sn_next
near_lo:
    cpy #win_y0
    beq n9
    dey
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d10
    cmp #14
    bne s10
d10:
    lda save_val,x
    and #$f0
    ora #haze_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s10:
    iny
n9:
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d11
    cmp #14
    bcc s11
d11:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s11:
    cpy #win_y0+win_h-1
    beq +
    iny
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d12
    cmp #14
    bcc s12
d12:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s12:
    dey
+   rts
near_hi:
    cpy #win_y0
    beq n13
    dey
    lda (ptr),y
    sta save_val,x
    and #$f0
    beq d14
    cmp #$e0
    bne s14
d14:
    lda save_val,x
    and #$0f
    ora #haze_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s14:
    iny
n13:
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcs d15
    cmp #$10
    bcs s15
d15:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s15:
    cpy #win_y0+win_h-1
    beq +
    iny
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcs d16
    cmp #$10
    bcs s16
d16:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s16:
    dey
+   rts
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
+   stx save_n
    jmp sn_next
