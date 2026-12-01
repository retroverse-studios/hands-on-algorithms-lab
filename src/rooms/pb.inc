; Pack the bag. Eight things, each with kilos and a worth, and a bag that
; holds only so many kilos. Greedy takes the best value for its weight
; first, then the next, whatever still fits; then every one of the 256 bags
; is tried for the best. docs/rooms/pack-the-bag.md is the spec, and
; sims/pb_model.py the answer key the test compares this with.
; Every global label starts with Pb.

        include "pb_tab.inc"

PB_T_GREEDY     = 36            ; greedy's step: a thing looked at, and drawn in the bag. Measured 33.4
PB_T_TRY        = 44            ; eight bags tried: 40.3
PB_T_ROW        = 40            ; a row of the things: 37.2
PB_T_BAG        = 43            ; a bag's outline: 39.5
PB_T_SORT       = 38            ; a thing put in order, up to 7 compares: 32.6
PB_T_SEG        = 35            ; a thing drawn in the best bag: 32.2
PB_T_TEXT       = 40            ; half a line, built and drawn: 36.4

; ================================================================ start and work
        SUBROUTINE
PbInit  lda #0
        sta PBST
        sta PBHLP
        rts

        SUBROUTINE
PbWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx PBST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp PbEnter             ; fire: into the room
.help   lda PBHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda PBHLP
        ldx #HELP_PB
        jsr HelpStep
        inc PBHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .g
        jsr PbInput
        jsr PbClock
.g      lda PBGDUE              ; greedy's step, due on the clock
        beq .s
        TIME_LEFT PB_T_GREEDY
        bcc .out
        lda #0
        sta PBGDUE
        jsr PbGreedy
.s      lda PBSDUE              ; or the bags to try this frame
        beq .clr
        TIME_LEFT PB_T_TRY
        bcc .out
        lda #0
        sta PBSDUE
        jsr PbTry
.clr    lda PBCLR               ; clearing, a column a unit
        beq .rows
        TIME_LEFT 16
        bcc .out
        dec PBCLR
        ldx PBCLR
        jsr ClearCol
        jmp .clr
.rows   lda PBIROW              ; the things, a row a unit
        beq .bags
        TIME_LEFT PB_T_ROW
        bcc .out2
        dec PBIROW
        jsr PbThingRow
        jmp .rows
.bags   lda PBBAGS              ; the bags' outlines
        beq .sort
        TIME_LEFT PB_T_BAG
        bcc .out2
        dec PBBAGS
        jsr PbBag
        jmp .bags
.sort   lda PBSORT              ; the things in order, best buy first
        cmp #8
        bcs .bdr
        TIME_LEFT PB_T_SORT
        bcc .out2
        jsr PbSortStep
        inc PBSORT
        jmp .sort
.bdr    lda PBBDR               ; done: the best bag, a thing a unit
        cmp #8
        bcs .text
        TIME_LEFT PB_T_SEG
        bcc .out2
        jsr PbBestSeg
        jmp .bdr
.text   lda PBTXT               ; then the text, half a line a unit
        ora PBHALF
        beq .out2
        TIME_LEFT PB_T_TEXT
        bcc .out2
        jsr PbText
        jmp .text
.out2   rts

; PbEnter: from the help page: the first things, the middle bag.
        SUBROUTINE
PbEnter lda #PB_START_LIMIT
        sta PBLIM
        lda frame
        sta PBSEED
        ora #1
        sta PBSEED+1
; PbFirst: RESET's things, and nothing counted.
PbFirst ldx #7
.c      lda PbFirstW,x
        sta PBW,x
        lda PbFirstV,x
        sta PBV,x
        dex
        bpl .c
PbZero  lda #0
        sta PBLOST
        sta PBN
; PbStart: pack these things: put them in order, greedy, then every bag.
PbStart lda #PB_GREEDY
        sta PBST
        ldx #7
.o      txa
        sta PBORD,x
        dex
        bpl .o
        lda #1
        sta PBSORT
        lda #0
        sta PBGI
        sta PBGW
        sta PBGV
        sta PBGDUE
        sta PBSDUE
        sta PBTRY
        sta PBTRY+1
        sta PBBM
        sta PBBW
        sta PBBV
        sta PBHALF
        lda #8
        sta PBBDR
        sta PBREF
        lda #PB_GAP
        sta PBGTCK
        lda #12
        sta PBCLR
        lda #16
        sta PBIROW
        lda #2
        sta PBBAGS
        lda #$7F
        sta PBTXT
        rts

; PbDeal: eight new things from the dice: kilos 1-9, then worth 1-8.
        SUBROUTINE
PbDeal  ldx #0
.t      stx PBTMP+3
.w      jsr PbRoll
        and #15
        cmp #9
        bcs .w
        adc #1
        ldx PBTMP+3
        sta PBW,x
.v      jsr PbRoll
        and #7
        clc
        adc #1
        ldx PBTMP+3
        sta PBV,x
        inx
        cpx #8
        bne .t
        rts

; PbRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
PbRoll  lda PBSEED+1
        lsr
        lda PBSEED
        ror
        eor PBSEED+1
        sta PBSEED+1
        ror
        eor PBSEED
        sta PBSEED
        eor PBSEED+1
        sta PBSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
PbInput lda btnNew
        and #$01
        beq .nr
        jmp PbFirst
.nr     lda btnNew
        bpl .stick
        lda PBST
        cmp #PB_DONE
        bne .out
        jsr PbDeal
        jmp PbStart
.stick  lda joyNew
        and #$30
        beq .out
        and #$10
        beq .down
        ldx PBLIM               ; up: a bigger bag
        cpx #2
        bcs .out
        inc PBLIM
        jmp PbZero
.down   ldx PBLIM
        beq .out
        dec PBLIM
        jmp PbZero
.out    rts

; PbClock: once a frame, when nothing is left to draw and the things are
; in order. Greedy steps every PB_GAP frames; the bags are tried every frame.
        SUBROUTINE
PbClock lda PBCLR
        ora PBIROW
        ora PBBAGS
        bne .out
        lda PBSORT
        cmp #8
        bcc .out
        lda PBST
        cmp #PB_GREEDY
        bne .srch
        dec PBGTCK
        bne .out
        lda #PB_GAP
        sta PBGTCK
        lda #1
        sta PBGDUE
.out    rts
.srch   cmp #PB_SEARCH
        bne .out
        lda #1
        sta PBSDUE
        dec PBREF
        bne .out
        lda #8
        sta PBREF
        lda PBTXT
        ora #$20                ; the count of bags tried
        sta PBTXT
        rts

; ================================================================ packing
; PbGreedy: the next thing, best buy first. The first gets a line under it.
; If it fits, into greedy's bag.
        SUBROUTINE
PbGreedy
        ldx PBGI
        bne .fit
        ldx PBORD               ; the best buy: a line under it
        jsr PbSlot
        lda #PB_MARK
        sec
        jsr PicSpan
.fit    jsr PbThing
        lda PBGW
        clc
        adc PBW,x
        ldy PBLIM
        cmp PbLimits,y
        beq .take
        bcs .next
.take   txa                     ; a click as greedy takes it
        pha
        CLICK
        pla
        tax
        lda PBGW                ; drawn from the kilos so far
        ldy PbBagTop
        jsr PbSeg
        jsr PbThing
        lda PBGW
        clc
        adc PBW,x
        sta PBGW
        lda PBGV
        clc
        adc PBV,x
        sta PBGV
        lda PBTXT
        ora #$04                ; greedy's line
        sta PBTXT
.next   inc PBGI
        lda PBGI
        cmp #8
        bne .out
        lda #PB_SEARCH          ; greedy is done: now every bag
        sta PBST
        lda PBTXT
        ora #$28                ; the best line and the status
        sta PBTXT
.out    rts

; PbThing: X = the thing greedy is at.
PbThing ldx PBGI
        lda PBORD,x
        tax
        rts

; PbSlot: thing X's first dot in X and its last in Y: 12 a thing, 1 a kilo.
        SUBROUTINE
PbSlot  lda PBW,x
        sta PBTMP+1
        txa
        asl
        asl
        sta PBTMP               ; 4k
        asl
        adc PBTMP               ; 12k
        sta PBTMP
        clc
        adc PBTMP+1
        tay
        ldx PBTMP
        inx
        rts

; PbSeg: thing X in a bag whose top row is Y, from A kilos in: 4 dots a
; kilo less one, on the four rows inside.
        SUBROUTINE
PbSeg   asl
        asl
        adc #PB_BAGX
        sta PBTMP               ; the first dot
        lda PBW,x
        asl
        asl
        adc PBTMP
        sec
        sbc #2
        sta PBTMP+1             ; the last
        iny
        sty PBTMP+3             ; the row
        tya
        clc
        adc #4
        sta PBTMP+2             ; one past the last row
.r      lda PBTMP+3
        ldx PBTMP
        ldy PBTMP+1
        sec
        jsr PicSpan
        inc PBTMP+3
        lda PBTMP+3
        cmp PBTMP+2
        bne .r
        rts

; PbTry: the next PB_TRIES bags, a bit a thing. The best is the first with
; the most worth that fits.
        SUBROUTINE
PbTry   lda #PB_TRIES
        sta PBTMP+3
.m      lda PBTRY
        sta PBTMP+2
        lda #0
        sta PBTMP               ; kilos
        sta PBTMP+1             ; worth
        ldx #0
.b      lsr PBTMP+2
        bcc .nb
        lda PBTMP
        clc
        adc PBW,x
        sta PBTMP
        lda PBTMP+1
        clc
        adc PBV,x
        sta PBTMP+1
.nb     inx
        cpx #8
        bne .b
        ldy PBLIM
        lda PbLimits,y
        cmp PBTMP               ; fits?
        bcc .no
        lda PBBV
        cmp PBTMP+1             ; worth more than the best so far?
        bcs .no
        lda PBTRY
        sta PBBM
        lda PBTMP
        sta PBBW
        lda PBTMP+1
        sta PBBV
        lda PBTXT
        ora #$08                ; the best line
        sta PBTXT
.no     inc PBTRY
        bne .more
        inc PBTRY+1             ; 256: every bag tried
        jmp PbDone
.more   dec PBTMP+3
        bne .m
        rts

; PbDone: counted, and the best bag to draw.
        SUBROUTINE
PbDone  lda #PB_DONE
        sta PBST
        lda PBN
        cmp #255
        beq .nc
        inc PBN
        lda PBGV
        cmp PBBV
        bcs .nc
        inc PBLOST
.nc     lda #0
        sta PBBDR
        sta PBBU
        lda PBTXT
        ora #$38                ; best, the tally, the status
        sta PBTXT
        lda PBGV                ; greedy lost: a buzz. Greedy as good: a chime
        cmp PBBV
        bcs .same
        BUZZ
        rts
.same   CHIME
        rts

; PbBestSeg: thing PBBDR, if the best bag has it, drawn in it.
        SUBROUTINE
PbBestSeg
        ldx PBBDR
        inc PBBDR
        lda PBBM
        and PbBit,x
        beq .out
        lda PBBU
        ldy PbBagTop+1
        jsr PbSeg
        ldx PBBDR
        dex
        lda PBBU
        clc
        adc PBW,x
        sta PBBU
.out    rts

; PbThingRow: row PBIROW of the things, from the bottom: a thing worth v
; is 2v rows tall.
        SUBROUTINE
PbThingRow
        ldx #0
.k      stx PBTMP+2
        lda PBV,x
        asl
        cmp PBIROW
        beq .nx
        bcc .nx
        jsr PbSlot
        lda #PB_BASE
        sec
        sbc PBIROW
        sec
        jsr PicSpan
.nx     ldx PBTMP+2
        inx
        cpx #8
        bne .k
        rts

; PbBag: bag PBBAGS's outline: 4 dots a kilo inside.
        SUBROUTINE
PbBag   ldx PBBAGS
        lda PbBagTop,x
        sta PBTMP+2
        lda PbBagBot,x
        sta PBTMP+3
        ldy PBLIM
        lda PbLimits,y
        asl
        asl
        adc #PB_BAGX
        sta PBTMP+1             ; the right side
        lda PBTMP+2
        ldx #PB_BAGX-1
        ldy PBTMP+1
        sec
        jsr PicSpan
        lda PBTMP+3
        ldx #PB_BAGX-1
        ldy PBTMP+1
        sec
        jsr PicSpan
        lda PBTMP+2
        ldx #PB_BAGX-1
        ldy PBTMP+3
        jsr PicVert
        lda PBTMP+2
        ldx PBTMP+1
        ldy PBTMP+3
        jmp PicVert

; PbSortStep: thing PBSORT moves ahead of each worse buy before it.
        SUBROUTINE
PbSortStep
        ldx PBSORT
.j      stx PBTMP+3
        lda PBORD,x
        sta PBTMP+2
        lda PBORD-1,x
        tax
        jsr PbBetter
        bcc .out
        ldx PBTMP+3
        lda PBORD,x
        pha
        lda PBORD-1,x
        sta PBORD,x
        pla
        sta PBORD-1,x
        dex
        bne .j
.out    rts

; PbBetter: carry set if thing PBTMP+2 is a better buy than thing X:
; its worth times X's kilos is more than X's worth times its kilos.
        SUBROUTINE
PbBetter
        ldy PBTMP+2
        lda PBV,y
        sta PBTMP
        lda PBW,x
        sta PBTMP+1
        jsr PbMul
        pha
        lda PBV,x
        sta PBTMP
        ldy PBTMP+2
        lda PBW,y
        sta PBTMP+1
        jsr PbMul
        sta PBTMP
        pla
        cmp PBTMP
        beq .eq
        rts
.eq     clc
        rts

; PbMul: A = PBTMP times PBTMP+1 (under 16). Uses Y.
        SUBROUTINE
PbMul   lda #0
        ldy #4
.l      lsr PBTMP+1
        bcc .n
        clc
        adc PBTMP
.n      asl PBTMP
        dey
        bne .l
        rts

; ================================================================ the text
; PbText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0 kilos, 1 worth, 2 greedy, 3 best, 4 the
; tally, 5 status, 6 knob.
        SUBROUTINE
PbText  lda PBHALF
        beq .new
        lda #0
        sta PBHALF
        lda #12
        ldy #<(PBLINE+12)
        bne .draw
.new    lda PBTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx PBLN
        lda PbBit,x
        eor #$FF
        and PBTXT
        sta PBTXT
        jsr .go
        lda #1
        sta PBHALF
        lda #0
        ldy #<PBLINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx PBLN
        lda PbRow,x
        sta trow
        jmp DrawStr
.go     txa
        asl
        tax
        lda PbBuild+1,x
        pha
        lda PbBuild,x
        pha
        rts

PbBuild .word PbBKilos-1, PbBWorth-1, PbBGreedy-1, PbBBest-1, PbBTally-1, PbBStatus-1, PbBKnob-1

        SUBROUTINE
PbBKilos
        ldx #0
        ldy #0
.k      lda #" "
        sta PBLINE,y
        sta PBLINE+2,y
        lda PBW,x
        ora #"0"
        sta PBLINE+1,y
        iny
        iny
        iny
        inx
        cpx #8
        bne .k
        rts

        SUBROUTINE
PbBWorth
        ldx #0
        ldy #0
.k      lda #" "
        sta PBLINE,y
        sta PBLINE+2,y
        lda PBV,x
        ora #"0"
        sta PBLINE+1,y
        iny
        iny
        iny
        inx
        cpx #8
        bne .k
        rts

PbBGreedy
        lda #PB_L_GREEDY
        jsr PbTpl
        lda PBGW
        ldx #8
        jsr PbNumA
        lda PBGV
        ldx #21
        jmp PbNumA

PbBBest lda #PB_L_BEST
        jsr PbTpl
        lda PBBW
        ldx #8
        jsr PbNumA
        lda PBBV
        ldx #21
        jmp PbNumA

PbBTally
        lda #PB_L_TALLY
        jsr PbTpl
        lda PBLOST
        ldx #12
        jsr PbNumA
        lda PBN
        ldx #19
        jmp PbNumA

PbBKnob lda #PB_L_KNOB
        jsr PbTpl
        ldy PBLIM
        lda PbLimits,y
        ldx #9
        jmp PbNumA

        SUBROUTINE
PbBStatus
        lda PBST
        cmp #PB_GREEDY
        bne .s
        lda #PB_L_PACKING
        jmp PbTpl
.s      cmp #PB_SEARCH
        bne .d
        lda #PB_L_TRYING
        jsr PbTpl
        lda PBTRY
        sta PBTMP
        lda PBTRY+1
        sta PBTMP+1
        ldx #7
        jmp PbNum
.d      lda PBGV                ; done: did greedy lose, and was the best buy left out?
        cmp PBBV
        bcs .same
        ldx PBORD
        lda PbBit,x
        and PBBM
        bne .loses
        lda #PB_L_LEAVES
        jmp PbTpl
.loses  lda #PB_L_LOSES
        jmp PbTpl
.same   lda #PB_L_SAME
        jmp PbTpl

; PbTpl: line A of the model's, into PBLINE.
        SUBROUTINE
PbTpl   tax
        lda PbTplLo,x
        sta PBTMP+2
        lda PbTplHi,x
        sta PBTMP+3
        ldy #23
.c      lda (PBTMP+2),y
        sta PBLINE,y
        dey
        bpl .c
        rts

; PbNum: PBTMP (16 bits, under 1,000) as three places, spaces in front,
; into PBLINE from X. PbNumA: A, the same.
        SUBROUTINE
PbNumA  sta PBTMP
        lda #0
        sta PBTMP+1
PbNum   ldy #"0"-1
.h      iny
        lda PBTMP
        sec
        sbc #100
        sta PBTMP
        lda PBTMP+1
        sbc #0
        sta PBTMP+1
        bcs .h
        lda PBTMP
        adc #100                ; carry clear: back once
        sty PBLINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta PBLINE+2,x
        sty PBLINE+1,x
        lda PBLINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta PBLINE,x
        lda PBLINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta PBLINE+1,x
.o      rts
