; Hires cores sit in front of multicolor candle shells. The spare sprites
; carry a near flake and an ember. VIC coordinates start at ($18,$32).
sprite_ptr = $47f8
sprite_core = $70
sprite_shell = $71
sprite_snow = $72
sprite_spark = $74
.if cycle3 != 0
    near_speed = 161
.else
    near_speed = 114
.endif

init_sprites:
    ldx #sprite_regs_end - sprite_registers - 1
save_sprite_registers:
    ldy sprite_registers,x
    lda $d000,y
    sta sprite_saved,x
    dex
    bpl save_sprite_registers
    inc sprites_started
    lda #0
    sta $d015
    sta $d010
    sta $d017
    sta $d01b
    sta $d01d
    lda #%00111000
    sta $d01c
    lda #8
    sta $d025
    lda #1
    sta $d026
    ldx #0
init_sprite:
    lda shape,x
    sta sprite_ptr,x
    lda tint,x
    sta $d027,x
    inx
    cpx #8
    bne init_sprite
    rts

restore_sprites:
    lda sprites_started
    beq sprites_restored
    ldx #sprite_regs_end - sprite_registers - 1
restore_sprite_registers:
    ldy sprite_registers,x
    lda sprite_saved,x
    sta $d000,y
    dex
    bpl restore_sprite_registers
sprites_restored:
    rts

paint_sprites:
    ldx #2
candle_sprite:
    lda effect_phase_hi,x
    lsr a
    lsr a
    lsr a
    lsr a
    tay
    lda flame_sway,y
    clc
    adc candle_x,x
    ldy core_register,x
    sta $d000,y
    sta $d006,y
    lda effect_phase_hi,x
    lsr a
    lsr a
    lsr a
    lsr a
    tay
    lda flame_lift,y
    clc
    adc candle_y,x
    ldy core_register,x
    sta $d001,y
    sta $d007,y
    dex
    bpl candle_sprite

    lda #%00111111
    sta sprite_enable
    jsr near_flake
    jsr flying_ember
    lda #%01000000
    sta $d010
    lda sprite_enable
    sta $d015
    rts

near_flake:
    ; This foreground flake moves in single-pixel steps across the glass.
    ; Take its start and drift from the existing particle RNG on wrap.
    clc
    lda near_y_frac
    adc #near_speed
    sta near_y_frac
    lda near_y
    adc #0
    and #$7f
    sta near_y
    bne near_x_step
    lda near_y_frac
    cmp #near_speed
    bcs near_x_step
    jsr random_byte
    and #$3f
    sta near_x
    jsr random_byte
    and #1
    clc
    adc #sprite_snow
    sta sprite_ptr+6

near_x_step:
    lda video_done
    and #7
    bne locate_near_flake
    inc near_x
locate_near_flake:
    lda near_x
    and #$3f
    sta near_x
    lsr a
    tax
    ldy near_y
    ; Check the right pair and the next row so all shapes clear the frame.
    lda snow_mask_lo,y
    sta mask_ptr
    lda snow_mask_hi,y
    sta mask_ptr+1
    txa
    tay
    cpy #31
    bcs near_hidden
    lda (mask_ptr),y
    beq near_hidden
    iny
    lda (mask_ptr),y
    beq near_hidden
    ldy near_y
    cpy #127
    beq near_hidden
    iny
    lda snow_mask_lo,y
    sta mask_ptr
    lda snow_mask_hi,y
    sta mask_ptr+1
    txa
    tay
    lda (mask_ptr),y
    beq near_hidden
    iny
    lda (mask_ptr),y
    beq near_hidden
    lda near_x
    clc
    adc #24
    sta $d00c
    lda near_y
    clc
    adc #50
    sta $d00d
    lda sprite_enable
    ora #%01000000
    sta sprite_enable
near_hidden:
    rts

flying_ember:
    lda ember_life
    bne move_ember
    lda video_done
    and #$3f
    bne ember_hidden
    jsr random_byte
    and #3
    bne ember_hidden
    jsr random_byte
    and #$1f
    clc
    adc #163
    sta $d00e
    lda #166
    sta $d00f
    lda #45
    sta ember_life
move_ember:
    dec ember_life
    lda ember_life
    and #3
    beq ember_tint
    dec $d00f
ember_tint:
    lda ember_life
    and #7
    bne ember_color
    inc $d00e
ember_color:
    ldy #8
    lda ember_life
    cmp #23
    bcc set_ember_color
    ldy #7
set_ember_color:
    sty $d02e
    lda sprite_enable
    ora #%10000000
    sta sprite_enable
ember_hidden:
    rts

sprites_started: .byte 0
sprite_saved: .fill sprite_regs_end - sprite_registers, 0
sprite_registers:
    ; Restore the enable mask after the positions, mode, and colors.
    .byte $15, range($11), $17, $1b, $1c, $1d, range($25,$2f)
sprite_regs_end:
sprite_enable: .byte 0
near_y:        .byte 23
near_y_frac:   .byte 0
near_x:        .byte 24
ember_life:    .byte 0
shape: .byte sprite_core,sprite_core,sprite_core,sprite_shell,sprite_shell,sprite_shell,sprite_snow,sprite_spark
tint: .byte 1,1,1,7,7,7,1,7
core_register: .byte 0,2,4
candle_x: .byte 130,178,226
candle_y: .byte 80,80,81
flame_sway: .char 0,0,1,0,-1,-1,0,1,1,0,-1,0,1,0,0,-1
flame_lift: .char 0,1,0,-1,0,1,0,0,-1,-1,0,1,0,0,-1,0
