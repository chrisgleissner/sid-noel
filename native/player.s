; SIDNOEL v1, 64tass. The protocol and debug RAM layout are in docs/STATE.md.
screen    = $0400
ring      = $3000                    ; two 256-byte slots
header    = $3200
probe     = $3300
write_count = $fb                    ; zero page reserved after BASIC SYS
msg_ptr   = $fd
sid_bases = [$d400,$d480,$d500,$d580,$d420,$d4a0,$d520,$d5a0,$d440,$d460]

state       = $c000
frames      = $c001                  ; 24-bit played frames
wraps       = $c004                  ; 16-bit completed wraps
peak        = $c006                  ; 16-bit CIA PHI2 ticks
env_bits    = $c008                  ; 10 bits, one per exact identity row
latch       = $c00a
turbo       = $c00c                  ; D031 readback
loaded      = $c00d                  ; 1 = loaded by DOS; 0 = already in REU
stop        = $c00e                  ; host writes nonzero to stop and mute
warm_peak   = $c00f                  ; peak after first 200 audio frames
usb         = $c011                  ; ASCII volume digit
cfg_attempts = $c014                 ; first status byte per USB candidate
uci_status  = $c012                  ; first two bytes from latest command
env_matrix  = $c020                  ; ten rows of ten raw ENV3 values

* = $0801
    .word basic_end
    .word 10
    .byte $9e
    .text "2061"
    .byte 0
basic_end:
    .word 0
start:
    cld
    lda #0
    tax
clear_debug:
    sta state,x
    inx
    cpx #$84
    bne clear_debug
    ldx #0
    lda #$20
clear_screen:
    sta screen,x
    sta screen+$100,x
    sta screen+$200,x
    sta screen+$300,x
    dex
    bne clear_screen
    .print title, screen

    lda #0
    sta probe_bank
    lda #$91
    jsr dma_probe
    lda probe
    sta saved_probe
    eor #$a5
    sta probe
    lda #$90
    jsr dma_probe
    lda saved_probe
    sta probe
    lda #$91
    jsr dma_probe
    lda probe
    eor #$a5
    cmp saved_probe
    php
    lda saved_probe
    sta probe
    lda #$90
    jsr dma_probe
    plp
    bne no_reu

    sta $d07a                         ; keep startup I/O at stock speed
    lda $df1d
    cmp #$c9
    bne no_uci
    lda #4
    sta $df1c
    lda #8
    sta $df1c

    ; COPY_UI_PATH is unimplemented. A release has a fixed directory on USB.
    ldx #0
find_config:
    stx usb_index
    lda usb_digits,x
    sta usb
    sta cfg_digit
    sta reu_digit
    .command config_cmd
    ldx usb_index
    lda uci_status
    sta cfg_attempts,x
    bcc config_ok
    inx
    cpx #size(usb_digits)
    bne find_config
    jmp no_config
config_ok:
    jsr read_header
    beq have_magic
    .print loading, screen+40
    .command close_cmd
    .command open_cmd
    bcs no_image
    .command load_cmd
    php
    .command close_cmd
    plp
    bcs no_image
    inc loaded
    jsr read_header
    bne bad_header
have_magic:
    jsr validate_header
    bcs bad_header
    jsr check_size
    bcs small_reu

    lda #1
    sta state
    .print env_testing, screen+40
    jsr test_env
    lda stop
    bne cancelled
    lda env_bits
    and env_bits+1
    cmp #3
    bne bad_map
    lda env_bits
    cmp #$ff
    bne bad_map
    .print env_ok, screen+40
    .print playing, screen+80

    ; Detect the raster's high region. PAL goes past line 287, NTSC does not.
    jsr wait_frame
wait_high:
    bit $d011
    bpl wait_high
detect_video:
    lda $d012
    cmp #32
    bcs pal_video
    bit $d011
    bmi detect_video
    lda #<$4fb3
    ldx #>$4fb3
    bne set_latch
pal_video:
    lda #<$4cc7
    ldx #>$4cc7
set_latch:
    sta latch
    stx latch+1
    lda $d031
    cmp #$ff
    beq turbo_set
    and #$80
    ora #$0f
    sta $d031
    lda $d031
turbo_set:
    sta turbo

    sei
    lda #$7f
    sta $dc0d
    lda $dc0d
    lda #0
    sta $d01a
    sta $dc0e
    sta $dd0f
    lda #$02
    sta $dd0d
    lda #$ff
    sta $dd06
    sta $dd07
    lda #$11
    sta $dd0f                         ; CIA2 timer B free runs on PHI2
    lda #$35
    sta $01                           ; I/O on, RAM vectors
    lda #<irq
    sta $fffe
    lda #>irq
    sta $ffff
    lda #<nmi
    sta $fffa
    lda #>nmi
    sta $fffb
    ; Initial DMA is done by the first IRQ.
    lda #1
    sta first_page
    lda latch
    sta $dc04
    lda latch+1
    sta $dc05
    lda #$81
    sta $dc0d
    lda #$11
    sta $dc0e
    lda #2
    sta state
    cli
foreground:
    lda stop
    beq foreground
    sei
    lda #0
    sta $dc0e
    lda $dc0d
    jsr mute
    lda state
    bmi stream_error
    lda #3
    sta state
    .print stopped, screen+80
    jmp halted
stream_error:
    .print bad_stream_msg, screen+80
halted:
    jmp halted

no_reu:
    .print no_reu_msg, screen+40
    lda #$81
    bne startup_error
no_uci:
    .print no_uci_msg, screen+40
    lda #$82
    bne startup_error
no_config:
    .print no_config_msg, screen+40
    lda #$83
    bne startup_error
no_image:
    .print no_image_msg, screen+40
    lda #$84
    bne startup_error
bad_header:
    .print bad_header_msg, screen+40
    lda #$85
    bne startup_error
small_reu:
    .print small_reu_msg, screen+40
    lda #$86
    bne startup_error
cancelled:
    lda #3
    bne startup_error
bad_map:
    jsr mute
    .print bad_map_msg, screen+40
    lda #$87
startup_error:
    sta state
    rts                                ; return to BASIC SYS / READY

; Direct screen output keeps the KERNAL usable during startup and at errors.
print .macro
    lda #<\1
    sta msg_ptr
    lda #>\1
    sta msg_ptr+1
    lda #<\2
    sta print_store+1
    lda #>\2
    sta print_store+2
    jsr print_line
.endmacro
print_line:
    lda #0
    sta print_padding
    ldy #0
print_next:
    lda print_padding
    bne print_blank
    lda (msg_ptr),y
    bne print_char
    inc print_padding
print_blank:
    lda #$20
print_char:
    and #$3f
print_store:
    sta $ffff,y
    lda #1
    ; All status rows are on the first screen page.
    sta $d800,y
    sta $d828,y
    sta $d850,y
    iny
    cpy #40
    bne print_next
    rts

; Limit each UCI command to 8*256 KERNAL jiffies. Drain full response blocks.
command .macro
    lda #<\1
    ldx #>\1
    ldy #size(\1)
    jsr uci
.endmacro
uci:
    sta msg_ptr
    stx msg_ptr+1
    sty command_len
    lda $a1
    sta deadline_base
uci_idle:
    jsr uci_timeout
    bcs uci_failed
    lda $df1c
    and #$37                         ; include CMD/ACK/ABORT handshakes
    beq uci_send
    cmp #$20
    bcc uci_idle
    lda #2
    sta $df1c
    bne uci_idle
uci_send:
    ldy #0
    sty uci_status
    sty uci_status+1
uci_byte:
    lda (msg_ptr),y
    sta $df1d
    iny
    cpy command_len
    bne uci_byte
    lda #1
    sta $df1c
uci_wait:
    jsr uci_timeout
    bcs uci_failed
    lda $df1c
    and #$34
    cmp #$20
    bcc uci_wait
    and #$30
    sta reply_state
    lda #4
    sta data_pages
    ldx #0
uci_data:
    bit $df1c
    bpl uci_read_status
    lda $df1e
    inx
    bne uci_data
    dec data_pages
    bne uci_data
    beq uci_failed
uci_read_status:
    ldx #0
uci_status_byte:
    bit $df1c
    bvc uci_ack
    lda $df1f
    cpx #2
    bcs uci_skip_status
    sta uci_status,x
uci_skip_status:
    inx
    bne uci_status_byte
    beq uci_failed
uci_ack:
    lda #2
    sta $df1c
    lda reply_state
    cmp #$30
    beq uci_wait
    lda uci_status
    cmp #$30
    bne uci_failed
    lda uci_status+1
    cmp #$30
    bne uci_failed
    clc
    rts
uci_timeout:
    lda $a1
    sec
    sbc deadline_base
    cmp #8
    rts
uci_failed:
    sec
    rts

; DMA registers are set with IRQs masked; DF01 is always last.
dma_probe:
    php
    sei
    pha
    lda #0
    sta $df02
    sta $df04
    sta $df05
    sta $df08
    sta $df09
    sta $df0a
    lda probe_bank
    sta $df06
    lda #>probe
    sta $df03
    lda #1
    sta $df07
    pla
    sta $df01
    nop
    nop
    plp
    rts

read_header:
    php
    sei
    lda #0
    ldx #0
    ldy #>header
    jsr dma_page
    plp
    ldx #8
compare_magic:
    lda header,x
    cmp magic,x
    bne magic_done
    dex
    bpl compare_magic
    lda #0
magic_done:
    rts

validate_header:
    lda header+9
    ora header+10
    ora header+11
    beq invalid_header
    lda header+15
    ora header+16
    ora header+17
    beq invalid_header
    lda header+12
    bne invalid_header
    lda header+14
    cmp #$10
    bcc invalid_header

    ; Highest occupied bank = (length - 1 + aligned stream offset) >> 16.
    sec
    lda header+15
    sbc #1
    lda header+16
    sbc #0
    sta end_mid
    lda header+17
    sbc #0
    sta end_bank
    clc
    lda end_mid
    adc header+13
    sta end_mid
    lda end_bank
    adc header+14
    bcs invalid_header
    sta end_bank
    clc
    rts
invalid_header:
    sec
    rts

check_size:
    ; The top set bank bit must not alias bank zero.
    lda #$80
find_bank:
    bit end_bank
    bne bank_found
    lsr a
    bne find_bank
bank_found:
    sta size_bank
    lda #$91
    jsr dma_probe
    lda probe
    sta saved_zero
    lda size_bank
    sta probe_bank
    lda #$91
    jsr dma_probe
    lda probe
    sta saved_probe
    lda saved_zero
    eor #$a5
    sta probe
    lda #$90
    jsr dma_probe
    lda #0
    sta probe_bank
    lda #$91
    jsr dma_probe
    lda probe
    cmp saved_zero
    php
    lda size_bank
    sta probe_bank
    lda saved_probe
    sta probe
    lda #$90
    jsr dma_probe
    lda #0
    sta probe_bank
    plp
    beq size_ok
    sec
    rts
size_ok:
    clc
    rts

dma_page:                            ; A = REU middle, X = bank, Y = RAM page
    sta $df05
    stx $df06
    sty $df03
    lda #0
    sta $df02
    sta $df04
    sta $df07
    sta $df09
    sta $df0a
    lda #1
    sta $df08
    lda #$91
    sta $df01
    nop
    nop
    rts

wait_frame:
    bit $d011
    bpl wait_frame
wait_low:
    bit $d011
    bmi wait_low
    rts

sid_ptr:                             ; X = SID slot
    lda sid_lo,x
    sta msg_ptr
    lda sid_hi,x
    sta msg_ptr+1
    rts

mute:
    ldx #9
mute_sid:
    jsr sid_ptr
    ldy #24
    lda #0
mute_reg:
    sta (msg_ptr),y
    dey
    bpl mute_reg
    dex
    bpl mute_sid
    rts

test_env:
    jsr mute
    ldx #0
    stx env_row
    stx env_offset
env_drive:
    ldx env_row
    jsr sid_ptr
    ldy #15
    lda #$ff
    sta (msg_ptr),y
    ldy #20
    lda #$f0
    sta (msg_ptr),y
    ldy #18
    lda #$11
    sta (msg_ptr),y
    jsr wait_frame
    jsr wait_frame
    jsr wait_frame
    ldx #0
    lda #1
    sta row_ok
env_read:
    lda env_lo,x
    sta msg_ptr
    lda sid_hi,x
    sta msg_ptr+1
    ldy #0
    lda (msg_ptr),y
    ldy env_offset
    sta env_matrix,y
    inc env_offset
    cpx env_row
    beq env_on
    cmp #0
    beq env_next
    bne env_fail
env_on:
    cmp #$ff
    beq env_next
env_fail:
    lda #0
    sta row_ok
env_next:
    inx
    cpx #10
    bne env_read

    ldx env_row
    jsr sid_ptr
    ldy #18
    lda #0
    sta (msg_ptr),y
    lda row_ok
    beq env_release
    txa
    and #7
    tay
    lda bit_masks,y
    cpx #8
    bcs env_high
    ora env_bits
    sta env_bits
    jmp env_release
env_high:
    ora env_bits+1
    sta env_bits+1
env_release:
    jsr wait_frame
    jsr wait_frame
    inc env_row
    lda env_row
    cmp #10
    bne env_drive
    jmp mute

irq:
    pha
    txa
    pha
    tya
    pha
    lda $dc0d
    and #1
    beq irq_exit
    jsr read_cycles
    stx started_lo
    sta started_hi
    lda first_page
    beq resumed
    dec first_page
    jsr restart_stream
    jmp play_frame
resumed:
    ldy cursor
play_frame:
    jsr stream_frame
    bcs irq_bad_stream
    sty cursor
    lda volume_limit
    cmp #16
    beq count_frame
    jsr ramp_volumes
    inc volume_limit
    lda volume_limit
    cmp #16
    bne count_frame
    jsr route_live_volume
count_frame:
    inc frames
    bne measure
    inc frames+1
    bne measure
    inc frames+2
measure:
    jsr read_cycles
    sta ended_hi
    stx ended_lo
    sec
    lda started_lo
    sbc ended_lo
    tax
    lda started_hi
    sbc ended_hi
    cmp peak+1
    bcc warm_test
    bne update_peak
    cpx peak
    bcc warm_test
update_peak:
    stx peak
    sta peak+1
warm_test:
    ldy warmed
    bne compare_warm
    ldy frames
    cpy #200
    bcc irq_exit
    inc warmed
    bne irq_exit
compare_warm:
    cmp warm_peak+1
    bcc irq_exit
    bne update_warm
    cpx warm_peak
    bcc irq_exit
update_warm:
    stx warm_peak
    sta warm_peak+1
irq_exit:
    pla
    tay
    pla
    tax
    pla
nmi:
    rti
irq_bad_stream:
    lda #$88
    sta state
    sta stop
    bne irq_exit

read_cycles:
    lda $dd07
    ldx $dd06
    cmp $dd07
    bne read_cycles
    rts

restart_stream:
    lda #>(ring+$100)
    sta index_read+2
    sta value_read+2
    ldy #0
    sty index_limit+1
    sty value_limit+1
    sty page_final
    lda header+13
    sta reu_mid
    lda header+14
    sta reu_bank
    ldx #2
reset_counts:
    lda header+9,x
    sta frames_left,x
    dex
    bpl reset_counts
    rts

; Y is the cursor. On a full page the limit of zero matches after Y wraps.
; At EOF, a partial-page limit matches before touching any unowned bytes.
next_page:
    bit page_final
    bmi no_page
    txa
    pha
    lda index_read+2
    eor #1
    sta index_read+2
    sta value_read+2
    tay
    lda reu_mid
    ldx reu_bank
    jsr dma_page
    lda reu_bank
    cmp end_bank
    bne page_advance
    lda reu_mid
    cmp end_mid
    bne page_advance
    lda #$80
    sta page_final
    lda header+15
    sta index_limit+1
    sta value_limit+1
page_advance:
    inc reu_mid
    bne page_loaded
    inc reu_bank
page_loaded:
    pla
    tax
    ldy #0
    clc
    rts
no_page:
    sec
    rts

stream_frame:
    lda #0
    sta write_count
frame_index:
index_limit:
    cpy #0
    beq index_boundary
index_read:
    lda ring,y
    iny
    tax
    cpx #250
    bcs frame_token
    lda reg_lo,x
    sta write_sid+1
    lda reg_hi,x
    sta write_sid+2
value_limit:
    cpy #0
    beq value_boundary
value_read:
    lda ring,y
write_sid:
    sta $ffff
    iny
    inc write_count
    bne frame_index
bad_frame:
    sec
    rts
index_boundary:
    jsr next_page
    bcc index_read
    bcs bad_frame
value_boundary:
    jsr next_page
    bcc value_read
    bcs bad_frame
frame_token:
    cpx #$fe
    beq loop_stream
    cpx #$ff
    bne bad_frame
    lda frames_left
    bne frame_low
    lda frames_left+1
    bne frame_mid
    lda frames_left+2
    beq bad_frame
    dec frames_left+2
frame_mid:
    dec frames_left+1
frame_low:
    dec frames_left
    clc
    rts
loop_stream:
    bit page_final
    bpl bad_frame
    cpy header+15
    bne bad_frame
    lda frames_left
    ora frames_left+1
    ora frames_left+2
    bne bad_frame
    inc wraps
    bne restart
    inc wraps+1
restart:
    jsr restart_stream
    jmp frame_index

; During the first 16 ticks, the register table directs $x18 writes to RAM.
; Apply the keyframe's filter bits at step zero, then raise each volume.
ramp_volumes:
    ldx #9
ramp_sid:
    lda vol_target,x
    and #$0f
    cmp volume_limit
    bcc limit_ready
    lda volume_limit
limit_ready:
    sta ramp_level
    lda vol_target,x
    and #$f0
    ora ramp_level
    cmp vol_applied,x
    beq ramp_next
    sta vol_applied,x
    pha
    lda vol_lo,x
    sta ramp_store+1
    lda sid_hi,x
    sta ramp_store+2
    pla
ramp_store:
    sta $ffff
ramp_next:
    dex
    bpl ramp_sid
    rts

route_live_volume:
    ldx #9
    ldy #249
restore_destination:
    lda vol_lo,x
    sta reg_lo,y
    lda sid_hi,x
    sta reg_hi,y
    tya
    sec
    sbc #25
    tay
    dex
    bpl restore_destination
    rts

title:          .null "SID NOEL - NATIVE REU PLAYER"
loading:        .null "LOADING TEST.REU FROM USB"
env_testing:    .null "TESTING ENV3 - TEN SID WINDOWS"
env_ok:         .null "ENV3 IDENTITY PASSED - 10/10"
playing:        .null "PLAYING - CIA 1 TIMER A"
stopped:        .null "STOPPED"
no_reu_msg:     .null "ENABLE RAM EXPANSION UNIT"
no_uci_msg:     .null "ENABLE COMMAND INTERFACE"
no_config_msg:  .null "CHECK USB SID-NOEL/SIDNOEL.CFG"
no_image_msg:   .null "CHECK USB SID-NOEL/TEST.REU"
bad_header_msg: .null "INVALID SIDNOEL1 REU HEADER"
small_reu_msg:  .null "INCREASE REU SIZE"
bad_map_msg:    .null "ENV3 FAILED - CHECK SID MAP AND SOCKETS"
bad_stream_msg: .null "INVALID REU STREAM"
magic:          .text "SIDNOEL1", 1

usb_digits: .text "2013"
config_cmd: .block
    .byte 4,$50
    .null "/USB2/sid-noel/sidnoel.cfg"
.bend
cfg_digit = config_cmd+6
open_cmd: .block
    .byte 1,2,1
    .text "/USB2/sid-noel/test.reu"
.bend
reu_digit = open_cmd+7
load_cmd:  .byte 1,$21, 0,0,0,0, 0,0,0,1
close_cmd: .byte 1,3

sid_lo: .byte <sid_bases
sid_hi: .byte >sid_bases
vol_lo: .byte <(sid_bases+24)
env_lo: .byte <(sid_bases+28)
bit_masks: .byte 1,2,4,8,16,32,64,128
    .align 256
reg_lo:
.for slot in range(10)
    .byte <(sid_bases[slot]+range(24))
    .byte <(vol_target+slot)
.endfor
    .align 256
reg_hi:
.for slot in range(10)
    .byte >(sid_bases[slot]+range(24))
    .byte >(vol_target+slot)
.endfor

print_padding:     .byte 0
saved_probe:       .byte 0
saved_zero:        .byte 0
probe_bank:        .byte 0
size_bank:         .byte 0
end_mid:           .byte 0
end_bank:          .byte 0
usb_index:         .byte 0
deadline_base:     .byte 0
command_len:       .byte 0
reply_state:       .byte 0
data_pages:        .byte 0
env_row:           .byte 0
env_offset:        .byte 0
row_ok:            .byte 0
first_page:        .byte 0
cursor:            .byte 0
reu_mid:           .byte 0
reu_bank:          .byte 0
page_final:        .byte 0
frames_left:       .fill 3,0
volume_limit:      .byte 0
ramp_level:        .byte 0
vol_applied:       .fill 10,0
vol_target:        .fill 10,0
started_lo:        .byte 0
started_hi:        .byte 0
ended_lo:          .byte 0
ended_hi:          .byte 0
warmed:            .byte 0
