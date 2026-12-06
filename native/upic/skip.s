; Song skip, part 2: the skip itself, one step per frame in the raster IRQ in place of music_frame.
; Assembled for the music ring (ring, $ea00-$ebff) but kept in the REU (skip_stash_*, art/upic_build.py):
; the loader stores it there, and keys.s fetches it into the ring when a skip starts. The stream stops
; for the skip, so the ring is free. The last step runs from the first page and loads the seek record
; over the second, whose code (frames 1-8) is done by then.
;
; Frame 1:    find the playing song (frames_left against seek_frames_left), choose the next or previous one,
;             send volume writes to vol_target again (as at start) and begin the fade.
; Frames 1-8: fade: volume_limit 16 -> 0 in steps of 2 while the music holds still (ramp_volumes).
;             At volume 0: gates off with release 0, so every envelope is at zero by the next frame.
; Next frame: fetch the target's seek record (tools/seek_table.py) into ring+$100, write its register
;             file through reg_lo/reg_hi (volume into vol_target), set the stream position and frames_left, hand the IRQ back to music_frame, which ramps the volume
;             up exactly as at start (volume_limit 0 -> 16, then route_live_volume).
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
    ldx #0                           ; register file, in index order (volume into vol_target)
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
    sta volume_limit                 ; music_frame ramps up from 0, as at start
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
    ldx #9                           ; volume writes to vol_target, as during the start ramp
    ldy #249
-   txa
    clc
    adc #<vol_target
    sta reg_lo,y
    lda #>vol_target
    sta reg_hi,y
    tya
    sec
    sbc #25
    tay
    dex
    bpl -
    lda volume_limit                 ; 16, or lower inside a ramp
    sta skip_level
    inc skip_phase
skip_fade:
    lda skip_level
    sec
    sbc #2
    bcs +
    lda #0
+   sta skip_level
    sta volume_limit
    jsr ramp_volumes
    lda skip_level
    bne skip_out
    ldx #9                           ; silent: every gate off, release 0 (6 ms)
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
    inc skip_phase
skip_out:
    rts

skip_fl0: .byte <seek_frames_left
skip_fl1: .byte >seek_frames_left
skip_fl2: .byte `seek_frames_left
