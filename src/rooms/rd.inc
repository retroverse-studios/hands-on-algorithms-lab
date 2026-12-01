; Cheapest roads. A few villages, and roads so every village can reach every
; other, as little road as possible. Kruskal's rule: the shortest road not
; yet looked at is built, unless its villages are already joined, when it
; would make a loop and is skipped (drawn dotted). It ends with one road
; fewer than villages, and the least road of any network.
; docs/rooms/cheapest-roads.md is the spec, and sims/rd_model.py the answer
; key the test compares this with. Every global label starts with Rd. Its
; help page is in this slice (decision 25).

        include "rd_tab.inc"
        include "help_rd.inc"

RD_T_GEN        = 12            ; a village made: measured 6.4, more for the dice rolling again
RD_T_BOX        = 14            ; a village's box: 11.7
RD_T_SCAN       = 21            ; seven roads looked at: 17.4
RD_T_DECIDE     = 15            ; the shortest built or skipped: 11.3
RD_T_LINE       = 26            ; six dots of a road: 23.0
RD_T_TEXT       = 38            ; half a line, built and drawn: 35.6

RdBit   .byte 1, 2, 4

; ================================================================ start and work
        SUBROUTINE
RdInit  lda #0
        sta RDST
        sta RDHLP
        rts

        SUBROUTINE
RdWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx RDST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp RdEnter             ; fire: into the room
.help   lda RDHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda RDHLP
        ldx #<HelpRd
        ldy #>HelpRd
        jsr HelpHere
        inc RDHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr RdInput
        jsr RdClock
.clr    lda RDCLR               ; clearing, a column a unit
        beq .gen
        TIME_LEFT 16
        bcc .out
        dec RDCLR
        ldx RDCLR
        jsr ClearCol
        jmp .clr
.gen    lda RDGEN               ; new villages, one a unit
        cmp #8
        bcs .box
        TIME_LEFT RD_T_GEN
        bcc .out
        jsr RdGen
        jmp .gen
.box    lda RDBOX               ; the villages drawn
        beq .ph
        TIME_LEFT RD_T_BOX
        bcc .out
        jsr RdBox
        jmp .box
.ph     ldx RDPH                ; the road: looking, building, drawing
        beq .text
        dex
        bne .dec
        TIME_LEFT RD_T_SCAN
        bcc .out2
        jsr RdScan
        jmp .ph
.dec    dex
        bne .line
        TIME_LEFT RD_T_DECIDE
        bcc .out2
        jsr RdDecide
        jmp .ph
.line   TIME_LEFT RD_T_LINE
        bcc .out2
        jsr RdLine
        jmp .ph
.text   lda RDTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT RD_T_TEXT
        bcc .out2
        jsr RdText
        jmp .text
.out2   rts

; RdEnter: from the help page: the first villages, eight of them.
        SUBROUTINE
RdEnter lda #RD_START_N
        sta RDN
        lda frame
        sta RDSEED
        ora #1
        sta RDSEED+1
; RdReset: RESET's villages, ready.
RdReset ldx #7
.c      lda RdFirstX,x
        sta RDX,x
        lda RdFirstY,x
        sta RDY,x
        dex
        bpl .c
        lda #8
        sta RDGEN
; RdStart: these villages, ready. RdFresh: and the state left as it is.
RdStart lda #RD_READY
        sta RDST
RdFresh lda #0
        sta RDPH
        sta RDBUILT
        sta RDREJ
        sta RDLEN
        sta RDLEN+1
        sta RDLD
        sta RDLD+1
        sta RDLP
        sta RDPD
        ldx #7
.g      txa
        sta RDC,x
        dex
        bpl .g
        ldx RDN
        lda RdVill,x
        sta RDBOX
        lda #12
        sta RDCLR
        lda #RD_STEP
        sta RDTCK
        lda #7
        sta RDTXT
        rts

; RdRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte. Keeps X and Y.
        SUBROUTINE
RdRoll  lda RDSEED+1
        lsr
        lda RDSEED
        ror
        eor RDSEED+1
        sta RDSEED+1
        ror
        eor RDSEED
        sta RDSEED
        eor RDSEED+1
        sta RDSEED+1
        rts

; RdGen: village RDGEN from the dice: a column, then a row, kept only if it
; is RD_APART from every village before it across or down; if not, the
; dice roll again next unit.
        SUBROUTINE
RdGen
.x      jsr RdRoll
        and #127
        cmp #RD_XR+1
        bcs .x
        adc #RD_X0              ; carry clear
        sta RDTMP
.y      jsr RdRoll
        and #63
        cmp #RD_YR+1
        bcs .y
        adc #RD_Y0
        sta RDTMP+1
        ldx #0
.c      cpx RDGEN
        beq .ok
        lda RDX,x
        sec
        sbc RDTMP
        bcs .px
        eor #$FF
        adc #1
.px     cmp #RD_APART
        bcs .nx                 ; far enough across
        lda RDY,x
        sec
        sbc RDTMP+1
        bcs .py
        eor #$FF
        adc #1
.py     cmp #RD_APART
        bcc .out                ; too near: again
.nx     inx
        bne .c
.ok     ldx RDGEN
        lda RDTMP
        sta RDX,x
        lda RDTMP+1
        sta RDY,x
        inc RDGEN
.out    rts

; RdBox: village RDBOX - 1, a box of 8 dots round it.
        SUBROUTINE
RdBox   dec RDBOX
        ldx RDBOX
        lda RDX,x
        sta RDTMP
        lda RDY,x
        sta RDTMP+1
        ldx RDTMP
        dex
        ldy RDTMP
        iny
        lda RDTMP+1
        sec
        sbc #1
        sec
        jsr PicSpan
        ldx RDTMP
        dex
        ldy RDTMP
        iny
        lda RDTMP+1
        clc
        adc #1
        sec
        jsr PicSpan
        ldx RDTMP
        dex
        ldy RDTMP+1
        jsr Plot
        ldx RDTMP
        inx
        ldy RDTMP+1
        jmp Plot

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
RdInput lda btnNew
        and #$01
        beq .nr
        jmp RdReset
.nr     lda btnNew
        bpl .stick
        lda RDST
        cmp #RD_DONE
        beq .new
        cmp #RD_RUN
        beq .pause
        lda #RD_RUN             ; ready or paused: go
        bne .set
.pause  lda #RD_PAUSED
.set    sta RDST
        lda RDTXT
        ora #$02                ; the status line
        sta RDTXT
        rts
.new    lda #0                  ; done: new villages, and go
        sta RDGEN
        jsr RdFresh
        lda #RD_RUN
        sta RDST
        rts
.stick  lda joyNew
        and #$30
        beq .out
        ldx RDST                ; only when ready or done
        cpx #RD_READY
        beq .ok
        cpx #RD_DONE
        bne .out
.ok     and #$10
        beq .down
        ldx RDN                 ; up: more villages
        cpx #RD_NN-1
        bcs .out
        inc RDN
        bne .deal
.down   ldx RDN
        beq .out
        dec RDN
.deal   lda #0
        sta RDGEN
        jmp RdStart
.out    rts

; RdClock: once a frame while building and nothing is left to draw: a road
; every RD_STEP frames.
        SUBROUTINE
RdClock lda RDST
        cmp #RD_RUN
        bne .out
        lda RDCLR
        ora RDPH
        ora RDBOX
        bne .out
        lda RDGEN
        cmp #8
        bcc .out
        dec RDTCK
        bne .out
        lda #RD_STEP
        sta RDTCK
        lda #1                  ; look for the shortest road not yet looked at
        sta RDPH
        lda #0
        sta RDSI
        lda #1
        sta RDSJ
        lda #$FF
        sta RDBD
        sta RDBD+1
        sta RDBP
.out    rts

; ================================================================ the roads
; RdScan: seven roads, i < j, looked at: the shortest after the last road
; looked at is kept. Roads are ordered by squared length, then 8 i + j, as
; the model sorts them.
        SUBROUTINE
RdScan  lda #7
        sta RDTMP+3
.p      ldx RDSI
        ldy RDSJ
        lda RDX,x               ; across
        sec
        sbc RDX,y
        bcs .ax
        eor #$FF
        adc #1
.ax     sta RDTMP+2
        lda RDY,x               ; down
        sec
        sbc RDY,y
        bcs .ay
        eor #$FF
        adc #1
.ay     tay
        ldx RDTMP+2
        lda RdSqLo,x            ; the squared length
        clc
        adc RdSqLo,y
        sta RDTMP
        lda RdSqHi,x
        adc RdSqHi,y
        sta RDTMP+1
        lda RDSI
        asl
        asl
        asl
        ora RDSJ
        sta RDTMP+2
        lda RDTMP+1             ; after the last road looked at?
        cmp RDLD+1
        bne .c1
        lda RDTMP
        cmp RDLD
        bne .c1
        lda RDTMP+2
        cmp RDLP
        beq .skip
.c1     bcc .skip
        lda RDTMP+1             ; shorter than the best found?
        cmp RDBD+1
        bne .c2
        lda RDTMP
        cmp RDBD
        bne .c2
        lda RDTMP+2
        cmp RDBP
.c2     bcs .skip
        lda RDTMP
        sta RDBD
        lda RDTMP+1
        sta RDBD+1
        lda RDTMP+2
        sta RDBP
.skip   ldx RDN                 ; the next road
        inc RDSJ
        lda RDSJ
        cmp RdVill,x
        bcc .more
        inc RDSI
        lda RDSI
        clc
        adc #1
        sta RDSJ
        cmp RdVill,x
        bcc .more
        lda #2                  ; every road looked at
        sta RDPH
        rts
.more   dec RDTMP+3
        beq .out
        jmp .p
.out    rts

; RdIJ: the last road's villages: X the first, Y the second.
RdIJ    lda RDLP
        and #7
        tay
        lda RDLP
        lsr
        lsr
        lsr
        tax
        rts

; RdDecide: the shortest road found: built, if its villages are not yet
; joined, and the groups made one; or skipped as a loop. Then drawn.
        SUBROUTINE
RdDecide
        lda RDBD
        sta RDLD
        lda RDBD+1
        sta RDLD+1
        lda RDBP
        sta RDLP
        jsr RdIJ
        lda RDC,x
        cmp RDC,y
        bne .build
        inc RDREJ               ; a loop
        BUZZ
        lda #$80
        sta RDPD
        bne .line
.build  lda RDC,y               ; every village of j's group into i's
        sta RDTMP
        lda RDC,x
        sta RDTMP+1
        ldx #7
.r      lda RDC,x
        cmp RDTMP
        bne .nr
        lda RDTMP+1
        sta RDC,x
.nr     dex
        bpl .r
        inc RDBUILT
        jsr RdRoot              ; its length, rounded down
        clc
        adc RDLEN
        sta RDLEN
        bcc .nc
        inc RDLEN+1
.nc     lda #0
        sta RDPD
        NOTE 10                 ; a road built
.line   jsr RdIJ
        jsr RdRoad
        lda #3
        sta RDPH
        lda RDTXT
        ora #$03                ; the count and the status
        sta RDTXT
        ldx RDN                 ; every village joined?
        lda RdVill,x
        sec
        sbc #1
        cmp RDBUILT
        bne .out
        CHIME
        lda #RD_DONE
        sta RDST
.out    rts

; RdRoot: A = the square root of RDLD, rounded down, a bit at a time
; against the table of squares.
        SUBROUTINE
RdRoot  lda #0
        sta RDTMP
        lda #64
        sta RDTMP+1
.b      lda RDTMP
        ora RDTMP+1
        cmp #RD_ROOT+1
        bcs .n
        tax
        lda RdSqHi,x
        cmp RDLD+1
        bcc .y
        bne .n
        lda RdSqLo,x
        cmp RDLD
        beq .y
        bcs .n
.y      stx RDTMP
.n      lsr RDTMP+1
        bne .b
        lda RDTMP
        rts

; RdRoad: start drawing the road from village X to village Y: its first
; dot, which way it goes, its longer and shorter ways. RDPD's bit 7 is set
; already for a loop.
        SUBROUTINE
RdRoad  lda RDX,x
        sta RDPX
        lda RDY,x
        sta RDPY
        lda RDX,y
        sec
        sbc RDPX
        bcs .xr
        eor #$FF
        adc #1
        inc RDPD                ; bit 0: left
.xr     sta RDTMP
        lda RDY,y
        sec
        sbc RDPY
        bcs .yd
        eor #$FF
        adc #1
        pha
        lda RDPD
        ora #2                  ; bit 1: up
        sta RDPD
        pla
.yd     sta RDTMP+1
        cmp RDTMP
        beq .ac
        bcs .dn
.ac     lda RDTMP               ; across is the longer way, or as long
        sta RDPMJ
        lda RDTMP+1
        sta RDPMN
        lda RDPD
        ora #4
        sta RDPD
        bne .go
.dn     sta RDPMJ
        lda RDTMP
        sta RDPMN
.go     lda #0
        sta RDPE
        ldx RDPMJ
        inx
        stx RDPK
        rts

; RdLine: six dots of the road: each dot lit (a loop's, every other),
; then a step along the longer way, and along the shorter when twice what
; has built up reaches the longer.
        SUBROUTINE
RdLine  lda #6
        sta RDTMP+3
.d      bit RDPD
        bpl .plot               ; built: every dot
        bvs .skip               ; a loop: every other
.plot   ldx RDPX
        ldy RDPY
        jsr Plot
.skip   lda RDPD
        eor #$40
        sta RDPD
        dec RDPK
        beq .end
        lda RDPD
        and #4
        beq .dn
        jsr RdStepX
        jmp .mn
.dn     jsr RdStepY
.mn     lda RDPE
        clc
        adc RDPMN
        sta RDPE
        bmi .no
        lda RDPMJ
        clc
        adc #1
        lsr
        sta RDTMP+2
        lda RDPE
        cmp RDTMP+2
        bcc .no
        lda RDPD
        and #4
        beq .sx
        jsr RdStepY
        jmp .sub
.sx     jsr RdStepX
.sub    lda RDPE
        sec
        sbc RDPMJ
        sta RDPE
.no     dec RDTMP+3
        bne .d
        rts
.end    lda #0
        sta RDPH
        rts

RdStepX lda RDPD
        lsr
        bcs .l
        inc RDPX
        rts
.l      dec RDPX
        rts

RdStepY lda RDPD
        and #2
        bne .u
        inc RDPY
        rts
.u      dec RDPY
        rts

; ================================================================ the text
; RdText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0 the count, 1 status, 2 knob.
        SUBROUTINE
RdText  lda RDTXT
        bpl .new
        and #$7F
        sta RDTXT
        lda #12
        ldy #<(RDLINE+12)
        bne .draw
.new    ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx RDLN
        lda RdBit,x
        eor #$FF
        and RDTXT
        ora #$80
        sta RDTXT
        jsr .push
        lda #0
        ldy #<RDLINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx RDLN
        lda RdRow,x
        sta trow
        jmp DrawStr
.push   lda RDLN                ; to the line's builder, which returns to .hit's caller
        asl
        tax
        lda RdBuild+1,x
        pha
        lda RdBuild,x
        pha
        rts

RdBuild .word RdBCount-1, RdBStatus-1, RdBKnob-1

RdBCount
        lda #RD_L_COUNT
        jsr RdTpl
        lda RDBUILT
        ora #"0"
        sta RDLINE+6
        ldx RDN
        lda RdVill,x
        clc
        adc #"0"-1
        sta RDLINE+11
        lda RDLEN
        sta RDTMP
        lda RDLEN+1
        sta RDTMP+1
        ldx #21
        jmp RdNum

        SUBROUTINE
RdBStatus
        lda RDST
        cmp #RD_DONE
        bne .r
        lda #RD_L_DONE
        jsr RdTpl
        lda RDBUILT
        ora #"0"
        sta RDLINE+8
        rts
.r      cmp #RD_RUN
        bne .o
        lda #RD_L_RUN
        bit RDPD                ; the last road a loop?
        bpl .t
        lda #RD_L_LOOP
.t      jmp RdTpl
.o      cmp #RD_READY
        bne .p
        lda #RD_L_READY
        jmp RdTpl
.p      lda #RD_L_PAUSED
        jmp RdTpl

RdBKnob lda #RD_L_KNOB
        jsr RdTpl
        ldx RDN
        lda RdVill,x
        ora #"0"
        sta RDLINE+9
        rts

; RdTpl: line A of the model's, into RDLINE.
        SUBROUTINE
RdTpl   tax
        lda RdTplLo,x
        sta RDTMP+2
        lda RdTplHi,x
        sta RDTMP+3
        ldy #23
.c      lda (RDTMP+2),y
        sta RDLINE,y
        dey
        bpl .c
        rts

; RdNum: RDTMP (16 bits, under 1,000) as three places, spaces in front,
; into RDLINE from X.
        SUBROUTINE
RdNum   ldy #"0"-1
.h      iny
        lda RDTMP
        sec
        sbc #100
        sta RDTMP
        lda RDTMP+1
        sbc #0
        sta RDTMP+1
        bcs .h
        lda RDTMP
        adc #100                ; carry clear: back once
        sty RDLINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta RDLINE+2,x
        sty RDLINE+1,x
        lda RDLINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta RDLINE,x
        lda RDLINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta RDLINE+1,x
.o      rts
