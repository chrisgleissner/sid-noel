; Ultimate Audio sampler support: detection and silencing. Stored in the PRG, copied by resident_init to
; sampler_code (the unused part of the variables page) and called from there: the resident block has no room.
; The $FD stream record itself is executed by sampler_record in resident.s.

; Detection (c64bridge data/ultimate/hardware.md, "Detecting the sampler"): with the mapping off the area is
; open bus, which reads $10 now and then. Mapped, 256 reads each of $df21 and $df23 all return $10 and the even
; offsets $df20 and $df22 (IRQ status) return $00. All four must hold on every pass. Run before the turbo,
; with the screen state the program keeps (display off). Found: sampler_ok = $80 and every voice is stopped.
detect_sampler:
    lda #0
    sta sampler_ok
    tax
ds_read:
    lda $df21
    cmp #$10
    bne ds_absent
    lda $df23
    cmp #$10
    bne ds_absent
    lda $df20
    ora $df22
    bne ds_absent
    inx
    bne ds_read
    lda #$80
    sta sampler_ok
    ; stop every voice

; Control 0 and volume 0 on voices 0-6 ($df20 + 32 n): a voice that is only stopped keeps its last level.
; Then $FF to $df3f clears the IRQ status. Do not write the sampler before detection: an end-of-sample IRQ left
; pending by an earlier program makes the even offsets read non-zero and detection can miss it.
sampler_off:
    bit sampler_ok
    bpl ds_absent
    ldx #0
    lda #0
-   sta $df20,x
    sta $df21,x
    txa
    clc
    adc #$20
    tax
    lda #0
    cpx #$e0
    bne -
    lda #$ff
    sta $df3f                        ; $FF to +$1F clears every pending end-of-sample IRQ (sampler_regs.vhd)
ds_absent:
    rts
