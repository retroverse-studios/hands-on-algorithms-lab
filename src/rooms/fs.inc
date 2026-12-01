; Fair shuffle. Three cards shuffled ten thousand times two ways: the obvious
; way, which swaps each card with any of the three, and Fisher-Yates, which
; swaps each with one not yet passed. Six bars for each count how often each
; order comes out. docs/rooms/fair-shuffle.md is the spec, and
; sims/fs_model.py the answer key the test compares this with.
;
; One room in the kit's picture: a help page first (FST 0), then the room.
; The shuffling stops for the time left after any draw of the dice, so no
; unit waits on the dice for long: a draw that does not fit is drawn again. Every global label
; starts with Fs: all rooms share one set of names.

        include "fs_tab.inc"

; ================================================================ start and work
        SUBROUTINE
FsInit  lda #0
        sta FST
        sta FHELP
        rts

        SUBROUTINE
FsWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx FST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp FsEnter             ; fire: into the room
.help   lda FHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda FHELP
        ldx #HELP_FS
        jsr HelpStep
        inc FHELP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr FsInput
        jsr FsClock
.clr    lda FCLR                ; clearing first, a column a unit
        beq .fix
        TIME_LEFT 16
        bcc .out
        dec FCLR
        ldx FCLR
        jsr ClearCol
        jmp .clr
.fix    lda FFIX                ; then what is drawn once, a piece a unit
        beq .bars
        TIME_LEFT TEXT_TICKS+2
        bcc .out
        dec FFIX
        ldx FFIX
        jsr FsFixed
        jmp .fix
.bars   lda FBD                 ; then the bars, a row a unit
        beq .text
        TIME_LEFT 21            ; 18.2 measured
        bcc .out2
        jsr FsBar
        jmp .bars
.text   lda FTXT                ; then the numbers
        beq .dice
        TIME_LEFT TEXT_TICKS+2
        bcc .out2
        jsr FsText
        jmp .text
.dice   lda FST                 ; and with what time is left, the shuffling, a roll a unit
        cmp #FS_RUN
        bne .out2
        TIME_LEFT FS_T_DRAW
        bcc .out2
        jsr FsShuffle
        jmp .bars
.out2   rts

; FsEnter: from the help page. The dice from the frame count, as Sorting race's.
        SUBROUTINE
FsEnter lda frame
        eor #$E1
        sta FSEED
        lda frame
        eor #$AC
        sta FSEED+1
        lda #0
        sta FW
        sta FW+1
        sta FSEL
        sta FNB
        jsr FsCursor
; FsClear: nothing counted, and the picture drawn again.
FsClear lda #FS_READY
        sta FST
        lda #0
        sta FT
        sta FT+1
        sta FBD
        sta FSTEP
        ldx #11
.c      sta FCL,x
        sta FCH,x
        sta FH,x
        dex
        bpl .c
        jsr FsDeck
        lda #12
        sta FCLR
        lda #FS_NFIX
        sta FFIX
        lda #$1F
        sta FTXT
        lda #FS_REFRESH
        sta FREF
; FsQuiet: the riffle stopped.
FsQuiet lda #0
        sta FSND
        sta AUDV0
        rts

; FsDeck: the three cards in order.
        SUBROUTINE
FsDeck  ldx #2
.d      txa
        sta FD,x
        dex
        bpl .d
        rts

; FsCursor: the cursor under the chosen order's label.
        SUBROUTINE
FsCursor
        lda FSEL
        asl
        asl
        asl
        asl
        clc
        adc #FS_CUR_DX
        ldy #FS_CUR_ROW
        jmp SetCursor

; ================================================================ the controls
; RESET first, then fire, then left, then right: as the model.
        SUBROUTINE
FsInput lda btnNew
        and #$01
        beq .nr
        jmp FsClear
.nr     lda btnNew
        bpl .stick
        lda FST                 ; fire
        cmp #FS_RUN
        bne .nrun
        lda #FS_PAUSED          ; pause, and show the numbers as they stand
        sta FST
        lda FTXT
        ora #$1D
        sta FTXT
        jmp FsQuiet
.nrun   cmp #FS_DONE
        bne .go
        jsr FsClear             ; after ten thousand: count again
.go     lda #FS_RUN
        sta FST
        lda FTXT
        ora #$10
        sta FTXT
        rts
.stick  lda joyNew
        and #$40                ; left first, as the model
        beq .nl
        ldx FSEL
        dex
        bpl .set
        ldx #5
        bne .set
.nl     lda joyNew
        bpl .out                ; bit 7: right
        ldx FSEL
        inx
        cpx #6
        bcc .set
        ldx #0
.set    stx FSEL
        lda FTXT
        ora #$0E                ; the order's name and its two counts
        sta FTXT
        jmp FsCursor
.out    rts

; FsClock: once a frame. While shuffling, the numbers are drawn again every
; FS_REFRESH frames, each time with a short burst of noise, a riffle.
        SUBROUTINE
FsClock lda FSND
        beq .run
        dec FSND
        bne .run
        lda #0                  ; the burst is over
        sta AUDV0
.run    lda FST
        cmp #FS_RUN
        bne .out
        dec FREF
        bne .out
        lda #FS_REFRESH
        sta FREF
        lda FTXT
        ora #$0D
        sta FTXT
        lda #FS_NOISE_C
        sta AUDC0
        lda #FS_NOISE_F
        sta AUDF0
        lda #FS_NOISE_V
        sta AUDV0
        lda #FS_NOISE_N
        sta FSND
.out    rts

; ================================================================ the dice
; FsRoll: Sorting race's xorshift, plus the high byte of a Weyl count stepped
; by $9E37 each roll. A: the roll.
        SUBROUTINE
FsRoll  lda FSEED+1
        lsr
        lda FSEED
        ror
        eor FSEED+1
        sta FSEED+1
        ror
        eor FSEED
        sta FSEED
        eor FSEED+1
        sta FSEED+1
        sta t0
        clc
        lda FW
        adc #FS_STEP_LO
        sta FW
        lda FW+1
        adc #FS_STEP_HI
        sta FW+1
        clc
        adc t0
        rts

; FsShuffle: shuffle while there is time, a draw at a time. A draw is two
; bits of a roll, four to a roll. One that is too big is thrown away and the
; next drawn. After the obvious way's third swap, the order it came out in is
; kept and the cards put back; after Fisher-Yates's second, both are counted.
; Called with FS_T_DRAW ticks left; it stops when there are fewer, and where
; it stopped, in the middle of a pair or not, is where the next goes on.
FS_T_DRAW = 9                   ; the longest draw, at the end of a pair: 6.9 ticks measured
        SUBROUTINE
FsShuffle
.draw   ldx FNB
        bne .have
        jsr FsRoll
        sta FBITS
        ldx #4
.have   dex
        stx FNB
        lda FBITS
        lsr FBITS
        lsr FBITS
        ldx FSTEP
        and FsMaskS,x
        cmp FsMaxS,x
        beq .ok
        bcs .next               ; too big: draw again
.ok     tay                     ; swap card FsCardI with card A
        lda FsCardI,x
        tax
        lda FD,x
        sta t0
        lda FD,y
        sta FD,x
        lda t0
        sta FD,y
        ldx FSTEP
        cpx #2
        bne .n2
        jsr FsOrder             ; the obvious way is done
        sta FOBV
        jsr FsDeck
        inc FSTEP
        bne .next
.n2     cpx #4
        beq .pair
        inc FSTEP
.next   TIME_LEFT FS_T_DRAW
        bcs .draw
        rts
.pair   jsr FsOrder             ; Fisher-Yates is done: count them both
        clc
        adc #6
        tax
        jsr FsCount
        ldx FOBV
        jsr FsCount
        jsr FsDeck
        lda #0
        sta FSTEP
        inc FT
        bne .t
        inc FT+1
.t      lda FT
        cmp #<FS_RUNS
        bne .more
        lda FT+1
        cmp #>FS_RUNS
        bne .more
        lda #FS_DONE            ; ten thousand: stop, and show where it ended
        sta FST
        lda FTXT
        ora #$1D
        sta FTXT
        jmp FsQuiet
.more   lda FBD                 ; a bar to grow: back to the work loop, which grows it first
        beq .next
        rts

; FsOrder: A = the order the cards are in, 0-5, from the first two.
        SUBROUTINE
FsOrder lda FD
        asl
        adc FD                  ; carry clear: FD is 0-2
        adc FD+1
        tax
        lda FsOrd,x
        rts

; FsCount: one more for bar X. If that makes it a row taller, it is to be drawn.
        SUBROUTINE
FsCount inc FCL,x
        bne .h
        inc FCH,x
.h      jsr FsHeight
        cmp FH,x
        beq .out
        sta FBD
.out    rts

; FsHeight: A = the rows bar X's count earns: count x 5 / 512, at most FS_BAR_MAX. X is kept.
        SUBROUTINE
FsHeight
        lda FCL,x
        sta t0
        lda FCH,x
        sta mb
        asl t0
        rol mb
        asl t0
        rol mb
        lda t0
        clc
        adc FCL,x
        lda mb
        adc FCH,x
        lsr
        cmp #FS_BAR_MAX+1
        bcc .ok
        lda #FS_BAR_MAX
.ok     rts

; ================================================================ the picture
; FsBar: the first bar shorter than its count grows a row. None: nothing to do.
        SUBROUTINE
FsBar   ldx #11
.l      jsr FsHeight
        cmp FH,x
        beq .next
        bcs .grow
.next   dex
        bpl .l
        lda #0
        sta FBD
        rts
.grow   inc FH,x
        lda FH,x
        cpx #6
        bcs .fy
        eor #$FF                ; the obvious way's bars grow up: row FS_OBV_BASE - h
        sec
        adc #FS_OBV_BASE
        bne .row
.fy     clc                     ; Fisher-Yates's grow down: row FS_FY_BASE + h
        adc #FS_FY_BASE
        dex
        dex
        dex
        dex
        dex
        dex
.row    sta mb                  ; the row
        txa
        asl
        sta FTMP                ; the bar's first column of bytes
        tax
        ldy mb
        lda #$FF
        jsr PicOr
        ldx FTMP
        inx
        ldy mb
        lda #$E0
        jmp PicOr

; FsFixed: piece X of what is drawn once: text, or a dotted line at a fair share.
        SUBROUTINE
FsFixed cpx #6
        beq FsWord6
        cpx #9
        bcc FsPiece
        lda #FS_OBV_BASE-FS_FAIR
        cpx #9
        beq .line
        lda #FS_FY_BASE+FS_FAIR
.line   sta FTMP+1
        ldx #11
.d      stx FTMP
        ldy FTMP+1
        lda #$AA
        jsr PicOr
        ldx FTMP
        dex
        bpl .d
        rts

; FsPiece: piece X of the text: its row, column, length and characters.
        SUBROUTINE
FsPiece lda FsPLo,x
        sta tptr
        lda FsPHi,x
        sta tptr+1
FsPut   lda FsPRow,x
        sta trow
        lda FsPCol,x
        sta tcol
        lda FsPLen,x
        sta tlen
        jmp DrawStr

; FsWord6: the state's word at the front of the status line.
        SUBROUTINE
FsWord6 lda FST
        sec
        sbc #1
        asl
        sta t0
        asl
        asl
        adc t0                  ; x 10
        adc #<FsWord
        sta tptr
        lda #>FsWord
        adc #0
        sta tptr+1
        ldx #6
        jmp FsPut

; FsText: the first changing piece waiting, and its bit taken away.
        SUBROUTINE
FsText  lda FTXT
        and #$10
        beq .num
        lda FTXT                ; the state's word
        and #$EF
        sta FTXT
        jmp FsWord6
.num    lda FTXT
        lsr
        bcc .n0
        lda FTXT                ; the shuffles done
        and #$FE
        sta FTXT
        lda FT
        sta FTMP
        lda FT+1
        sta FTMP+1
        jsr FsDec
        ldx #9
        bne FsPiece
.n0     lsr
        bcc .n1
        lda FTXT                ; the chosen order's name
        and #$FD
        sta FTXT
        lda FSEL
        asl
        asl
        sta t0
        asl
        adc t0                  ; x 12
        adc #<FsKnob
        sta tptr
        lda #>FsKnob
        adc #0
        sta tptr+1
        ldx #10
        bne FsPut
.n1     lsr
        bcc .n2
        lda FTXT                ; its count the obvious way
        and #$FB
        sta FTXT
        ldx FSEL
        ldy #11
        bne .count
.n2     lda FTXT                ; and Fisher-Yates's
        and #$F7
        sta FTXT
        lda FSEL
        clc
        adc #6
        tax
        ldy #12
.count  lda FCL,x
        sta FTMP
        lda FCH,x
        sta FTMP+1
        sty mb
        jsr FsDec
        ldx mb
        jmp FsPiece

; FsDec: FTMP as five places in FBUF, spaces for the zeros in front, and a
; space after. FTMP is used up.
        SUBROUTINE
FsDec   ldx #0
.p      ldy #"0"
.s      lda FTMP
        sec
        sbc FsPowLo,x
        sta t0
        lda FTMP+1
        sbc FsPowHi,x
        bcc .d
        sta FTMP+1
        lda t0
        sta FTMP
        iny
        bne .s
.d      sty FBUF,x
        inx
        cpx #4
        bne .p
        lda FTMP
        ora #"0"
        sta FBUF+4
        lda #" "
        sta FBUF+5
        ldx #0
.b      lda FBUF,x
        cmp #"0"
        bne .out
        lda #" "
        sta FBUF,x
        inx
        cpx #4
        bne .b
.out    rts

FsPowLo .byte <10000, <1000, <100, <10
FsPowHi .byte >10000, >1000, >100, >10
