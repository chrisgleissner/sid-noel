; Snow helpers and tables, run from $0a00-$0bff (copied there by resident_init before the picture
; load overwrites the PRG image). Part of the snow in effects.s; the resident block at $ed00 is full.
layer_first: .byte 0, 32, 60, 82
layer_half:  .byte $80, $80, 0, 0
flake_speed_lo:   .byte $40,$80,$80,$00  ; 1/256 px per step: haze, far, mid, near (art/snow_model.py)
layer_vh:         .byte $00,$00,$00,$01  ; fall speed high byte (never carries: base + mask < 256)
flake_speed_mask: .byte $1f,$3f,$3f,$7f
land_base: .byte 100, 106, 122, 148
land_mask: .byte 15, 15, 7, 0
hi4: .byte 0, 1, $fe, $ff             ; high byte of 4 A, by the top two bits of A
even_lo: .byte <draw_haze_e, <draw_far_e, <draw_mid_e, <draw_near_e
even_hi: .byte >draw_haze_e, >draw_far_e, >draw_mid_e, >draw_near_e
odd_lo:  .byte <draw_haze_o, <draw_far_o, <draw_mid_o, <draw_near_o
odd_hi:  .byte >draw_haze_o, >draw_far_o, >draw_mid_o, >draw_near_o

; new weather targets: every 82-245 s; the music's mood biases the density target
new_weather:
    jsr rand_fx                      ; timer = 4096 + 32 r
    sta tmp
    lsr a
    lsr a
    lsr a
    clc
    adc #16
    sta wtimer+1
    lda tmp
    asl a
    asl a
    asl a
    asl a
    asl a
    sta wtimer
    lda frames_left+1                ; mood index = frames_left >> 10
    lsr a
    lsr a
    sta tmp
    lda frames_left+2
    asl a
    asl a
    asl a
    asl a
    asl a
    asl a
    ora tmp
    tay
    lda snow_mood,y
    asl a
    asl a
    clc
    adc #64
    sta den_t
    jsr rand_fx
    ldy #112
    jsr scale_y
    clc
    adc den_t
    sta den_t
    jsr rand_fx
    ldy #23
    jsr scale_y
    sec
    sbc #7
    sta wb_t
    jsr rand_fx
    ldy #26
    jsr scale_y
    clc
    adc #6
    sta gu_t
    rts

; X = den, wb or gu offset (0, 2, 4), Y = target offset (0, 1, 2): v += (target * 256 - v) >> 8.
; Density and gustiness are unsigned, so the difference has 9 bits: its sign is the borrow of the
; subtraction. The breeze is signed and small: its sign is bit 7 of the high byte.
ease_v:
    sec
    lda #0
    sbc den,x
    lda den_t,y
    sbc den+1,x
    sta tmp
    ldy #0
    bcs +
    dey                              ; borrow: negative
+   cpx #2
    bne +
    ldy #0
    bit tmp
    bpl +
    dey
+   sty tmp2
    clc
    lda den,x
    adc tmp
    sta den,x
    lda den+1,x
    adc tmp2
    sta den+1,x
    rts

flake_spawn:                         ; X = fl_i: new x, top row, fall speed and flutter
    txa
    ldy #0
    cmp #32
    bcc +
    iny
    cmp #60
    bcc +
    iny
    cmp #82
    bcc +
    iny
+   sty pix_c
    jsr rand_fx
    ldy #win_w
    jsr scale_y
    sta fxh,x
    jsr rand_fx
    sta fxl,x
    sta fyl,x
    lda #0
    sta fyh,x
    jsr rand_fx
    ldy pix_c
    and flake_speed_mask,y
    clc
    adc flake_speed_lo,y
    sta fvl,x
    and land_mask,y                  ; landing row: distant flakes land behind the firs
    clc
    adc land_base,y
    sta fland,x
    jsr rand_fx
    sta fph,x
    rol a                            ; step = 3 + (r >> 6)
    rol a
    rol a
    and #3
    clc
    adc #3
    cpy #2                           ; haze and far step every other frame: twice the phase step
    bcs +
    asl a
+   sta fdp,x
    rts

; Snow drawing, part C: a near flake's column is its dim tail above two front pixels; a mid flake is the
; two front pixels alone (front_lo, front_hi).
; In all snow drawing code: Y = picture row of the flake, ptr = $00 / column page, X = save list index.
; The pixel tests follow art/snow_model.py MAY: haze only over the sky (14), far over sky and snow light
; (14, 15), front over those and the firs (0), the near flakes' dim tail over the sky and the firs.
; One block of code per pixel, unrolled for speed.

near_lo:
    cpy #win_y0
    beq front_lo
    dey
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d6
    cmp #14
    bne s6
d6:
    lda save_val,x
    and #$f0
    ora #haze_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s6:
    iny
front_lo:
    lda (ptr),y
    sta save_val,x
    and #$0f
    beq d7
    cmp #14
    bcc s7
d7:
    lda save_val,x
    and #$f0
    ora #snow_c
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
    and #$0f
    beq d8
    cmp #14
    bcc s8
d8:
    lda save_val,x
    and #$f0
    ora #snow_c
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s8:
    dey
+   rts
near_hi:
    cpy #win_y0
    beq front_hi
    dey
    lda (ptr),y
    sta save_val,x
    and #$f0
    beq d10
    cmp #$e0
    bne s10
d10:
    lda save_val,x
    and #$0f
    ora #haze_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s10:
    iny
front_hi:
    lda (ptr),y
    sta save_val,x
    cmp #$e0
    bcs d11
    cmp #$10
    bcs s11
d11:
    lda save_val,x
    and #$0f
    ora #snow_c*16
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
    cmp #$e0
    bcs d12
    cmp #$10
    bcs s12
d12:
    lda save_val,x
    and #$0f
    ora #snow_c*16
    sta (ptr),y
    tya
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    inx
s12:
    dey
+   rts
