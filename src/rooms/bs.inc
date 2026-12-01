; Higher or lower. The console picks a page of a book, 100 pages to four
; million. You guess with a pointer on the pages still possible and fire;
; it says HIGHER or LOWER. The pointer goes back to the middle after each
; guess, so fire alone is halving: binary search. docs/rooms/higher-or-lower.md
; is the spec, and sims/bs_model.py the answer key the test compares this with.
;
; One room in the kit's picture: a help page first (BST 0), then the room.
; Pages are 24-bit numbers. A line of text is built a half at a time into
; BBUF, which can take a unit of its own (a number with its commas), then
; drawn. Every global label starts with Bs: all rooms share one set of names.

        include "bs_tab.inc"

; ================================================================ start and work
        SUBROUTINE
BsInit  lda #0
        sta BST
        sta BHLP
        rts

        SUBROUTINE
BsWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx BST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp BsEnter             ; fire: into the room
.help   lda BHLP                ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda BHLP
        ldx #HELP_BS
        jsr HelpStep
        inc BHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .pick
        jsr BsInput
.pick   lda BNEW                ; a page to pick first
        beq .clr
        jsr BsPick
        lda BNEW
        bne .out
.clr    lda BCLR                ; then clearing, a column a unit
        beq .fix
        TIME_LEFT 16
        bcc .out
        dec BCLR
        ldx BCLR
        jsr ClearCol
        jmp .clr
.fix    lda BFIX                ; then the pointer's bar, a piece a unit
        beq .text
        TIME_LEFT 20
        bcc .out
        dec BFIX
        ldx BFIX
        jsr BsBarPiece
        jmp .fix
.text   lda BPH                 ; then the text: half a line built, then drawn
        lsr
        bcc .build
        TIME_LEFT TEXT_TICKS+2
        bcc .out2
        jsr DrawStr
        inc BPH
        lda BPH
        and #3
        sta BPH
        jmp .text
.build  lda BPH
        bne .b
        lda BTX
        ora BTX+1
        beq .out2
.b      TIME_LEFT 43            ; 40.5 measured: a number of seven digits and its commas
        bcc .out2
        jsr BsBuild
        inc BPH
        jmp .text
.out2   rts

; BsEnter: from the help page. The dice from the frame count, as Sorting race's.
        SUBROUTINE
BsEnter lda frame
        eor #$E1
        sta BSEED
        lda frame
        eor #$AC
        sta BSEED+1
        lda #BS_START
        sta BSZ
        lda #12
        sta BCLR
        lda #18
        sta BFIX
; BsNew: a new game: a page to pick, the whole book, the pointer in the middle.
BsNew   lda #1
        sta BNEW
        lda #BS_READY
        sta BST
        lda #0
        sta BCNT
        sta BLN
        sta BPH
        sta BLO+1
        sta BLO+2
        lda #1
        sta BLO
        ldx BSZ
        lda BsN0,x
        sta BHI
        lda BsN1,x
        sta BHI+1
        lda BsN2,x
        sta BHI+2
        lda #$FF                ; every line of text
        sta BTX
        lda #$03
        sta BTX+1
        lda #BS_MIDDLE
        sta BSLOT
; BsMoved: the pointer, or the pages left, changed: the page it is on, and the cursor.
BsMoved jsr BsPreview
        lda BTX+1
        ora #$01                ; the status line
        sta BTX+1
        lda BST
        cmp #BS_FOUND
        beq .hide
        lda BSLOT
        asl
        sta t0
        asl
        adc t0                  ; x 6
        ldy #BS_CUR_ROW
        jmp SetCursor
.hide   lda #$FF
        sta cur
        rts

; BsPick: roll a page from 0 to the book's size less one, and add one. One too
; big is rolled again, with the time looked at before each try.
        SUBROUTINE
BsPick  TIME_LEFT 5
        bcc .out
        ldx BSZ
        jsr BsRoll
        and BsMask0,x
        sta BSEC
        jsr BsRoll
        and BsMask1,x
        sta BSEC+1
        jsr BsRoll
        and BsMask2,x
        sta BSEC+2
        lda BSEC                ; under the size?
        cmp BsN0,x
        lda BSEC+1
        sbc BsN1,x
        lda BSEC+2
        sbc BsN2,x
        bcs BsPick
        inc BSEC                ; it is: one more is the page
        bne .ok
        inc BSEC+1
        bne .ok
        inc BSEC+2
.ok     lda #0
        sta BNEW
.out    rts

; BsRoll: Sorting race's xorshift. A: the new high byte. X is kept.
        SUBROUTINE
BsRoll  lda BSEED+1
        lsr
        lda BSEED
        ror
        eor BSEED+1
        sta BSEED+1
        ror
        eor BSEED
        sta BSEED
        eor BSEED+1
        sta BSEED+1
        rts

; BsPreview: BG = lo + (hi - lo) x slot / 16.
        SUBROUTINE
BsPreview
        sec
        lda BHI
        sbc BLO
        sta BNUM
        lda BHI+1
        sbc BLO+1
        sta BNUM+1
        lda BHI+2
        sbc BLO+2
        sta BNUM+2
        lda #0
        sta BP
        sta BP+1
        sta BP+2
        sta BP+3
        lda BSLOT
        asl
        asl
        asl
        asl
        sta t0                  ; the slot's four bits, highest first
        ldy #4
.bit    asl BP                  ; the product twice over
        rol BP+1
        rol BP+2
        rol BP+3
        asl t0
        bcc .next
        clc                     ; and the pages left once more
        lda BP
        adc BNUM
        sta BP
        lda BP+1
        adc BNUM+1
        sta BP+1
        lda BP+2
        adc BNUM+2
        sta BP+2
        bcc .next
        inc BP+3
.next   dey
        bne .bit
        ldy #4
.shr    lsr BP+3                ; over 16
        ror BP+2
        ror BP+1
        ror BP
        dey
        bne .shr
        clc
        lda BLO
        adc BP
        sta BG
        lda BLO+1
        adc BP+1
        sta BG+1
        lda BLO+2
        adc BP+2
        sta BG+2
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down, then left, then right: as the model.
        SUBROUTINE
BsInput lda BNEW
        bne .out
        lda btnNew
        and #$01
        beq .nr
        jmp BsNew
.nr     lda btnNew
        bpl .stick
        lda BST
        cmp #BS_FOUND
        bne .guess
        jmp BsNew               ; found: another page
.guess  jmp BsGuess
.stick  lda joyNew
        and #$30
        beq .lr
        and #$10                ; up: a bigger book
        beq .down
        ldx BSZ
        inx
        cpx #BS_NSIZES
        bcc .size
        ldx #0
        beq .size
.down   ldx BSZ
        dex
        bpl .size
        ldx #BS_NSIZES-1
.size   stx BSZ
        jmp BsNew
.lr     lda BST
        cmp #BS_READY
        bne .out
        lda joyNew
        and #$40
        beq .nl
        lda BSLOT               ; left
        cmp #2
        bcc .out
        dec BSLOT
        jmp BsMoved
.nl     lda joyNew
        bpl .out
        lda BSLOT               ; right
        cmp #15
        bcs .out
        inc BSLOT
        jmp BsMoved
.out    rts

; BsGuess: the page the pointer is on. Found, higher or lower; the log, the
; range, the pointer back in the middle.
        SUBROUTINE
BsGuess lda BCNT
        cmp #255
        beq .c
        inc BCNT
.c      lda BLN                 ; the log: room for one more, the oldest dropped if full
        cmp #6
        bcc .room
        ldx #0
.sh     lda BLOG+3,x
        sta BLOG,x
        inx
        cpx #15
        bne .sh
        ldx #0
.sw     lda BLOGW+1,x
        sta BLOGW,x
        inx
        cpx #5
        bne .sw
        dec BLN
.room   lda BLN
        asl
        adc BLN                 ; x 3
        tax
        lda BG
        sta BLOG,x
        lda BG+1
        sta BLOG+1,x
        lda BG+2
        sta BLOG+2,x
        lda BG                  ; the page, against the guess
        cmp BSEC
        bne .ne
        lda BG+1
        cmp BSEC+1
        bne .ne
        lda BG+2
        cmp BSEC+2
        bne .ne
        lda #BS_FOUND           ; found
        sta BST
        CHIME
        ldx #2
.f      lda BG,x
        sta BLO,x
        sta BHI,x
        dex
        bpl .f
        lda #2
        bne .word
.ne     lda BSEC                ; is the page higher than the guess?
        cmp BG
        lda BSEC+1
        sbc BG+1
        lda BSEC+2
        sbc BG+2
        bcc .lower
        clc                     ; higher: lo = guess + 1
        lda BG
        adc #1
        sta BLO
        lda BG+1
        adc #0
        sta BLO+1
        lda BG+2
        adc #0
        sta BLO+2
        lda #0
        beq .word
.lower  sec                     ; lower: hi = guess - 1
        lda BG
        sbc #1
        sta BHI
        lda BG+1
        sbc #0
        sta BHI+1
        lda BG+2
        sbc #0
        sta BHI+2
        lda #1
.word   ldx BLN
        sta BLOGW,x
        inc BLN
        lda BTX
        ora #$FF                ; the guesses, the range, the pages left
        sta BTX
        lda BTX+1
        ora #$01                ; and the status line
        sta BTX+1
        lda #BS_MIDDLE
        sta BSLOT
        jmp BsMoved

; ================================================================ the text
; BsBuild: the next half line into BBUF, or the place in ROM it comes from,
; and where it goes. BPH 0: the left half of the first line waiting, 2: the right half.
        SUBROUTINE
BsBuild lda BPH
        bne .have
        ldx #0                  ; the first line waiting, and its bit taken away
        lda BTX
        bne .lo
        ldx #8
        lda BTX+1
.lo     lsr
        bcs .hit
        inx
        bne .lo
.hit    stx BPC
        txa
        and #7
        tay
        lda BsBitN,y
        cpx #8
        bcs .hi
        and BTX
        sta BTX
        jmp .have
.hi     and BTX+1
        sta BTX+1
.have   ldx BPC
        lda BsRow,x
        sta trow
        lda #12
        sta tlen
        lda #<BBUF              ; built here unless it comes from ROM
        sta tptr
        lda #0
        sta tptr+1
        lda BPH
        beq .left
        lda #12
.left   sta tcol
        cpx #6
        bcs .n6
        jmp BsLogHalf
.n6     bne .n7
        jmp BsRangeHalf
.n7     cpx #7
        bne .n8
        lda BPH
        bne .pagesr
        jsr BsLeftNum           ; pages left
        ldx #12
        jmp BsComma
.pagesr ldx #2                  ; one page left, or more?
.eq     lda BLO,x
        cmp BHI,x
        bne .many
        dex
        bpl .eq
        lda #<BsLeft1
        ldy #>BsLeft1
        jmp BsRom
.many   lda #<BsLeftR
        ldy #>BsLeftR
        jmp BsRom
.n8     cpx #8
        bne .knob
        jmp BsStatusHalf
.knob   lda BSZ                 ; the knob line: the book's size and its most
        asl
        sta t0
        asl
        adc t0                  ; x 6
        asl
        asl                     ; x 24
        ldx BPH
        beq .k
        adc #12
.k      clc
        adc #<BsKnob
        pha
        lda #>BsKnob
        adc #0
        tay
        pla
        jmp BsRom

BsBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

; BsRom: the half line is in ROM at A (low), Y (high).
BsRom   sta tptr
        sty tptr+1
        rts

; BsLogHalf: guess X of the log: its number and page, or what it was told.
        SUBROUTINE
BsLogHalf
        cpx BLN
        bcc .there
        lda #<(BsWord+36)       ; none yet: twelve spaces
        ldy #>(BsWord+36)
        jmp BsRom
.there  lda BPH
        beq .left
        lda BLOGW,x             ; what it was told
        asl
        asl
        sta t0
        asl
        adc t0                  ; x 12
        adc #<BsWord
        pha
        lda #>BsWord
        adc #0
        tay
        pla
        jmp BsRom
.left   stx BTMP
        txa                     ; its page
        asl
        adc BTMP
        tax
        lda BLOG,x
        sta BNUM
        lda BLOG+1,x
        sta BNUM+1
        lda BLOG+2,x
        sta BNUM+2
        ldx #12
        jsr BsComma
        lda BCNT                ; and its number: count - entries + 1 + X
        sec
        sbc BLN
        sec
        adc BTMP
        jmp BsByte3

; BsRangeHalf: the first page still possible on the left, the last on the right.
        SUBROUTINE
BsRangeHalf
        ldx #2
        lda BPH
        bne .hi
.lo     lda BLO,x
        sta BNUM,x
        dex
        bpl .lo
        ldx #12
        jsr BsComma
        ldy #0                  ; to the left: move it along
.mv     lda BBUF,x
        sta BBUF,y
        iny
        inx
        cpx #12
        bne .mv
        lda #" "
.sp     cpy #12
        beq .out
        sta BBUF,y
        iny
        bne .sp
.out    rts
.hi     lda BHI,x
        sta BNUM,x
        dex
        bpl .hi
        ldx #12
        jmp BsComma

; BsLeftNum: BNUM = hi - lo + 1.
        SUBROUTINE
BsLeftNum
        sec
        lda BHI
        sbc BLO
        sta BNUM
        lda BHI+1
        sbc BLO+1
        sta BNUM+1
        lda BHI+2
        sbc BLO+2
        sta BNUM+2
        inc BNUM
        bne .out
        inc BNUM+1
        bne .out
        inc BNUM+2
.out    rts

; BsStatusHalf: guessing, the page the pointer is on and FIRE: GUESS; found,
; FOUND IT IN and how many guesses.
        SUBROUTINE
BsStatusHalf
        lda BST
        cmp #BS_FOUND
        beq .found
        lda BPH
        bne .fire
        ldx #2
.g      lda BG,x
        sta BNUM,x
        dex
        bpl .g
        ldx #11
        jsr BsComma
        lda #"?"
        sta BBUF+11
        rts
.fire   lda #<BsFire
        ldy #>BsFire
        jmp BsRom
.found  lda BPH
        bne .count
        lda #<BsFound
        ldy #>BsFound
        jmp BsRom
.count  ldx #8
.c      lda BsGuesses,x
        sta BBUF+3,x
        dex
        bpl .c
        lda BCNT
; BsByte3: A as three places, spaces in front, in BBUF 0-2.
BsByte3 ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100
        sty BBUF
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"
        sta BBUF+2
        sty BBUF+1
        lda BBUF                ; the zeros in front are spaces
        cmp #"0"
        bne .out
        lda #" "
        sta BBUF
        lda BBUF+1
        cmp #"0"
        bne .out
        lda #" "
        sta BBUF+1
.out    rts

; BsComma: BNUM with its commas, ending just before BBUF X, and spaces in
; front of it to BBUF 0. Leaves X at its first character. BNUM is used up.
        SUBROUTINE
BsComma stx BTMP+1
        ldx #0                  ; its seven digits, by taking away powers of ten
.p      ldy #0
.s      lda BNUM
        sec
        sbc BsPow0,x
        sta t0
        lda BNUM+1
        sbc BsPow1,x
        sta mb
        lda BNUM+2
        sbc BsPow2,x
        bcc .d
        sta BNUM+2
        lda mb
        sta BNUM+1
        lda t0
        sta BNUM
        iny
        bne .s
.d      sty BDIG,x
        inx
        cpx #6
        bne .p
        lda BNUM
        sta BDIG+6
        ldy #0                  ; the first digit that is not a zero in front
.f      lda BDIG,y
        bne .g
        iny
        cpy #6
        bne .f
.g      sty t0
        ldx BTMP+1
        ldy #6                  ; from the last digit back, a comma before each three
.w      lda BDIG,y
        ora #"0"
        dex
        sta BBUF,x
        cpy t0
        beq .pad
        dey
        cpy #3
        beq .comma
        cpy #0
        bne .w
.comma  dex
        lda #","
        sta BBUF,x
        jmp .w
.pad    stx BTMP+1
        lda #" "
.sp     dex
        bmi .done
        sta BBUF,x
        jmp .sp
.done   ldx BTMP+1
        rts

; ================================================================ the picture
; BsBarPiece: piece X of the pointer's bar. 17 the line, 1-15 a slot's tick
; (taller at the quarters), 16 and 0 the two ends.
        SUBROUTINE
BsBarPiece
        cpx #17
        bne .tick
        ldx #11                 ; the line
.ln     stx BTMP
        ldy #BS_BAR_ROW
        lda #$FF
        jsr PicOr
        ldx BTMP
        dex
        bpl .ln
        rts
.tick   txa
        beq .right
        cmp #16
        beq .left
        asl                     ; a slot: column 6k
        sta t0
        asl
        adc t0
        sta BTMP
        lda #BS_TICK_TOP
        cpx #4
        beq .big
        cpx #8
        beq .big
        cpx #12
        bne .rows
.big    lda #BS_BIG_TOP
.rows   sta BTMP+1              ; rows from here to the line
.r      ldx BTMP
        ldy BTMP+1
        jsr Plot
        inc BTMP+1
        lda BTMP+1
        cmp #BS_BAR_ROW
        bne .r
        rts
.left   lda #0
        beq .end
.right  lda #95
.end    sta BTMP
        lda #BS_BIG_TOP
        sta BTMP+1
.e      ldx BTMP
        ldy BTMP+1
        jsr Plot
        inc BTMP+1
        lda BTMP+1
        cmp #BS_END_BOTTOM+1
        bne .e
        rts
