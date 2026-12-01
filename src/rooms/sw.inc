; Shortest way home. A town of 24 places, six across and four down, with
; roads across and down between neighbours, some missing. Dijkstra's
; algorithm spreads from home, the top left place, settling the nearest
; place not yet settled and looking along its roads, until it settles the
; place the player chose. docs/rooms/shortest-way-home.md is the spec, and
; sims/sw_model.py the answer key the test compares this with.
;
; A road is as long as it is drawn, in dots, so distances fit a byte: by
; the roads back toward home every place is at most 91 + 44 dots away.
; Every global label starts with Sw; the variables with WH.

        include "sw_tab.inc"

SW_DRAWN        = $20           ; in a place's flags: its mark is drawn. Not the model's: the test leaves it out

SW_T_SETTLE     = 35            ; a place settled: the scan, its box, its roads looked along: 31.0 measured
SW_T_PLACE      = 20            ; a place of the town drawn, with its roads back: 17.5
SW_T_MARK       = 18            ; a reached place's mark, found and drawn: 15.3
SW_T_ROUTE      = 12            ; a road of the shortest way drawn again beside itself: 8.9
SW_T_TEXT       = 44            ; half a line, built and drawn: 40.0

; ================================================================ start and work
        SUBROUTINE
SwInit  lda #0
        sta WHST
        sta WHHLP
        rts

        SUBROUTINE
SwWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx WHST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp SwEnter             ; fire: into the room
.help   lda WHHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda WHHLP
        ldx #HELP_SW
        jsr HelpStep
        inc WHHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .due
        jsr SwInput
        jsr SwClock
.due    lda WHST                ; a place due to be settled comes first
        cmp #SW_RUN
        bne .clr
        lda WHCLR
        ora WHDRAW
        ora WHTCK
        bne .clr
        TIME_LEFT SW_T_SETTLE
        bcc .out
        jsr SwSettle
.clr    lda WHCLR               ; then clearing, a column a unit
        beq .draw
        TIME_LEFT 16
        bcc .out
        dec WHCLR
        ldx WHCLR
        jsr ClearCol
        jmp .clr
.draw   lda WHDRAW              ; then the town, a place a unit
        beq .mark
        TIME_LEFT SW_T_PLACE
        bcc .out2
        dec WHDRAW
        lda WHDRAW
        jsr SwPlace
        jmp .draw
.mark   lda WHMK                ; then the marks of places reached
        beq .route
        TIME_LEFT SW_T_MARK
        bcc .out2
        jsr SwMark
        jmp .mark
.route  lda WHST                ; done: the shortest way, a road a unit
        cmp #SW_DONE
        bne .text
        lda WHCUR
        beq .text
        TIME_LEFT SW_T_ROUTE
        bcc .out2
        jsr SwRoute
        jmp .route
.text   lda WHTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT SW_T_TEXT
        bcc .out2
        jsr SwText
        jmp .text
.out2   rts

; SwEnter: from the help page. The dice are seeded from the frame count.
        SUBROUTINE
SwEnter lda #SW_START_DEST
        sta WHDEST
        lda frame
        sta WHSEED
        ora #1
        sta WHSEED+1
; SwTown: a new town from the dice, nothing settled, all drawn again.
SwTown  lda #SW_X0
        sta WHX
        ldx #0
.x      jsr SwRoll
        and #SW_X_MORE
        clc
        adc #SW_X_STEP
        adc WHX,x
        sta WHX+1,x
        inx
        cpx #5
        bne .x
        lda #SW_Y0
        sta WHY
        ldx #0
.y      jsr SwRoll
        and #SW_Y_MORE
        clc
        adc #SW_Y_STEP
        adc WHY,x
        sta WHY+1,x
        inx
        cpx #3
        bne .y
        lda #SW_REACHED         ; home: reached, at no distance
        sta WHF
        lda #0
        sta WHD
        ldx #1
.p      lda #SW_FAR
        sta WHD,x
        lda SwRow,x
        bne .notop
        lda #SW_LEFT            ; the top row: the road to the left
        bne .set
.notop  lda SwCol,x
        bne .roll
        lda #SW_UP              ; the left column: the road up
        bne .set
.roll   jsr SwRoll              ; else one or both
        and #3
        tay
        lda SwRoads,y
.set    sta WHF,x
        inx
        cpx #SW_N
        bne .p
        lda #SW_READY
        sta WHST
        lda #0
        sta WHDONE
        sta WHCUR
        lda #SW_PERIOD
        sta WHTCK
        lda #1                  ; home's mark
        sta WHMK
        lda #12
        sta WHCLR
        lda #SW_N
        sta WHDRAW
        lda #$FF
        sta WHTXT
        sta cur                 ; no cursor until the town is drawn
        rts

SwRoads .byte SW_LEFT, SW_UP, SW_LEFT|SW_UP, SW_LEFT|SW_UP

; SwRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte. Keeps X.
        SUBROUTINE
SwRoll  lda WHSEED+1
        lsr
        lda WHSEED
        ror
        eor WHSEED+1
        sta WHSEED+1
        ror
        eor WHSEED
        sta WHSEED
        eor WHSEED+1
        sta WHSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then the stick: as the model.
        SUBROUTINE
SwInput lda btnNew
        and #$01
        beq .nr
        jmp SwTown
.nr     lda btnNew
        bpl .stick
        lda WHST
        cmp #SW_DONE
        bne .nd
        jmp SwTown              ; done: a new town
.nd     cmp #SW_RUN
        bne .go
        lda #SW_PAUSED
        bne .st
.go     lda #SW_RUN
.st     sta WHST
        lda WHTXT
        ora #$30
        sta WHTXT
.out    rts
.stick  lda WHST                ; ready: the stick moves where to
        cmp #SW_READY
        bne .out
        lda joyNew
        and #$F0
        beq .out
        ldx WHDEST
        lda SwCol,x
        sta WHTMP
        lda SwRow,x
        sta WHTMP+1
        lda joyNew
        and #$40
        beq .r
        dec WHTMP               ; left
        jmp .mv
.r      lda joyNew
        bpl .u
        inc WHTMP               ; right
        jmp .mv
.u      lda joyNew
        and #$10
        beq .d
        dec WHTMP+1             ; up
        jmp .mv
.d      inc WHTMP+1             ; down
.mv     lda WHTMP
        cmp #SW_ACROSS
        bcs .out                ; off the town (or $FF)
        lda WHTMP+1
        cmp #4
        bcs .out
        asl                     ; the place: row x 6 + column
        adc WHTMP+1
        asl
        adc WHTMP
        beq .out                ; not home itself
        sta WHDEST
        lda WHDRAW              ; the cursor, once the town is drawn
        ora WHCLR
        bne .out
        jmp SwCursor

; SwClock: once a frame. Spreading, with the town drawn: a place is due every SW_PERIOD frames.
        SUBROUTINE
SwClock lda WHST
        cmp #SW_RUN
        bne .out
        lda WHCLR
        ora WHDRAW
        bne .out
        lda WHTCK
        beq .out
        dec WHTCK
.out    rts

; SwCursor: the kit's cursor on the place to find the way to.
        SUBROUTINE
SwCursor
        lda WHDEST
        jsr SwXY
        lda WHTMP
        sec
        sbc #1
        ldy WHTMP+1
        jmp SetCursor

; ================================================================ Dijkstra
; SwSettle: the nearest place reached and not settled (ties: the first),
; settled; then each of its roads looked along, left, right, up, down.
        SUBROUTINE
SwSettle
        CLICK                   ; a place settled
        lda #SW_PERIOD
        sta WHTCK
        lda #$FF
        sta WHTMP+2             ; the nearest so far: none
        ldx #0
.s      lda WHF,x
        and #SW_REACHED|SW_SETTLED
        cmp #SW_REACHED
        bne .n
        lda WHD,x
        cmp WHTMP+2
        bcs .n
        sta WHTMP+2
        stx WHCUR
.n      inx
        cpx #SW_N
        bne .s
        ldx WHCUR
        lda WHF,x
        ora #SW_SETTLED
        sta WHF,x
        inc WHDONE
        txa
        jsr SwXY
        jsr SwBox
        ldx WHCUR               ; left
        lda SwCol,x
        beq .right
        lda WHF,x
        and #SW_LEFT
        beq .right
        ldy SwCol,x
        lda WHX,y
        sec
        sbc WHX-1,y
        ldy #SW_FROM_RIGHT<<2
        dex
        jsr SwRelax
.right  ldx WHCUR
        lda SwCol,x
        cmp #SW_ACROSS-1
        beq .up
        lda WHF+1,x
        and #SW_LEFT
        beq .up
        ldy SwCol,x
        lda WHX+1,y
        sec
        sbc WHX,y
        ldy #SW_FROM_LEFT<<2
        inx
        jsr SwRelax
.up     ldx WHCUR
        lda SwRow,x
        beq .down
        lda WHF,x
        and #SW_UP
        beq .down
        ldy SwRow,x
        lda WHY,y
        sec
        sbc WHY-1,y
        pha
        txa
        sec
        sbc #SW_ACROSS
        tax
        pla
        ldy #SW_FROM_DOWN<<2
        jsr SwRelax
.down   ldx WHCUR
        lda SwRow,x
        cmp #3
        beq .end
        lda WHF+SW_ACROSS,x
        and #SW_UP
        beq .end
        ldy SwRow,x
        lda WHY+1,y
        sec
        sbc WHY,y
        pha
        txa
        clc
        adc #SW_ACROSS
        tax
        pla
        ldy #SW_FROM_UP<<2
        jsr SwRelax
.end    lda WHTXT
        ora #$0F                ; the distance and the places looked at
        sta WHTXT
        lda WHCUR
        cmp WHDEST
        bne .out
        CHIME
        lda #SW_DONE            ; the place asked for: done, and the way drawn
        sta WHST
        lda #$FF
        sta WHTXT
.out    rts

; SwRelax: place X, by a road A dots long from the place just settled, the
; way Y (in bits 2-4). Reached for the first time: noted and marked. Reached
; before, by a longer way, and not settled: the shorter way noted.
        SUBROUTINE
SwRelax sty WHTMP+2
        ldy WHCUR
        clc
        adc WHD,y
        sta WHTMP+3             ; the distance by this way
        lda WHF,x
        bmi .out                ; settled: done with
        and #SW_REACHED
        beq .new
        lda WHTMP+3
        cmp WHD,x
        bcs .out                ; not shorter
.note   lda WHTMP+3
        sta WHD,x
        lda WHF,x
        and #SW_LEFT|SW_UP|SW_DRAWN
        ora WHTMP+2
        ora #SW_REACHED
        sta WHF,x
.out    rts
.new    inc WHMK                ; its mark, drawn by SwMark
        bne .note

; ================================================================ the drawing
; SwXY: place A's column of dots in WHTMP and row in WHTMP+1. X: the place.
        SUBROUTINE
SwXY    tax
        ldy SwCol,x
        lda WHX,y
        sta WHTMP
        ldy SwRow,x
        lda WHY,y
        sta WHTMP+1
        rts

; SwPlace: place A of the town: its dot, its roads back left and up, and
; its marks. The last one drawn puts the cursor on the place asked for.
        SUBROUTINE
SwPlace sta WHTMP+2
        jsr SwXY
        lda WHTMP+1             ; the dot
        ldx WHTMP
        ldy WHTMP
        sec
        jsr PicSpan
        ldx WHTMP+2
        lda WHF,x
        and #SW_LEFT
        beq .up
        ldy SwCol,x             ; the road left
        lda WHX-1,y
        tax
        lda WHTMP+1
        ldy WHTMP
        sec
        jsr PicSpan
.up     ldx WHTMP+2
        lda WHF,x
        and #SW_UP
        beq .mk
        ldy SwRow,x             ; the road up
        lda WHY-1,y
        ldx WHTMP
        ldy WHTMP+1
        jsr PicVert
.mk     ldx WHTMP+2             ; marks are SwMark's; only a new town is drawn here
        lda WHF,x
        bpl .last
        jsr SwBox
.last   lda WHDRAW
        bne .out
        jmp SwCursor
.out    rts

; SwMark: the first reached place whose mark is not drawn: drawn.
        SUBROUTINE
SwMark  ldx #0
.s      lda WHF,x
        and #SW_REACHED|SW_DRAWN
        cmp #SW_REACHED
        beq .hit
        inx
        cpx #SW_N
        bne .s
        lda #0                  ; none: should not happen
        sta WHMK
        rts
.hit    lda WHF,x
        ora #SW_DRAWN
        sta WHF,x
        dec WHMK
        txa
        jsr SwXY
        jmp SwReach

; SwReach: a reached place's mark: the rows above and below it, 3 dots.
        SUBROUTINE
SwReach lda WHTMP+1
        sec
        sbc #1
        jsr .row
        lda WHTMP+1
        clc
        adc #1
.row    ldx WHTMP
        dex
        ldy WHTMP
        iny
        sec
        jmp PicSpan

; SwBox: a settled place's box, 5 by 5 round it.
        SUBROUTINE
SwBox   lda WHTMP+1
        sec
        sbc #2
        jsr .row
        lda WHTMP+1
        clc
        adc #2
        jsr .row
        lda WHTMP
        sec
        sbc #2
        jsr .col
        lda WHTMP
        clc
        adc #2
.col    tax
        lda WHTMP+1
        clc
        adc #2
        tay
        lda WHTMP+1
        sec
        sbc #2
        jmp PicVert
.row    ldx WHTMP
        dex
        dex
        ldy WHTMP
        iny
        iny
        sec
        jmp PicSpan

; SwRoute: the road from WHCUR back the way it was reached, drawn again a
; dot below or to the right of itself; WHCUR moves back along it.
        SUBROUTINE
SwRoute lda WHCUR
        jsr SwXY
        lda WHF,x
        lsr
        lsr
        and #7
        tay
        lda WHTMP+1
        clc
        adc #1
        sta WHTMP+2             ; the row below
        lda WHTMP
        clc
        adc #1
        sta WHTMP+3             ; the column to the right
        cpy #SW_FROM_LEFT
        bne .r
        dec WHCUR
        ldy SwCol,x
        lda WHX-1,y
        tax
        ldy WHTMP
        lda WHTMP+2
        sec
        jmp PicSpan
.r      cpy #SW_FROM_RIGHT
        bne .u
        inc WHCUR
        ldy SwCol,x
        lda WHX+1,y
        tay
        ldx WHTMP
        lda WHTMP+2
        sec
        jmp PicSpan
.u      cpy #SW_FROM_UP
        bne .d
        lda WHCUR
        sec
        sbc #SW_ACROSS
        sta WHCUR
        ldy SwRow,x
        lda WHY-1,y
        ldx WHTMP+3
        ldy WHTMP+1
        jmp PicVert
.d      lda WHCUR
        clc
        adc #SW_ACROSS
        sta WHCUR
        ldy SwRow,x
        lda WHY+1,y
        tay
        lda WHTMP+1
        ldx WHTMP+3
        jmp PicVert

; ================================================================ the text
; SwText: the first half line waiting, built and drawn. 0-1 the distance,
; 2-3 the places looked at, 4-5 the status line, 6-7 the knob line.
        SUBROUTINE
SwText  lda WHTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda SwBitN,x
        and WHTXT
        sta WHTXT
        lda SwTextRow,x
        sta trow
        txa
        and #1
        beq .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #<WHBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda SwPiece+1,x
        pha
        lda SwPiece,x
        pha
        lda #" "                ; a blank half line to build on
        ldx #11
.sp     sta WHBUF,x
        dex
        bpl .sp
        rts

SwPiece .word SwDistL-1, SwDistR-1, SwLookL-1, SwLookR-1, SwStatL-1, SwStatR-1, SwKnobL-1, SwKnobR-1
SwBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

SwDistL lda WHST                ; "HOME TO HERE" when done, "NEAREST NOW:" while spreading
        cmp #SW_DONE
        bne .nl
        lda #<(SwWords+SWW_HOME)
        ldy #>(SwWords+SWW_HOME)
        jmp SwRom
.nl     lda WHDONE
        beq SwDraw
        lda #<(SwWords+SWW_NEAREST)
        ldy #>(SwWords+SWW_NEAREST)
        jmp SwRom

SwDistR lda WHST                ; done: ": 98 DOTS"; spreading: " 54 DOTS"
        cmp #SW_DONE
        bne .nr
        ldy #SWW_COLON
        ldx #0
        lda #SWW_COLON_N
        jsr SwCopy
        ldx WHDEST
        lda WHD,x
        ldx #2
        jsr SwNum
        ldx #5
        bne .dots
.nr     lda WHDONE
        beq SwDraw
        ldx WHCUR
        lda WHD,x
        ldx #1
        jsr SwNum
        ldx #4
.dots   ldy #SWW_DOTS
        lda #SWW_DOTS_N
        jsr SwCopy
SwDraw  jmp DrawStr

SwLookL ldy #SWW_LOOKED         ; "LOOKED AT 19"
        ldx #0
        lda #SWW_LOOKED_N
        jsr SwCopy
        lda WHDONE
        ldx #9
        jsr SwNum
        jmp DrawStr

SwLookR ldy #SWW_OF             ; " OF 24"
        ldx #0
        lda #SWW_OF_N
        jsr SwCopy
        jmp DrawStr

SwStatL lda #0
        beq SwStat
SwStatR lda #12
SwStat  sta t0                  ; 24 a state, from ready
        lda WHST
        sec
        sbc #1
        asl
        asl
        asl
        sta mb
        asl
        adc mb
        adc t0
        adc #<SwStatus
        pha
        lda #>SwStatus
        adc #0
        tay
        pla
SwRom   sta tptr
        sty tptr+1
        jmp DrawStr

SwKnobL ldy #0                  ; the roads, counted, and " ROADS"
        ldx #SW_N-1
.c      lda WHF,x
        lsr
        bcc .a
        iny
.a      lsr
        bcc .b
        iny
.b      dex
        bpl .c
        tya
        ldx #0
        jsr SwNum
        ldy #SWW_ROADS
        ldx #3
        lda #SWW_ROADS_N
        jsr SwCopy
        jmp DrawStr

SwKnobR ldy #SWW_PLACES         ; "24 PLACES"
        ldx #0
        lda #SWW_PLACES_N
        jsr SwCopy
        jmp DrawStr

; SwCopy: A characters of SwWords from Y into WHBUF from X.
        SUBROUTINE
SwCopy  sta t0
.c      lda SwWords,y
        sta WHBUF,x
        iny
        inx
        dec t0
        bne .c
        rts

; SwNum: A (0-255) as three places, spaces for the zeros in front, into WHBUF from X.
        SUBROUTINE
SwNum   ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100                ; carry clear: back once
        sty WHBUF,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta WHBUF+2,x
        sty WHBUF+1,x
        lda WHBUF,x
        cmp #"0"
        bne .o
        lda #" "
        sta WHBUF,x
        lda WHBUF+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta WHBUF+1,x
.o      rts
