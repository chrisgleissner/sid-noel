; Song skip, part 1: the keyboard, once per frame from the main loop after the frame work.
; Runs from the bottom of the stack page ($0100-$01bf; the loader copies it there and starts the stack at
; $01ff, and the engine never uses more than about 40 bytes of stack).
; Next song: SPACE, F7, CRSR RIGHT. Previous song: F1, <- (left arrow), SHIFT + CRSR (left).
;
; CIA1: the engine stops its interrupts and timer A; the loader sets the port directions the KERNAL uses
; too (port A out, port B in). Matrix: column = port A bit (written low), row = port B bit (reads low when pressed).
;   column 0: row 2 CRSR LEFT/RIGHT, row 3 F7, row 4 F1     column 1: row 7 LEFT SHIFT
;   column 6: row 4 RIGHT SHIFT                             column 7: row 1 <-, row 4 SPACE
; A joystick in port 1 pulls port B low whatever the column, one in port 2 pulls port A low: when either
; shows up with no column selected, the frame counts as "no decision". A key acts once per press: on the
; second frame in a row that reads the same keys, and only after a frame pair with no key down.
keys:
    ldy #4                           ; columns 0, 7, 6, 1, then none (left selected)
-   lda key_columns,y
    sta $dc00
    ldx #key_settle                  ; let the lines settle: about 5 us at 64 MHz
-   dex
    bne -
    lda $dc01
    eor #$ff
    sta key_rows,y                   ; pressed rows, bits set
    dey
    bpl --
    lda $dc00                        ; no column selected: a low line is a joystick
    eor #$ff
    ora key_rows
    bne key_blocked
    lda key_rows+4                   ; column 0: F7 (row 3) next, F1 (row 4) previous
    tax
    and #$18
    sta key_now
    txa
    and #$04                         ; CRSR: next, with a shift previous
    beq +
    lda key_rows+1
    asl a                            ; C = left shift (column 1, row 7)
    lda key_rows+2
    and #$10                         ; right shift (column 6, row 4)
    bne k_shifted
    bcs k_shifted
    lda #$08
    .byte $2c                        ; bit abs: skip the next lda
k_shifted:
    lda #$10
+   ora key_now
    sta key_now
    lda key_rows+3                   ; column 7: SPACE (row 4) next
    and #$10
    lsr a
    ora key_now
    sta key_now
    lda key_rows+3                   ; <- (row 1) previous
    and #$02
    asl a
    asl a
    asl a
    ora key_now                      ; $08 next, $10 previous, $18 both (ignored), 0 none
.if key_inject_test != 0
    ora key_inject                   ; hardware test build only: keys written over REST
.endif
    cmp key_prev
    sta key_prev
    bne key_done                     ; not the same as last frame yet
    tax
    beq key_release
    cpx #$18
    beq key_done
    lda key_armed
    beq key_done                     ; still held from the last action
    lda skip_dir
    bne key_done                     ; a skip is running: act when it is over, if still held
    sta key_armed
    stx skip_dir                     ; $08 next, $10 previous
    lda #<skip_weather               ; new snow weather for the new song: the skip lands within 9 frames
    sta wtimer                       ; (8 fade, 1 landing), the snow takes new targets 12 snow steps from now
    lda #>skip_weather
    sta wtimer+1
    php                              ; the skip code into the ring, the IRQ to it instead of music_frame
    sei
    ldy #(>ring)+1
-   tya
    clc
    adc #skip_stash_mid-(>ring)
    ldx #skip_stash_bank
    jsr res_dma_page
    dey
    cpy #(>ring)-1
    bne -
    lda #<skip_entry
    sta music_call+1
    lda #>skip_entry
    sta music_call+2
    plp
key_done:
    rts
key_release:
    lda #1
    sta key_armed
    rts
key_blocked:
    lda #$80
    sta key_prev
    rts
key_columns: .byte $ff, $fd, $bf, $7f, $fe
