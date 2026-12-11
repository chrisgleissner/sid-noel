; Song skip, part 2: the skip itself, one step per frame in the raster IRQ in place of music_frame.
; Assembled for the music ring (ring, $ea00-$ebff) but kept in the REU (skip_stash_*, art/upic_build.py):
; the loader stores it there, and keys.s fetches it into the ring when a skip starts. The stream stops
; for the skip, so the ring is free. The last step runs from the first page and loads the seek record
; over the second, whose code (frames 1-8) is done by then.
;
; Frame 1:    find the playing song (frames_left against seek_frames_left), choose the next or previous one,
;             and fade every voice with its envelope: attack 0, decay 3, sustain 0, release 3 (72 ms to
;             zero, plus at most 33 ms of the SID's rate-counter delay), while the music holds still.
;             The volume register is not touched: on the UltiSID it hardly scales the voices but moves a
;             DC offset, so a volume fade is a thump followed by a hard cut (measured on the C64U).
; Frames 1-8: wait; at frame 8: gates off with release 0 (the envelopes are at zero by then).
; Next frame: fetch the target's seek record (tools/seek_table.py) into ring+$100, put the current
;             volume nibbles (vol_target, bits 0-3 only; the filter mode stays the record's) into it, write its register file through reg_lo/reg_hi, set the stream
;             position and frames_left and hand the IRQ back to music_frame. The new song's held notes
;             attack from zero; the volume stays as it was, so there is no DC step.
record = ring+$100

skip_entry:
    lda skip_phase
    cmp #2
    beq skip_land
    tax
    beq +
    jmp skip_fade
+   jmp skip_begin

skip_land:
    lda skip_target                  ; the target's seek record over the code of frames 1-8
    clc
    adc #seek_base_mid
    ldx #seek_base_bank
    ldy #>record
    jsr res_dma_page
    ldx #9                           ; the volumes as they are (a record holds those of its song's start,
    ldy #249                         ; and song 1's are 0): vol_target, which reg_lo/reg_hi feed during the
-   lda record,y                     ; start ramp, and which the live volume equals after it. Only the volume
    eor vol_target,x                 ; nibble (bits 0-3) is taken from it: bits 4-7 are the filter mode, which
    and #$0f                         ; the stream changes after the ramp (vol_target is stale then), so the
    eor record,y                     ; record's own bits stay
    sta record,y
    tya
    sec
    sbc #25
    tay
    dex
    bpl -
    ldx #0                           ; register file, in index order
-   lda reg_lo,x
    sta write_count
    lda reg_hi,x
    sta write_count+1
    lda record,x
    ldy #0
    sta (write_count),y
    inx
    cpx #250
    bne -
    ldx #2
-   lda record+250,x
    sta frames_left,x
    dex
    bpl -
    lda record+253
    sta reu_mid
    lda record+254
    sta reu_bank
    lda #0
    sta page_final
    sta index_limit+1
    sta value_limit+1
    sta skip_phase
    lda #>ring                       ; the next page goes to ring+$100 (EOR #1), never over this code
    sta index_read+2
    sta value_read+2
    lda record+255
    sta cursor
    beq +                            ; offset 0: music_frame loads the page itself
    jsr next_page                    ; the record is used up: load the seek page into ring+$100
+   lda #<music_frame
    sta music_call+1
    lda #>music_frame
    sta music_call+2
    lda #0
    sta skip_dir
    rts

    .cerror * > record, "The last skip step must run from the first ring page"

skip_begin:
    ldx #seek_regions-1              ; the playing song: the last one that starts at or before this frame,
-   lda skip_fl0,x                   ; i.e. the last whose frames_left at its start is >= frames_left now
    cmp frames_left
    lda skip_fl1,x
    sbc frames_left+1
    lda skip_fl2,x
    sbc frames_left+2
    bcs +
    dex
    bne -                            ; song 1 starts with frames_left = the frame count: always >= now
+   inx                              ; next
    lda skip_dir
    cmp #$08
    beq +
    dex                              ; previous
    dex
+   txa
    bpl +
    lda #seek_regions-1              ; before the first: the last
+   cmp #seek_regions
    bcc +
    lda #0                           ; after the last: the first
+   sta skip_target
    ldx #9                           ; every voice decays to zero: AD $03, SR $03
-   lda res_sid_lo,x
    sta write_count
    lda res_sid_hi,x
    sta write_count+1
    lda #$03
    ldy #5
    sta (write_count),y
    iny
    sta (write_count),y
    ldy #12
    sta (write_count),y
    iny
    sta (write_count),y
    ldy #19
    sta (write_count),y
    iny
    sta (write_count),y
    dex
    bpl -
    lda #skip_fade_frames
    sta skip_level
    inc skip_phase
skip_fade:
    dec skip_level
    bne skip_out
    ldx #9                           ; silent: every gate off, release 0
-   lda res_sid_lo,x
    sta write_count
    lda res_sid_hi,x
    sta write_count+1
    lda #0
    ldy #6
    sta (write_count),y
    ldy #13
    sta (write_count),y
    ldy #20
    sta (write_count),y
    ldy #4
    sta (write_count),y
    ldy #11
    sta (write_count),y
    ldy #18
    sta (write_count),y
    dex
    bpl -
    jsr sampler_off                  ; every sampler voice: control 0, volume 0 (sampler.s)
    inc skip_phase
skip_out:
    rts

skip_fade_frames = 8                 ; frames 1-8: 160 ms for the envelopes to reach zero
skip_fl0: .byte <seek_frames_left
skip_fl1: .byte >seek_frames_left
skip_fl2: .byte `seek_frames_left
