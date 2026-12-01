; The desk. A reader asks for books from a shelf of twelve, one at a time;
; a desk holds a few. A book not on the desk is a trip to the shelf, and if
; the desk is full one goes back: on three desks, the oldest, the least
; recently used, or the one wanted furthest in the future. Least recent
; looks back; the future looks on; both comes close, once the desk holds
; what the reader is working on. docs/rooms/the-desk.md is the spec, and
; sims/dk_model.py the answer key the test compares this with. Every
; global label starts with Dk. Its help page is in this slice (decision 25).

        include "dk_tab.inc"
        include "help_dk.inc"

DK_T_DEAL       = 26            ; five asks made: measured 21.3, more for the dice rolling again
DK_T_STEP       = 28            ; a desk's step, or eight asks looked along: 24.7, about the most it can be
DK_T_TEXT       = 44            ; half a line, built and drawn: 41.1, the line of books coming

DkLineBits .byte 4+32, 8+64, 16+128    ; a desk's name line and its desk line
DkDeskBit  .byte 32, 64, 128           ; its desk line

; ================================================================ start and work
        SUBROUTINE
DkInit  lda #0
        sta DKST
        sta DKHLP
        rts

        SUBROUTINE
DkWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx DKST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp DkEnter             ; fire: into the room
.help   lda DKHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda DKHLP
        ldx #<HelpDk
        ldy #>HelpDk
        jsr HelpHere
        inc DKHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr DkInput
        jsr DkClock
.clr    lda DKCLR               ; clearing, a column a unit
        beq .deal
        TIME_LEFT 16
        bcc .out
        dec DKCLR
        ldx DKCLR
        jsr ClearCol
        jmp .clr
.deal   lda DKGEN               ; a new reading, five asks a unit
        cmp #DK_N
        bcs .step
        TIME_LEFT DK_T_DEAL
        bcc .out
        jsr DkDeal
        jmp .deal
.step   lda DKSTEP              ; an ask, a desk a unit
        beq .text
        TIME_LEFT DK_T_STEP
        bcc .out2
        jsr DkStep
        jmp .step
.text   lda DKTXT               ; then the text, half a line a unit
        ora DKTXT+1
        ora DKHALF
        beq .out2
        TIME_LEFT DK_T_TEXT
        bcc .out2
        jsr DkText
        jmp .text
.out2   rts

; DkEnter: from the help page: the first reading, a desk of three.
        SUBROUTINE
DkEnter lda #DK_START_D
        sta DKD
        lda frame
        sta DKSEED
        ora #1
        sta DKSEED+1
; DkReset: RESET's reading, ready.
DkReset ldx #DK_N/2-1
.c      lda DkFirst,x
        sta DKREQ,x
        dex
        bpl .c
        lda #DK_N
        sta DKGEN
; DkStart: this reading, ready. DkFresh: and the state left as it is.
DkStart lda #DK_READY
        sta DKST
DkFresh lda #0
        sta DKI
        sta DKSTEP
        sta DKSCAN
        sta DKFIFO
        sta DKTRIP
        sta DKTRIP+1
        sta DKTRIP+2
        sta DKHALF
        lda #$FF
        ldx #11
.d      sta DKDESK,x
        dex
        bpl .d
        sta DKNEW
        sta DKNEW+1
        sta DKNEW+2
        sta DKTXT
        lda #$03
        sta DKTXT+1
        lda #12
        sta DKCLR
        lda #DK_STEP
        sta DKTCK
        rts

; ================================================================ the asks
; DkReq: A = the book of ask X. Uses Y.
        SUBROUTINE
DkReq   txa
        lsr
        tay
        lda DKREQ,y
        bcc .e
        lsr
        lsr
        lsr
        lsr
        rts
.e      and #15
        rts

; DkDeal: five more asks of a new reading. First the topic's three books.
; Every DK_SHIFT asks, one of them changes. An ask is one of the topic,
; unless the dice say any book (one in eight).
        SUBROUTINE
DkDeal  lda DKGEN
        bne .more
        ldx #0                  ; the topic, in order
.t      stx DKTMP+3
        jsr DkU11
        ldx DKTMP+3
        sta DKTOP,x
        inx
        cpx #3
        bne .t
.more   lda #5
        sta DKTMP+2
.a      lda DKGEN
        beq .ask
        sec                     ; a multiple of DK_SHIFT?
.m      sbc #DK_SHIFT
        bcs .m
        adc #DK_SHIFT           ; carry clear: the remainder
        bne .ask
        jsr DkU2                ; which of the three, then its new book
        sta DKTMP+3
        jsr DkU11
        ldx DKTMP+3
        sta DKTOP,x
.ask    jsr DkRoll
        and #7
        beq .any
        jsr DkU2
        tax
        lda DKTOP,x
        jmp .put
.any    jsr DkU11
.put    sta DKTMP+1             ; two asks a byte, an even one low
        lda DKGEN
        lsr
        tay
        lda DKTMP+1
        bcc .ev
        asl
        asl
        asl
        asl
        ora DKREQ,y
.ev     sta DKREQ,y
        inc DKGEN
        lda DKGEN
        cmp #DK_N
        beq .out
        dec DKTMP+2
        bne .a
.out    rts

; DkU11, DkU2: a number 0-11, or 0-2, every one as likely: roll until one fits.
DkU11   jsr DkRoll
        and #15
        cmp #12
        bcs DkU11
        rts
DkU2    jsr DkRoll
        and #3
        cmp #3
        bcs DkU2
        rts

; DkRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
DkRoll  lda DKSEED+1
        lsr
        lda DKSEED
        ror
        eor DKSEED+1
        sta DKSEED+1
        ror
        eor DKSEED
        sta DKSEED
        eor DKSEED+1
        sta DKSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
DkInput lda btnNew
        and #$01
        beq .nr
        jmp DkReset
.nr     lda btnNew
        bpl .stick
        lda DKST
        cmp #DK_DONE
        beq .new
        cmp #DK_RUN
        beq .pause
        lda #DK_RUN             ; ready or paused: go
        bne .set
.pause  lda #DK_PAUSED
.set    sta DKST
        lda DKTXT+1
        ora #$01                ; the status line
        sta DKTXT+1
        rts
.new    lda #0                  ; done: a new reading, and go
        sta DKGEN
        jsr DkFresh
        lda #DK_RUN
        sta DKST
        rts
.stick  lda joyNew
        and #$30
        beq .out
        ldx DKST                ; only when ready or done
        cpx #DK_READY
        beq .ok
        cpx #DK_DONE
        bne .out
.ok     and #$10
        beq .down
        ldx DKD                 ; up: a bigger desk
        cpx #DK_NDESK-1
        bcs .out
        inc DKD
        jmp DkStart
.down   ldx DKD
        beq .out
        dec DKD
        jmp DkStart
.out    rts

; DkClock: once a frame while reading and the reading is made: an ask
; every DK_STEP frames, for each desk to step.
        SUBROUTINE
DkClock lda DKST
        cmp #DK_RUN
        bne .out
        lda DKCLR
        ora DKSTEP
        bne .out
        lda DKGEN
        cmp #DK_N
        bcc .out
        dec DKTCK
        bne .out
        lda #DK_STEP
        sta DKTCK
        lda #3
        sta DKSTEP
.out    rts

; ================================================================ a desk's step
; DkStep: desk DKSTEP - 1 at ask DKI. On the desk: nothing to fetch. If not,
; a trip: into an empty place, or in place of the book the desk sends back.
; Oldest out sends back in turn. Least recent looks back along the asks,
; and the future on, eight asks a unit, marking each book of the desk as
; it is met; the last one met goes back, or if some are never met, the
; first of those. Uses pSL (the desk), pSH (its first place), pDL (its
; places) and pDH (the book asked for), worked out again each unit.
        SUBROUTINE
DkStep  ldx DKSTEP
        dex
        stx pSL
        txa
        asl
        asl
        sta pSH
        ldy DKD
        lda DkDesks,y
        sta pDL
        ldx DKI
        jsr DkReq
        sta pDH
        lda DKSCAN
        bne .scan
        ldx pSH                 ; on the desk?
        ldy #0
.h      lda DKDESK,x
        cmp pDH
        bne .nh
        jmp .hit
.nh     inx
        iny
        cpy pDL
        bne .h
        CLICK                   ; a trip to the shelf
        ldx pSL                 ; a trip
        inc DKTRIP,x
        ldx pSH                 ; an empty place?
        ldy #0
.e      lda DKDESK,x
        cmp #$FF
        beq .put
        inx
        iny
        cpy pDL
        bne .e
        lda pSL
        bne .look
        ldy DKFIFO              ; oldest out: the next in turn
        tya
        clc
        adc #1
        cmp pDL
        bne .f
        lda #0
.f      sta DKFIFO
        jmp .put
.look   lda #0                  ; a look along the asks
        sta DKTMP               ; places met
        lda pDL
        sta DKTMP+1             ; places not met
        lda DKI
        sta DKTMP+2             ; the ask
        lda #1
        sta DKSCAN
.scan   lda #8
        sta DKTMP+3
.s      lda pSL
        cmp #1
        bne .fwd
        lda DKTMP+2             ; least recent: back
        beq .pick
        dec DKTMP+2
        jmp .one
.fwd    inc DKTMP+2             ; the future: on
        lda DKTMP+2
        cmp #DK_N
        bcs .pick
.one    ldx DKTMP+2
        jsr DkReq
        jsr DkMark
        lda DKTMP+1
        cmp #1
        beq .pick
        dec DKTMP+3
        bne .s
        rts                     ; more next unit
.pick   ldy #0                  ; the first place not met
.p      lda DkBit,y
        bit DKTMP
        beq .got
        iny
        bne .p
.got    lda #0
        sta DKSCAN
.put    tya                     ; Y: the place. The book in it, its lines, the bar
        ldx pSL
        sta DKNEW,x
        clc
        adc pSH
        tax
        lda pDH
        sta DKDESK,x
        ldx pSL
        lda DkLineBits,x
        ora DKTXT
        sta DKTXT
        lda DKTRIP,x            ; a dot of the bar: 2 dots a trip
        asl
        sec
        sbc #2
        pha
        lda DkBar,x
        sta DKTMP+3
        tay
        iny
        pla
        tax
        lda DKTMP+3
        jsr PicVert
        jmp .next
.hit    ldx pSL                 ; on the desk: no change, but the mark goes
        lda DKNEW,x
        cmp #$FF
        beq .next
        lda #$FF
        sta DKNEW,x
        lda DkDeskBit,x
        ora DKTXT
        sta DKTXT
.next   dec DKSTEP
        bne .out
        inc DKI                 ; every desk stepped: the next ask
        lda DKTXT
        ora #$03                ; asked, coming
        sta DKTXT
        lda DKI
        cmp #DK_N
        bne .out
        CHIME
        lda #DK_DONE
        sta DKST
        lda DKTXT+1
        ora #$01                ; the status
        sta DKTXT+1
.out    rts

; DkMark: book A met: the place of the desk holding it is marked, if not yet.
        SUBROUTINE
DkMark  sta t0
        ldx pSH
        ldy #0
.k      lda DKDESK,x
        cmp t0
        bne .n
        lda DkBit,y
        bit DKTMP
        bne .o
        ora DKTMP
        sta DKTMP
        dec DKTMP+1
.o      rts                     ; a desk's books differ: one place at most
.n      inx
        iny
        cpy pDL
        bne .k
        rts

; ================================================================ the text
; DkText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0 asked, 1 coming, 2-4 the desks' names and
; trips, 5-7 the desks, 8 status, 9 knob.
        SUBROUTINE
DkText  lda DKHALF
        beq .new
        lda #0
        sta DKHALF
        lda #12
        ldy #<(DKLINE+12)
        bne .draw
.new    ldx #0
        lda DKTXT
        bne .f
        ldx #8
        lda DKTXT+1
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx DKLN
        cpx #8
        bcs .hi
        lda DkBit,x
        eor #$FF
        and DKTXT
        sta DKTXT
        jmp .go
.hi     lda DkBit-8,x
        eor #$FF
        and DKTXT+1
        sta DKTXT+1
.go     jsr .push
        lda #1
        sta DKHALF
        lda #0
        ldy #<DKLINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx DKLN
        lda DkRow,x
        sta trow
        jmp DrawStr
.push   lda DKLN                ; to the line's builder, which returns to .go
        asl
        tax
        lda DkBuild+1,x
        pha
        lda DkBuild,x
        pha
        rts

DkBuild .word DkBAsked-1, DkBComing-1, DkBName-1, DkBName-1, DkBName-1, DkBDesk-1, DkBDesk-1, DkBDesk-1, DkBStatus-1, DkBKnob-1

        SUBROUTINE
DkBAsked
        lda #DK_L_ASKED
        jsr DkTpl
        lda DKI
        ldx #5
        jsr DkNumA
        ldx DKI
        beq .blank
        dex
        jsr DkReq
        clc
        adc #"A"
        sta DKLINE+21
        rts
.blank  lda #" "                ; nothing asked yet: no book
        sta DKLINE+16
        sta DKLINE+17
        sta DKLINE+18
        sta DKLINE+19
        rts

        SUBROUTINE
DkBComing
        lda #DK_L_COMING
        jsr DkTpl
        ldx DKI
        ldy #7
.c      cpx #DK_N
        bcs .out
        sty DKTMP
        stx DKTMP+1
        jsr DkReq
        clc
        adc #"A"
        ldy DKTMP
        sta DKLINE,y
        iny
        iny
        ldx DKTMP+1
        inx
        cpy #23
        bcc .c
.out    rts

DkBName lda DKLN
        sec
        sbc #2
        pha
        jsr DkTpl
        pla
        tax
        lda DKTRIP,x
        ldx #19
        jmp DkNumA

        SUBROUTINE
DkBDesk lda #DK_L_DESK
        jsr DkTpl
        lda DKLN
        sec
        sbc #5
        sta DKTMP+3             ; the desk
        asl
        asl
        sta DKTMP+2             ; its first place
        ldy DKD
        lda DkDesks,y
        sta DKTMP+1             ; its places
        ldx #0
        ldy #5
.k      stx DKTMP
        txa
        ldx DKTMP+3
        cmp DKNEW,x
        bne .nb
        lda #"["                ; the place just changed
        sta DKLINE,y
        lda #"]"
        sta DKLINE+2,y
.nb     lda DKTMP
        clc
        adc DKTMP+2
        tax
        lda DKDESK,x
        cmp #$FF
        bne .bk
        lda #"-"-"A"            ; empty
.bk     clc
        adc #"A"
        sta DKLINE+1,y
        iny
        iny
        iny
        ldx DKTMP
        inx
        cpx DKTMP+1
        bne .k
        rts

        SUBROUTINE
DkBStatus
        lda DKST
        cmp #DK_DONE
        beq .d
        clc
        adc #DK_L_READY-DK_READY
        jmp DkTpl
.d      lda DKTRIP+1            ; done: least recent against the future
        sec
        sbc DKTRIP+2
        beq .same
        cmp #3
        bcc .near
        lda #DK_L_BEATS
        jmp DkTpl
.same   lda #DK_L_SAME
        jmp DkTpl
.near   lda #DK_L_NEAR
        jmp DkTpl

DkBKnob lda #DK_L_KNOB
        jsr DkTpl
        ldx DKD
        lda DkDesks,x
        ora #"0"
        sta DKLINE+11
        rts

; DkTpl: line A of the model's, into DKLINE.
        SUBROUTINE
DkTpl   tax
        lda DkTplLo,x
        sta DKTMP+2
        lda DkTplHi,x
        sta DKTMP+3
        ldy #23
.c      lda (DKTMP+2),y
        sta DKLINE,y
        dey
        bpl .c
        rts

; DkNumA: A (under 256) as three places, spaces in front, into DKLINE from X.
        SUBROUTINE
DkNumA  ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100                ; carry clear: back once
        sty DKLINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta DKLINE+2,x
        sty DKLINE+1,x
        lda DKLINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta DKLINE,x
        lda DKLINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta DKLINE+1,x
.o      rts
