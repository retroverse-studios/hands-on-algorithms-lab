; One queue or many. Two shops, four tills each, and the same shoppers come
; to both: shop A has one line for every till, shop B a line at each till,
; and a shopper joins the shortest and stays. Which waits less, and what
; happens as the shops get busier? docs/rooms/one-queue-or-many.md is the
; spec, and sims/qu_model.py the answer key the test compares this with.
;
; Shop A's line is always the last shoppers to come, so it needs nothing
; but its length: a shopper's minutes at a till come from a table of 256
; kinds, by when they came. Shop B's lines keep each shopper's kind, 4 bits.
; Every global label starts with Qu.

        include "qu_tab.inc"

QU_T_MIN        = 30            ; a minute in both shops: measured 26.4
QU_T_DRAW       = 16            ; one thing drawn again, a till or a shopper in a line: measured 13.0
QU_T_TEXT       = 47            ; a piece of text, built and drawn: measured 45.1

; The text unit's scratch: the kit's multiply pointers, free while no
; picture is drawn (PicSpan uses them, and the text unit does not draw).
QQ0     = pSL                   ; a number being divided, then the result: 3 bytes
QQR     = pSH+1                 ; the remainder: 2 bytes
QQT     = pDL+1                 ; one byte more

; ================================================================ start and work
        SUBROUTINE
QuInit  lda #0
        sta QUST
        sta QUHLP
        rts

        SUBROUTINE
QuWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx QUST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp QuEnter             ; fire: into the room
.help   lda QUHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda QUHLP
        ldx #HELP_QU
        jsr HelpStep
        inc QUHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr QuInput
        jsr QuClock
.clr    lda QUCLR               ; clearing, a column a unit, then the words that
        beq .draw               ; do not change
        cmp #5
        bcc .name
        TIME_LEFT 16
        bcc .out
        dec QUCLR
        lda QUCLR
        sec
        sbc #4
        tax
        jsr ClearCol
        jmp .clr
.name   TIME_LEFT QU_T_TEXT
        bcc .out
        dec QUCLR
        jsr QuName
        jmp .clr
.draw   TIME_LEFT QU_T_DRAW     ; then the picture caught up, a thing a unit
        bcc .out2
        jsr QuDraw
        bcs .draw
.text   lda QUTXT               ; then the text, half a line a unit
        beq .flat
        TIME_LEFT QU_T_TEXT
        bcc .out2
        jsr QuText
        jmp .text
.flat   lda QUST                ; and flat out, as many minutes as there is time for
        cmp #QU_RUN
        bne .out2
        ldx QUSPD
        lda QuPeriod,x
        bne .out2
        TIME_LEFT QU_T_MIN
        bcc .out2
        jsr QuMinute
        jmp .flat
.out2   rts

; QuEnter: from the help page. The dice are seeded from the frame count.
        SUBROUTINE
QuEnter lda #QU_START_LEVEL
        sta QULVL
        lda #QU_START_SPEED
        sta QUSPD
        lda frame
        sta QUSEED
        ora #1
        sta QUSEED+1
; QuFresh: both shops empty and shut, the clock at 0, all drawn again.
QuFresh lda #QU_READY
        sta QUST
        jsr QuRoll
        sta QUOFF
        lda #0
        ldx #QUZEND-QUZERO-1
.z      sta QUZERO,x
        dex
        bpl .z
        lda #$FF                ; every till drawn again
        sta QUDT
        sta QUTXT
        lda #16                 ; 12 columns, then four pieces of words
        sta QUCLR
        lda #1
        sta QUTCK
        lda #QU_REFRESH
        sta QUREF
        rts

; QuRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
QuRoll  lda QUSEED+1
        lsr
        lda QUSEED
        ror
        eor QUSEED+1
        sta QUSEED+1
        ror
        eor QUSEED
        sta QUSEED
        eor QUSEED+1
        sta QUSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down, then left, then right: as the model.
        SUBROUTINE
QuInput lda btnNew
        and #$01
        beq .nr
        jmp QuFresh
.nr     lda btnNew
        bpl .stick
        lda QUST
        cmp #QU_RUN
        bne .nrun
        lda #QU_PAUSED
        bne .state
.nrun   cmp #QU_DONE
        bne .go
        jmp QuFresh
.go     lda #QU_RUN
.state  sta QUST
        lda QUTXT               ; the numbers as they stand, and the status
        ora #$3F
        sta QUTXT
        rts
.stick  lda joyNew
        and #$30
        beq .lr
        ldx QUST
        cpx #QU_RUN
        beq .out
        and #$10
        beq .down
        ldx QULVL               ; up: busier
        cpx #2
        bcs .out
        inc QULVL
        jmp QuFresh
.down   ldx QULVL
        beq .out
        dec QULVL
        jmp QuFresh
.lr     lda joyNew
        and #$40
        beq .nl
        ldx QUSPD               ; left: slower
        beq .out
        dec QUSPD
        bpl .speed
.nl     lda joyNew
        bpl .out
        ldx QUSPD               ; right: faster
        cpx #2
        bcs .out
        inc QUSPD
.speed  lda #1
        sta QUTCK
        lda QUTXT
        ora #$80
        sta QUTXT
.out    rts

; QuClock: once a frame, open and the picture cleared. The numbers are drawn
; again every QU_REFRESH frames, once the text waiting is drawn; not flat out, a minute is due every
; QuPeriod frames, once the picture has caught up.
        SUBROUTINE
QuClock lda QUST
        cmp #QU_RUN
        bne .out
        lda QUCLR
        bne .out
        dec QUREF
        bne .r
        lda QUTXT               ; only when all the text waiting is drawn, so the
        beq .ref                ; numbers never keep the status line waiting
        inc QUREF
        bne .r
.ref    lda #QU_REFRESH
        sta QUREF
        lda #$0F
        sta QUTXT
.r      ldx QUSPD
        lda QuPeriod,x
        beq .out
        jsr QuFind
        bcs .out
        dec QUTCK
        bne .out
        ldx QUSPD
        lda QuPeriod,x
        sta QUTCK
        jmp QuMinute
.out    rts

; ================================================================ a minute
; QuMinute: the tills work; perhaps a shopper comes, to both shops; free
; tills take the next shopper; everyone still in a line waits a minute.
        SUBROUTINE
QuMinute
        ldx #3
.w      lda QUAT,x
        beq .a
        dec QUAT,x
.a      lda QUBT,x
        beq .b
        dec QUBT,x
.b      dex
        bpl .w
        jsr QuRoll
        ldx QULVL
        cmp QuChance,x
        bcs .starts
        lda QUN                 ; a shopper, of kind QuKind(n + off)
        clc
        adc QUOFF
        jsr QuKindOf
        sta QUTMP
        inc QUN
        bne .n1
        inc QUN+1
.n1     inc QUAL                ; shop A: the end of the one line
        lda #$FF                ; shop B: the line with fewest people, at the till or in it
        sta QUTMP+1
        ldx #3
.s      lda QUBT,x
        cmp #1                  ; carry: the till is busy
        lda QUBL,x
        adc #0
        cmp QUTMP+1
        bcc .take
        bne .nx
.take   sta QUTMP+1             ; as few or fewer: the lowest such till wins
        stx t0
.nx     dex
        bpl .s
        ldx t0
        lda QUBL,x
        cmp #QU_ROOM
        bcs .starts             ; full: never, in the model's days
        inc QUBL,x
        lsr                     ; its place: byte k x 8 + place / 2, low half first
        php
        sta QUTMP+1
        txa
        asl
        asl
        asl
        adc QUTMP+1
        tay
        lda QUTMP
        plp
        bcc .lo
        asl
        asl
        asl
        asl
.lo     ora QUBQ,y
        sta QUBQ,y
.starts ldx #0                  ; free tills take the next, till 0 first, shop A then B
.st     lda QUAT,x
        bne .sb
        lda QUAL
        beq .sb
        lda QUN                 ; the first in shop A's line came n - QUAL
        sec
        sbc QUAL
        clc
        adc QUOFF
        jsr QuKindOf
        tay
        lda QuServe,y
        sta QUAT,x
        dec QUAL
.sb     lda QUBT,x
        bne .nk
        lda QUBL,x
        beq .nk
        jsr QuPop
        tay
        lda QuServe,y
        sta QUBT,x
.nk     inx
        cpx #4
        bne .st
        lda QUWA                ; everyone in a line waits a minute
        clc
        adc QUAL
        sta QUWA
        bcc .wa
        inc QUWA+1
        bne .wa
        inc QUWA+2
.wa     lda QUBL
        clc
        adc QUBL+1
        adc QUBL+2
        adc QUBL+3
        clc
        adc QUWB
        sta QUWB
        bcc .wb
        inc QUWB+1
        bne .wb
        inc QUWB+2
.wb     inc QUTIME
        bne .t
        inc QUTIME+1
.t      lda QUTIME
        cmp #<QU_DAY
        bne .o
        lda QUTIME+1
        cmp #>QU_DAY
        bne .o
        CHIME
        lda #QU_DONE            ; closing time
        sta QUST
        lda #$FF
        sta QUTXT
.o      rts

; QuKindOf: the kind of shopper A in the table, two to a byte, the even one low.
        SUBROUTINE
QuKindOf
        lsr
        tay
        lda QuKind,y
        bcc .lo
        lsr
        lsr
        lsr
        lsr
.lo     and #15
        rts

; QuPop: the first in shop B's line X: its kind in A, and the rest move up
; half a byte. X is kept.
        SUBROUTINE
QuPop   stx t0
        txa
        asl
        asl
        asl
        tax
        lda QUBQ,x
        and #15
        pha
        ldy #4
.sh     lsr QUBQ+7,x
        ror QUBQ+6,x
        ror QUBQ+5,x
        ror QUBQ+4,x
        ror QUBQ+3,x
        ror QUBQ+2,x
        ror QUBQ+1,x
        ror QUBQ,x
        dey
        bne .sh
        ldx t0
        dec QUBL,x
        pla
        rts

; ================================================================ the picture
; QuFind: the first thing drawn that is not as it is: carry set and X 0-7 a
; till (bit k shop A's till k, 4 + k shop B's), 8 shop A's line, 9-12 shop
; B's line X - 9. Carry clear: all as it is. t0: the tills as they are.
        SUBROUTINE
QuFind  lda #0
        sta t0
        ldx #3
.b      lda QUBT,x
        cmp #1
        rol t0
        dex
        bpl .b
        ldx #3
.a      lda QUAT,x
        cmp #1
        rol t0
        dex
        bpl .a
        lda t0
        eor QUDT
        beq .lines
        ldx #0
.f      lsr
        bcs .out
        inx
        bne .f
.lines  lda QUAL
        cmp #QU_SEEN
        bcc .s
        lda #QU_SEEN
.s      cmp QUDA
        beq .bl
        ldx #8
        sec
.out    rts
.bl     ldx #3
.c      lda QUBL,x
        cmp QUDB,x
        bne .fb
        dex
        bpl .c
        clc
        rts
.fb     txa
        clc
        adc #9
        tax
        sec
        rts

QuBit   .byte $01, $02, $04, $08, $10, $20, $40, $80

; QuDraw: the first thing not as it is, drawn again. Carry clear: nothing was.
        SUBROUTINE
QuDraw  jsr QuFind
        bcs .one
        rts
.one    cpx #8
        bcs .line
        lda QuBit,x             ; a till: as drawn, from now
        eor QUDT
        sta QUDT
        lda QuBit,x
        and t0
        cmp #1
        ror QUTMP               ; bit 7: busy
        txa                     ; its top row: 4k, shop B's 20 more
        and #3
        asl
        asl
        cpx #4
        bcc .sa
        adc #19
.sa     sta QUTMP+1
        lda QUTMP
        asl                     ; busy: the top two rows lit
        lda QUTMP+1
        ldx #0
        ldy #7
        jsr PicSpan
        lda QUTMP+1
        clc
        adc #1
        pha
        lda QUTMP
        asl
        pla
        ldx #0
        ldy #7
        jsr PicSpan
        lda QUTMP+1             ; the counter, always lit
        clc
        adc #2
        ldx #0
        ldy #7
        sec
        jsr PicSpan
        sec
        rts
.line   bne .bl
        lda #6                  ; shop A's line, on rows 6 and 7
        sta QUTMP+1
        lda QUAL
        cmp #QU_SEEN
        bcc .w
        lda #QU_SEEN
.w      cmp QUDA
        bcc .ash
        lda QUDA                ; longer: a shopper more at the end
        inc QUDA
        bcs .blk
.ash    dec QUDA                ; shorter: the last put out
        lda QUDA
        bcc .blk
.bl     txa                     ; shop B's line k, on rows 20 + 4k and the next
        sec
        sbc #9
        tax
        asl
        asl
        adc #20
        sta QUTMP+1
        lda QUBL,x
        cmp QUDB,x
        bcc .bsh
        lda QUDB,x
        inc QUDB,x
        bcs .blk
.bsh    dec QUDB,x
        lda QUDB,x
.blk    php                     ; A: the place in the line; carry: lit or put out
        sta QUTMP
        asl
        clc
        adc QUTMP
        adc #12                 ; 3 dots a shopper, after 12
        sta QUTMP
        tay
        iny
        tax
        lda QUTMP+1
        plp
        php
        jsr PicSpan
        lda QUTMP+1
        clc
        adc #1
        ldx QUTMP
        ldy QUTMP
        iny
        plp
        jsr PicSpan
        sec
        rts

; ================================================================ the text
; QuName: words that do not change, piece QUCLR (tools/make_qu.py): the
; shops' names with "WAIT", "MINUTE" and "PEOPLE".
        SUBROUTINE
QuName  ldx QUCLR
        lda QuLabRow,x
        sta trow
        lda QuLabCol,x
        sta tcol
        lda QuLabLen,x
        sta tlen
        lda QuLabOff,x
        clc
        adc #<QuLabels
        sta tptr
        lda #>QuLabels
        adc #0
        sta tptr+1
        jmp DrawStr

; QuText: the first half line waiting, built and drawn. 0 shop A's wait, 1
; shop B's, 2 the minute, 3 the shoppers, 4-5 the status line, 6-7 the knob line.
        SUBROUTINE
QuText  lda QUTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda QuBit,x
        eor #$FF
        and QUTXT
        sta QUTXT
        lda QuTextRow,x
        sta trow
        lda QuTextCol,x
        sta tcol
        lda #12
        sta tlen
        lda #<QUBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda QuPiece+1,x
        pha
        lda QuPiece,x
        pha
        lda #" "                ; a blank half line to build on
        ldx #11
.sp     sta QUBUF,x
        dex
        bpl .sp
        rts

QuPiece .word QuWaitA-1, QuWaitB-1, QuClockT-1, QuPeople-1, QuStatL-1, QuStatR-1, QuKnobL-1, QuKnobR-1

QuWaitA ldx #0                  ; the minutes waited on average, to a tenth:
        beq QuWait              ; 8 characters after "WAIT"
QuWaitB ldx #3
QuWait  lda #8
        sta tlen
        lda QUN
        ora QUN+1
        bne .w
        lda #"-"                ; no one yet
        sta QUBUF+6
        jmp DrawStr
.w      jsr QuTenths
        ldx #1                  ; five places, the last two always
        ldy #2
        jsr QuNum5
        lda QUBUF+5             ; the point before the last
        sta QUBUF+6
        lda #"."
        sta QUBUF+5
        jmp DrawStr

QuClockT lda QUTIME              ; the minutes open, after "MINUTE"
        sta QQ0
        lda QUTIME+1
        sta QQ0+1
        ldx #1
        bne QuSix

QuPeople lda QUN                ; the shoppers so far, before "PEOPLE"
        sta QQ0
        lda QUN+1
        sta QQ0+1
        ldx #0
QuSix   lda #6                  ; six characters: five places and a space
        sta tlen
        ldy #1
        jsr QuNum5
        jmp DrawStr

QuStatL lda #0
        beq QuStat
QuStatR lda #12
QuStat  sta QQT
        lda QUST                ; 24 a state, from ready; closed: 3 + who won
        cmp #QU_DONE
        bne .st
        lda QUWA                ; the minutes waited, all told, compared
        cmp QUWB
        lda QUWA+1
        sbc QUWB+1
        lda QUWA+2
        sbc QUWB+2
        lda #3                  ; shop A's fewer: one line wins
        bcc .row
        lda QUWA
        eor QUWB
        bne .bw
        lda QUWA+1
        eor QUWB+1
        bne .bw
        lda QUWA+2
        eor QUWB+2
        bne .bw
        lda #5                  ; the same: a draw
        bne .row
.bw     lda #4                  ; four lines win
        bne .row
.st     sec
        sbc #1
.row    asl
        asl
        asl
        sta t0
        asl
        adc t0
        adc QQT
        adc #<QuStatus
        pha
        lda #>QuStatus
        adc #0
        tay
        pla
        jmp QuRom

QuKnobL lda QULVL               ; how busy
        ldx #<QuLevelT
        ldy #>QuLevelT
        bne QuRow12
QuKnobR lda QUSPD               ; how fast
        ldx #<QuSpeed
        ldy #>QuSpeed
QuRow12 sty t0                  ; row A of a table of 12-character rows at Y:X
        stx tptr
        asl
        asl
        sta mb
        asl
        adc mb
        adc tptr
        pha
        lda t0
        adc #0
        tay
        pla
QuRom   sta tptr
        sty tptr+1
        jmp DrawStr

; QuTenths: shop A's minutes waited (X = 0) or shop B's (X = 3), times 10,
; over the shoppers, rounded half up: in QQ0 (16 bits).
        SUBROUTINE
QuTenths
        lda QUWA,x
        sta QQ0
        lda QUWA+1,x
        sta QQ0+1
        lda QUWA+2,x
        sta QQ0+2
        asl QQ0                 ; times 2, kept
        rol QQ0+1
        rol QQ0+2
        lda QQ0
        sta QQR
        lda QQ0+1
        sta QQR+1
        lda QQ0+2
        sta QQT
        ldx #2                  ; times 8
.m      asl QQ0
        rol QQ0+1
        rol QQ0+2
        dex
        bne .m
        lda QQ0                 ; 8 + 2
        clc
        adc QQR
        sta QQ0
        lda QQ0+1
        adc QQR+1
        sta QQ0+1
        lda QQ0+2
        adc QQT
        sta QQ0+2
        lda QQ0+2               ; over the shoppers, a bit at a time. The result is
        sta QQR                 ; under 65,536 times the shoppers, so its top byte
        lda #0                  ; is 0 and the top byte of the number starts as the
        sta QQR+1               ; remainder: 16 steps, not 24
        ldx #16
.d      asl QQ0
        rol QQ0+1
        rol QQR
        rol QQR+1
        lda QQR
        sec
        sbc QUN
        tay
        lda QQR+1
        sbc QUN+1
        bcc .n
        sta QQR+1
        sty QQR
        inc QQ0
.n      dex
        bne .d
        asl QQR                 ; rounded: twice the remainder against the shoppers
        rol QQR+1
        lda QQR
        cmp QUN
        lda QQR+1
        sbc QUN+1
        bcc .o
        inc QQ0
        bne .o
        inc QQ0+1
.o      rts

; QuNum5: QQ0 (16 bits) as five places into QUBUF from X, the zeros in
; front as spaces, but always the last Y places.
        SUBROUTINE
QuNum5  stx QQR
        sty t0
        ldy #0
.p      lda #"0"
        sta QUBUF,x
.s      lda QQ0
        sec
        sbc QuPowLo,y
        sta QQT
        lda QQ0+1
        sbc QuPowHi,y
        bcc .nx
        sta QQ0+1
        lda QQT
        sta QQ0
        inc QUBUF,x
        bne .s
.nx     inx
        iny
        cpy #4
        bne .p
        lda QQ0
        ora #"0"
        sta QUBUF,x
        ldx QQR
        lda #5
        sec
        sbc t0
        sta t0
.z      lda QUBUF,x
        cmp #"0"
        bne .o
        lda #" "
        sta QUBUF,x
        inx
        dec t0
        bne .z
.o      rts

QuPowLo .byte <10000, <1000, <100, <10
QuPowHi .byte >10000, >1000, >100, >10
