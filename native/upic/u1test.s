; U1 feasibility build: palette command traffic and a 512-byte REU fetch in the hook.

effects_init:
    lda #0
    ldx #$24
-   sta tick_hist-1,x
    dex
    bne -
    sta test_phase
    sta test_level
    lda #$ff
    sta dma_min
    sta dma_min+1
    rts

; Blocking timings with interrupts off: 8 x $04 $53 (entry 15), 8 x $04 $52.
measure_blocking:
    ldy #0
mb_53:
    sty zp_d
    lda #4
    sta blk_cmd
    lda #$53
    sta blk_cmd+1
    lda #15
    sta blk_cmd+2
    lda base_palette+45
    sta blk_cmd+3
    lda base_palette+46
    sta blk_cmd+4
    lda base_palette+47
    sta blk_cmd+5
    lda #6
    jsr uci_block
    ldy zp_d
    lda blk_total
    sta block_53,y
    lda blk_total+1
    sta block_53+1,y
    lda blk_total+2
    bcc +
    lda #$ff                         ; error marker
+   sta block_53+2,y
    iny
    iny
    iny
    cpy #15
    bne mb_53
    ldy #0
mb_52:
    sty zp_d
    ldx #47
-   lda base_palette,x
    sta blk_cmd+2,x
    dex
    bpl -
    lda #4
    sta blk_cmd
    lda #$52
    sta blk_cmd+1
    lda #50
    jsr uci_block
    ldy zp_d
    lda blk_total
    sta block_52,y
    lda blk_total+1
    sta block_52+1,y
    lda blk_total+2
    bcc +
    lda #$ff
+   sta block_52+2,y
    iny
    iny
    iny
    cpy #15
    bne mb_52
    ; read-back: entry 15 := 12,34,56 with $53, then $51 must return it
    lda #4
    sta blk_cmd
    lda #$53
    sta blk_cmd+1
    lda #15
    sta blk_cmd+2
    lda #12
    sta blk_cmd+3
    lda #34
    sta blk_cmd+4
    lda #56
    sta blk_cmd+5
    lda #6
    jsr uci_block
    lda #$51
    sta blk_cmd+1
    lda #2
    jsr uci_block
    ldx #0
    lda pal_read+45
    cmp #12
    bne +
    lda pal_read+46
    cmp #34
    bne +
    lda pal_read+47
    cmp #56
    bne +
    inx
+   stx readback_ok
    lda blk_reply
    sta readback_len
    rts
readback_ok = $02a4
readback_len = $02a5

; In the IRQ hook: 512 bytes REU $01c000 -> $0e00, timed.
hook_fetch_test:
    jsr read_timer
    sta dma_t
    stx dma_t+1
    lda #<scratch
    sta $df02
    lda #>scratch
    sta $df03
    lda #$00
    sta $df04
    lda #$c0
    sta $df05
    lda #$01
    sta $df06
    lda #$00
    sta $df07
    lda #$02
    sta $df08
    lda #$91
    sta $df01
    nop
    nop
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda dma_t
    sbc t_tmp
    tay
    lda dma_t+1
    sbc t_tmp+1
    ldx warmed
    beq hft_done
    cmp dma_min+1
    bcc +
    bne hft_max
    cpy dma_min
    bcs hft_max
+   sty dma_min
    sta dma_min+1
hft_max:
    cmp dma_max+1
    bcc hft_done
    bne +
    cpy dma_max
    bcc hft_done
+   sty dma_max
    sta dma_max+1
hft_done:
    rts

; Main loop: queue the next palette command whenever the state machine is free.
; 14 x $53 on entry 15, then one $52, then one $51 read-back.
frame_work:
    lda sm_req_len
    ora sm_state
    bne fw_done
    lda test_phase
    cmp #14
    bcc fw_color
    beq fw_full
    lda #4
    sta sm_cmd
    lda #$51
    sta sm_cmd+1
    lda #2
    bne fw_queue
fw_full:
    ldx #47
-   lda base_palette,x
    sta sm_cmd+2,x
    dex
    bpl -
    lda #4
    sta sm_cmd
    lda #$52
    sta sm_cmd+1
    lda #50
    bne fw_queue
fw_color:
    lda #4
    sta sm_cmd
    lda #$53
    sta sm_cmd+1
    lda #15
    sta sm_cmd+2
    lda test_level
    clc
    adc #8
    sta test_level
    sta sm_cmd+3
    lsr a
    sta sm_cmd+4
    eor #$ff
    sta sm_cmd+5
    lda #6
fw_queue:
    ldx test_phase
    inx
    cpx #16
    bcc +
    ldx #0
+   stx test_phase
    sta sm_req_len
fw_done:
    clc
    rts

; In the hook: push the queued command and poll until the reply, at most
; 3000 PHI2 ticks. Histogram of push-to-reply ticks in 256-tick buckets at $0280.
tick_hist = $0280                    ; 16 x 16-bit
tick_max  = $02a0                    ; 16-bit
deferred  = $02a2                    ; 16-bit, replies later than the poll window
pal_hook_test:
    lda sm_state
    bne pht_done
    lda sm_req_len
    beq pht_done
    lda $df1c
    and #$37
    bne pht_done                     ; not idle: uci_step handles it
    jsr uci_step                     ; pushes
    jsr read_timer
    sta dma_t
    stx dma_t+1
pht_poll:
    lda $df1c
    and #$34
    cmp #$20
    bcs pht_reply
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda dma_t
    sbc t_tmp
    lda dma_t+1
    sbc t_tmp+1
    cmp #>3000
    bcc pht_poll
    inc deferred
    bne pht_done
    inc deferred+1
pht_done:
    rts
pht_reply:
    jsr read_timer
    sta t_tmp
    stx t_tmp+1
    sec
    lda dma_t
    sbc t_tmp
    tay
    lda dma_t+1
    sbc t_tmp+1
    cmp tick_max+1
    bcc +
    bne pht_newmax
    cpy tick_max
    bcc +
pht_newmax:
    sty tick_max
    sta tick_max+1
+   cmp #16
    bcc +
    lda #15
+   asl a
    tax
    inc tick_hist,x
    bne +
    inc tick_hist+1,x
+   jmp uci_step                     ; collect the reply now
