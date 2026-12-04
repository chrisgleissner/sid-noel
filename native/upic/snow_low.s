; Snow helpers and tables, run from $0a60-$0bff (copied there by resident_init before the picture
; load overwrites the PRG image). Part of the snow in effects.s; the resident block at $ed00 is full.
layer_first: .byte 0, 32, 60, 82
layer_half:  .byte $80, $80, 0, 0
flake_speed_lo:   .byte $40,$80,$80,$00  ; 1/256 px per step: haze, far, mid, near (art/snow_model.py)
flake_speed_hi:   .byte $00,$00,$00,$01
flake_speed_mask: .byte $1f,$3f,$3f,$7f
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

; X = den, wb or gu offset (0, 2, 4), Y = target offset (0, 1, 2): v += (target * 256 - v) >> 8
ease_v:
    sec
    lda #0
    sbc den,x
    lda den_t,y
    sbc den+1,x
    sta tmp
    lda #0
    bit tmp
    bpl +
    lda #$ff
+   sta tmp2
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
    lda flake_speed_hi,y
    adc #0
    sta fvh,x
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

