; Tower of discs. A tower of up to fifteen discs moved from the left peg to
; the right, a disc at a time, never a bigger on a smaller, by recursion: to
; move n, move the n - 1 above out of the way, the bottom disc across, and
; the n - 1 back on top. It takes 2^n - 1 moves. docs/rooms/tower-of-discs.md
; is the spec, and sims/tw_model.py the answer key the test compares this with.
;
; The recursion is a list of jobs in zero page, TSTK: each a tower to move,
; its size and its two pegs in a byte. The 6507's own stack is far too
; small for it. Every global label starts with Tw: all rooms share one set
; of names.

        include "tw_tab.inc"

; ================================================================ start and work
        SUBROUTINE
TwInit  lda #0
        sta TST
        sta THLP
        rts

        SUBROUTINE
TwWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx TST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp TwEnter             ; fire: into the room
.help   lda THLP                ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda THLP
        ldx #HELP_TW
        jsr HelpStep
        inc THLP
        jmp .help
.out    rts
.room   cmp #0
        bne .due
        jsr TwInput
        jsr TwClock
.due    lda TDUE                ; a move due on the clock comes first
        beq .clr
        TIME_LEFT TW_T_MOVE
        bcc .out
        lda #0
        sta TDUE
        jsr TwMove
.clr    lda TCLR                ; then clearing, a column a unit
        beq .fix
        TIME_LEFT 16
        bcc .out
        dec TCLR
        ldx TCLR
        jsr ClearCol
        jmp .clr
.fix    lda TFIX                ; then the board and the poles
        beq .discs
        TIME_LEFT 22            ; 19.2 measured: a pole
        bcc .out
        dec TFIX
        jsr TwBoard
        jmp .fix
.discs  lda TDR                 ; then a fresh tower, a disc a unit
        beq .text
        TIME_LEFT 16
        bcc .out2
        jsr TwFirst
        jmp .discs
.text   lda TTXT                ; then the text, half a line a unit
        beq .flat
        TIME_LEFT 47            ; 44.0 measured: the count, built and drawn
        bcc .out2
        jsr TwText
        jmp .text
.flat   lda TST                 ; and flat out, as many moves as there is time for
        cmp #TW_RUN
        bne .out2
        ldx TSPD
        lda TwPeriod,x
        bne .out2
        TIME_LEFT TW_T_MOVE
        bcc .out2
        jsr TwMove
        jmp .flat
.out2   rts

TW_T_MOVE = 49                  ; the longest move, 46.5 ticks measured: a fresh 15, unfolding 14 jobs first

; TwEnter: from the help page.
        SUBROUTINE
TwEnter lda #TW_START
        sta TN
        lda #TW_START_SPEED
        sta TSPD
; TwFresh: the whole tower on the left peg, nothing done, all drawn again.
TwFresh lda #TW_READY
        sta TST
        ldx #14
.p      lda #$FF                ; discs not in this tower are on no peg
        cpx TN
        bcs .set
        lda #0
.set    sta TPEG,x
        dex
        bpl .p
        lda TN
        sta THT
        sta TDR
        asl
        asl
        asl
        asl
        ora #2                  ; the one job: the whole tower, from peg 0 to peg 2
        sta TSTK
        lda #1
        sta TSP
        lda #0
        sta THT+1
        sta THT+2
        sta TMOV
        sta TMOV+1
        sta TDUE
        lda #12
        sta TCLR
        lda #4
        sta TFIX
        lda #$FF
        sta TTXT
TwPeriodSet
        ldx TSPD
        lda TwPeriod,x
        sta TTCK
        lda #TW_REFRESH
        sta TREF
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down, then left, then right: as the model.
        SUBROUTINE
TwInput lda btnNew
        and #$01
        beq .nr
        jmp TwFresh
.nr     lda btnNew
        bpl .stick
        lda TST
        cmp #TW_RUN
        bne .nrun
        lda #TW_PAUSED          ; pause, and show the count as it stands
        bne .state
.nrun   cmp #TW_DONE
        bne .go
        jmp TwFresh
.go     lda #TW_RUN
.state  sta TST
        lda TTXT
        ora #$31                ; the status line and the count
        sta TTXT
        rts
.stick  lda joyNew
        and #$30
        beq .lr
        ldx TST
        cpx #TW_RUN
        beq .out
        and #$10
        beq .down
        ldx TN                  ; up: a disc more
        cpx #15
        bcs .out
        inc TN
        jmp TwFresh
.down   ldx TN
        cpx #2
        bcc .out
        dec TN
        jmp TwFresh
.lr     lda joyNew
        and #$40
        beq .nl
        ldx TSPD                ; left: slower
        beq .out
        dec TSPD
        bpl .speed
.nl     lda joyNew
        bpl .out
        ldx TSPD                ; right: faster
        cpx #3
        bcs .out
        inc TSPD
.speed  lda TTXT
        ora #$80
        sta TTXT
        jmp TwPeriodSet
.out    rts

; TwClock: once a frame. Moving, and the tower drawn: a move is due every
; TwPeriod frames, or flat out the count is drawn again every TW_REFRESH.
        SUBROUTINE
TwClock lda TST
        cmp #TW_RUN
        bne .out
        lda TCLR
        ora TFIX
        ora TDR
        bne .out
        ldx TSPD
        lda TwPeriod,x
        beq .flat
        dec TTCK
        bne .out
        sta TTCK
        lda #1
        sta TDUE
.out    rts
.flat   dec TREF
        bne .out
        lda #TW_REFRESH
        sta TREF
        lda TTXT
        ora #$01
        sta TTXT
        rts

; ================================================================ the recursion
; TwMove: take jobs off the list until one is a single disc, and move it. A
; job of n discs, from f to t, is put back as three: n - 1 from f to the
; spare peg, on top so it is done first; then 1 from f to t; then n - 1 from
; the spare to t.
        SUBROUTINE
TwMove  CLICK                   ; a disc moved
        ldx TSP
.pop    dex
        lda TSTK,x
        sta TTMP                ; the job
        and #$0F
        sta TTMP+1              ; its pegs, f x 4 + t
        lsr
        lsr
        sta TTMP+2              ; f
        lda TTMP+1
        and #3
        sta TTMP+3              ; t
        lda TTMP
        cmp #$20
        bcc .one
        sec                     ; n - 1, in the high four bits
        sbc #$10
        and #$F0
        sta t0
        lda #3                  ; the spare peg: 3 - f - t
        sec
        sbc TTMP+2
        sec
        sbc TTMP+3
        sta mb
        asl
        asl
        ora t0
        ora TTMP+3
        sta TSTK,x              ; n - 1 from the spare to t: done last
        lda TTMP+1
        ora #$10
        sta TSTK+1,x            ; 1 from f to t
        lda TTMP+2
        asl
        asl
        ora t0
        ora mb
        sta TSTK+2,x            ; n - 1 from f to the spare: done first
        inx
        inx
        inx
        bne .pop
.one    stx TSP                 ; a single disc: the smallest on peg f
        ldx #0
.find   lda TPEG,x
        cmp TTMP+2
        beq .found
        inx
        bne .find
.found  lda TTMP+3
        sta TPEG,x
        inx
        stx TTMP                ; the disc, 1-15
        ldy TTMP+2              ; off peg f: its level is the discs left there
        lda THT,y
        sec
        sbc #1
        sta THT,y
        clc                     ; put out
        jsr TwDisc
        ldy TTMP+3              ; onto peg t, on top
        lda THT,y
        pha
        clc
        adc #1
        sta THT,y
        pla
        sty TTMP+2
        sec                     ; lit
        jsr TwDisc
        inc TMOV
        bne .c
        inc TMOV+1
.c      ldx TSPD
        lda TwPeriod,x
        beq .last
        lda TTXT                ; not flat out: the count drawn at every move
        ora #$01
        sta TTXT
.last   lda TSP
        bne .out
        CHIME
        lda #TW_DONE            ; no jobs left: done
        sta TST
        lda TTXT
        ora #$31
        sta TTXT
.out    rts

; TwDisc: disc TTMP on peg TTMP+2 at level A, lit if carry is set, put out
; if clear; put out, the pole is lit again through it.
        SUBROUTINE
TwDisc  php
        tax
        lda TwRow,x
        sta TTMP+1              ; its top row
        ldx TTMP+2
        lda TwPegX,x
        sta t0
        sec
        sbc TTMP
        sta TBUF                ; its first dot. TBUF is free between half lines
        lda t0
        clc
        adc TTMP
        sta TBUF+1              ; and its last
        lda t0
        sta TBUF+2              ; the pole
        plp
        php
        lda TTMP+1
        ldx TBUF
        ldy TBUF+1
        jsr PicSpan
        lda TTMP+1
        clc
        adc #1
        ldx TBUF
        ldy TBUF+1
        plp                     ; after the sum: the carry is the mode again
        php
        jsr PicSpan
        plp
        bcs .out
        lda TTMP+1              ; the pole, through both rows
        ldx TBUF+2
        ldy TTMP+1
        iny
        jmp PicVert
.out    rts

; TwFirst: one disc of a fresh tower, the biggest first, on the left peg.
        SUBROUTINE
TwFirst lda TDR
        sta TTMP
        lda #0
        sta TTMP+2
        lda TN
        sec
        sbc TDR                 ; its level
        dec TDR
        sec
        jmp TwDisc

; TwBoard: piece TFIX of the board: 3 the base, 2, 1, 0 a pole.
        SUBROUTINE
TwBoard ldx TFIX
        cpx #3
        bne .pole
        lda #TW_BASE_ROW
        ldx #0
        ldy #95
        sec
        jmp PicSpan
.pole   lda TwPegX,x
        tax
        lda #TW_POLE_TOP
        ldy #TW_BASE_ROW-1
        jmp PicVert

; ================================================================ the text
; TwText: the first half line waiting, built if it must be, and drawn.
; 0-1 the count of moves, 2-3 the time at one a second, 4-5 the status
; line, 6-7 the knob line.
        SUBROUTINE
TwText  lda TTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda TwBitN,x
        and TTXT
        sta TTXT
        lda TwTextRow,x
        sta trow
        txa
        and #1
        beq .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #<TBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda TwPiece+1,x
        pha
        lda TwPiece,x
        pha
        rts

TwPiece .word TwMoves-1, TwOfTot-1, TwHalf1T-1, TwTimeT-1, TwStatL-1, TwStatR-1, TwKnobL-1, TwKnobR-1
TwBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

TwMoves lda TMOV                ; "MOVE " and the count, seven places
        sta TTMP
        lda TMOV+1
        sta TTMP+1
        ldx #12
        jsr TwNum
        ldx #4
.m      lda TwMoveW,x
        sta TBUF,x
        dex
        bpl .m
        jmp DrawStr
TwMoveW .byte "MOVE "

TwOfTot ldx TN                  ; " OF " and the total, six places
        lda TwTotLo,x
        sta TTMP
        lda TwTotHi,x
        sta TTMP+1
        ldx #10
        jsr TwNum
        ldx #3
.o      lda TwOf,x
        sta TBUF,x
        dex
        bpl .o
        lda #" "
        sta TBUF+10
        sta TBUF+11
        jmp DrawStr

TwHalf1T
        lda #<TwHalf1
        ldy #>TwHalf1
        jmp TwRom

TwTimeT ldx TN                  ; the time for this many discs
        lda TwTimeLo-1,x
        ldy TwTimeHi-1,x
        jmp TwRom

TwStatL lda #0
        beq TwStat
TwStatR lda #12
TwStat  sta t0
        lda TST                 ; 24 a state
        sec
        sbc #1
        asl
        asl
        asl
        sta mb
        asl
        adc mb
        adc t0
        adc #<TwStatus
        pha
        lda #>TwStatus
        adc #0
        tay
        pla
        jmp TwRom

TwKnobL lda TN                  ; the discs, two places, and " DISCS"
        ldx #" "
        cmp #10
        bcc .one
        sbc #10
        ldx #"1"
.one    ora #"0"
        stx TBUF
        sta TBUF+1
        ldx #9
.d      lda TwDiscs,x
        sta TBUF+2,x
        dex
        bpl .d
        jmp DrawStr

TwKnobR lda TSPD                ; the speed's name
        asl
        asl
        sta t0
        asl
        adc t0
        adc #<TwSpeed
        pha
        lda #>TwSpeed
        adc #0
        tay
        pla
TwRom   sta tptr
        sty tptr+1
        jmp DrawStr

TwTimeLo
TWN     SET 0
        REPEAT 15
        .byte <(TwTime+12*TWN)
TWN     SET TWN+1
        REPEND
TwTimeHi
TWN     SET 0
        REPEAT 15
        .byte >(TwTime+12*TWN)
TWN     SET TWN+1
        REPEND

; TwNum: TTMP (16 bits) with its comma, ending just before TBUF X, and
; spaces in front of it to TBUF 0. TTMP is used up.
        SUBROUTINE
TwNum   stx TTMP+2
        ldx #0                  ; five digits, by taking away powers of ten
.p      ldy #0
.s      lda TTMP
        sec
        sbc TwPowLo,x
        sta t0
        lda TTMP+1
        sbc TwPowHi,x
        bcc .d
        sta TTMP+1
        lda t0
        sta TTMP
        iny
        bne .s
.d      sty TDIG,x
        inx
        cpx #4
        bne .p
        lda TTMP
        sta TDIG+4
        ldy #0                  ; the first digit that is not a zero in front
.z      lda TDIG,y
        bne .g
        iny
        cpy #4
        bne .z
.g      sty t0
        ldx TTMP+2
        ldy #4                  ; from the last digit back, a comma before the thousands
.w      lda TDIG,y
        ora #"0"
        dex
        sta TBUF,x
        cpy t0
        beq .pad
        dey
        cpy #1
        bne .w
        dex
        lda #","
        sta TBUF,x
        jmp .w
.pad    lda #" "
.sp     dex
        bmi .out
        sta TBUF,x
        jmp .sp
.out    rts

TwPowLo .byte <10000, <1000, <100, <10
TwPowHi .byte >10000, >1000, >100, >10
