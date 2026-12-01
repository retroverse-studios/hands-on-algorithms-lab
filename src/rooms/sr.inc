; Sorting race. Three shelves of fifteen bars, dealt in the same order.
; Bubble sort, insertion sort and quicksort each sort one, at the same pace:
; one comparison each a tick. docs/rooms/sorting-race.md is the spec, and
; sims/sr_model.py the answer key the test compares this with.
;
; One room in the kit's picture: a help page first (SST 0), then the room.
; A bar's worth is kept beside the worth it is drawn at, so the drawing
; follows the sorting at its own pace: SortBar, in cart_fixed.inc, grows or
; shrinks a bar. Every global label starts with Sr: all rooms share one set
; of names.

        include "sr_tab.inc"

; ================================================================ start and work
        SUBROUTINE
SrInit  lda #0
        sta SST
        sta SHELP
        rts

        SUBROUTINE
SrWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx SST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp SrEnter             ; fire: into the room
.help   lda SHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda SHELP
        ldx #HELP_SR
        jsr HelpStep
        inc SHELP
        jmp .help
.out    rts
.room   cmp #0
        bne .deal
        jsr SrInput
        jsr SrClock
.deal   lda SDEAL               ; a new shelf first
        beq .step
        TIME_LEFT 16
        bcc .out
        jsr SrDeal
        jmp .deal
.step   lda STP                 ; then this tick's comparisons, one sort a unit
        beq .clr
        TIME_LEFT 12
        bcc .out
        jsr SrStep
        jmp .step
.clr    lda SCLR                ; then clearing, a column a unit
        beq .fix
        TIME_LEFT 16
        bcc .out
        dec SCLR
        ldx SCLR
        jsr ClearCol
        jmp .clr
.fix    lda SHELP               ; then the sorts' names, a half line a unit
        beq .bars
        TIME_LEFT TEXT_TICKS+2
        bcc .out2
        dec SHELP
        jsr SrNamesHalf
        jmp .fix
.bars   lda SBD                 ; then the bars, one a unit
        beq .text
        TIME_LEFT 26
        bcc .out2
        jsr SrBar
        jmp .bars
.text   lda STXT                ; then the text that changes, a piece a unit
        beq .out2
        TIME_LEFT TEXT_TICKS+2
        bcc .out2
        jsr SrText
        jmp .text
.out2   rts

; SrEnter: from the help page. The dice from the frame count, a shuffled
; shelf, and nothing drawn yet.
        SUBROUTINE
SrEnter lda frame
        eor #$E1
        sta SSEED
        lda frame
        eor #$AC
        sta SSEED+1
        lda #0
        sta SKIND
        ldx #44
.z      sta SA,x                ; drawn at 0: the picture is about to be cleared
        dex
        bpl .z
        lda #12
        sta SCLR
        lda #2
        sta SHELP
; SrFresh: a new shelf of this kind, dealt by the next units, and nobody started.
SrFresh lda #1
        sta SDEAL
        lda #SR_READY
        sta SST
        lda #SR_TICK
        sta STCK
        lda #0
        sta STP
        ldx #2
.c      sta SCNT,x
        sta SPL,x
        dex
        bpl .c
        sta SBI
        sta SBSW
        sta SQLO
        sta SQM
        sta SQSP
        lda #14
        sta SBEND
        sta SQHI
        lda #1
        sta SII
        sta SIJ
        sta SQK
        lda #$7F                ; every piece of text
        sta STXT
        lda #7                  ; and every shelf
        sta SBD
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
SrInput lda btnNew
        and #$01                ; RESET: deal again
        beq .nr
        jmp SrFresh
.nr     lda btnNew
        bpl .stick
        lda SST                 ; fire
        cmp #SR_RUN
        bne .nrun
        lda #SR_PAUSED
        bne .set
.nrun   cmp #SR_DONE
        bne .go
        jmp SrFresh             ; after a race: another shelf of the same kind
.go     lda #SR_RUN
.set    sta SST
        lda STXT
        ora #$18                ; the status line
        sta STXT
        rts
.stick  lda SST                 ; up and down: the kind of shelf, not while racing
        cmp #SR_RUN
        beq .out
        lda joyNew
        and #$30
        beq .out
        and #$10
        beq .down
        ldx SKIND
        dex
        bpl .k
        ldx #2
        bne .k
.down   ldx SKIND
        inx
        cpx #3
        bcc .k
        ldx #0
.k      stx SKIND
        jmp SrFresh
.out    rts

; SrClock: once a frame. While racing, a tick every SR_TICK frames: each sort
; not yet finished is due to make one comparison.
        SUBROUTINE
SrClock lda SST
        cmp #SR_RUN
        bne .out
        dec STCK
        bne .out
        lda #SR_TICK
        sta STCK
        lda #0
        sta SFIN0
        sta STP
        ldx #2
.l      lda SPL,x
        beq .due
        inc SFIN0
        bne .next
.due    lda SrBit,x
        ora STP
        sta STP
.next   dex
        bpl .l
.out    rts

; ================================================================ the shelf
; SrRoll: John Metcalf's 16-bit xorshift (7, 9, 8). A: the new high byte.
        SUBROUTINE
SrRoll  lda SSEED+1
        lsr
        lda SSEED
        ror
        eor SSEED+1
        sta SSEED+1
        ror
        eor SSEED
        sta SSEED
        eor SSEED+1
        sta SSEED+1
        rts

; SrSwap: swap the worths of bars X and Y, leaving what is drawn.
        SUBROUTINE
SrSwap  lda SA,x
        eor SA,y
        and #$0F
        sta t0                  ; where the two worths differ
        lda SA,x
        eor t0
        sta SA,x
        lda SA,y
        eor t0
        sta SA,y
        rts

; SrDeal: a new shelf, a unit at a time. SDEAL 1: the first shelf in order,
; or backwards, or nearly in order. 2: one more bar of the shuffle, from the
; top down (Fisher-Yates). 3: the first shelf copied to the other two.
        SUBROUTINE
SrDeal  lda SDEAL
        cmp #2
        beq .fy
        bcc .fill
        jmp .copy
.fill   ldx #14
.s      stx t0
        lda SKIND
        cmp #2                  ; carry: backwards
        lda t0
        bcc .fw
        eor #$0F                ; 15 - x
        bcs .put
.fw     adc #1                  ; x + 1
.put    sta mb
        lda SA,x
        and #$F0
        ora mb
        sta SA,x
        dex
        bpl .s
        lda #3                  ; next, the copy
        sta SDEAL
        lda SKIND
        bne .nearly
        lda #2                  ; or first the shuffle
        sta SDEAL
        lda #14
        sta SDI
        rts
.fy     ldx SDI                 ; a bar 0 to SDI, each as likely: roll until one fits
.roll   jsr SrRoll
        and SrMask,x
        cmp SDI
        beq .hit
        bcs .roll
.hit    tay
        jsr SrSwap
        dec SDI
        bne .out
        lda #3
        sta SDEAL
.out    rts
.nearly cmp #1
        bne .out
        lda #$FF
        sta STMP                ; the pair swapped last: none yet
        lda #SR_NEARLY
        sta STMP+1
.ns     jsr SrRoll              ; a pair 0 to 13, not the last one again
        and #$0F
        cmp #14
        bcs .ns
        cmp STMP
        beq .ns
        sta STMP
        tax
        tay
        iny
        jsr SrSwap
        dec STMP+1
        bne .ns
        rts
.copy   ldx #14
.cp     lda SA,x
        eor SA+15,x
        and #$0F
        eor SA+15,x
        sta SA+15,x
        lda SA,x
        eor SA+30,x
        and #$0F
        eor SA+30,x
        sta SA+30,x
        dex
        bpl .cp
        lda #0
        sta SDEAL
        rts

; ================================================================ the sorts
; SrStep: the next sort due this tick makes its comparison.
        SUBROUTINE
SrStep  lda STP
        lsr
        bcc .nb
        asl
        sta STP
        jmp SrBubble
.nb     lsr
        bcc .nq
        asl
        asl
        sta STP
        jmp SrInsert
.nq     lda #0
        sta STP
        jmp SrQuick

; SrBubble: compare bar i with the next, and swap them if out of order.
; At the end of a pass, stop one sooner; a pass with no swap ends it.
        SUBROUTINE
SrBubble
        inc SCNT
        ldx SBI
        lda SA,x
        and #$0F
        sta t0
        lda SA+1,x
        and #$0F
        cmp t0
        bcs .ok
        txa
        tay
        iny
        jsr SrSwap
        lda #1
        sta SBSW
        lda SBD
        ora #1
        sta SBD
.ok     inc SBI
        lda SBI
        cmp SBEND
        bne .out
        dec SBEND               ; the end of a pass
        ldy SBSW
        ldx #0
        stx SBI
        stx SBSW
        tya
        beq .done               ; no swap: in order
        lda SBEND
        bne .out
.done   jsr SrFinish            ; X = 0
.out    lda STXT
        ora #1
        sta STXT
        rts

; SrInsert: compare bar j with the one before it, and swap them if out of
; order. When it is in place, the next bar.
        SUBROUTINE
SrInsert
        inc SCNT+1
        lda SIJ
        clc
        adc #15
        tax
        lda SA,x
        and #$0F
        sta t0
        lda SA-1,x
        and #$0F
        cmp t0
        beq .next
        bcc .next
        txa                     ; the one before is bigger
        tay
        dex
        jsr SrSwap
        lda SBD
        ora #2
        sta SBD
        dec SIJ
        bne .out
.next   inc SII
        lda SII
        sta SIJ
        cmp #15
        bne .out
        ldx #1
        jsr SrFinish
.out    lda STXT
        ora #2
        sta STXT
        rts

; SrQuick: compare bar k with the pivot, the stretch's first bar. A smaller
; one is swapped to the front pile. After the stretch's last bar the pivot
; goes between the piles, the smaller pile is next and the bigger waits.
        SUBROUTINE
SrQuick inc SCNT+2
        lda SQLO
        clc
        adc #30
        tax
        lda SA,x
        and #$0F
        sta t0                  ; the pivot
        lda SQK
        clc
        adc #30
        tay
        lda SA,y
        and #$0F
        cmp t0
        bcs .nless
        inc SQM                 ; smaller: to the front pile
        lda SQM
        clc
        adc #30
        tax
        jsr SrSwap
        lda SBD
        ora #4
        sta SBD
.nless  inc SQK
        lda SQHI
        cmp SQK
        bcc .split
        jmp .out
.split  lda SQLO                ; the pivot between the piles
        clc
        adc #30
        tax
        lda SQM
        clc
        adc #30
        tay
        jsr SrSwap
        lda SBD
        ora #4
        sta SBD
        lda SQM
        sec
        sbc SQLO
        sta t0                  ; bars in the left pile
        lda SQHI
        sec
        sbc SQM
        sta mb                  ; and in the right
        lda t0
        cmp #2
        bcc .noleft
        lda mb
        cmp #2
        bcc .left
        cmp t0                  ; both have two or more: the smaller is next
        bcc .pushl
        ldx SQSP                ; the right waits
        lda SQM
        clc
        adc #1
        asl
        asl
        asl
        asl
        ora SQHI
        sta SQS,x
        inc SQSP
.left   ldx SQM                 ; the left is next
        dex
        stx SQHI
        jmp .arm
.pushl  lda SQLO                ; the left waits
        asl
        asl
        asl
        asl
        sta t0
        ldy SQM
        dey
        tya
        ora t0
        ldx SQSP
        sta SQS,x
        inc SQSP
.right  ldx SQM                 ; the right is next
        inx
        stx SQLO
        jmp .arm
.noleft lda mb
        cmp #2
        bcs .right
        ldx SQSP                ; neither: a stretch that waited, or the end
        beq .done
        dex
        stx SQSP
        lda SQS,x
        and #$0F
        sta SQHI
        lda SQS,x
        lsr
        lsr
        lsr
        lsr
        sta SQLO
.arm    lda SQLO
        sta SQM
        clc
        adc #1
        sta SQK
.out    lda STXT
        ora #4
        sta STXT
        rts
.done   ldx #2
        jsr SrFinish
        jmp .out

; SrFinish: sort X has its shelf in order. Its place, and if it was the
; last, the race is over.
        SUBROUTINE
SrFinish
        ldy SFIN0
        iny
        sty SPL,x
        tya                     ; a note for each finish: higher for first
        asl
        asl
        adc #6
        ldx #4
        ldy #10
        jsr SndPlay
        lda SPL
        beq .out
        lda SPL+1
        beq .out
        lda SPL+2
        beq .out
        lda #SR_DONE
        sta SST
        lda STXT
        ora #$18
        sta STXT
.out    rts

; ================================================================ the picture
; SrBar: the first bar not drawn at its worth, on the first shelf marked,
; is drawn at it. A shelf with none is unmarked.
        SUBROUTINE
SrBar   lda SBD
        ldx #0
        ldy #0
        lsr
        bcs .shelf
        ldx #15
        iny
        lsr
        bcs .shelf
        ldx #30
        iny
.shelf  txa
        clc
        adc #15
        sta STMP                ; the end of the shelf
.scan   lda SA,x
        lsr
        lsr
        lsr
        lsr
        eor SA,x
        and #$0F
        bne .draw
        inx
        cpx STMP
        bne .scan
        lda SrBitN,y            ; every bar on it is drawn
        and SBD
        sta SBD
        rts
.draw   lda SA,x                ; the height it is drawn at
        lsr
        lsr
        lsr
        lsr
        tay
        lda SrRows,y
        sta STMP
        lda SA,x                ; and its worth, which is now what is drawn
        and #$0F
        tay
        ora SrHigh,y
        sta SA,x
        lda SrRows,y
        tay
        lda SrCol,x
        tax
        lda STMP
        jmp SortBar

; ================================================================ the text
; SrNamesHalf: half SHELP of the sorts' names.
        SUBROUTINE
SrNamesHalf
        lda #SR_NAME_ROW
        sta trow
        lda #<SrNames
        ldx SHELP
        beq .l
        lda #<(SrNames+12)
.l      sta tptr
        lda #>SrNames           ; the names do not cross a page: see the check at the end
        sta tptr+1
        lda SrHalfCol,x
        sta tcol
        lda #12
        sta tlen
        jmp DrawStr

SrHalfCol .byte 0, 12

; SrText: draw the first piece of changing text waiting, and take its bit away.
        SUBROUTINE
SrText  lda STXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda SrBitN,x
        and STXT
        sta STXT
        cpx #3
        bcs .line
        jmp SrCount
.line   cpx #5
        bcs .knob
        jsr SrWhich             ; the status line: which?
        ldy #ST_ROW
        bne .put
.knob   lda SKIND
        clc
        adc #SR_KNOB
        ldy #KN_ROW
.put    sty trow
        tay
        lda SrLineLo,y
        sta tptr
        lda SrLineHi,y
        sta tptr+1
        lda #0
        sta tcol
        txa
        and #1                  ; pieces 3 and 5 are left halves, 4 and 6 right
        bne .half
        lda #12
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .half
        inc tptr+1
.half   lda #12
        sta tlen
        jmp DrawStr

; SrWhich: A = the status line's number in SrLine for the state. X is kept.
        SUBROUTINE
SrWhich lda SST
        cmp #SR_DONE
        beq .done
        sec
        sbc #1
        rts
.done   lda #0
        sta t0                  ; how many came first
        ldy #2
.w      lda SPL,y
        cmp #1
        bne .nw
        inc t0
        sty mb                  ; and which
.nw     dey
        bpl .w
        lda t0
        cmp #1
        bne .tie
        lda mb
        clc
        adc #SR_WIN
        rts
.tie    clc
        adc #SR_WIN+1           ; two: SR_WIN+3, three: SR_WIN+4
        rts

; SrCount: shelf X's comparisons and place, as eight characters under its name.
        SUBROUTINE
SrCount stx STMP+1
        lda SCNT,x
        ldy #0
.h      cmp #100
        bcc .t
        sbc #100
        iny
        bne .h
.t      sty t0                  ; hundreds
        ldy #0
.tl     cmp #10
        bcc .o
        sbc #10
        iny
        bne .tl
.o      sty mb                  ; tens
        sta STMP                ; ones
        lda #" "
        sta SBUF
        sta SBUF+1
        sta SBUF+2
        sta SBUF+3
        ldy #0
        lda t0
        beq .nh
        ora #"0"
        sta SBUF
        iny
        bne .tens
.nh     lda mb
        beq .ones
.tens   lda mb
        ora #"0"
        sta SBUF,y
        iny
.ones   lda STMP
        ora #"0"
        sta SBUF,y
        lda STMP+1
        asl
        asl
        asl
        sta tcol
        lda #SR_CNT_ROW
        sta trow
        lda #<SBUF
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        sta tlen
        jsr DrawStr             ; tcol moves on four
        ldx STMP+1
        lda SPL,x
        asl
        asl
        clc
        adc #<SrPlace
        sta tptr
        lda #>SrPlace
        adc #0
        sta tptr+1
        lda #4
        sta tlen
        jmp DrawStr

        IF >SrNames != >(SrNames+12)
            ECHO "SrNames crosses a page: SrNamesHalf takes one high byte for both halves"
            ERR
        ENDIF
