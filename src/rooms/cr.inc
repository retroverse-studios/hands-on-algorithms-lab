; Cloakroom. Coats come one at a time, each with a name, and the peg is
; worked out from the name by a hash. How many coats until two names want
; the same peg? With 365 pegs, about 24. docs/rooms/cloakroom.md is the
; spec, and sims/cr_model.py the answer key the test compares this with.
;
; The picture keeps which pegs are taken: a coat is the dots under its peg,
; and PicGet reads one of them back. Every global label starts with Cr.

        include "cr_tab.inc"

CR_T_HANG       = 34            ; a coat: hashed, looked up, drawn: measured 30.4
CR_T_GRID       = 27            ; a row of pegs: measured 25.4
CR_T_SRCH       = 25            ; one earlier coat hashed again, at a clash: measured 22.3
CR_T_TEXT       = 45            ; half a line, built and drawn: measured 42.5

; ================================================================ start and work
        SUBROUTINE
CrInit  lda #0
        sta CRST
        sta CRHLP
        rts

        SUBROUTINE
CrWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx CRST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp CrEnter             ; fire: into the room
.help   lda CRHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda CRHLP
        ldx #HELP_CR
        jsr HelpStep
        inc CRHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .due
        jsr CrInput
        jsr CrClock
.due    lda CRDUE               ; a coat due on the clock comes first
        beq .clr
        TIME_LEFT CR_T_HANG
        bcc .out
        lda #0
        sta CRDUE
        jsr CrHang
.clr    lda CRCLR               ; then clearing, a column a unit
        beq .grid
        TIME_LEFT 16
        bcc .out
        dec CRCLR
        ldx CRCLR
        jsr ClearCol
        jmp .clr
.grid   lda CRGRID              ; then the pegs, a row a unit
        beq .srch
        TIME_LEFT CR_T_GRID
        bcc .out2
        dec CRGRID
        jsr CrGridRow
        jmp .grid
.srch   lda CRSRCH              ; at a clash, whose peg it was
        beq .text
        TIME_LEFT CR_T_SRCH
        bcc .out2
        jsr CrSearch
        jmp .srch
.text   lda CRTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT CR_T_TEXT
        bcc .out2
        jsr CrText
        jmp .text
.out2   rts

; CrEnter: from the help page. The dice are seeded from the frame count.
        SUBROUTINE
CrEnter lda #CR_START_PEGS
        sta CRP
        lda #CR_START_SPEED
        sta CRSPD
        lda frame
        sta CRSEED
        ora #1
        sta CRSEED+1
; CrFresh: no coats, no runs counted, the pegs drawn again.
CrFresh lda #CR_READY
        sta CRST
        lda #0
        sta CRJ
        sta CRRUNS
        sta CRTOT
        sta CRTOT+1
        sta CRSTART
        beq CrClean
; CrNewRun: the step through the names (odd, so none comes twice) and the
; first name, from the dice; the pegs drawn again empty.
CrNewRun
        jsr CrRoll
        ora #1
        sta CRSTEP
        jsr CrRoll
        sta CRNEXT
        sta CRFIRST
        lda #CR_RUN
        sta CRST
        lda #0
        sta CRJ
        inc CRSTART
        ldx CRSPD
        lda CrPeriod,x
        sta CRTCK
CrClean lda #0
        sta CRSRCH
        sta CRDUE
        lda #12
        sta CRCLR
        ldx CRP
        lda CrRows,x
        sta CRGRID
        lda #$FF
        sta CRTXT
        rts

; CrRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
CrRoll  lda CRSEED+1
        lsr
        lda CRSEED
        ror
        eor CRSEED+1
        sta CRSEED+1
        ror
        eor CRSEED
        sta CRSEED
        eor CRSEED+1
        sta CRSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down, then left, then right: as the model.
        SUBROUTINE
CrInput lda btnNew
        and #$01
        beq .nr
        jmp CrFresh
.nr     lda btnNew
        bpl .stick
        lda CRST
        cmp #CR_RUN
        beq .out
        jmp CrNewRun
.stick  lda joyNew
        and #$30
        beq .lr
        ldx CRST
        cpx #CR_RUN
        beq .out
        and #$10
        beq .down
        ldx CRP                 ; up: more pegs
        cpx #3
        bcs .out
        inc CRP
        jmp CrFresh
.down   ldx CRP
        beq .out
        dec CRP
        jmp CrFresh
.lr     lda joyNew
        and #$40
        beq .nl
        lda #0                  ; left: one run
        beq .spd
.nl     lda joyNew
        bpl .out
        lda #1                  ; right: nonstop
.spd    cmp CRSPD
        beq .out
        sta CRSPD
        lda CRTXT
        ora #$80
        sta CRTXT
.out    rts

; CrClock: once a frame, when nothing is left to draw. Hanging: a coat is
; due every CrPeriod frames. After a clash, nonstop: the next run after CR_WAIT.
        SUBROUTINE
CrClock lda CRCLR
        ora CRGRID
        ora CRSRCH
        bne .out
        lda CRST
        cmp #CR_RUN
        beq .run
        cmp #CR_CLASH
        bne .out
        lda CRSPD
        beq .out
        dec CRTCK
        bne .out
        jmp CrNewRun
.run    dec CRTCK
        bne .out
        ldx CRSPD
        lda CrPeriod,x
        sta CRTCK
        lda #1
        sta CRDUE
.out    rts

; ================================================================ the coats
; CrHang: the next coat. Its peg free: drawn. Taken: a clash.
        SUBROUTINE
CrHang  CLICK                   ; a coat hung
        lda CRNEXT
        sta CRLAST
        clc
        adc CRSTEP
        sta CRNEXT
        inc CRJ
        lda CRLAST
        jsr CrHash
        lda CRTMP
        sta CRPEG
        lda CRTMP+1
        sta CRPEG+1
        jsr CrTaken
        bne .clash
        lda CRTXT               ; the coat's line
        ora #$03
        sta CRTXT
        jsr CrPlace
        jmp CrCoat
.clash  BUZZ                    ; two want one peg
        lda #CR_CLASH
        sta CRST
        lda #CR_WAIT
        sta CRTCK
        lda CRRUNS              ; counted, up to 255 runs
        cmp #255
        beq .nt
        inc CRRUNS
        lda CRTOT
        clc
        adc CRJ
        sta CRTOT
        bcc .nt
        inc CRTOT+1
.nt     ldx CRJ                 ; look through the earlier coats for whose it is
        dex
        stx CRSRCH
        lda CRFIRST
        sta CRSN
        lda CRTXT
        ora #$0F                ; the coat's line and the runs
        sta CRTXT
        jsr CrPlace
        jmp CrMark

; CrSearch: one earlier coat, hashed again: on the clash's peg, it is whose.
        SUBROUTINE
CrSearch
        lda CRSN
        jsr CrHash
        lda CRTMP
        cmp CRPEG
        bne .no
        lda CRTMP+1
        cmp CRPEG+1
        bne .no
        lda CRSN
        sta CRWHO
        lda #0
        sta CRSRCH
        lda CRTXT
        ora #$30                ; the status line: whose it is
        sta CRTXT
        rts
.no     lda CRSN
        clc
        adc CRSTEP
        sta CRSN
        dec CRSRCH
        rts

; CrHash: the peg of name A, from 0, in CRTMP (16 bits); its row in
; CRTMP+2 and its place in the row in CRTMP+3. Start at 5381; for each
; letter, times 33 and add the letter; the remainder after dividing by the
; pegs, by taking away the pegs times 1024, 512 ... 1 (tools/make_cr.py).
        SUBROUTINE
CrHash  sta CRNM
        lda #<5381
        sta CRTMP
        lda #>5381
        sta CRTMP+1
        lda CRNM
        lsr
        lsr
        lsr
        lsr
        asl
        tay
        lda CrFirst,y
        jsr CrMix
        lda CrFirst+1,y
        jsr CrMix
        lda CRNM
        and #15
        asl
        tay
        lda CrSecond,y
        jsr CrMix
        lda CrSecond+1,y
        jsr CrMix
        ldx CRP
        ldy CrModAt,x
        ldx #11
.m      lda CRTMP
        cmp CrModLo,y
        lda CRTMP+1
        sbc CrModHi,y
        bcc .n
        sta CRTMP+1
        lda CRTMP
        sbc CrModLo,y
        sta CRTMP
.n      iny
        dex
        bne .m
        lda CRTMP               ; the row and the place: take away 24s
        sta CRTMP+3
        ldx CRTMP+1
        ldy #0
.d      txa
        bne .sub
        lda CRTMP+3
        cmp #24
        bcc .done
.sub    lda CRTMP+3
        sec
        sbc #24
        sta CRTMP+3
        bcs .nb
        dex
.nb     iny
        bne .d
.done   sty CRTMP+2
        rts

; CrMix: the hash so far, in CRTMP, times 33, and letter A added. Keeps Y.
        SUBROUTINE
CrMix   pha
        lda CRTMP
        sta CRTMP+2
        lda CRTMP+1
        sta CRTMP+3
        ldx #5
.s      asl CRTMP+2
        rol CRTMP+3
        dex
        bne .s
        lda CRTMP+2
        clc
        adc CRTMP
        sta CRTMP
        lda CRTMP+3
        adc CRTMP+1
        sta CRTMP+1
        pla
        clc
        adc CRTMP
        sta CRTMP
        bcc .o
        inc CRTMP+1
.o      rts

; CrTaken: not zero if the peg in row CRTMP+2, place CRTMP+3 has a coat:
; the dot at its left, one row under the peg.
        SUBROUTINE
CrTaken lda CRTMP+2
        asl
        adc CRTMP+2
        tay
        iny
        lda CRTMP+3
        lsr
        tax
        jsr PicGet
        sta t0
        lda CRTMP+3
        and #1
        tax
        lda CrMask,x
        and t0
        rts
CrMask  .byte $80, $08

; CrPlace: from row CRTMP+2 and place CRTMP+3, a coat's first dot in
; CRTMP, its last in CRTMP+3, and the peg's row in CRTMP+1.
        SUBROUTINE
CrPlace lda CRTMP+3
        asl
        asl
        sta CRTMP
        clc
        adc #2
        sta CRTMP+3
        lda CRTMP+2
        asl
        adc CRTMP+2
        sta CRTMP+1
        rts

; CrCoat: a coat, 3 dots by 2 rows under its peg. CrMark: at a clash, the
; peg's own row as well, so the peg shows solid.
        SUBROUTINE
CrCoat  lda CRTMP+1
        clc
        adc #1
        jsr .row
        lda CRTMP+1
        clc
        adc #2
.row    ldx CRTMP
        ldy CRTMP+3
        sec
        jmp PicSpan
CrMark  lda CRTMP+1
        jmp .row

; CrGridRow: row CRGRID of empty pegs, a dot each, 24 to a row; the last
; row has what is left. A byte of the picture holds two pegs: $44.
        SUBROUTINE
CrGridRow
        ldx CRP
        lda CrPegsLo,x
        sta CRTMP
        lda CrPegsHi,x
        sta CRTMP+1
        ldy CRGRID
        beq .m
.s      lda CRTMP               ; the pegs from this row on
        sec
        sbc #24
        sta CRTMP
        bcs .n
        dec CRTMP+1
.n      dey
        bne .s
.m      lda CRTMP+1
        bne .full
        lda CRTMP
        cmp #24
        bcc .some
.full   lda #24
.some   sta CRTMP               ; pegs in this row, 1-24
        lda CRGRID
        asl
        adc CRGRID
        sta CRTMP+2             ; its picture row
        lda #0
        sta CRTMP+1             ; the byte
.b      lda CRTMP+1
        asl
        adc #1
        cmp CRTMP
        lda #$44                ; both pegs of the byte
        bcc .put
        lda #$40                ; only the first
.put    ldx CRTMP+1
        ldy CRTMP+2
        jsr PicOr
        inc CRTMP+1
        lda CRTMP+1
        asl
        cmp CRTMP
        bcc .b
        rts

; ================================================================ the text
; CrText: the first half line waiting, built and drawn. 0-1 the coat, 2-3
; the runs, 4-5 the status line, 6-7 the knob line.
        SUBROUTINE
CrText  lda CRTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda CrBitN,x
        and CRTXT
        sta CRTXT
        lda CrTextRow,x
        sta trow
        txa
        and #1
        beq .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #<CRBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda CrPiece+1,x
        pha
        lda CrPiece,x
        pha
        lda #" "                ; a blank half line to build on
        ldx #11
.sp     sta CRBUF,x
        dex
        bpl .sp
        rts

CrPiece .word CrCoatL-1, CrCoatR-1, CrRunsL-1, CrRunsR-1, CrStatL-1, CrStatR-1, CrKnobL-1, CrKnobR-1
CrBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

CrCoatL lda CRJ                 ; "COAT" and the coats hung
        beq CrDraw
        ldy #0
        ldx #0
        lda #5
        jsr CrCopy
        lda CRJ
        ldx #5
        jmp CrNumA

CrCoatR lda CRJ                 ; the last coat's name, and its peg from 1
        beq CrDraw
        lda CRLAST
        ldx #0
        jsr CrName
        ldy #23
        ldx #4
        lda #5
        jsr CrCopy
        lda CRPEG
        clc
        adc #1
        sta CRTMP
        lda CRPEG+1
        adc #0
        sta CRTMP+1
        ldx #9
        jmp CrNum

CrRunsL lda CRRUNS              ; the runs counted, " RUN" or " RUNS"
        ldx #0
        jsr CrNumB
        lda CRRUNS
        cmp #1
        beq .one
        lda #5                  ; " RUNS"
        bne .cnt
.one    lda #4                  ; 1: " RUN"
.cnt    ldy #5
        ldx #3
        jsr CrCopy
CrDraw  jmp DrawStr

CrRunsR ldy #10                 ; "AVERAGE" and the coats a run, rounded
        ldx #0
        lda #8
        jsr CrCopy
        lda CRRUNS
        bne .avg
        lda #"-"
        sta CRBUF+10
        bne CrDraw
.avg    jsr CrAvg
        ldx #8
        jmp CrNum

CrStatL lda CRST
        cmp #CR_CLASH
        bne .roml
        lda CRWHO               ; "LINA HAS IT. FIRE: AGAIN"
        ldx #0
        jsr CrName
        ldy #28
        ldx #4
        lda #8
        jsr CrCopy
        jmp DrawStr
.roml   lda #0
        beq CrStatX
CrStatR lda CRST
        cmp #CR_CLASH
        bne .romr
        ldy #36
        ldx #0
        lda #12
        jsr CrCopy
        jmp DrawStr
.romr   lda #12
CrStatX
        sta t0                  ; 24 a state, from ready
        lda CRST
        sec
        sbc #1
        asl
        asl
        asl
        sta mb
        asl
        adc mb
        adc t0
        adc #<CrStatus
        pha
        lda #>CrStatus
        adc #0
        tay
        pla
        jmp CrRom

CrKnobL ldx CRP                 ; the pegs and " PEGS"
        lda CrPegsLo,x
        sta CRTMP
        lda CrPegsHi,x
        sta CRTMP+1
        ldx #0
        jsr CrNum0
        ldy #18
        ldx #3
        lda #5
        jsr CrCopy
        jmp DrawStr

CrKnobR lda CRSPD               ; the speed's name
        asl
        asl
        sta t0
        asl
        adc t0
        adc #<CrSpeed
        pha
        lda #>CrSpeed
        adc #0
        tay
        pla
CrRom   sta tptr
        sty tptr+1
        jmp DrawStr

; CrCopy: A characters of CrWords from Y into CRBUF from X.
        SUBROUTINE
CrCopy  sta t0
.c      lda CrWords,y
        sta CRBUF,x
        iny
        inx
        dec t0
        bne .c
        rts

; CrName: name A, four letters, into CRBUF from X.
        SUBROUTINE
CrName  pha
        lsr
        lsr
        lsr
        lsr
        asl
        tay
        lda CrFirst,y
        sta CRBUF,x
        lda CrFirst+1,y
        sta CRBUF+1,x
        pla
        and #15
        asl
        tay
        lda CrSecond,y
        sta CRBUF+2,x
        lda CrSecond+1,y
        sta CRBUF+3,x
        rts

; CrNum: CRTMP (16 bits, under 1,000) as three places, spaces in front, into
; CRBUF from X; and drawn. CrNumA: A, the same. CrNumB, CrNum0: not drawn.
        SUBROUTINE
CrNumA  sta CRTMP
        lda #0
        sta CRTMP+1
CrNum   jsr CrNum0
        jmp DrawStr
CrNumB  sta CRTMP
        lda #0
        sta CRTMP+1
CrNum0  ldy #"0"-1
.h      iny
        lda CRTMP
        sec
        sbc #100
        sta CRTMP
        lda CRTMP+1
        sbc #0
        sta CRTMP+1
        bcs .h
        lda CRTMP
        adc #100                ; carry clear: back once
        sty CRBUF,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta CRBUF+2,x
        sty CRBUF+1,x
        lda CRBUF,x             ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta CRBUF,x
        lda CRBUF+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta CRBUF+1,x
.o      rts

; CrAvg: the coats a run, CRTOT / CRRUNS rounded half up, in CRTMP.
        SUBROUTINE
CrAvg   lda CRTOT
        sta CRTMP
        lda CRTOT+1
        sta CRTMP+1
        lda #0
        sta CRTMP+2             ; the remainder
        ldx #16
.d      asl CRTMP
        rol CRTMP+1
        rol CRTMP+2
        bcs .sub
        lda CRTMP+2
        cmp CRRUNS
        bcc .n
.sub    lda CRTMP+2
        sbc CRRUNS              ; carry set either way
        sta CRTMP+2
        inc CRTMP
.n      dex
        bne .d
        lda CRTMP+2             ; round: twice the remainder against the runs
        asl
        bcs .up
        cmp CRRUNS
        bcc .o
.up     inc CRTMP
        bne .o
        inc CRTMP+1
.o      rts
