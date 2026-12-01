; When to stop. Flats come one at a time, each a score, all different; say
; no and it is gone. The rule: look at the first part of them, saying no;
; then take the first better than all seen; if none comes, the last. Look
; at 37% and the very best is taken about 37% of the time, for any number
; of flats. docs/rooms/when-to-stop.md is the spec, and sims/st_model.py
; the answer key the test compares this with. Global labels start with St.

        include "st_tab.inc"

ST_T_ARRIVE     = 42            ; a flat: its bar, taking, and at the last the end of the run: measured 38.5
ST_T_DEAL       = 20            ; a place of the shuffle: measured 3.4 typically; the ask covers 27 rolls
ST_T_TEXT       = 50            ; half a line, built and drawn: measured 45.1
ST_T_LINE       = 12            ; the line over the flats looked at: measured 8.3

; ================================================================ start and work
        SUBROUTINE
StInit  lda #0
        sta STST
        sta STHLP
        rts

        SUBROUTINE
StWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx STST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp StEnter             ; fire: into the room
.help   lda STHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda STHLP
        ldx #HELP_ST
        jsr HelpStep
        inc STHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .due
        jsr StInput
        jsr StClock
.due    lda STDUE               ; a flat due on the clock comes first
        beq .clr
        TIME_LEFT ST_T_ARRIVE
        bcc .out
        lda #0
        sta STDUE
        jsr StArrive
.clr    lda STCLR               ; then clearing, a column a unit
        beq .deal
        TIME_LEFT 16
        bcc .out
        dec STCLR
        ldx STCLR
        jsr ClearCol
        jmp .clr
.deal   lda STDEAL              ; then the shuffle
        beq .line
        TIME_LEFT ST_T_DEAL
        bcc .out2
        jsr StDeal
        jmp .deal
.line   lda STBRK               ; then the line over the flats looked at
        beq .text
        TIME_LEFT ST_T_LINE
        bcc .out2
        jsr StLine
.text   lda STTXT               ; then the text, half a line a unit
        beq .fast
        TIME_LEFT ST_T_TEXT
        bcc .out2
        jsr StText
        jmp .text
.fast   jsr StReady             ; fire held: as many flats as there is time for
        bne .out2
        lda STST
        cmp #ST_RUN
        bne .out2
        bit btn
        bpl .out2
        TIME_LEFT ST_T_ARRIVE
        bcc .out2
        jsr StArrive
        jmp .fast
.out2   rts

; StReady: zero when nothing is waiting to be drawn before the next flat.
StReady lda STCLR
        ora STDEAL
        ora STBRK
        rts

; StEnter: from the help page. The dice are seeded from the frame count.
        SUBROUTINE
StEnter lda #ST_START_FLATS
        sta STF
        lda #ST_START_LOOK
        sta STL
        lda frame
        sta STSEED
        ora #1
        sta STSEED+1
; StFresh: no flats, no runs counted, drawn again.
StFresh lda #ST_READY
        sta STST
        lda #0
        sta STRUNS
        sta STBEST
        sta STSTART
        sta STDEAL
        sta STARR
        lda #$FF
        sta STTAKE
        ldx STF                 ; the flats, and how many are looked at
        lda StFlats,x
        sta STN
        txa
        asl
        sta t0
        asl
        adc t0                  ; 6 a number of flats
        adc STL
        tax
        lda StLookK,x
        sta STK
        jmp StClean

; StNewRun: the flats in a fresh order, shuffled a few places a unit.
StNewRun
        ldx STN                 ; ranks 1 to n in order, then the shuffle
.f      txa
        sta STR-1,x
        dex
        bne .f
        lda STN
        sec
        sbc #1
        sta STDEAL
        lda #0
        sta STARR
        sta STSEEN
        lda #$FF
        sta STTAKE
        lda #ST_RUN
        sta STST
        inc STSTART
        lda #ST_PERIOD
        sta STTCK
StClean lda #0
        sta STDUE
        lda #12
        sta STCLR
        lda STK                 ; the line, if any are looked at
        beq .nl
        lda #1
.nl     sta STBRK
        lda #$FF
        sta STTXT
        rts

; StRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
StRoll  lda STSEED+1
        lsr
        lda STSEED
        ror
        eor STSEED+1
        sta STSEED+1
        ror
        eor STSEED
        sta STSEED
        eor STSEED+1
        sta STSEED+1
        rts

; StDeal: a place of Fisher-Yates, from the last down: place i swapped
; with place j, 0 to i, every one as likely (roll until one fits).
        SUBROUTINE
StDeal  ldx STDEAL
        lda StMask,x
        sta STTMP+1
.r      jsr StRoll
        and STTMP+1
        cmp STDEAL
        beq .ok
        bcs .r
.ok     tay
        ldx STDEAL
        lda STR,x
        pha
        lda STR,y
        sta STR,x
        pla
        sta STR,y
        dec STDEAL
        rts

; ================================================================ the controls
; RESET first, then fire, then up, down, left, right: as the model.
        SUBROUTINE
StInput lda btnNew
        and #$01
        beq .nr
        jmp StFresh
.nr     lda btnNew
        bpl .stick
        lda STST
        cmp #ST_RUN
        beq .out
        jmp StNewRun
.stick  lda STST
        cmp #ST_RUN
        beq .out
        lda joyNew
        and #$F0
        beq .out
        ldx STF
        ldy STL
        asl                     ; right
        bcc .nr2
        iny
        bne .try
.nr2    asl                     ; left
        bcc .nl
        dey
        bpl .try
        rts
.nl     asl                     ; down
        bcc .nd
        dex
        bpl .try
        rts
.nd     inx                     ; up
.try    cpx #3
        bcs .out
        cpy #6
        bcs .out
        stx STF
        sty STL
        jmp StFresh
.out    rts

; StClock: once a frame, when nothing is waiting to be drawn. Flats coming:
; one every ST_PERIOD frames (fire held: StWork takes as many as fit). Done,
; with fire held: the next run after ST_PAUSE frames.
        SUBROUTINE
StClock jsr StReady
        bne .out
        lda STST
        cmp #ST_RUN
        beq .run
        cmp #ST_DONE
        bne .out
        bit btn
        bpl .out
        dec STTCK
        bne .out
        jmp StNewRun
.run    bit btn
        bmi .out
        dec STTCK
        bne .out
        lda #ST_PERIOD
        sta STTCK
        lda #1
        sta STDUE
.out    rts

; ================================================================ the flats
; StArrive: the next flat. Looked at: no. After: taken if better than all
; seen. Its bar drawn. The last: the run ends.
        SUBROUTINE
StArrive
        CLICK                   ; a flat comes
        ldx STARR
        lda STR,x
        sta STTMP+2             ; its rank
        lda STTAKE
        cmp #$FF
        bne .seen
        cpx STK
        bcc .seen               ; still looking
        lda STTMP+2
        cmp STSEEN
        bcc .seen
        stx STTAKE              ; better than all seen: taken
        jsr StMarkT
        lda STTXT
        ora #$30
        sta STTXT
.seen   lda STTMP+2
        cmp STSEEN
        bcc .bar
        sta STSEEN
.bar    lda STARR               ; the bar, from nothing to its height
        jsr StX
        tax
        ldy STF
        lda StHtAt,y
        clc
        adc STTMP+2
        tay
        lda StHt,y
        tay
        lda #0
        jsr SortBar
        inc STARR
        lda STARR
        cmp STN
        beq .last
        cmp STK                 ; looking ends: the status line
        bne .out
        lda STTAKE
        cmp #$FF
        bne .out
        lda STTXT
        ora #$30
        sta STTXT
.out    rts
.last   lda STTAKE              ; none better came: the last
        cmp #$FF
        bne .end
        ldx STARR
        dex
        stx STTAKE
        jsr StMarkT
.end    CHIME
        lda #ST_DONE
        sta STST
        lda #ST_PAUSE
        sta STTCK
        lda #$3F                ; the result, the runs, the status
        ora STTXT
        sta STTXT
        lda STRUNS
        cmp #255
        beq .best
        inc STRUNS
        jsr StPlace
        cmp #1
        bne .best
        inc STBEST
.best   ldx #0                  ; the very best flat, marked
.b      lda STR,x
        cmp STN
        beq .mark
        inx
        bne .b
.mark   txa
        jsr StX
        tax
        tay
        iny
        lda #ST_BEST_ROW
        sec
        jmp PicSpan

; StMarkT: the mark over flat X, taken: three rows.
        SUBROUTINE
StMarkT txa
        jsr StX
        sta STTMP
        lda #ST_TAKEN_ROW
        sta STTMP+1
.r      ldx STTMP
        ldy STTMP
        iny
        lda STTMP+1
        sec
        jsr PicSpan
        inc STTMP+1
        lda STTMP+1
        cmp #ST_TAKEN_ROW+3
        bne .r
        rts

; StX: A = the left dot of flat A's bar.
        SUBROUTINE
StX     ldy STF
        ldx StShift,y
.sh     asl
        dex
        bne .sh
        clc
        adc StLeft,y
        rts

; StPlace: A = the taken flat's place, 1 the best: n + 1 - its rank.
        SUBROUTINE
StPlace ldx STTAKE
        lda STN
        sec
        sbc STR,x
        clc
        adc #1
        rts

; StLine: the line over the flats looked at.
        SUBROUTINE
StLine  lda #0
        sta STBRK
        lda STK
        sec
        sbc #1
        jsr StX
        sta STTMP
        ldy STF
        ldx StLeft,y
        ldy STTMP
        iny
        lda #ST_LOOK_ROW
        sec
        jmp PicSpan

; ================================================================ the text
; StText: the first half line waiting, built and drawn. 0-1 the result,
; 2-3 the runs, 4-5 the status line, 6-7 the knob line.
        SUBROUTINE
StText  lda STTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda StBitN,x
        and STTXT
        sta STTXT
        lda StTextRow,x
        sta trow
        txa
        and #1
        beq .l
        lda #12
.l      sta tcol
        sta STTMP+3             ; the half's first place in the line
        lda #12
        sta tlen
        lda #<STBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda StPiece+1,x
        pha
        lda StPiece,x
        pha
        lda #" "                ; a blank half line to build on
        ldx #11
.sp     sta STBUF,x
        dex
        bpl .sp
        rts

StPiece .word StRes-1, StRes-1, StRunsL-1, StRunsR-1, StStat-1, StStat-1, StKnobL-1, StKnobR-1
StBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

; StRes: the result, "TOOK THE BEST" or "TOOK THE 3RD BEST", the half of it
; from place STTMP+3. Blank until the run is done.
StRes   lda STST
        cmp #ST_DONE
        bne StDraw
        ldx #0
        ldy #0
        lda #9
        jsr StWord              ; "TOOK THE "
        jsr StPlace
        ldx #9                  ; StPlace used X: the place in the line again
        cmp #1
        beq .best
        ldy #"0"-1              ; the place, and its ending
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10                 ; carry clear
        sta t0                  ; the ones
        cpy #"0"
        beq .one
        tya
        jsr StPut
.one    lda t0
        ora #"0"
        jsr StPut
        lda t0                  ; the ending: TH for 10 to 19, else by the ones
        cpy #"1"
        beq .th
        cmp #4
        bcs .th
        cmp #0
        beq .th
        asl                     ; 1 ST, 2 ND, 3 RD: from 24 + 2 x (ones - 1)
        adc #22
        tay
        jmp .end
.th     ldy #30
.end    lda #2
        jsr StWord
        ldy #9                  ; " BEST"
        lda #5
        jsr StWord
        jmp StDraw
.best   ldy #10                 ; "BEST"
        lda #4
        jsr StWord
StDraw  jmp DrawStr

; StWord: A characters of StWords from Y, at place X of the line.
        SUBROUTINE
StWord  sta STTMP
.c      lda StWords,y
        jsr StPut
        iny
        dec STTMP
        bne .c
        rts

; StPut: character A at place X of the line, if it is in this half; X + 1. Keeps Y.
        SUBROUTINE
StPut   sta STTMP+1
        stx STTMP+2
        txa
        sec
        sbc STTMP+3
        cmp #12
        bcs .s
        tax
        lda STTMP+1
        sta STBUF,x
.s      ldx STTMP+2
        inx
        rts

StRunsL lda STRUNS              ; the runs counted, " RUN" or " RUNS"
        ldx #0
        jsr StNum
        lda STRUNS
        cmp #1
        beq .one
        lda #5
        bne .cnt
.one    lda #4
.cnt    sta t0
        ldy #14
        ldx #3
.c      lda StWords,y
        sta STBUF,x
        iny
        inx
        dec t0
        bne .c
        jmp DrawStr

StRunsR ldx #4                  ; "BEST" and the percent that took the best
.w      lda StWords+19,x
        sta STBUF,x
        dex
        bpl .w
        lda STRUNS
        bne .pct
        lda #"-"
        sta STBUF+7
        jmp DrawStr
.pct    jsr StPct
        ldx #5
        jsr StNum
        lda #"%"
        sta STBUF+8
        jmp DrawStr

StStat  lda STST                ; the status: ready, looking, waiting, taken, done
        cmp #ST_RUN
        beq .run
        lda #0
        ldx STST
        cpx #ST_READY
        beq .rom
        lda #4
        bne .rom
.run    lda #3
        ldx STTAKE
        cpx #$FF
        bne .rom
        lda STARR
        cmp STK
        lda #1
        bcc .rom
        lda #2
.rom    sta t0                  ; 24 a status
        asl
        asl
        asl
        sta mb
        asl
        adc mb
        adc STTMP+3
        adc #<StStatus
        pha
        lda #>StStatus
        adc #0
        tay
        pla
        jmp StRom

StKnobL lda STF                 ; "24 FLATS"
        ldx #<StKnobF
        ldy #>StKnobF
        bne StRow
StKnobR lda STL                 ; "LOOK AT 37%"
        ldx #<StKnobP
        ldy #>StKnobP
StRow   sta t0                  ; row A of 12 characters from (Y, X)
        stx tptr
        sty tptr+1
        asl
        adc t0
        asl
        asl
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      jmp DrawStr
StRom   sta tptr
        sty tptr+1
        jmp DrawStr

; StNum: A as three places, spaces in front, into STBUF from X.
        SUBROUTINE
StNum   ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100                ; carry clear: back once
        sty STBUF,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta STBUF+2,x
        sty STBUF+1,x
        lda STBUF,x             ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta STBUF,x
        lda STBUF+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta STBUF+1,x
.o      rts

; StPct: A = the runs that took the best, in percent, rounded half up.
        SUBROUTINE
StPct   lda STBEST              ; best x 100: x 4, x 32 and x 64
        asl
        sta STTMP
        lda #0
        rol
        sta STTMP+1
        asl STTMP
        rol STTMP+1             ; x 4
        lda STTMP
        sta STTMP+2
        lda STTMP+1
        sta STTMP+3
        ldx #3
.s      asl STTMP
        rol STTMP+1
        dex
        bne .s                  ; x 32
        lda STTMP
        clc
        adc STTMP+2
        sta STTMP+2
        lda STTMP+1
        adc STTMP+3
        sta STTMP+3             ; x 36
        asl STTMP
        rol STTMP+1             ; x 64
        lda STTMP
        clc
        adc STTMP+2
        sta STTMP
        lda STTMP+1
        adc STTMP+3
        sta STTMP+1             ; x 100
        lda #0
        sta STTMP+2             ; the remainder
        ldx #16
.d      asl STTMP
        rol STTMP+1
        rol STTMP+2
        bcs .sub
        lda STTMP+2
        cmp STRUNS
        bcc .n
.sub    lda STTMP+2
        sbc STRUNS              ; carry set either way
        sta STTMP+2
        inc STTMP
.n      dex
        bne .d
        lda STTMP+2             ; round: twice the remainder against the runs
        asl
        bcs .up
        cmp STRUNS
        bcc .o
.up     inc STTMP
.o      lda STTMP
        rts
