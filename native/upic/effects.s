; Scene effects, run by the main loop in the vertical blank after each picture.
; Order per frame: fire choice, palette push, fire columns, candles, snow,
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
fire_hdr = $3c                       ; level, next page (2), successor a page (2), b page (2), room level
                                     ; (byte 7 = $43 = kk: read right after fire_choose, before the snow)
lamp_p  = $28                        ; LED phase, low byte: one step every frame (art/upic_build.py
lamp_q  = $51                        ; led_channel); lamp_q is unused since 1.0.2, lamp_hi is bit 8 of the phase
lamp_hi = $52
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

; RAM. Snow layout (art/snow_model.py): 104 flakes, haze 0-43, far 44-75, mid 76-91, near 92-103.
save_lo  = $0400                     ; snow save list: one entry per pixel written (at most 180)
save_hi  = $04b4
save_val = $0568
flakes   = 104
layer1   = 44
layer2   = 76
layer3   = 92
fxl = $061c
fxh = fxl+flakes
fyl = fxh+flakes
fyh = fyl+flakes                     ; win_h and above: parked below the window
fvl = fyh+flakes                     ; fall speed, low byte (the high byte is fixed per layer: layer_vh)
fph = fvl+flakes                     ; flutter phase
fdp = fph+flakes                     ; flutter phase step; ends $08f3
    .cerror fdp + flakes > $0900, "snow arrays overlap the variables at $0900"
; Tables in the REU low block ($0c00-$0fff, loaded at start; art/upic_build.py, art/snow_model.py).
; $0e00 is also the U1 test variant's scratch buffer; that variant does not run the scene.
sine     = $0d00                     ; 256 signed bytes, amplitude 12 (wind units)
snow_mood = $0e00                    ; 133 entries 0-15, indexed by frames_left >> 10
frank    = $0e90                     ; 104 ranks: a flake is active while its rank is below the density
fland    = $0f00                     ; 104 landing rows (art/snow_model.py LAND_BASE), set by flake_spawn
fire_burn = $0f80                    ; 128 entries 0-2*burn_span, indexed by the frame counter >> 9 (art/upic_build.py)
cd_lean   = $0e87                    ; 3: candle lean 0-15 (free low-block bytes between snow_mood and frank)
cd_h      = cd_lean+3                ; 3: candle height 0-7 (cd_step relies on the offset)
cand_last = $0e8d                    ; 3: image number last drawn per candle (cd_draw)
cd_dr     = $0f68                    ; 4: draught, 1/4 units: candles 0-2 and the window frame (free after fland)
cd_srate  = $0f6c                    ; 3: quick phase rates
cd_ps     = $0f6f                    ; 3: quick phase
cd_ss     = $0f72                    ; 3: slow sway phase
cd_shtab  = $0f75                    ; 8: the flicker's shift, by draught >> 5
cd_swtab  = $0f7d                    ; 3: slow sway rates
; All candle state starts as the low block holds it (art/candle_model.py low_tables, written by art/upic_build.py):
; effects_init runs once, right after the low block is loaded, and needs no candle code.
cd_lv     = pix_x                    ; candles.s: smoothed fire level of the frame
cd_src    = pix_y                    ; candles.s: draught source (the wind, then the previous candle's draught)
cd_half   = pix_c                    ; candles.s: draught of the candle, 1/4 units (cd_draw uses pix_c afterwards)
cd_h3     = hh                       ; candles.s: draught >> 3 (the flake loop's zero page is free until the snow runs)
seg_hist  = $093b                    ; 3: start page high bytes of the current fire segment and the two before
pal_pending = $0950
eddy      = $0952                    ; 16-bit: mean-wind displacement, 1/64 px (near layer)
eddy_t    = $0954                    ; slow change of the eddy field
tick      = $0955
eddy_off  = $0956                    ; 4: eddy displacement per layer in px (haze, far, mid, near)
eddy_rate = $095a
den       = $095b                    ; weather, 8.8: density, breeze, gustiness
wb        = $095d
gu        = $095f
den_t     = $0961                    ; targets
wb_t      = $0962
gu_t      = $0963
wtimer    = $0964                    ; 16-bit
; zero page for the flake loop
kk      = $43                        ; eddy index of the current flake
hh      = $44                        ; its horizontal step
ds      = $45                        ; layer: depth shift
ks      = $46                        ; layer: eddy wavenumber shift
cur_off = $47                        ; layer: eddy displacement
calm    = $48                        ; $80 when the eddies are halved
swirl   = $49                        ; $80 when the eddies also move flakes up and down
lay     = $4a
lfirst  = $4b                        ; first flake of the layer
half    = $4f                        ; $80 for the half-rate layers
parity  = $50
a4lo    = $4c
a4hi    = $4d
pix_save = $4e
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
snow_c = 15
haze_c = 3                           ; dim flakes: palette entry 3 (39, 45, 62)
calm_below = 14                      ; gustiness thresholds
swirl_from = 18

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
    ; the LED bit table from the REU (art/upic_build.py LED_BITS_REU) to led_bits
    lda #<led_bits
    sta dma_c
    lda #>led_bits
    sta dma_c+1
    lda #<led_bits_reu
    sta dma_r
    lda #>led_bits_reu
    sta dma_r+1
    lda #`led_bits_reu
    sta dma_r+2
    lda #led_count
    sta dma_n
    jsr dma_go
    lda #$ff                         ; no previous fire segments yet
    ldx #2
-   sta seg_hist,x
    dex
    bpl -
    ; weather and wind (art/snow_model.py Snow.__init__)
    lda #0
    sta save_n
    sta wind
    sta wind+1
    sta wind_t
    sta eddy
    sta eddy+1
    sta eddy_t
    sta tick
    sta parity
    sta lamp_p
    sta lamp_q
    sta den
    sta wb
    sta gu
    lda #100
    sta gust_timer
    lda #$80
    sta eddy_rate
    lda #160
    sta den+1
    sta den_t
    lda #5
    sta wb+1
    sta wb_t
    lda #14
    sta gu+1
    sta gu_t
    lda #<1500
    sta wtimer
    lda #>1500
    sta wtimer+1
    ; flakes: random positions over the whole window, then the inactive ones parked
    ldx #flakes-1
-   stx fl_i
    jsr flake_spawn
    jsr rand_fx
    ldy fland,x
    jsr scale_y
    sta fyh,x
    dex
    bpl -
    ldx #flakes-1
-   lda frank,x
    cmp den+1
    bcc +
    lda #win_h
    sta fyh,x
+   dex
    bpl -
    rts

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

; ---- palette: entries 0-3 static, 4-7 smoothed fire level (room light), 8-11 fire level, 12-13 lamp
; phase, 14-15 outdoor ----
level_row:                           ; dma_r = row A of a 16-byte table at $01xx00 (high byte in Y)
    sta tmp
    asl a
    asl a
    asl a
    asl a
    sta dma_r
    lda tmp
    lsr a
    lsr a
    lsr a
    lsr a
    sty tmp
    ora tmp
    sta dma_r+1
    lda #$01
    sta dma_r+2
    rts

palette_compose:
    lda fire_hdr                     ; flame entries 8-11 from the fire level
    jsr burn_level
    ldy #$d0
    jsr level_row
    inc dma_r                        ; skip entry 7 of the row
    inc dma_r
    inc dma_r
    lda #<(sm_cmd+2+24)
    sta dma_c
    lda #>(sm_cmd+2+24)
    sta dma_c+1
    lda #12
    sta dma_n
    jsr dma_go
    lda fire_hdr+7                   ; room entries 4-7 from the smoothed level (art/upic_build.py smooth_levels)
    jsr burn_level
    ldy #room_table_mid
    jsr level_row
    lda #<(sm_cmd+2+12)
    sta dma_c
    lda #>(sm_cmd+2+12)
    sta dma_c+1
    lda #12
    sta dma_n
    jsr dma_go
    inc lamp_p                       ; LED phase (0-511): one step every frame
    bne +
    lda lamp_hi
    eor #1
    sta lamp_hi
+   jsr led_switch
lp_fetch:
    lda lamp_p                       ; table row: $01d400 + 8 x phase
    asl a
    asl a
    asl a
    sta dma_r
    lda lamp_hi
    asl a
    asl a
    asl a
    sta tmp
    lda lamp_p
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc tmp
    adc #$d4
    sta dma_r+1
    lda #$01
    sta dma_r+2
    lda #<(sm_cmd+2+36)
    sta dma_c
    lda #>(sm_cmd+2+36)
    sta dma_c+1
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
    clc
    adc #$e4                         ; outdoor table at $01e400, after the 512 LED rows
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
    jsr seg_avoid                    ; not the segment played two or three segments ago
    inc jumps_taken
    bne +
    inc jumps_taken+1
+   lda fire_hdr+1,x
    sta fire_next
    lda fire_hdr+2,x
    sta fire_next+1
    rts

; X = 2 or 4 (successor a or b). If its start page is that of the segment before the current one or the one
; before that, take the other successor (no 2- or 3-segment loops; realism review item 8). The segments' start
; pages differ in their high bytes (art/upic_build.py asserts it), so only those are kept: seg_hist = current,
; previous, the one before. art/upic_build.py fire_sequence.
seg_avoid:
    lda fire_hdr+2,x
    cmp seg_hist+1
    beq +
    cmp seg_hist+2
    bne sa_keep
+   txa
    eor #6
    tax
sa_keep:
    lda seg_hist+1
    sta seg_hist+2
    lda seg_hist
    sta seg_hist+1
    lda fire_hdr+2,x
    sta seg_hist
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

; ---- candles: the motion is native/upic/candles.s, copied into the zero page (upic.s candles_image) ----
; cd_step: X = candle, A = lean target 0-15; moves the lean one step towards it, the height one step towards
; 4 + sin(ps) >> shift - draught >> 5 (0-7), and goes on into cd_draw with the image number
; height * 16 + lean.
; cd_draw: A = image number n (0-127) of candle X; DMA it to the picture when it differs from the image last
; drawn: REU = candle_base + candle * 128 images * 128 bytes + n * 128. All three candles may be drawn in one
; frame (3 x candle_cols x candle_rows bytes; tests/test_frame_budget.py). Keeps X.
cd_step:
    jsr cd_move                      ; lean
    ldy cd_ps,x
    lda sine,y
    jsr cd_sar                       ; sin >> shift
    clc
    adc #4                           ; still-air height (art/candle_model.py HEIGHT_BASE)
    sta tmp
    lda cd_h3
    lsr a
    lsr a
    eor #$ff
    sec
    adc tmp                          ; - draught >> 5: a bent flame is shorter
    bpl +
    lda #0
+   cmp #8
    bcc +
    lda #7
+   inx                              ; cd_h = cd_lean + 3
    inx
    inx
    jsr cd_move
    lda cd_lean,x                    ; the height
    dex
    dex
    dex
    asl a
    asl a
    asl a
    asl a
    ora cd_lean,x                    ; image number height * 16 + lean; on into cd_draw
cd_draw:
    cmp cand_last,x
    beq cd_done
    sta cand_last,x
    lsr a                            ; *128 = (n >> 1) pages + (n & 1) * $80
    tay
    lda #0
    ror a                            ; carry is clear afterwards
    php
    sei
    sta $df04
    tya
    adc cd_base_mid,x
    sta $df05
    lda cd_base_bank,x
    adc #0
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
cd_done:
    rts
cd_move:                             ; one step of cd_lean,x towards A
    cmp cd_lean,x
    beq +
    bcc ++
    inc cd_lean,x
+   rts
+   dec cd_lean,x
    rts

; ---- snow: restore, weather, wind, move, draw (art/snow_model.py Snow.step, bit for bit) ----
snow:
    ; restore in reverse order: save_hi = page, save_lo = row
    lda #0
    sta ptr                          ; stays 0: the draw routines index rows with Y
    ldx save_n
    beq sn_weather
-   dex
    lda save_hi,x
    sta ptr+1
    ldy save_lo,x
    lda save_val,x
    sta (ptr),y
    txa
    bne -
    stx save_n
sn_weather:
    ; weather: new targets every 82-245 s; the music's mood biases the density target
    lda wtimer
    bne +
    dec wtimer+1
+   dec wtimer
    lda wtimer
    ora wtimer+1
    bne sn_ease_weather
    jsr new_weather
sn_ease_weather:
    lda wtimer                       ; every 16th frame: v += (target * 256 - v) >> 8
    and #15
    bne sn_flags
    ldx #0
    ldy #0
    jsr ease_v
    ldx #2
    ldy #1
    jsr ease_v
    ldx #4
    ldy #2
    jsr ease_v
sn_flags:
    lda gu+1
    cmp #calm_below
    lda #0
    bcs +
    lda #$80
+   sta calm
    lda gu+1
    cmp #swirl_from
    lda #0
    bcc +
    lda #$80
+   sta swirl
    ; gusts: a new wind target every 100-227 frames, spread by the gustiness; new eddy speed
    dec gust_timer
    bne sn_wind
    jsr rand_fx
    lsr a
    clc
    adc #100
    sta gust_timer
    jsr rand_fx
    ldy gu+1
    jsr scale_y
    clc
    adc wb+1
    sta tmp
    lda gu+1
    lsr a
    sta tmp2
    lda tmp
    sec
    sbc tmp2
    sta wind_t
    jsr rand_fx
    and #$7f
    clc
    adc #$40
    sta eddy_rate
    jsr rand_fx                      ; 1 gust in 64 (about once a song): twice the wind target
    and #63
    bne sn_wind
    lda wind_t
    clc
    adc #64
    bmi sn_wind                      ; only targets in -64..63
    asl wind_t
sn_wind:
    ; wind += (target - wind) / 64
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
    ; the eddies drift with the mean wind and change by themselves at eddy_rate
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
    adc eddy_rate
    sta tick
    bcc +
    inc eddy_t
+   lda eddy+1                       ; haze and far: eddy >> 8, mid: >> 7, near: >> 6
    sta eddy_off
    sta eddy_off+1
    lda eddy
    asl a
    sta tmp
    lda eddy+1
    rol a
    sta eddy_off+2
    asl tmp
    rol a
    sta eddy_off+3
    lda parity                       ; haze and far: alternate flakes on alternate frames
    eor #1
    sta parity
    ; layers from near to haze, flakes from last to first; each layer patches its shifts and draw routine
    lda #3
    sta lay
    ldx #flakes-1
sn_layer:
    jsr too_late                     ; deadline: the remaining layers wait for the next frame (the raster IRQ
    bcs sn_cut                       ; draws the picture and plays the music whatever this loop does)
    ldy lay
    lda layer_first,y
    sta lfirst
    lda eddy_off,y
    sta cur_off
    lda layer_half,y
    sta half
    lda layer_vh,y
    sta sn_vh1+1
    sta sn_vh2+1
    lda ks_lo,y
    sta sn_ks+1
    lda ks_hi,y
    sta sn_ks+2
    lda ds_lo,y
    sta sn_ds1+1
    clc
    adc #<(ds0b-ds0a)
    sta sn_ds2+1
    lda ds_hi,y
    sta sn_ds1+2
    adc #>(ds0b-ds0a)
    sta sn_ds2+2
    lda even_lo,y
    sta sn_even+1
    lda even_hi,y
    sta sn_even+2
    lda odd_lo,y
    sta sn_odd+1
    lda odd_hi,y
    sta sn_odd+2
sn_flake:
    stx fl_i
    bit half
    bpl sn_step
    txa
    eor parity
    lsr a
    bcc sn_step
    lda fyh,x                        ; not this flake's frame: drawn where it is
    cmp #win_h
    bcc sn_draw
    jmp sn_next
sn_step:
    lda fyh,x
    cmp #win_h
    bcc sn_active
    lda frank,x                      ; parked: rejoin at the top when the density allows
    cmp den+1
    bcs +
    jsr flake_spawn
+   jmp sn_next
sn_active:
    ; eddy index k = ((x + y/2 - drift) << eddy shift) + eddy_t
    lsr a
    clc
    adc fxh,x
    sec
    sbc cur_off
sn_ks:
    jmp ks1
ks4: asl a
ks3: asl a
ks2: asl a
ks1: asl a
    clc
    adc eddy_t
    sta kk
    tay
    lda sine,y
    bit calm
    bpl +
    cmp #$80
    ror a
+   sta tmp
    lda fph,x                        ; flutter
    clc
    adc fdp,x
    sta fph,x
    tay
    lda sine,y
    clc
    adc tmp
    clc
    adc wind+1
sn_ds1:                              ; perspective
    jmp ds0a
ds3a: cmp #$80
    ror a
ds2a: cmp #$80
    ror a
ds1a: cmp #$80
    ror a
ds0a:
    sta hh
    ; fall: y += v, v = fall speed (+ 4 (sine(k + 64) >> shift) in gusty weather)
    bit swirl
    bmi sn_swirl
    lda fyl,x
    clc
    adc fvl,x
    sta fyl,x
    lda fyh,x
sn_vh1:
    adc #0                           ; patched per layer: fall speed high byte
    jmp sn_ycheck
sn_swirl:
    lda kk
    clc
    adc #64
    tay
    lda sine,y
sn_ds2:
    jmp ds0b
ds3b: cmp #$80
    ror a
ds2b: cmp #$80
    ror a
ds1b: cmp #$80
    ror a
ds0b:
    asl a                            ; 4 (s >> shift) fits in a byte: |s| <= 12
    asl a
    ldy #0
    cmp #$80
    bcc +
    dey
+   clc
    adc fyl,x
    sta fyl,x
    tya
    adc fyh,x
    sta tmp2
    lda fyl,x
    clc
    adc fvl,x
    sta fyl,x
    lda tmp2
sn_vh2:
    adc #0                           ; patched per layer
sn_ycheck:
    cmp fland,x
    bcc sn_in
    lda frank,x                      ; landed: a new flake, or parked
    cmp den+1
    bcs +
    jsr flake_spawn
    jmp sn_next
+   lda #win_h
    sta fyh,x
    jmp sn_next
sn_in:
    sta fyh,x
    ; x += 4 h, wrapped across the window width
    lda hh
    rol a
    rol a
    rol a
    and #3
    tay
    lda hh
    asl a
    asl a
    clc
    adc fxl,x
    sta fxl,x
    lda hi4,y
    adc fxh,x
    cmp #win_w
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
sn_draw:
    ; Y = picture row, ptr = column page, X = save list index; the layer's routine for even or odd x
    lda fyh,x
    clc
    adc #win_y0
    tay
    lda fxh,x
    ldx save_n
    lsr a
    bcs +
    adc #$90+(win_x0-256)/2
    sta ptr+1
sn_even:
    jmp draw_haze_e
+   adc #$90+(win_x0-256)/2-1
    sta ptr+1
sn_odd:
    jmp draw_haze_o
sn_next:
    ldx fl_i
    dex
    bmi sn_done
    cpx lfirst
    bcc +
    jmp sn_flake
+   dec lay
    jmp sn_layer
sn_done:
    rts
sn_cut:
    inc snow_skipped                 ; counted with the skipped snow frames
    bne +
    inc snow_skipped+1
+   rts

ks_lo: .byte <ks4, <ks3, <ks2, <ks1
ks_hi: .byte >ks4, >ks3, >ks2, >ks1
ds_lo: .byte <ds2a, <ds1a, <ds1a, <ds0a
ds_hi: .byte >ds2a, >ds1a, >ds1a, >ds0a

; ---- tree LEDs (art/upic_build.py led_string): two channels, palette entries 12 and 13, fade in antiphase.
; A channel is fully dark at phase 128 or 384 (A) and 0 or 256 (B); there it switches to its other colour:
; its LEDs of the new colour take the channel's entry, the others the off colour. Called after each step.
led_switch:
    lda lamp_p
    and #$7f
    bne ls_done                      ; only at phases 0, 128, 256, 384
    lda lamp_p                       ; channel: A (0) at 128 / 384, B (1) at 0 / 256
    asl a                            ; C = 1 for phase 128 / 384
    lda #0
    rol a
    eor #1                           ; 0 = A, 1 = B
    sta tmp2
    tax                              ; colour now shown: B: bit 8 of the phase; A: bit 8 of (phase + 128)
    lda lamp_hi
    cpx #0
    bne +
    ldy lamp_p                       ; A: + 128 carries into bit 8 when the low byte is 128
    bpl +
    eor #1
+   and #1
    ror a
    ror a                            ; colour into bit 7
    sta pix_x
    lda #12
    clc
    adc tmp2
    sta pix_c                        ; the channel's palette entry
    ldx tmp2                         ; LEDs of this channel: index parity
ls_led:
    cpx #led_count
    bcs ls_done
    lda led_bits,x
    and #$3f
    clc
    adc #$10
    sta ptr+1
    lda led_rows,x
    sta ptr
    lda led_bits,x
    eor pix_x
    bmi +                            ; another colour: off
    lda pix_c
    .byte $2c                        ; bit abs: skip the next load
+   lda #led_off
    sta pix_y                        ; nybble value
    asl a
    asl a
    asl a
    asl a
    ora pix_y                        ; in both nybbles
    sta pix_y
    ldy #0                           ; an LED is both pixels of its byte (1.0.2: 2 px wide)
    lda pix_y
    sta (ptr),y
    inx
    inx
    jmp ls_led
ls_done:
    rts
