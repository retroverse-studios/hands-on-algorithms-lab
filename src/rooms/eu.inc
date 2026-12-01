; Euclid's tiles. A floor, EUA dots across and EUB down, set with the stick.
; Fire cuts off the biggest square that fits, again and again, a line at a
; time, until what is left is a square: the biggest tile that fits both
; lengths, their greatest common divisor. Each of Euclid's steps cuts as
; many squares of one size as fit. docs/rooms/euclids-tiles.md is the spec,
; and sims/eu_model.py the answer key the test compares this with. Every
; global label starts with Eu. Its help page is in this slice (decision 25).

        include "eu_tab.inc"
        include "help_eu.inc"

EU_T_OUT        = 26            ; a side of the floor: measured 23.6, the floor 56 down
EU_T_CUT        = 28            ; a cut, and the next step: 25.4
EU_T_GRID       = 21            ; eight corners of the tiles: 18.6
EU_T_TEXT       = 41            ; half a line, built and drawn: 38.9

EuBit   .byte 1, 2, 4
EuStr
EuSq    .byte " SQUARE", 0
EuS     .byte "S", 0
EuOf    .byte " OF ", 0
EuBy    .byte " BY ", 0
EuFit   .byte " TILES FIT BOTH", 0

; ================================================================ start and work
        SUBROUTINE
EuInit  lda #0
        sta EUST
        sta EUHLP
        rts

        SUBROUTINE
EuWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx EUST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp EuEnter             ; fire: into the room
.help   lda EUHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda EUHLP
        ldx #<HelpEu
        ldy #>HelpEu
        jsr HelpHere
        inc EUHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr EuInput
        jsr EuClock
.clr    lda EUCLR               ; clearing, a column a unit
        beq .ph
        TIME_LEFT 16
        bcc .out
        dec EUCLR
        ldx EUCLR
        jsr ClearCol
        jmp .clr
.ph     ldx EUPH
        beq .cut
        dex
        bne .g
        TIME_LEFT EU_T_OUT      ; the floor's outline, a side a unit
        bcc .out
        jsr EuSide
        jmp .ph
.g      TIME_LEFT EU_T_GRID     ; the tiles' corners
        bcc .out2
        jsr EuGrid
        jmp .ph
.cut    lda EUCUT               ; a cut
        beq .text
        TIME_LEFT EU_T_CUT
        bcc .out2
        jsr EuCut
        jmp .ph
.text   lda EUTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT EU_T_TEXT
        bcc .out2
        jsr EuText
        jmp .text
.out2   rts

; EuEnter: from the help page. EuReset: RESET's floor, ready.
        SUBROUTINE
EuEnter
EuReset lda #EU_A0
        sta EUA
        lda #EU_B0
        sta EUB
; EuStart: this floor, ready. EuFresh: and the state left as it is: the
; picture cleared, the outline drawn again, nothing cut, the first step.
EuStart lda #EU_READY
        sta EUST
EuFresh lda #0
        sta EUX
        sta EUY
        sta EUK
        sta EUC
        sta EUCUT
        lda EUA
        sta EUW
        lda EUB
        sta EUH
        lda #1
        sta EUPH
        lda #4
        sta EUPART
        lda #12
        sta EUCLR
        lda #EU_STEP
        sta EUTCK
        lda #7
        sta EUTXT               ; and the first step, which the count shows
; EuBegin: the next of Euclid's steps: its squares' side, the shorter way
; of what is left, and how many fit along the longer.
        SUBROUTINE
EuBegin inc EUK
        lda EUW
        cmp EUH
        bcc .down
        lda EUH                 ; across is the longer: squares of the height
        sta EUS
        lda EUW
        bcs .q
.down   lda EUW
        sta EUS
        lda EUH
.q      ldx #0
.d      cmp EUS
        bcc .o
        sbc EUS
        inx
        bne .d
.o      stx EUQ
        rts

; ================================================================ the controls
; RESET first, then fire, then the stick, pushed or held: as the model.
        SUBROUTINE
EuInput lda btnNew
        and #$01
        beq .nr
        jmp EuReset
.nr     lda btnNew
        bpl .stick
        lda EUST
        cmp #EU_DONE
        beq .again
        cmp #EU_RUN
        beq .pause
        lda #EU_RUN             ; ready or paused: cut
        bne .set
.pause  lda #EU_PAUSED
.set    sta EUST
        lda EUTXT
        ora #$03                ; the count and the status
        sta EUTXT
        rts
.again  jsr EuFresh             ; done: the same floor again, and cut
        lda #EU_RUN
        sta EUST
        rts
.stick  lda EUST                ; only when ready or done
        cmp #EU_READY
        beq .ok
        cmp #EU_DONE
        bne .out
.ok     lda joyNew
        and #$F0
        beq .held
        ldx #EU_REP1
        stx EUREP
        bne EuAct
.held   lda joy
        and #$F0
        beq .out
        dec EUREP
        bne .out
        ldx #EU_REP
        stx EUREP
        jmp EuAct
.out    rts

; EuAct: the stick, A its bits: the first way pushed, right, left, down,
; up, makes the floor a dot bigger or smaller; ready.
        SUBROUTINE
EuAct   asl
        bcc .l
        lda EUA                 ; right
        cmp #EU_AMAX
        bcs .s
        inc EUA
        bcc .s
.l      asl
        bcc .d
        lda EUA                 ; left
        cmp #EU_AMIN+1
        bcc .s
        dec EUA
        bcs .s
.d      asl
        bcc .u
        lda EUB                 ; down
        cmp #EU_BMAX
        bcs .s
        inc EUB
        bcc .s
.u      lda EUB                 ; up
        cmp #EU_BMIN+1
        bcc .s
        dec EUB
.s      jmp EuStart

; EuClock: once a frame while cutting and nothing is left to draw: a cut
; every EU_STEP frames.
        SUBROUTINE
EuClock lda EUST
        cmp #EU_RUN
        bne .out
        lda EUCLR
        ora EUPH
        ora EUCUT
        bne .out
        dec EUTCK
        bne .out
        lda #EU_STEP
        sta EUTCK
        lda #1
        sta EUCUT
.out    rts

; ================================================================ the floor
; EuSide: side EUPART - 1 of the floor's outline: 3 the top, 2 the
; bottom, 1 the left, 0 the right.
        SUBROUTINE
EuSide  dec EUPART
        lda EUPART
        cmp #2
        bcc .v
        bne .t
        lda #EU_Y0              ; the bottom
        clc
        adc EUB
        bne .h
.t      lda #EU_Y0              ; the top
.h      ldx #EU_X0
        pha
        lda #EU_X0
        clc
        adc EUA
        tay
        pla
        sec
        jsr PicSpan
        jmp .end
.v      tax                     ; 1 the left, 0 the right
        beq .r
        ldx #EU_X0
        bne .p
.r      lda #EU_X0
        clc
        adc EUA
        tax
.p      lda #EU_Y0
        clc
        adc EUB
        tay
        lda #EU_Y0
        jsr PicVert
.end    lda EUPART
        bne .o
        sta EUPH                ; the outline done
.o      rts

; EuCut: what is left a square: done. If not, the biggest square cut off,
; a line down or across; if what is left has turned the other way, the
; next step.
        SUBROUTINE
EuCut   lda #0
        sta EUCUT
        lda EUW
        cmp EUH
        bne .cut
        CHIME
        lda #EU_DONE            ; a square: the tile
        sta EUST
        lda EUTXT
        ora #$02
        sta EUTXT
        lda EUW
        cmp #EU_GRID
        bcc .o
        lda #0                  ; big enough to show: its corners
        sta EUGI
        sta EUGJ
        lda #2
        sta EUPH
.o      rts
.cut    bcc .across
        lda #EU_X0              ; wider: a line down at its left plus its height
        clc
        adc EUX
        adc EUH
        tax
        lda #EU_Y0
        clc
        adc EUY
        sta EUTMP
        adc EUH
        tay
        lda EUTMP
        jsr PicVert
        lda EUX
        clc
        adc EUH
        sta EUX
        lda EUW
        sec
        sbc EUH
        sta EUW
        cmp EUH                 ; now taller?
        bcs .n
        bcc .new
.across lda #EU_Y0              ; taller: a line across at its top plus its width
        clc
        adc EUY
        adc EUW
        sta EUTMP
        lda #EU_X0
        clc
        adc EUX
        tax
        adc EUW
        tay
        lda EUTMP
        sec
        jsr PicSpan
        lda EUY
        clc
        adc EUW
        sta EUY
        lda EUH
        sec
        sbc EUW
        sta EUH
        cmp EUW                 ; now wider?
        bcs .n
.new    jsr EuBegin
.n      CLICK                   ; a square cut
        inc EUC
        lda EUTXT
        ora #$03                ; the count and the status
        sta EUTXT
        rts

; EuGrid: eight of the tiles' corners lit, every EUW dots across and down.
        SUBROUTINE
EuGrid  lda #8
        sta EUTMP+3
.c      lda #EU_X0
        clc
        adc EUGI
        tax
        lda #EU_Y0
        clc
        adc EUGJ
        tay
        jsr Plot
        lda EUGI                ; the next across, or the next row
        clc
        adc EUW
        sta EUGI
        cmp EUA
        beq .k
        bcc .k
        lda #0
        sta EUGI
        lda EUGJ
        clc
        adc EUW
        sta EUGJ
        cmp EUB
        beq .k
        bcc .k
        lda #0                  ; every corner
        sta EUPH
        rts
.k      dec EUTMP+3
        bne .c
        rts

; ================================================================ the text
; EuText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0 the count, 1 status, 2 knob.
        SUBROUTINE
EuText  lda EUTXT
        bpl .new
        and #$7F
        sta EUTXT
        lda #12
        ldy #<(EULINE+12)
        bne .draw
.new    ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx EULN
        lda EuBit,x
        eor #$FF
        and EUTXT
        ora #$80
        sta EUTXT
        jsr .push
        lda #0
        ldy #<EULINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx EULN
        lda EuRow,x
        sta trow
        jmp DrawStr
.push   lda EULN                ; to the line's builder, which returns to .hit
        asl
        tax
        lda EuBuild+1,x
        pha
        lda EuBuild,x
        pha
        rts

EuBuild .word EuBCount-1, EuBStatus-1, EuBKnob-1

EuBCount
        lda #EU_L_COUNT
        jsr EuTpl
        lda EUA
        ldx #5
        jsr EuNumA
        lda EUB
        ldx #11
        jsr EuNumA
        lda EUK
        ldx #21
        jmp EuNumA

        SUBROUTINE
EuBStatus
        lda EUST
        cmp #EU_RUN
        beq .run
        cmp #EU_DONE
        beq .done
        cmp #EU_READY
        bne .p
        lda #EU_L_READY
        jmp EuTpl
.p      lda #EU_L_PAUSED
        jmp EuTpl
.done   lda EUW                 ; the tile
        cmp #2
        bcs .t
        lda #EU_L_ONE
        jmp EuTpl
.t      jsr EuBlank
        lda EUW                 ; "12 BY 12 TILES FIT BOTH"
        jsr EuDig
        ldx #EuBy-EuStr
        jsr EuApp
        lda EUW
        jsr EuDig
        ldx #EuFit-EuStr
        jmp EuApp
.run    jsr EuBlank             ; "2 SQUARES OF 36"
        lda EUQ
        jsr EuDig
        ldx #EuSq-EuStr
        jsr EuApp
        lda EUQ
        cmp #2
        bcc .one
        ldx #EuS-EuStr
        jsr EuApp
.one    ldx #EuOf-EuStr
        jsr EuApp
        lda EUS
        jmp EuDig

EuBKnob lda #EU_L_KNOB
        jmp EuTpl

; EuBlank: EULINE all spaces, and Y = 0 to write from.
        SUBROUTINE
EuBlank lda #" "
        ldy #23
.c      sta EULINE,y
        dey
        bpl .c
        iny
        rts

; EuDig: A (under 100) in EULINE from Y, no spaces in front; Y moves on.
        SUBROUTINE
EuDig   ldx #0
.t      cmp #10
        bcc .u
        sbc #10
        inx
        bne .t
.u      pha
        txa
        beq .one
        ora #"0"
        sta EULINE,y
        iny
.one    pla
        ora #"0"
        sta EULINE,y
        iny
        rts

; EuApp: the words at EuStr + X, to their 0, in EULINE from Y; Y moves on.
        SUBROUTINE
EuApp   lda EuStr,x
        beq .o
        sta EULINE,y
        inx
        iny
        bne EuApp
.o      rts

; EuTpl: line A of the model's, into EULINE.
        SUBROUTINE
EuTpl   tax
        lda EuTplLo,x
        sta EUTMP+2
        lda EuTplHi,x
        sta EUTMP+3
        ldy #23
.c      lda (EUTMP+2),y
        sta EULINE,y
        dey
        bpl .c
        rts

; EuNumA: A (under 256) as three places, spaces in front, into EULINE from X.
        SUBROUTINE
EuNumA  ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100                ; carry clear: back once
        sty EULINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta EULINE+2,x
        sty EULINE+1,x
        lda EULINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta EULINE,x
        lda EULINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta EULINE+1,x
.o      rts
