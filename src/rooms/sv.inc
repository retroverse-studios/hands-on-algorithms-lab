; The sieve. Eratosthenes's: the numbers in rows; the first not crossed out
; is prime, and its multiples are crossed out from its square; again, until
; a prime's square is past the last number, when the rest are prime. The
; picture is the sieve: a number's two top dots are lit until it is crossed
; out, and a prime found has the two under them lit too.
; docs/rooms/the-sieve.md is the spec, and sims/sv_model.py the answer key
; the test compares this with. Every global label starts with Sv. Its help
; page is in this slice (decision 25).

        include "sv_tab.inc"
        include "help_sv.inc"

SV_T_GRID       = 28            ; five numbers drawn: measured 25.4
SV_T_FIND       = 33            ; four numbers looked at, or a prime found and its square placed: 29.4
SV_T_CROSS      = 24            ; four multiples crossed out: 21.1
SV_T_REST       = 25            ; four numbers of the rest marked: 22.5
SV_T_TEXT       = 42            ; half a line, built and drawn: 39.4

SvBit   .byte 1, 2, 4

; ================================================================ start and work
        SUBROUTINE
SvInit  lda #0
        sta SVST
        sta SVHLP
        rts

        SUBROUTINE
SvWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx SVST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp SvEnter             ; fire: into the room
.help   lda SVHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda SVHLP
        ldx #<HelpSv
        ldy #>HelpSv
        jsr HelpHere
        inc SVHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr SvInput
        jsr SvClock
.clr    lda SVCLR               ; clearing, a column a unit
        beq .ph
        TIME_LEFT 16
        bcc .out
        dec SVCLR
        ldx SVCLR
        jsr ClearCol
        jmp .clr
.ph     ldx SVPH
        beq .text
        dex
        bne .f
        TIME_LEFT SV_T_GRID     ; 1: the numbers drawn
        bcc .out2
        jsr SvGrid
        jmp .ph
.f      dex
        bne .x
        TIME_LEFT SV_T_FIND     ; 2: the next prime
        bcc .out2
        jsr SvFind
        jmp .ph
.x      dex
        bne .r
        TIME_LEFT SV_T_CROSS    ; 3: its multiples crossed out
        bcc .out2
        jsr SvCross
        jmp .ph
.r      TIME_LEFT SV_T_REST     ; 4: the rest prime
        bcc .out2
        jsr SvRest
        jmp .ph
.text   lda SVTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT SV_T_TEXT
        bcc .out2
        jsr SvText
        jmp .text
.out2   rts

; SvEnter: from the help page: rows of six.
        SUBROUTINE
SvEnter lda #SV_START_W
        sta SVW
; SvStart: these rows, ready. SvFresh: and the state left as it is: the
; picture cleared and the numbers drawn again, from 2.
SvStart lda #SV_READY
        sta SVST
SvFresh ldx SVW
        lda SvNLo,x
        sta SVN
        lda SvNHi,x
        sta SVN+1
        lda #1
        sta SVPH
        sta SVKC
        lda #2
        sta SVK
        lda #0
        sta SVK+1
        sta SVKR
        sta SVP
        sta SVCNT
        lda #12
        sta SVCLR
        lda #SV_STEP
        sta SVTCK
        lda #7
        sta SVTXT
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
SvInput lda btnNew
        and #$01
        beq .nr
        jmp SvStart
.nr     lda btnNew
        bpl .stick
        lda SVST
        cmp #SV_DONE
        beq .new
        cmp #SV_RUN
        beq .pause
        lda #SV_RUN             ; ready or paused: go
        bne .set
.pause  lda #SV_PAUSED
.set    sta SVST
        lda SVTXT
        ora #$02                ; the status line
        sta SVTXT
        rts
.new    jsr SvFresh             ; done: sieve again
        lda #SV_RUN
        sta SVST
        rts
.stick  lda joyNew
        and #$30
        beq .out
        ldx SVST                ; only when ready or done
        cpx #SV_READY
        beq .ok
        cpx #SV_DONE
        bne .out
.ok     and #$10
        beq .down
        ldx SVW                 ; up: longer rows
        cpx #SV_NW-1
        bcs .out
        inc SVW
        jmp SvStart
.down   ldx SVW
        beq .out
        dec SVW
        jmp SvStart
.out    rts

; SvClock: once a frame while sieving and nothing is left to do: the next
; prime looked for every SV_STEP frames, from the number after the last.
        SUBROUTINE
SvClock lda SVST
        cmp #SV_RUN
        bne .out
        lda SVCLR
        ora SVPH
        bne .out
        dec SVTCK
        bne .out
        lda #SV_STEP
        sta SVTCK
        lda #2
        sta SVPH
        lda SVP                 ; from the number after it: its place is the prime's
        bne .p
        lda #1                  ; the first time, from 2
.p      sta SVK
        ldx #0
        stx SVK+1
        stx SVKR
        inc SVK
        ldx SVW
.d      cmp SvW,x               ; its row and column: divided by the row's width
        bcc .s
        sbc SvW,x
        inc SVKR
        bne .d
.s      sta SVKC
.out    rts

; ================================================================ the numbers
; SvXY: the number SVK's first dot: X its column, Y its row. Uses SVTMP.
        SUBROUTINE
SvXY    ldy SVW
        lda SVKC
        sta SVTMP
        asl
        adc SVTMP
        adc SvX0,y
        tax
        lda SVKR
        asl
        tay
        rts

; SvLit: the dot at column X, row Y: Z clear if it is lit. Uses SVTMP+2, +3.
        SUBROUTINE
SvLit   stx SVTMP+3
        txa
        lsr
        lsr
        lsr
        tax
        jsr PicGet
        sta SVTMP+2
        lda SVTMP+3
        and #7
        tay
        lda BitMask,y
        and SVTMP+2
        rts

; SvNext: the number after SVK, and its place.
        SUBROUTINE
SvNext  inc SVK
        bne .c
        inc SVK+1
.c      inc SVKC
        ldx SVW
        lda SVKC
        cmp SvW,x
        bne .o
        lda #0
        sta SVKC
        inc SVKR
.o      rts

; SvPast: carry clear if SVK is past the last number.
SvPast  lda SVN
        cmp SVK
        lda SVN+1
        sbc SVK+1
        rts

; SvMark: SVK is prime: the two dots under its top two lit, and counted.
        SUBROUTINE
SvMark  jsr SvXY
        iny
        stx SVTMP
        tya
        ldy SVTMP
        iny
        sec
        jsr PicSpan
        inc SVCNT
        lda SVTXT
        ora #$01                ; the count
        sta SVTXT
        rts

; SvGrid: five numbers drawn, their two top dots.
        SUBROUTINE
SvGrid  lda #5
        sta SVTMP+1
.c      jsr SvXY
        stx SVTMP
        tya
        ldy SVTMP
        iny
        sec
        jsr PicSpan
        jsr SvNext
        jsr SvPast
        bcc .end
        dec SVTMP+1
        bne .c
        rts
.end    lda #0
        sta SVPH
        rts

; SvFind: up to four numbers looked at for the first still lit: prime. If
; its square is past the last number, the rest are prime; if not, its
; multiples are crossed out from its square.
        SUBROUTINE
SvFind  lda #4
        sta SVTMP+1
.c      jsr SvXY
        jsr SvLit
        bne .found
        jsr SvNext
        dec SVTMP+1
        bne .c
        rts
.found  lda SVK
        sta SVP
        jsr SvMark
        NOTE 10                 ; a prime
        lda SVTXT
        ora #$02                ; the status line
        sta SVTXT
        lda SVP                 ; its square
        sta SVTMP+2
        tax
        lda #0
        sta SVTMP
        sta SVTMP+1
.a      lda SVTMP
        clc
        adc SVTMP+2
        sta SVTMP
        bcc .n
        inc SVTMP+1
.n      dex
        bne .a
        lda SVN                 ; past the last number?
        cmp SVTMP
        lda SVN+1
        sbc SVTMP+1
        bcs .cross
        lda #4                  ; the rest are prime, from the next
        sta SVPH
        jmp SvNext
.cross  lda SVTMP               ; cross out from the square
        sta SVK
        lda SVTMP+1
        sta SVK+1
        lda SVTMP               ; its place: the square less one, divided by the width
        sec
        sbc #1
        sta SVTMP
        bcs .w
        dec SVTMP+1
.w      ldx SVW
        lda SvW,x
        sta SVTMP+3
        lda #0
        ldy #16
.d      asl SVTMP
        rol SVTMP+1
        rol
        cmp SVTMP+3
        bcc .z
        sbc SVTMP+3
        inc SVTMP
.z      dey
        bne .d
        sta SVKC
        lda SVTMP
        sta SVKR
        lda #3
        sta SVPH
        rts

; SvCross: up to four multiples of SVP crossed out: their top dots put out.
        SUBROUTINE
SvCross lda #4
        sta SVTMP+1
.c      jsr SvXY
        stx SVTMP
        tya
        ldy SVTMP
        iny
        clc
        jsr PicSpan
        lda SVK                 ; the next multiple
        clc
        adc SVP
        sta SVK
        bcc .h
        inc SVK+1
.h      ldx SVW
        lda SVKC
        clc
        adc SVP
.w      cmp SvW,x
        bcc .s
        sbc SvW,x
        inc SVKR
        bne .w
.s      sta SVKC
        jsr SvPast
        bcc .end
        dec SVTMP+1
        bne .c
        rts
.end    lda #0
        sta SVPH
        rts

; SvRest: up to four numbers past the last prime crossed out: each still
; lit is prime. At the last number, done.
        SUBROUTINE
SvRest  lda #4
        sta SVTMP+1
.c      jsr SvXY
        jsr SvLit
        beq .n
        jsr SvMark
.n      jsr SvNext
        jsr SvPast
        bcc .end
        dec SVTMP+1
        bne .c
        rts
.end    CHIME
        lda #0
        sta SVPH
        lda #SV_DONE
        sta SVST
        lda SVTXT
        ora #$02                ; the status line
        sta SVTXT
        rts

; ================================================================ the text
; SvText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0 the count, 1 status, 2 knob.
        SUBROUTINE
SvText  lda SVTXT
        bpl .new
        and #$7F
        sta SVTXT
        lda #12
        ldy #<(SVLINE+12)
        bne .draw
.new    ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx SVLN
        lda SvBit,x
        eor #$FF
        and SVTXT
        ora #$80
        sta SVTXT
        jsr .push
        lda #0
        ldy #<SVLINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx SVLN
        lda SvRow,x
        sta trow
        jmp DrawStr
.push   lda SVLN                ; to the line's builder, which returns to .hit
        asl
        tax
        lda SvBuild+1,x
        pha
        lda SvBuild,x
        pha
        rts

SvBuild .word SvBCount-1, SvBStatus-1, SvBKnob-1

SvBCount
        lda #SV_L_COUNT
        jsr SvTpl
        ldx #6
        jsr SvNumN
        lda SVCNT
        ldx #18
        jmp SvNumA

        SUBROUTINE
SvBStatus
        lda SVST
        cmp #SV_DONE
        bne .r
        lda #SV_L_DONE
        jsr SvTpl
        ldx SVW
        lda SvW,x
        ldx #7
        jmp SvNumA
.r      cmp #SV_RUN
        bne .o
        lda SVP
        bne .p
        lda #SV_L_START
        jmp SvTpl
.p      lda SVPH
        cmp #4
        beq .rest
        lda #SV_L_CROSS
        jsr SvTpl
        lda SVP
        ldx #16
        jmp SvNumA
.rest   lda #SV_L_REST          ; "29X29 > 780: REST PRIME"
        jsr SvTpl
        lda SVP
        ldx #0
.t      cmp #10
        bcc .u
        sbc #10
        inx
        bne .t
.u      ora #"0"
        sta SVLINE+1
        sta SVLINE+4
        txa
        ora #"0"
        sta SVLINE
        sta SVLINE+3
        ldx #8
        jmp SvNumN
.o      cmp #SV_READY
        bne .q
        lda #SV_L_READY
        jmp SvTpl
.q      lda #SV_L_PAUSED
        jmp SvTpl

SvBKnob lda #SV_L_KNOB
        jsr SvTpl
        ldx SVW
        lda SvW,x
        ldx #16
        jmp SvNumA

; SvTpl: line A of the model's, into SVLINE.
        SUBROUTINE
SvTpl   tax
        lda SvTplLo,x
        sta SVTMP+2
        lda SvTplHi,x
        sta SVTMP+3
        ldy #23
.c      lda (SVTMP+2),y
        sta SVLINE,y
        dey
        bpl .c
        rts

; SvNumN: the last number, SVN, as three places into SVLINE from X.
; SvNumA: A, the same. SvNum: SVTMP (16 bits, under 1,000).
        SUBROUTINE
SvNumN  lda SVN
        sta SVTMP
        lda SVN+1
        sta SVTMP+1
        jmp SvNum
SvNumA  sta SVTMP
        lda #0
        sta SVTMP+1
SvNum   ldy #"0"-1
.h      iny
        lda SVTMP
        sec
        sbc #100
        sta SVTMP
        lda SVTMP+1
        sbc #0
        sta SVTMP+1
        bcs .h
        lda SVTMP
        adc #100                ; carry clear: back once
        sty SVLINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta SVLINE+2,x
        sty SVLINE+1,x
        lda SVLINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta SVLINE,x
        lda SVLINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta SVLINE+1,x
.o      rts
