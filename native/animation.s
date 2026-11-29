; REU art layout and raster scheduler. The CIA IRQ can preempt the work,
; except for guarded REU register setup and transfer.
raster_pending = $c087
video_ticks    = $c088
video_done     = $c08b
video_missed   = $c08e
render_peak    = $c090
dma_ticks      = $c092
store_ticks    = $c094
video_overrun  = $c096

art_planes = $b800
scatter_lo = $8000
scatter_hi = $8200
snow_mask  = $8400
effect_table = $9400
weather_table = $b400
fire_bytes = $b600
max_effects = 18 + 10*detail_sprites
anim_ptr   = $f7
mask_ptr   = $f9
.if cycle3 != 0
    snow_layers = [25,21,17]
    flakes = 63
    snow_save_capacity = flakes + 2*snow_layers[2]
.else
    flakes = 34
    snow_save_capacity = flakes + 11
.endif

animation_id:
    .byte $00,$00,$01
    .byte 0,< (graphics_length >> 8),> (graphics_length >> 8)
    .byte stream_sum
    .dword expected_id
.if cycle3 != 0
    .text "ANM3"
.elsif detail_sprites != 0
    .text "ANM2"
.else
    .text "ANM1"
.endif
    .dword graphics_id

; A/X = REU source middle/bank, Y = destination page, length in pages.
art_load .macro
    lda #\4
    sta $df08
    lda #\1
    ldx #\2
    ldy #\3
    jsr art_dma
.endmacro

load_art:
    .art_load $00,1,$60,32
    .art_load $20,1,$44,4
    .art_load $24,1,>art_planes,4
    .art_load $28,1,>scatter_lo,54
.if graphics_length > $10000
    .if detail_sprites != 0
        .art_load $60,1,$48,20
        .art_load $78,1,$5c,2
    .else
        .art_load $60,1,$48,24
    .endif
.endif
    rts

art_dma:
    sta $df05
    stx $df06
    sty $df03
    lda #0
    sta $df02
    sta $df04
    sta $df07
    sta $df09
    sta $df0a
    lda #$91
    sta $df01
    nop
    nop
    rts

anim_init:
    lda turbo
    cmp #$ff
    beq no_animation
    and #$0f
    cmp #4
    bcc no_animation
    lda effect_table
    cmp #max_effects+1
    bcs no_animation
    lda #$1d
    sta random_state
    lda #$c2
    sta random_state+1
    lda #$a1
    sta random_state+2
    lda #$5b
    sta random_state+3
    ldx #flakes-1
place_flakes:
    jsr random_byte
    sta snow_x_frac,x
    and #$1f
    sta snow_x,x
    jsr random_byte
    sta snow_y_frac,x
    and #$7f
    sta snow_y,x
    jsr random_byte
    and #$1f
    sta snow_variation,x
    dex
    bpl place_flakes
    jsr init_effects
.if detail_sprites != 0
    jsr init_sprites
.endif
    lda #251
    sta $d012
    lda #1
    sta $d019
    sta $d01a
no_animation:
    rts

animate:
    lda raster_pending
    beq anim_done
    lda #0
    sta raster_pending
    jsr read_cycles
    stx render_start
    sta render_start+1
    jsr fetch_fire
.if graphics_length > $10000
    jsr paint_fire
    jsr paint_effects
    jsr weather
.endif
    jsr snow
.if detail_sprites != 0
    jsr paint_sprites
.endif
    jsr read_cycles
    sta render_end_hi
    txa
    eor #$ff
    sec
    adc render_start
    tax
    lda render_start+1
    sbc render_end_hi
    cmp render_peak+1
    bcc check_raster
    bne record_render
    cpx render_peak
    bcc check_raster
record_render:
    stx render_peak
    sta render_peak+1
check_raster:
    bit $d011
    bmi count_render
    lda $d012
    cmp #48
    bcc count_render
    cmp #251
    bcs count_render
    inc video_overrun
    bne count_render
    inc video_overrun+1
count_render:
    inc video_done
    bne measure_stores
    inc video_done+1
    bne measure_stores
    inc video_done+2
measure_stores:
    lda store_ticks
    ora store_ticks+1
    bne anim_done
    jsr benchmark_stores
anim_done:
    rts

fetch_fire:
    ; Wait with interrupts enabled. After reload, give a pending CIA
    ; interrupt time to enter before masking for a fresh REU transfer.
dma_guard:
    lda $dc05
    cmp #4
    bcc dma_guard
    cmp latch+1
    bcs dma_guard
    sei
    lda $dc05
    cmp #4
    bcc dma_retry
    cmp latch+1
    bcc run_fire_dma
dma_retry:
    cli
    jmp dma_guard
run_fire_dma:
    jsr read_cycles
    stx dma_start
    sta dma_start+1
    lda #2
    sta $df08
    lda fire_frame
    asl a
    ldx fire_bank
    ldy #>fire_bytes
    jsr art_dma
    cli
    jsr read_cycles
    sta dma_end_hi
    txa
    eor #$ff
    sec
    adc dma_start
    tax
    lda dma_start+1
    sbc dma_end_hi
    ldy dma_ticks+1
    bne dma_check_hi
    ldy dma_ticks
    beq record_dma
dma_check_hi:
    cmp dma_ticks+1
    bcc record_dma
    bne next_fire
    cpx dma_ticks
    bcs next_fire
record_dma:
    stx dma_ticks
    sta dma_ticks+1
next_fire:
.if graphics_length > $10000
    inc fire_frame
    bne fire_fetched
    jsr random_byte
    and #7
    sta fire_next
    lda fire_node
    asl a
    asl a
    asl a
    ora fire_next
    asl a
    clc
    adc #2
    sta fire_bank
    lda fire_next
    sta fire_node
fire_fetched:
    lda fire_frame
    cmp #$80
    bne fire_return
    inc fire_bank
fire_return:
.endif
    rts

paint_fire:
    ldx #0
copy_fire:
    lda scatter_lo,x
    sta anim_ptr
    lda scatter_hi,x
    sta anim_ptr+1
    lda fire_bytes,x
    ldy #0
    sta (anim_ptr),y
    lda scatter_lo+$100,x
    sta anim_ptr
    lda scatter_hi+$100,x
    sta anim_ptr+1
    lda fire_bytes+$100,x
    sta (anim_ptr),y
    inx
    bne copy_fire
    rts

; Restore in reverse order so overlapping flakes recover the underlying byte.
snow:
    ldx snow_count
    beq snow_wind
    ldy #0
erase_flake:
    dex
    lda snow_old_lo,x
    sta anim_ptr
    lda snow_old_hi,x
    sta anim_ptr+1
    lda snow_old_byte,x
    sta (anim_ptr),y
    txa
    bne erase_flake
    stx snow_count
snow_wind:
    lda video_done
    bne move_flakes
    jsr random_byte
    and #$3f
.if detail_sprites != 0
    sec
    sbc #32
    eor #$80
.endif
    sta wind_target
move_flakes:
    lda wind
    cmp wind_target
    beq start_flakes
    bcc stronger_wind
    dec wind
    bcs start_flakes
stronger_wind:
    inc wind
start_flakes:
    ldx #flakes-1
move_flake:
    clc
    lda snow_x_frac,x
    adc snow_drift,x
    sta snow_x_frac,x
    lda snow_x,x
    adc #0
    and #$1f
    sta snow_x,x
    clc
    lda snow_x_frac,x
    .if detail_sprites != 0
        lda wind
        eor #$80
        tay
        adc snow_x_frac,x
    .else
        adc wind
    .endif
    sta snow_x_frac,x
    lda snow_x,x
    adc #0
    .if detail_sprites != 0
        cpy #$80
        bcc positive_wind
        sec
        sbc #1
positive_wind:
    .endif
    and #$1f
    sta snow_x,x
    clc
    lda snow_speed,x
    adc snow_variation,x
    adc snow_y_frac,x
    sta snow_y_frac,x
    lda snow_y,x
    adc #0
    cmp #$80
    and #$7f
    sta snow_y,x
    bcc flake_position
    jsr random_byte
    and #$1f
    sta snow_x,x
    jsr random_byte
    and #$1f
    sta snow_variation,x
flake_position:
    lda snow_y,x
    sta flake_y
    jsr draw_flake
    lda snow_level,x
    cmp #2
    bne following_flake
    lda flake_y
    beq following_flake
    dec flake_y
    jsr draw_flake
.if cycle3 != 0
    lda flake_y
    beq following_flake
    lda snow_variation,x
    and #8
    beq following_flake
    dec flake_y
    jsr draw_flake
.endif
following_flake:
    dex
    bpl move_flake
    rts

draw_flake:
    ldy flake_y
    lda snow_mask_lo,y
    sta mask_ptr
    lda snow_mask_hi,y
    sta mask_ptr+1
    ldy snow_x,x
    lda (mask_ptr),y
    beq flake_done
    ldy flake_y
    lda snow_row_lo,y
    clc
    ldy snow_x,x
    adc snow_column,y
    sta anim_ptr
    ldy flake_y
    lda snow_row_hi,y
    adc #0
    sta anim_ptr+1
    ldy #0
    lda (anim_ptr),y
    ldy snow_count
    sta snow_old_byte,y
    lda anim_ptr
    sta snow_old_lo,y
    lda anim_ptr+1
    sta snow_old_hi,y
    inc snow_count

    lda snow_x,x
    and #3
    tay
    ; Select a dimmer slot for the deep field and the reserved bright slot
    ; for the front two layers.
    lda snow_level,x
    beq deep_flake
    lda flake_on,y
    bne flake_pixel
deep_flake:
    lda flake_dim,y
flake_pixel:
    pha
    lda flake_clear,y
    ldy #0
    and (anim_ptr),y
    sta (anim_ptr),y
    pla
    ora (anim_ptr),y
    sta (anim_ptr),y
flake_done:
    rts

; 32-bit Galois LFSR. This seed repeats after 21,691,754 bit steps.
random_byte:
    ldy #8
random_bit:
    lsr random_state+3
    ror random_state+2
    ror random_state+1
    ror random_state
    bcc random_done
    lda random_state+3
    eor #$d0
    sta random_state+3
random_done:
    dey
    bne random_bit
    lda random_state
    eor random_state+2
    rts

benchmark_stores:
    jsr read_cycles
    stx bench_start
    sta bench_start+1
    ldy #8
bench_loop:
    .rept 128
        sta fire_bytes
    .endrept
    dey
    bne bench_loop
    jsr read_cycles
    sta bench_end_hi
    txa
    eor #$ff
    sec
    adc bench_start
    sta store_ticks
    lda bench_start+1
    sbc bench_end_hi
    sta store_ticks+1
    rts

fire_bank:      .byte 2
fire_frame:     .byte 0
fire_node:      .byte 0
fire_next:      .byte 0
render_start:   .word 0
render_end_hi:  .byte 0
dma_start:      .word 0
dma_end_hi:     .byte 0
bench_start:    .word 0
bench_end_hi:   .byte 0
random_state:   .dword 0
wind:          .byte 26 + 102*detail_sprites
wind_target:   .byte 26 + 102*detail_sprites
snow_count:    .byte 0
flake_y:       .byte 0
snow_x:        .fill flakes,0
snow_x_frac:   .fill flakes,0
snow_y:        .fill flakes,0
snow_y_frac:   .fill flakes,0
snow_variation: .fill flakes,0
snow_old_lo:   .fill snow_save_capacity,0
snow_old_hi:   .fill snow_save_capacity,0
snow_old_byte: .fill snow_save_capacity,0

.if cycle3 != 0
snow_speed:  .byte [17] x snow_layers[0], [49] x snow_layers[1], [114] x snow_layers[2]
snow_drift:  .byte [4] x snow_layers[0], [12] x snow_layers[1], [27] x snow_layers[2]
snow_level:  .byte [0] x snow_layers[0], [1] x snow_layers[1], [2] x snow_layers[2]
.else
snow_speed:  .byte [15+4*detail_sprites,39+4*detail_sprites,76+6*detail_sprites] x 11,15+4*detail_sprites
snow_drift:  .byte [4,11,27] x 11,4
snow_level:  .byte [0,1,2] x 11,0
.endif
flake_clear: .byte $3f,$cf,$f3,$fc
flake_on:    .byte $c0,$30,$0c,$03
flake_dim:   .byte $80,$20,$08,$02

snow_mask_lo: .byte <(snow_mask + range(128)*32)
snow_mask_hi: .byte >(snow_mask + range(128)*32)
snow_column:  .byte range(32)/4*8
snow_row_lo:
    .for row in range(128)
        .byte <($6100 + (row/8)*320 + row%8)
    .endfor
snow_row_hi:
    .for row in range(128)
        .byte >($6100 + (row/8)*320 + row%8)
    .endfor

; Each independent channel is addressed by its 16-bit phase. A row holds
; its destination address followed by 32 precomputed bitmap values.
init_effects:
    ldx #0
    ldy #1
init_channel:
    cpx effect_table
    bcs effects_ready
    lda effect_table,y
    sta effect_lo,x
    iny
    lda effect_table,y
    sta effect_hi,x
    iny
    lda effect_table,y
    sta effect_rows,x
    iny
    lda effect_table,y
    sta effect_step_lo,x
    iny
    lda effect_table,y
    sta effect_step_hi,x
    iny
    lda effect_table,y
    sta effect_phase_lo,x
    iny
    lda effect_table,y
    sta effect_phase_hi,x
    iny
    lda #$ff
    sta effect_last,x
    inx
    bne init_channel
effects_ready:
    rts

paint_effects:
    ldx effect_table
    beq effects_done
next_effect:
    dex
    lda effect_rows,x
    bpl advance_effect
    lda video_done
    and #$3f
    bne advance_effect
    jsr random_byte
    and #$7f
    sta effect_jitter,x
advance_effect:
    clc
    lda effect_phase_lo,x
    adc effect_jitter,x
    sta effect_phase_lo,x
    bcc regular_step
    inc effect_phase_hi,x
regular_step:
    clc
    lda effect_phase_lo,x
    adc effect_step_lo,x
    sta effect_phase_lo,x
    lda effect_phase_hi,x
    adc effect_step_hi,x
    sta effect_phase_hi,x
    ldy #66
    lsr a
    lsr a
    ; Test the row count's texture-size bit without changing the phase.
    pha
    lda effect_rows,x
    bmi choose_step
    ldy #34
choose_step:
    sty effect_stride
    pla
    cpy #66
    beq compare_step
    lsr a
compare_step:
    cmp effect_last,x
    beq effect_finished
    sta effect_last,x
    clc
    adc #2
    sta effect_slot
    lda effect_rows,x
    and #$7f
    beq effect_finished
    sta rows_left
    lda effect_lo,x
    sta mask_ptr
    lda effect_hi,x
    sta mask_ptr+1
effect_row:
    ldy #0
    lda (mask_ptr),y
    sta anim_ptr
    iny
    lda (mask_ptr),y
    sta anim_ptr+1
    ldy effect_slot
    lda (mask_ptr),y
    ldy #0
    sta (anim_ptr),y
    clc
    lda mask_ptr
    adc effect_stride
    sta mask_ptr
    bcc more_rows
    inc mask_ptr+1
more_rows:
    dec rows_left
    bne effect_row
effect_finished:
    txa
    bne next_effect
effects_done:
    rts

weather:
    clc
    lda weather_phase
    adc #5
    sta weather_phase
    lda weather_phase+1
    adc #0
    sta weather_phase+1
    lsr a
    lsr a
    lsr a
    cmp weather_last
    beq weather_done
    sta weather_last
    tay
    lda weather_table+1,y
    sta moonlight
    lda #<(weather_table+33)
    sta mask_ptr
    lda #>(weather_table+33)
    sta mask_ptr+1
    ldx weather_table
    beq weather_done
weather_cell:
    ldy #0
    lda (mask_ptr),y
    sta anim_ptr
    iny
    lda (mask_ptr),y
    sta anim_ptr+1
    iny
    lda moonlight
    cmp (mask_ptr),y
    lda #$6e
    bcc sky_color
    lda #$6c
sky_color:
    ldy #0
    sta (anim_ptr),y
    clc
    lda mask_ptr
    adc #3
    sta mask_ptr
    bcc next_weather
    inc mask_ptr+1
next_weather:
    dex
    bne weather_cell
weather_done:
    rts

effect_lo:       .fill max_effects,0
effect_hi:       .fill max_effects,0
effect_rows:     .fill max_effects,0
effect_phase_lo: .fill max_effects,0
effect_phase_hi: .fill max_effects,0
effect_step_lo:  .fill max_effects,0
effect_step_hi:  .fill max_effects,0
effect_last:     .fill max_effects,0
effect_jitter:   .fill max_effects,0
effect_stride:   .byte 0
effect_slot:     .byte 0
rows_left:       .byte 0
weather_phase:   .word 0
weather_last:    .byte $ff
moonlight:       .byte 0

.if detail_sprites != 0
    .include "details.s"
.endif
