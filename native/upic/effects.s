; Scene effects, run by the main loop in the vertical blank after each picture.
; Order per frame: fire choice, palette push, fire columns, candles, snow, lamps,
; palette reply. Every REU transfer is set up and run with interrupts masked; the
; raster IRQ (picture and music) preempts everything else.
    .include "../../build/upic/scene_tables.s"

; zero page
lf0     = $10                        ; fire PRNG, 32-bit Galois, taps $a3000000
lf_out  = $14
lx0     = $15                        ; effects PRNG
lx_out  = $19
dma_c   = $1a                        ; C64 address
dma_r   = $1c                        ; REU address, 3 bytes
dma_n   = $1f                        ; length, 1-256 (0 = 256)
fire_cur = $20                       ; 16-bit REU page of the current fire frame
fire_next = $22
fire_hdr = $3c                       ; level, next page (2), successor a page (2), b page (2), 0
lamp_p  = $28
out_q   = $29                        ; 16-bit, high byte indexes the outdoor table
wind    = $2b                        ; signed 8.8
wind_t  = $2d                        ; signed target, high byte only
gust_timer = $2e
tmp     = $2f
tmp2    = $30
ptr     = $31
save_n  = $33
fl_i    = $34
pix_x   = $35
pix_y   = $36
pix_c   = $37
work_frame = $38
cand_i  = $39

; RAM
save_lo  = $0400                     ; snow save list
save_hi  = $04a0
save_val = $0540
flakes   = 64                       ; far 0-31, mid 32-51, near 52-63 (art/snow_model.py)
fxl = $0600
fxh = fxl+flakes
fyl = fxh+flakes
fyh = fyl+flakes
fvl = fyh+flakes
fvh = fvl+flakes
flayer = fvh+flakes
fph = flayer+flakes                  ; flutter phase
fdp = fph+flakes                     ; flutter phase step; ends $083f
lamp_as  = $0900                     ; 0 = L1, 1 = L2, 2 = off
lamp_gl  = $0920                     ; glint frames left
cand_sway = $0940
cand_h    = $0943
pal_pending = $0950
fl_front  = $0951                    ; nonzero while a mid or near flake is drawn
eddy      = $0952                    ; 16-bit: mean-wind displacement, 1/64 px (near layer)
eddy_t    = $0954                    ; slow change of the eddy field, one step per two frames
tick      = $0955
eddy_off  = $0956                    ; 3: eddy displacement per layer in px (far, mid, near)
sine      = $0a00                    ; 256 signed bytes, amplitude 12 (wind units)
pal_late  = $0280                    ; 16-bit telemetry in $0280-$029f
jumps_taken = $0282
fire_skipped = $0284
snow_skipped = $0286
pal_done_late = $0288
work_lines = $028a                   ; raster line at the end of the last frame's work
effects_peak = $028c                 ; 16-bit PHI2, frame work without the palette wait
pal_missed = $028e                   ; 16-bit, palette reply not in by the deadline
fx_t0   = $3a                        ; 2

win_x0 = 318
win_y0 = 12
win_w  = 66
win_h  = 148
glass_lo = 14                        ; outdoor palette entries 14 and 15
fir_c  = 0                           ; the fir silhouettes on the glass (black; off the glass in the
                                     ; snow area never: art/upic_build.py keeps that true)
snow_c = 15

effects_init:
    lda #0
    ldx #$20
-   sta pal_late-1,x
    dex
    bne -
    ldx #$3f
-   sta lf0-$10+$10,x
    dex
    bpl -
    lda #$1a                         ; fire PRNG seed $2f6e2b1a (art/upic_build.py)
    sta lf0
    lda #$2b
    sta lf0+1
    lda #$6e
    sta lf0+2
    lda #$2f
    sta lf0+3
    lda #<fire_start_page            ; open on a full-flame frame (art/upic_build.py)
    sta fire_next
    lda #>fire_start_page
    sta fire_next+1
    lda #$c5
    sta lx0
    lda #$37
    sta lx0+1
    lda #$91
    sta lx0+2
    lda #$5e
    sta lx0+3
    lda #0
    sta pal_pending
    ; static palette part of the command
    lda #4
    sta sm_cmd
    lda #$52
    sta sm_cmd+1
    ldx #47
-   lda base_palette,x
    sta sm_cmd+2,x
    dex
    bpl -
    ; lamps alternate between the two lamp entries
    ldx #lamp_count-1
-   txa
    and #1
    sta lamp_as,x
    lda #0
    sta lamp_gl,x
    dex
    bpl -
    ldx #2
-   lda #3
    sta cand_sway,x
    lda #1
    sta cand_h,x
    dex
    bpl -
    ; flakes: random positions over the whole window, layer by index
    ldx #flakes-1
-   stx fl_i
    jsr flake_spawn
    jsr rand_fx
    ldy #win_h
    jsr scale_y
    ldx fl_i
    sta fyh,x
    dex
    bpl -
    lda #0
    sta save_n
    sta wind
    sta wind+1
    sta wind_t
    lda #100
    sta gust_timer
    lda #0
    sta eddy
    sta eddy+1
    sta eddy_t
    sta tick
    ; sine table from the quarter wave: s(64+i) = q(64-i), s(128+i) = -q(i), s(192+i) = -q(64-i)
    ldx #0
-   stx tmp
    lda #64
    sec
    sbc tmp
    tay
    lda quarter_sine,y
    sta sine+64,x
    eor #$ff
    clc
    adc #1
    sta sine+192,x
    lda quarter_sine,x
    sta sine,x
    eor #$ff
    clc
    adc #1
    sta sine+128,x
    inx
    cpx #64
    bne -
    rts
quarter_sine:                        ; round(12 sin(2 pi i / 256)), i = 0..64 (art/snow_model.py)
    .byte 0,0,1,1,1,1,2,2,2,3,3,3,3,4,4,4,5,5,5,5,6,6,6,6,7,7,7,7,8,8,8,8
    .byte 8,9,9,9,9,9,10,10,10,10,10,10,11,11,11,11,11,11,11,11,11,12,12,12,12,12,12,12,12,12,12,12
    .byte 12

; ---- PRNGs: one output byte = eight Galois steps ----
rand_fire:
    ldx #8
-   lsr lf0+3
    ror lf0+2
    ror lf0+1
    ror lf0
    bcc +
    lda lf0+3
    eor #$a3
    sta lf0+3
+   rol lf_out
    dex
    bne -
    lda lf_out
    rts
rand_fx:
    txa
    pha
    ldx #8
-   lsr lx0+3
    ror lx0+2
    ror lx0+1
    ror lx0
    bcc +
    lda lx0+3
    eor #$a3
    sta lx0+3
+   rol lx_out
    dex
    bne -
    pla
    tax
    lda lx_out
    rts
; A = random byte, Y = range -> A = A*Y/256
scale_y:
    sta tmp
    sty tmp2
    lda #0
    ldx #8
    lsr tmp2
-   bcc +
    clc
    adc tmp
+   ror a
    ror tmp2
    dex
    bne -
    ldx fl_i
    rts

; ---- REU fetch: dma_r -> dma_c, dma_n bytes, interrupts masked ----
dma_go:
    php
    sei
    lda dma_c
    sta $df02
    lda dma_c+1
    sta $df03
    lda dma_r
    sta $df04
    lda dma_r+1
    sta $df05
    lda dma_r+2
    sta $df06
    lda dma_n
    sta $df07
    lda #0
    sta $df09
    sta $df0a
    lda dma_n
    beq +
    lda #0
    beq ++
+   lda #1
+   sta $df08
    lda #$91
    sta $df01
    plp
    rts

; carry set when the work must stop: raster between line $0c and the picture
too_late:
    bit $d011
    bmi +
    lda $d012
    cmp #$0c
    rts
+   clc
    rts

frame_work:
    lda vframes
    sta work_frame
    jsr read_timer
    sta fx_t0
    stx fx_t0+1
    jsr palette_collect
    jsr fire_choose
    jsr palette_compose
    jsr palette_push
    bit $d011                        ; the fire needs about 20 lines: start below line 256 only
    bpl fw_skip_fire
    jsr fire_dma
    jsr candles
    jmp fw_snow
fw_skip_fire:
    inc fire_skipped
    bne fw_snow
    inc fire_skipped+1
fw_snow:
    jsr too_late
    bcs fw_skip_snow
    jsr snow
    jsr lamps
    jmp fw_poll
fw_skip_snow:
    inc snow_skipped
    bne fw_poll
    inc snow_skipped+1
fw_poll:
    jsr read_timer
    sta tmp
    stx tmp2
    lda warmed
    beq fw_wait
    sec
    lda fx_t0
    sbc tmp
    tay
    lda fx_t0+1
    sbc tmp2
    cmp effects_peak+1
    bcc fw_wait
    bne +
    cpy effects_peak
    bcc fw_wait
+   sty effects_peak
    sta effects_peak+1
fw_wait:
-   lda pal_pending
    beq +
    jsr palette_collect
    lda pal_pending
    beq +
    jsr too_late
    bcc -
    inc pal_missed
    bne +
    inc pal_missed+1
+   lda $d012
    sta work_lines
    lda vframes
    cmp work_frame
    beq +
    sec                              ; the picture interrupted the work
    rts
+   clc
    rts

; ---- palette: entries 0-6 static, 7-11 fire level, 12-13 lamp phase, 14-15 outdoor ----
palette_compose:
    lda fire_hdr
    and #63
    pha
    asl a
    asl a
    asl a
    asl a
    sta dma_r
    pla
    lsr a
    lsr a
    lsr a
    lsr a
    ora #$d0
    sta dma_r+1
    lda #$01
    sta dma_r+2
    lda #<(sm_cmd+2+21)
    sta dma_c
    lda #>(sm_cmd+2+21)
    sta dma_c+1
    lda #15
    sta dma_n
    jsr dma_go
    inc lamp_p
    inc lamp_p
    lda lamp_p
    asl a
    asl a
    asl a
    sta dma_r
    lda lamp_p
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    ora #$d4
    sta dma_r+1
    lda #<(sm_cmd+2+36)
    sta dma_c
    lda #6
    sta dma_n
    jsr dma_go
    inc out_q
    bne +
    inc out_q+1
+   lda out_q+1
    asl a
    asl a
    asl a
    sta dma_r
    lda out_q+1
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    ora #$dc
    sta dma_r+1
    lda #<(sm_cmd+2+42)
    sta dma_c
    jmp dma_go

palette_push:
    lda pal_pending
    beq +
    inc pal_late                     ; previous reply still outstanding: skip this frame
    bne pp_done
    inc pal_late+1
pp_done:
    rts
+   lda $df1c
    and #$37
    beq +
    cmp #$20
    bcc pp_done
    lda #2
    sta $df1c
    rts
+   ldx #0
-   lda sm_cmd,x
    sta $df1d
    inx
    cpx #50
    bne -
    lda #1
    sta $df1c
    sta pal_pending
    inc pal_sent
    bne +
    inc pal_sent+1
+   rts

palette_collect:
    lda pal_pending
    beq pc_done
    lda $df1c
    and #$34
    cmp #$20
    bcc pc_done
-   bit $df1c
    bpl +
    lda $df1e
    jmp -
+   ldx #0
-   bit $df1c
    bvc +
    lda $df1f
    cpx #2
    bcs pc_skip
    sta pal_last_status,x
pc_skip:
    inx
    bne -
+   lda #2
    sta $df1c
    lda #0
    sta pal_pending
    lda vframes
    cmp work_frame
    beq +
    inc pal_done_late
    bne +
    inc pal_done_late+1
+   lda pal_last_status
    cmp #'0'
    bne pc_bad
    lda pal_last_status+1
    cmp #'0'
    bne pc_bad
    inc pal_ok
    bne pc_done
    inc pal_ok+1
pc_done:
    rts
pc_bad:
    inc pal_err
    bne pc_done
    inc pal_err+1
    rts

; ---- fire: the frame chosen last time becomes current; choose the next ----
fire_base:                           ; dma_r = fire_cur * 256 (frames never cross a 512 KiB REU boundary)
    lda #0
    sta dma_r
    lda fire_cur
    sta dma_r+1
    lda fire_cur+1
    sta dma_r+2
    rts

fire_choose:
    lda fire_next
    sta fire_cur
    sta fire_frame
    lda fire_next+1
    sta fire_cur+1
    sta fire_frame+1
    jsr fire_base
    lda #<fire_hdr
    sta dma_c
    lda #0
    sta dma_c+1
    lda #8
    sta dma_n
    jsr dma_go
    jsr rand_fire                    ; one PRNG step per frame, as the replay
    ldx #0                           ; X = 0: the sequential next frame
    ldy fire_hdr+4
    cpy #$ff
    beq +
    and #jump_mask                   ; segment end: bit 0 picks successor a or b
    asl a
    adc #2
    tax
    inc jumps_taken
    bne +
    inc jumps_taken+1
+   lda fire_hdr+1,x
    sta fire_next
    lda fire_hdr+2,x
    sta fire_next+1
    rts

fire_dma:
    ; One REU address setup, then per column only the C64 address, the length and the
    ; command: the REU address advances by itself after each transfer. Interrupts stay
    ; masked for the whole loop, so the music fetch cannot move the REU address.
    jsr fire_base
    php
    sei
    lda #8
    sta $df04
    lda dma_r+1
    sta $df05
    lda dma_r+2
    sta $df06
    lda #0
    sta $df08
    sta $df09
    sta $df0a
    ldy #0
-   lda fire_col_page,y
    sta $df03
    lda fire_col_row,y
    sta $df02
    lda fire_col_len,y
    sta $df07
    lda #$91
    sta $df01
    iny
    cpy #fire_columns
    bne -
    plp
    rts

; ---- candles: sway 0-7 and height 0-3 random walks; frame = height*8 + sway ----
candles:
    ldx #2
cd_loop:
    stx cand_i
    jsr rand_fx
    sta tmp
    and #3
    bne cd_height
    lda tmp
    and #4
    beq cd_left
    lda cand_sway,x
    cmp #7
    beq cd_height
    inc cand_sway,x
    bne cd_height
cd_left:
    lda cand_sway,x
    beq cd_height
    dec cand_sway,x
cd_height:
    lda tmp
    and #$70
    bne cd_draw
    lda tmp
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

; ---- snow: restore, move, draw. Three depths, mean wind with drifting eddies, flutter ----
snow:
    ; restore in reverse order
    ldx save_n
    beq sn_move
-   dex
    lda save_lo,x
    sta ptr
    lda save_hi,x
    sta ptr+1
    lda save_val,x
    ldy #0
    sta (ptr),y
    txa
    bne -
    stx save_n
sn_move:
    ; Mean wind: a new target every 100-227 frames (-10..21, mostly a light breeze to the right),
    ; approached as wind += (target - wind) / 64 (time constant 1.3 s). Wind is signed 8.8, the
    ; high byte in 1/64 px per frame for the near layer. Model and physics: art/snow_model.py.
    dec gust_timer
    bne sn_ease
    jsr rand_fx
    lsr a
    clc
    adc #100
    sta gust_timer
    jsr rand_fx
    and #31
    sec
    sbc #10
    sta wind_t
sn_ease:
    sec
    lda #0
    sbc wind
    sta tmp
    lda wind_t
    sbc wind+1
    ldy #6
-   cmp #$80
    ror a
    ror tmp
    dey
    bne -
    sta tmp2
    clc
    lda wind
    adc tmp
    sta wind
    lda wind+1
    adc tmp2
    sta wind+1
    ; the eddies drift with the mean wind (eddy += wind high byte, signed) and change slowly
    ldy #0
    lda wind+1
    bpl +
    dey
+   clc
    adc eddy
    sta eddy
    tya
    adc eddy+1
    sta eddy+1
    lda tick
    clc
    adc #$80
    sta tick
    bcc +
    inc eddy_t
+   lda eddy+1                       ; far: eddy >> 8, mid: >> 7, near: >> 6 (px of each layer)
    sta eddy_off
    lda eddy
    asl a
    sta tmp
    lda eddy+1
    rol a
    sta eddy_off+1
    asl tmp
    rol a
    sta eddy_off+2
    ldx #flakes-1
sn_flake:
    stx fl_i
    ; fall: y += v (terminal velocity per flake)
    clc
    lda fyl,x
    adc fvl,x
    sta fyl,x
    lda fyh,x
    adc fvh,x
    sta fyh,x
    cmp #win_h
    bcc +
    jsr flake_spawn
    jmp sn_next
    ; eddy at the flake: sine((x + y/2 - drift) << (3 - layer) + eddy_t)
+   ldy flayer,x
    lsr a
    clc
    adc fxh,x
    sec
    sbc eddy_off,y
    cpy #2
    beq +
    asl a
    cpy #1
    beq +
    asl a
+   asl a
    clc
    adc eddy_t
    tay
    lda sine,y
    sta tmp
    ; flutter
    lda fph,x
    clc
    adc fdp,x
    sta fph,x
    tay
    lda sine,y
    clc
    adc tmp
    clc
    adc wind+1
    ; perspective: far /4, mid /2, near /1
    ldy flayer,x
    cpy #2
    beq +
    cmp #$80
    ror a
    cpy #1
    beq +
    cmp #$80
    ror a
+   sta tmp                          ; x += 4 h (h signed, 1/64 px per frame)
    and #$80
    beq +
    lda #$ff
+   sta tmp2
    asl tmp
    rol tmp2
    asl tmp
    rol tmp2
    clc
    lda fxl,x
    adc tmp
    sta fxl,x
    lda fxh,x
    adc tmp2
    cmp #win_w                       ; wrap across the window width
    bcc sn_xok
    cmp #$80
    bcs +
    sec
    sbc #win_w
    bcs sn_xok
+   clc
    adc #win_w
sn_xok:
    sta fxh,x
    jsr flake_draw
sn_next:
    ldx fl_i
    dex
    bpl sn_flake
    rts

flake_spawn:                         ; X = fl_i: new x, top row, fall speed and flutter
    txa
    ldy #0
    cmp #32
    bcc +
    iny
    cmp #52
    bcc +
    iny
+   tya
    sta flayer,x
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
    ldy flayer,x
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
    sta fdp,x
    rts
flake_speed_lo:   .byte $40,$80,$00  ; 1/256 px per frame: far, mid, near
flake_speed_hi:   .byte $00,$00,$01
flake_speed_mask: .byte $1f,$3f,$7f

flake_draw:                          ; X = flake. Far flakes fall behind the firs (sky only);
    lda flayer,x                     ; mid and near flakes fall in front of them.
    sta fl_front
    lda fxh,x
    clc
    adc #<win_x0
    sta pix_x                        ; picture x - 256 (window lies in 318-383)
    lda fyh,x
    clc
    adc #win_y0
    sta pix_y
    jsr plot_snow
    ldx fl_i
    lda flayer,x
    beq fd_done
    inc pix_y                        ; mid and near: second row
    jsr plot_snow
    ldx fl_i
    lda flayer,x
    cmp #2
    bne fd_done
    inc pix_x                        ; near: 2x2
    jsr plot_snow
    dec pix_y
    jsr plot_snow
fd_done:
    rts

; pix_x = picture x - 256 (62-127), pix_y = row. Saves the byte, then sets the
; nybble to the snow colour when the pixel shows the outdoor scene: the sky (14, 15)
; for every flake, the firs (fir_c) too for a mid or near flake (fl_front).
plot_snow:
    lda pix_y
    cmp #win_y0+win_h
    bcs ps_done
    lda pix_x
    cmp #128
    bcs ps_done
    lsr a
    clc
    adc #$10+128
    sta ptr+1
    lda pix_y
    sta ptr
    ldx save_n
    cpx #160
    bcs ps_done
    sta save_lo,x
    lda ptr+1
    sta save_hi,x
    ldy #0
    lda (ptr),y
    sta save_val,x
    inc save_n
    sta tmp
    lda pix_x
    lsr a
    bcs ps_odd
    lda tmp
    and #$0f
    cmp #glass_lo
    bcs ps_draw_lo
    cmp #fir_c
    bne ps_done
    lda fl_front
    beq ps_done
ps_draw_lo:
    lda tmp
    ora #snow_c
    sta (ptr),y
ps_done:
    rts
ps_odd:
    lda tmp
    cmp #glass_lo*16
    bcs ps_draw_hi
    and #$f0
    cmp #fir_c*16
    bne ps_done
    lda fl_front
    beq ps_done
ps_draw_hi:
    lda tmp
    ora #snow_c*16
    sta (ptr),y
    rts

; ---- tree lamps: two entries fade in antiphase (lamp_p), lamps swap entries at the
; crossings and go off or come back at an entry's minimum; rare glints ----
lamps:
    lda lamp_p
    cmp #64
    beq lm_cross
    cmp #192
    beq lm_cross
    cmp #128
    beq lm_min1
    cmp #0
    beq lm_min2
    jmp lm_glint
lm_cross:
    ldx #lamp_count-1
-   lda lamp_as,x
    cmp #2
    beq +
    jsr rand_fx
    and #1
    eor lamp_as,x
    sta lamp_as,x
+   dex
    bpl -
    jmp lm_glint
lm_min1:
    lda #0
    beq +
lm_min2:
    lda #1
+   sta tmp2
    ldx #lamp_count-1
lm_min_loop:
    jsr rand_fx
    and #3
    bne lm_min_next
    lda lamp_as,x
    cmp tmp2
    bne +
    lda #2                           ; at its minimum the lamp entry equals the off colour
    sta lamp_as,x
    bne lm_min_next
+   cmp #2
    bne lm_min_next
    lda tmp2
    sta lamp_as,x
lm_min_next:
    dex
    bpl lm_min_loop
lm_glint:
    jsr rand_fx
    and #63
    bne lm_draw
    jsr rand_fx
    and #31
    cmp #lamp_count
    bcs lm_draw
    tax
    lda lamp_as,x
    cmp #2
    beq lm_draw
    lda #3
    sta lamp_gl,x
lm_draw:
    ldx #lamp_count-1
lm_pix:
    lda lamp_gl,x
    beq +
    dec lamp_gl,x
    lda #glint_colour
    bne lm_have
+   ldy lamp_as,x
    lda lamp_colour,y
lm_have:
    sta pix_c
    lda lamp_page,x
    sta ptr+1
    lda lamp_row,x
    sta ptr
    ldy #0
    lda lamp_odd,x
    bne +
    lda (ptr),y
    and #$f0
    ora pix_c
    sta (ptr),y
    jmp lm_next
+   lda pix_c
    asl a
    asl a
    asl a
    asl a
    sta pix_c
    lda (ptr),y
    and #$0f
    ora pix_c
    sta (ptr),y
lm_next:
    dex
    bpl lm_pix
    rts
lamp_colour: .byte 12, 13, lamp_dim
