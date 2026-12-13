; SIDNOEL uPic engine, 64tass. 384x256 pixels, 16 colours, PAL, C64 Ultimate.
; The uPic display technique is Aleksi Eeben's; see native/upic/README.md.
; This file is an independent implementation of the published timing.
;
; Memory while the picture is shown ($01 = $35, KERNAL and BASIC banked out):
;   $0002-$0052 zero page, $0053-$00ef candle walk code (candles.s)   $0100 stack ($0100-$01bf: song skip keys, keys.s; SP starts at $ff)
;   $0200-$023f header copy  $0240-$02ff engine variables  $0340-$03ff telemetry (REST)
;   (the loader runs with the KERNAL: only $0334-$03ff may be cleared before the switch)
;   $0400-$0fff effect tables and state (loaded from the REU)
;   $1000-$cfff picture, byte column c at $1000 + c*256, rows 0-255
;   $e000-$e9ff generated line renderer   $ea00-$ebff music ring (song skip code and record during a skip)
;   $ec00 nybble table                    $ed00/$ee00 register tables
;   The ring must start on an even page: next_page flips pages with EOR #1.
;   $ef00-$fff9 resident code             $0200 header copy, $0300 variables

telemetry   = $0340
state       = telemetry+$00          ; 0 start, 1 ENV3, 2 playing, 3 stopped, $8x error
frames      = telemetry+$01          ; 24-bit music frames
wraps       = telemetry+$04
env_bits    = telemetry+$06
turbo       = telemetry+$08
loaded      = telemetry+$09
stop        = telemetry+$0a          ; host writes 1 to stop
disk_source = telemetry+$0b
rejections  = telemetry+$0c
active_id   = telemetry+$0d          ; 4 bytes
uci_status  = telemetry+$11          ; 2 bytes
usb         = telemetry+$13
cfg_attempts = telemetry+$14         ; 4 bytes
vframes     = telemetry+$18          ; 24-bit IRQ frames
late_irq    = telemetry+$1b          ; 16-bit, IRQ entered after line $17
irq_peak    = telemetry+$1d          ; 16-bit PHI2, whole IRQ after warmup
music_peak  = telemetry+$1f          ; 16-bit PHI2, music part of the hook
work_peak   = telemetry+$21          ; 16-bit PHI2, main-loop frame work
overruns    = telemetry+$23          ; 16-bit, frame work not finished by the deadline
dma_min     = telemetry+$25          ; 16-bit PHI2, best 512-byte REU fetch in the hook
dma_max     = telemetry+$27
pal_sent    = telemetry+$29          ; 16-bit palette commands pushed
pal_ok      = telemetry+$2b          ; 16-bit completed with status 00
pal_err     = telemetry+$2d          ; 16-bit completed with another status
pal_hist    = telemetry+$2f          ; 8 x 8-bit latency histogram, frames 1..7, 8+
pal_last_status = telemetry+$37      ; 2 bytes
render_end  = telemetry+$39          ; raster line low byte at the end of the last picture
entry_line  = telemetry+$3a          ; raster line at IRQ entry (last frame)
hook_peak   = telemetry+$3b          ; 16-bit PHI2, hook total (music, UCI, telemetry)
work_skipped = telemetry+$3d         ; 16-bit frames whose work was not started
restore_ok  = telemetry+$3f          ; 1 when the startup palette was restored
pal_saved   = telemetry+$40          ; 48 bytes: palette at startup, restored at stop
pal_read    = telemetry+$70          ; 48 bytes: last GET_PALETTE reply
block_53    = telemetry+$a0          ; 5 x 24-bit PHI2, blocking $04 $53
block_52    = telemetry+$af          ; 5 x 24-bit PHI2, blocking $04 $52
pal_restore_status = telemetry+$be   ; 2 bytes, ends at $03ff

screen    = $0400
ring      = $ea00
renderer  = $e000
nyb       = $ec00
    .cerror ((>ring) & 1) != 0, "ring must start on an even page"
reg_lo    = $ed00
reg_hi    = $ee00
header    = $3200                    ; loader only
res_header = $0200                   ; resident copy of the REU header
probe     = $3300
reply_data = $3400
file_cmd   = $3500
write_count = $fb
write_pages = $fc
msg_ptr   = $fd
zp_a      = $f0
cand_zp   = $53                    ; candle motion code (candles.s), $53 up to cand_zp_end; effects.s zero page ends at $52
cand_zp_end = zp_a-1               ; end of the candle code area (one spare byte below zp_a; cd_busy until 1.0.2)
zp_b      = $f2
zp_c      = $f4
zp_d      = $f6
sid_bases = [$d400,$d480,$d500,$d580,$d420,$d4a0,$d520,$d5a0,$d440,$d460]
raster_irq_line = $17
first_line = $18                     ; picture row 0 is drawn on line $19
delay_count = 83
turbo_value = $8f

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
    sta telemetry,x
    inx
    cpx #$c0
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
.if upic_test == 0
    .print keys_next_msg, screen+160
    .print keys_prev_msg, screen+200
    ldx #79
    lda #1
-   sta $d800+160,x
    dex
    bpl -
.endif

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
    beq reu_ok
    jmp no_reu
reu_ok:
    sta $d07a                         ; keep startup I/O at stock speed
    lda $df1d
    cmp #$c9
    beq uci_ok
    jmp no_uci
uci_ok:
    lda #4
    sta $df1c
    lda #8
    sta $df1c

    .command close_cmd
    jsr read_header
    bne find_files
    jsr compare_id
    bne find_files
    lda header+25
    ora header+26
    ora header+27
    ora header+28
    sta resident_id
find_files:
    jsr find_release
    bcc release_ok
    lda rejections
    beq +
    jmp bad_header
+   lda image_found
    beq +
    jmp no_config
+   lda resident_id
    beq +
    jmp no_config
+   jmp no_image
release_ok:
    ldx #3
remember_id:
    lda header+25,x
    sta active_id,x
    dex
    bpl remember_id
    jsr validate_header
    bcc +
    jmp bad_header
+   jsr check_size
    bcc +
    jmp small_reu
+
    ; Palette commands must exist: save the palette now, restore it at stop.
    .command get_palette_cmd
    bcc palette_saved
    jmp no_palette
palette_saved:
    lda reply_len
    cmp #48
    beq +
    jmp no_palette
+   ldx #47
-   lda reply_data,x
    sta pal_saved,x
    dex
    bpl -

    lda #1
    sta state
    .print env_testing, screen+40
    jsr test_env
    lda stop
    beq +
    jmp cancelled
+   lda env_bits
    and env_bits+1
    cmp #3
    beq +
    jmp bad_map
+   lda env_bits
    cmp #$ff
    beq +
    jmp bad_map
+   .print env_ok, screen+40

    ; uPic is PAL only. PAL goes past raster line 287, NTSC does not.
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
    jmp not_pal
pal_video:
    lda $d031
    cmp #$ff
    bne +
    jmp no_turbo
+   .print playing, screen+80

    ; Resident code goes under the KERNAL, the second block over the loader.
    sei
    lda #$7f
    sta $dc0d
    lda $dc0d
    lda #0
    sta $d01a
    sta $dc0e
    lda #$7f
    sta $dd0d
    lda $dd0d
    lda #0
    sta $dd0f
    lda #$ff
    sta $dd06
    sta $dd07
    lda #$11
    sta $dd0f                         ; CIA2 timer B free runs on PHI2
    lda #$35
    sta $01
    ldx #63
copy_header:
    lda header,x
    sta res_header,x
    dex
    bpl copy_header
    lda end_mid
    sta res_end_mid
    lda end_bank
    sta res_end_bank
.if upic_test == 0
    lda #$ff                         ; song skip: CIA1 port A drives the keyboard columns, port B reads rows
    sta $dc02
    lda #0
    sta $dc03
    ldx #0                           ; song skip: keys into the stack page, the skip code into the REU
keys_copy:
-   lda keys_image,x                 ; (counts up: keys_size is above 128, so a DEX/BPL loop would stop at once)
    sta keys_start,x
    inx
    cpx #keys_size
    bne -
keys_copied:
    lda #<skip_image
    sta $df02
    lda #>skip_image
    sta $df03
    lda #0
    sta $df04
    sta $df07
    sta $df09
    sta $df0a
    lda #skip_stash_mid
    sta $df05
    lda #skip_stash_bank
    sta $df06
    lda #2                           ; two pages
    sta $df08
    lda #$90                         ; C64 -> REU, now
    sta $df01
    nop
    nop
.endif
    ; copy the resident block to $ef00
    lda #<resident_image
    sta zp_a
    lda #>resident_image
    sta zp_a+1
    lda #<resident_start
    sta zp_b
    lda #>resident_start
    sta zp_b+1
    ldx #>(resident_size+255)
    jsr copy_pages
    ldx #$ff                         ; the stack from the top: keys.s lives at the bottom of the page
    txs
    jmp resident_init

copy_pages:                          ; zp_a source, zp_b destination, X pages
    ldy #0
-   lda (zp_a),y
    sta (zp_b),y
    iny
    bne -
    inc zp_a+1
    inc zp_b+1
    dex
    bne -
    rts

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
no_palette:
    .print no_palette_msg, screen+40
    lda #$89
    bne startup_error
not_pal:
    jsr mute
    .print not_pal_msg, screen+40
    lda #$8a
    bne startup_error
no_turbo:
    jsr mute
    .print no_turbo_msg, screen+40
    lda #$8b
    bne startup_error
bad_map:
    jsr mute
    .print bad_map_msg, screen+40
    lda #$87
startup_error:
    sta state
    rts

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
    sta $d800,y
    sta $d828,y
    sta $d850,y
    iny
    cpy #40
    bne print_next
    rts

; Release search, as native/player.s: DOS cwd, then /USB0-3/sid-noel/, then /SD/sid-noel/.
find_release:
    .command path_cmd
    bcs fixed_paths
    lda data_pages
    cmp #4
    bne fixed_paths
    lda reply_len
    beq fixed_paths
    cmp #240
    bcs fixed_paths
    lda reply_data
    cmp #'/'
    bne fixed_paths
    lda #1
    sta disk_source
    jsr try_release
    bcs fixed_paths
    rts
fixed_paths:
    ldx #0
next_usb:
    stx usb_index
    lda usb_digits,x
    sta usb
    sta usb_dir+4
    ldx #size(usb_dir)
copy_usb:
    lda usb_dir-1,x
    sta reply_data-1,x
    dex
    bne copy_usb
    lda #size(usb_dir)
    sta reply_len
    lda #2
    sta disk_source
    jsr try_release
    ldx usb_index
    lda uci_status
    sta cfg_attempts,x
    bcc release_found
    inx
    cpx #size(usb_digits)
    bne next_usb
    ldx #size(sd_dir)
copy_sd:
    lda sd_dir-1,x
    sta reply_data-1,x
    dex
    bne copy_sd
    lda #size(sd_dir)
    sta reply_len
    lda #0
    sta usb
    lda #3
    sta disk_source
    jmp try_release
release_found:
    rts

try_release:
    ldx reply_len
    lda reply_data-1,x
    cmp #'/'
    beq path_ready
    lda #'/'
    sta reply_data,x
    inx
path_ready:
    stx directory_len
copy_directory:
    lda reply_data-1,x
    sta file_cmd+2,x
    dex
    bne copy_directory
    lda resident_id
    bne resident_config
    ldx directory_len
    ldy #0
copy_reu_name:
    lda reu_name,y
    sta file_cmd+3,x
    inx
    iny
    cpy #size(reu_name)
    bne copy_reu_name
    lda #1
    sta file_cmd
    sta file_cmd+2
    lda #2
    sta file_cmd+1
    txa
    clc
    adc #3
    jsr send_file_cmd
    bcs release_found
    inc image_found
    .print loading, screen+40
    .command load_cmd
    php
    .command close_cmd
    plp
    bcs wrong_image
    jsr read_header
    bne wrong_image
    jsr compare_id
    bne wrong_image
resident_config:
    ldx directory_len
    ldy #0
copy_cfg_name:
    lda cfg_name,y
    sta file_cmd+3,x
    inx
    iny
    cpy #size(cfg_name)
    bne copy_cfg_name
    lda #4
    sta file_cmd+1
    lda #$50
    sta file_cmd+2
    txa
    clc
    adc #2
    tay
    lda #<(file_cmd+1)
    ldx #>(file_cmd+1)
    jsr uci
    bcs release_found
    lda resident_id
    bne release_found
    inc loaded
    rts
wrong_image:
    inc rejections
    sec
    rts

send_file_cmd:
    tay
    lda #<file_cmd
    ldx #>file_cmd
    jmp uci

compare_id:
    ldx #18
check_identity:
    lda header+18,x
    cmp image_identity,x
    bne id_done
    dex
    bpl check_identity
    lda #0
id_done:
    rts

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
    and #$37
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
    stx reply_len
uci_data:
    bit $df1c
    bpl uci_read_status
    lda $df1e
    sta reply_data,x
    inx
    stx reply_len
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
    jsr loader_dma_page
    plp
    ldx #7
compare_magic:
    lda header,x
    cmp magic,x
    bne magic_done
    dex
    bpl compare_magic
    lda header+8                      ; stream version 1, or 2 with $FD sampler records
    cmp #1
    beq magic_ok
    cmp #2
    bne magic_done
magic_ok:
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

loader_dma_page:                     ; A = REU middle, X = bank, Y = RAM page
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

sid_ptr:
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

title:          .null "SID NOEL - UPIC ENGINE"
loading:        .null "LOADING SIDNOEL.REU"
env_testing:    .null "TESTING ENV3 - TEN SID WINDOWS"
env_ok:         .null "ENV3 IDENTITY PASSED - 10/10"
playing:        .null "STARTING UPIC"
no_reu_msg:     .null "ENABLE RAM EXPANSION UNIT"
no_uci_msg:     .null "ENABLE COMMAND INTERFACE"
no_config_msg:  .null "CANNOT LOAD SIDNOEL.CFG"
no_image_msg:   .null "CANNOT LOAD SIDNOEL.REU"
bad_header_msg: .null "INVALID OR WRONG SIDNOEL.REU"
small_reu_msg:  .null "INCREASE REU SIZE"
bad_map_msg:    .null "ENV3 FAILED - CHECK SID MAP AND SOCKETS"
no_palette_msg: .null "FIRMWARE WITHOUT PALETTE CONTROL"
not_pal_msg:    .null "UPIC NEEDS PAL"
no_turbo_msg:   .null "SELECT C64U TURBO REGISTERS"
keys_next_msg:  .null "NEXT SONG:     SPACE  F7  CRSR RIGHT"
keys_prev_msg:  .null "PREVIOUS SONG: F1  ", $5f, "  SHIFT+CRSR LEFT"   ; $5f: the left-arrow key
magic:          .text "SIDNOEL1"
usb_digits: .text "0123"
usb_dir:    .text "/USB0/sid-noel/"
sd_dir:     .text "/SD/sid-noel/"
cfg_name:   .null "sidnoel.cfg"
reu_name:   .text "sidnoel.reu"
path_cmd:   .byte 1,$12
load_cmd:   .byte 1,$21, 0,0,0,0, 0,0,0,1
close_cmd:  .byte 1,3
get_palette_cmd: .byte 4,$51
image_identity:                       ; header bytes 18..36
    .byte $00,$00,$01
    .byte 0,< (graphics_length >> 8),> (graphics_length >> 8)
    .byte stream_sum
    .dword expected_id
    .text "UPC1"
    .dword graphics_id
sid_lo: .byte <sid_bases
sid_hi: .byte >sid_bases
vol_lo: .byte <(sid_bases+24)
env_lo: .byte <(sid_bases+28)
bit_masks: .byte 1,2,4,8,16,32,64,128

print_padding:     .byte 0
saved_probe:       .byte 0
saved_zero:        .byte 0
probe_bank:        .byte 0
size_bank:         .byte 0
end_mid:           .byte 0
end_bank:          .byte 0
usb_index:         .byte 0
resident_id:       .byte 0
image_found:       .byte 0
reply_len:         .byte 0
directory_len:     .byte 0
deadline_base:     .byte 0
command_len:       .byte 0
reply_state:       .byte 0
data_pages:        .byte 0
env_row:           .byte 0
env_offset:        .byte 0
row_ok:            .byte 0

resident_image:
    .logical $ed00
resident_start:
    .include "resident.s"
resident_size = * - resident_start
    .cerror * > $fff8, "Resident code too large: ", *
    .cerror * < resident_start, "Resident code wraps past $ffff: ", *
    .here
.if upic_test == 0
low_image:
    .logical $0a00
low_start:
    .include "snow_low.s"
low_size = * - low_start
    .cerror * > $0c00, "Snow helpers too large: ", *
    .here
draw_image:
    .logical $e990
draw_start:
    .include "snow_draw.s"
draw_size = * - draw_start
    .cerror * > ring, "Snow drawing A too large: ", *
    .here
sampler_image:
    .logical sampler_code
sampler_start:
    .include "sampler.s"
sampler_size = * - sampler_start
    .cerror * > vars+$b0, "Sampler code overlaps the skip variables: ", *
    .here
keys_image:
    .logical $0100
keys_start:
    .include "keys.s"
keys_size = * - keys_start
    .cerror * > $01c0, "Song skip keys too large for the stack page: ", *
    .here
skip_image:
    .logical ring
skip_start:
    .include "skip.s"
skip_size = * - skip_start
    .cerror * > ring+$200, "Song skip code larger than the ring: ", *
    .here
key_settle = 64
.weak
key_inject_test = 0                  ; build.sh SIDNOEL_KEY_INJECT=1: hardware test variant (keys.s)
.endweak
skip_weather = 12                    ; snow steps from a skip request to new weather targets (keys.s)
candles_image:
    .logical cand_zp
candles_start:
    .include "candles.s"
candles_size = * - candles_start
    .cerror * > cand_zp_end, "Candle code too large for the zero page below cand_zp_end: ", *
    .here
drawb_image:
    .logical wtimer+2
drawb_start:
    .include "snow_draw_b.s"
    .include "burn_level.s"
drawb_size = * - drawb_start
    .cerror * > $0a00, "Snow drawing B too large: ", *
    .here
renderer_size = 144 + 5 + 24 * 2 + 168 * 3 + 192 * 9 + 8   ; build_renderer: patch list, code, line end
    .cerror renderer + renderer_size > draw_start, "Renderer overlaps the snow drawing"
.endif
    .cerror * > header, "PRG overlaps loader buffers"
