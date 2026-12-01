; Squeeze the picture. The top 48 rows of the picture are a canvas, 576
; bytes kept plainly. Run-length encoding keeps it as runs of dark and light
; instead, each run a byte. The player draws with the cursor, or RESET
; gives the next ready-made picture, and the room counts the squeezed size
; again whenever the picture changes. docs/rooms/squeeze-the-picture.md is
; the spec, and sims/sq_model.py the answer key the test compares this with.
;
; Every global label starts with Rl (run length).

        include "sq_tab.inc"

RL_T_MAKE       = 30            ; a row of the picture, or a span of the house: measured in the spec
RL_T_COUNT      = 40            ; half a row counted
RL_T_PCT        = 21            ; the percent
RL_T_TEXT       = 46            ; half a line, built and drawn

; ================================================================ start and work
        SUBROUTINE
RlInit  lda #0
        sta RLST
        sta RLHLP
        rts

        SUBROUTINE
RlWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx RLST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp RlEnter             ; fire: into the room
.help   lda RLHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda RLHLP
        ldx #HELP_SQ
        jsr HelpStep
        inc RLHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr RlInput
.clr    lda RLCLR               ; clearing, a column a unit
        beq .make
        TIME_LEFT 16
        bcc .out
        dec RLCLR
        ldx RLCLR
        jsr ClearCol
        jmp .clr
.make   lda RLMK                ; then the picture, a row or a span a unit
        beq .count
        TIME_LEFT RL_T_MAKE
        bcc .out
        dec RLMK
        jsr RlMake
        jmp .make
.count  lda RLDIRTY             ; then the count, from the top again if it changed
        beq .c2
        jsr RlStart
.c2     lda RLROW
        bmi .text
        TIME_LEFT RL_T_COUNT
        bcc .out2
        jsr RlCount
        jmp .c2
.text   lda RLPDUE              ; the percent, once a count is done
        beq .t2
        TIME_LEFT RL_T_PCT
        bcc .out2
        lda #0
        sta RLPDUE
        jsr RlPct
.t2     lda RLTXT               ; then the text, half a line a unit
        beq .out2
        TIME_LEFT RL_T_TEXT
        bcc .out2
        jsr RlText
        jmp .t2
.out2   rts

; RlEnter: from the help page. The dice are seeded from the frame count.
        SUBROUTINE
RlEnter lda #1
        sta RLST
        sta RLMODE
        lda frame
        sta RLSEED
        ora #1
        sta RLSEED+1
        lda #RL_X0
        sta RLX
        lda #RL_Y0
        sta RLY
        lda #0
        sta RLHOLD
        sta RLHAVE
        lda #$FF
        sta RLROW
        lda #RL_START
        sta RLPIC
        jsr RlCursor
; RlNew: picture RLPIC made afresh, and everything drawn again.
RlNew   lda #12
        sta RLCLR
        ldx RLPIC
        lda RlUnits,x
        sta RLMK
        lda #1
        sta RLDIRTY
        lda #$FF
        sta RLTXT
        rts

RlCursor
        lda RLX
        ldy RLY
        jmp SetCursor

; RlRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
RlRoll  lda RLSEED+1
        lsr
        lda RLSEED
        ror
        eor RLSEED+1
        sta RLSEED+1
        ror
        eor RLSEED
        sta RLSEED
        eor RLSEED+1
        sta RLSEED+1
        rts

; ================================================================ the controls
; RESET first (not while a picture is being made), then the stick, then fire.
        SUBROUTINE
RlInput lda RLCLR
        ora RLMK
        sta RLTMP+3             ; busy making a picture
        lda btnNew
        and #$01
        beq .mv
        lda RLTMP+3
        bne .mv
        lda RLPIC               ; RESET: the next picture
        clc
        adc #1
        cmp #5
        bcc .p
        lda #0
.p      sta RLPIC
        jmp RlNew
.mv     lda joy                 ; frames a direction has been held
        and #$F0
        beq .nh
        lda RLHOLD
        cmp #255
        beq .h
        inc RLHOLD
        bne .h
.nh     lda #0
        sta RLHOLD
.h      lda RLHOLD              ; held long enough: every frame; else only a new push
        cmp #RL_REPEAT
        lda joyNew
        bcc .k
        lda joy
.k      and #$F0
        sta RLTMP+2
        beq .paint
        and #$10                ; up
        beq .d
        lda RLY
        beq .d
        dec RLY
.d      lda RLTMP+2
        and #$20                ; down
        beq .l
        lda RLY
        cmp #47
        bcs .l
        inc RLY
.l      lda RLTMP+2
        and #$40                ; left
        beq .r
        lda RLX
        beq .r
        dec RLX
        dec RLX
.r      lda RLTMP+2             ; right
        bpl .cur
        lda RLX
        cmp #94
        bcs .cur
        inc RLX
        inc RLX
.cur    jsr RlCursor
.paint  lda RLTMP+3
        bne .o                  ; busy: no painting
        lda btn
        bpl .o                  ; fire not held
        lda btnNew
        bpl .apply
        jsr RlDot               ; a new press: on a lit dot it rubs out, else it paints
        beq .pt
        lda #0
        beq .sm
.pt     lda #1
.sm     sta RLMODE
.apply  lda RLMODE
        beq .er
        ldx RLX
        ldy RLY
        jsr Plot
        ldx RLX
        inx
        ldy RLY
        jsr Plot
        jmp .dirty
.er     ldx RLX
        ldy RLY
        jsr Unplot
        ldx RLX
        inx
        ldy RLY
        jsr Unplot
.dirty  CLICK                   ; the pen on the picture
        lda #1
        sta RLDIRTY
.o      rts

; RlDot: not zero if the dot under the cursor is lit.
        SUBROUTINE
RlDot   lda RLX
        lsr
        lsr
        lsr
        tax
        ldy RLY
        jsr PicGet
        sta RLTMP
        lda RLX
        and #7
        tax
        lda BitMask,x
        and RLTMP
        rts

; ================================================================ the pictures
; RlMake: unit RLMK of picture RLPIC: a span of the house, or a row.
        SUBROUTINE
RlMake  lda RLPIC
        cmp #2
        beq RlStripe
        bcs RlRow
RlHouse ldx RLMK                ; a span, lit or put out
        lda RlHX0,x
        sta RLTMP
        ldy RlHX1,x
        lda RlHOn,x
        lsr
        lda RlHRow,x
        ldx RLTMP
        jmp PicSpan
RlStripe
        lda RLMK                ; rows 0-3 lit, 4-7 dark, and so on
        and #4
        bne .o
        lda RLMK
        ldx #0
        ldy #95
        sec
        jmp PicSpan
.o      rts
; RlRow: bars ($F0 a byte) or noise (a roll a byte), the twelve bytes of row RLMK.
RlRow   lda #0
        sta RLTMP
.b      lda #$F0
        ldx RLPIC
        cpx #4
        bne .put
        jsr RlRoll
.put    ldx RLTMP
        ldy RLMK
        jsr PicOr
        inc RLTMP
        lda RLTMP
        cmp #12
        bne .b
        rts

; ================================================================ the count
; RlStart: the count from the top again.
        SUBROUTINE
RlStart lda RLROW
        bpl .c                  ; already counting: the status line says so
        lda RLTXT
        ora #$30
        sta RLTXT
.c      lda #0
        sta RLROW
        sta RLN
        sta RLN+1
        sta RLC
        sta RLL
        sta RLDIRTY
        rts

; RlCount: half row RLROW, six bytes, a dot at a time. A dot like the run
; makes it longer, and a run of 256 is written as 255 and 0 of the other
; colour; a dot not like it ends the run, a byte. After the last, the last run.
        SUBROUTINE
RlCount lda RLROW
        lsr
        sta RLTMP               ; the row
        lda #0
        bcc .l
        lda #6
.l      sta RLTMP+1             ; the first column of bytes
        lda #6
        sta RLTMP+2
.byte   ldx RLTMP+1
        ldy RLTMP
        jsr PicGet
        sta RLB
        ldx #8
.bit    asl RLB
        lda #0
        rol
        cmp RLC
        bne .chg
        inc RLL
        bne .nx
        inc RLL                 ; 256: 255 and a 0, two bytes, and this dot starts a run of 1
        inc RLN
        bne .one
        inc RLN+1
        bne .one
.chg    sta RLC
        lda #1
        sta RLL
.one    inc RLN
        bne .nx
        inc RLN+1
.nx     dex
        bne .bit
        inc RLTMP+1
        dec RLTMP+2
        bne .byte
        inc RLROW
        lda RLROW
        cmp #96
        bne .o
        inc RLN                 ; the end: the last run
        bne .e
        inc RLN+1
.e      lda RLN
        sta RLSHOWN
        lda RLN+1
        sta RLSHOWN+1
        lda #$FF
        sta RLROW
        lda #1
        sta RLHAVE
        sta RLPDUE              ; (A = 1) the percent next
        lda RLTXT
        ora #$38                ; the squeezed size and the status line
        sta RLTXT
.o      rts

; RlPct: RLSHOWN as a percent of 576, rounded: (25n + 72) / 144, in RLPCT.
        SUBROUTINE
RlPct   lda RLSHOWN             ; 8n, 24 bits, in RLDIG
        sta RLDIG
        lda RLSHOWN+1
        sta RLDIG+1
        lda #0
        sta RLDIG+2
        ldx #3
.s      asl RLDIG
        rol RLDIG+1
        rol RLDIG+2
        dex
        bne .s
        lda RLSHOWN             ; n + 72
        clc
        adc #72
        sta RLTMP
        lda RLSHOWN+1
        adc #0
        sta RLTMP+1
        lda #0
        sta RLTMP+2
        ldx #2                  ; and 8n, and 16n
.a      lda RLTMP
        clc
        adc RLDIG
        sta RLTMP
        lda RLTMP+1
        adc RLDIG+1
        sta RLTMP+1
        lda RLTMP+2
        adc RLDIG+2
        sta RLTMP+2
        asl RLDIG
        rol RLDIG+1
        rol RLDIG+2
        dex
        bne .a
        lda #0                  ; divided by 144, a bit at a time
        sta RLDIG
        ldx #24
.d      asl RLTMP
        rol RLTMP+1
        rol RLTMP+2
        rol RLDIG
        bcs .sub
        lda RLDIG
        cmp #144
        bcc .n
.sub    lda RLDIG
        sbc #144                ; carry set either way
        sta RLDIG
        inc RLTMP
.n      dex
        bne .d
        lda RLTMP
        sta RLPCT
        lda RLTMP+1
        sta RLPCT+1
        rts

; ================================================================ the text
; RlText: the first half line waiting, built and drawn. 0-1 the raw size,
; 2-3 the squeezed size, 4-5 the status line, 6-7 the picture.
        SUBROUTINE
RlText  lda RLTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    lda RlBitN,x
        and RLTXT
        sta RLTXT
        lda RlTextRow,x
        sta trow
        txa
        and #1
        beq .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #<RLBUF
        sta tptr
        lda #0
        sta tptr+1
        txa
        asl
        tax
        lda RlPiece+1,x
        pha
        lda RlPiece,x
        pha
        lda #" "                ; a blank half line to build on
        ldx #11
.sp     sta RLBUF,x
        dex
        bpl .sp
        rts

RlPiece .word RlRawLT-1, RlRawRT-1, RlSqLT-1, RlSqRT-1, RlStatL-1, RlStatR-1, RlPicLT-1, RlPicRT-1
RlBitN  .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

RlRawLT lda #<RlRawL
        ldy #>RlRawL
        jmp RlRom
RlRawRT lda #<RlRawR
        ldy #>RlRawR
        jmp RlRom
RlSqLT  lda #<RlSqL
        ldy #>RlSqL
        jmp RlRom
RlSqRT  lda RLHAVE              ; the last full count, with its comma, and " BYTES"
        beq RlDraw
        lda RLSHOWN
        sta RLTMP
        lda RLSHOWN+1
        sta RLTMP+1
        ldx #5
        jsr RlNum
        ldy #0
        ldx #5
        lda #6
        jsr RlCopy
RlDraw  jmp DrawStr

RlStatL lda RLROW               ; counting: "COUNTING..."
        bmi .pct
        lda #<RlCntT
        ldy #>RlCntT
        jmp RlRom
.pct    lda RLHAVE
        beq RlDraw
        lda RLPCT               ; the percent, and "% OF THE " or "%: BIGGER"
        sta RLTMP
        lda RLPCT+1
        sta RLTMP+1
        ldx #3
        jsr RlNum
        ldy #6
        jsr RlBig
        bcc .sm
        ldy #27
.sm     ldx #3
        lda #9
        jsr RlCopy
        jmp DrawStr
RlStatR lda RLROW
        bmi .pctr
        lda #<(RlCntT+12)
        ldy #>(RlCntT+12)
        jmp RlRom
.pctr    lda RLHAVE
        beq RlDraw
        ldy #15                 ; "RAW SIZE" or " THAN RAW"
        jsr RlBig
        bcc .smr
        ldy #36
.smr     ldx #0
        lda #12
        jsr RlCopy
        jmp DrawStr

RlPicLT lda #<RlPicL
        ldy #>RlPicL
        jmp RlRom
RlPicRT lda RLPIC               ; the picture's name
        asl
        asl
        sta t0
        asl
        adc t0
        adc #<RlNames
        pha
        lda #>RlNames
        adc #0
        tay
        pla
RlRom   sta tptr
        sty tptr+1
        jmp DrawStr

; RlBig: carry set if the percent is over 100. Keeps Y.
        SUBROUTINE
RlBig   lda RLPCT+1
        bne .y
        lda RLPCT
        cmp #101
        rts
.y      sec
        rts

; RlCopy: A characters of RlWords from Y into RLBUF from X.
        SUBROUTINE
RlCopy  sta t0
.c      lda RlWords,y
        sta RLBUF,x
        iny
        inx
        dec t0
        bne .c
        rts

; RlNum: RLTMP (16 bits) with its comma, ending just before RLBUF X, and
; spaces in front of it to RLBUF 0. RLTMP is used up. As Tower of discs' TwNum.
        SUBROUTINE
RlNum   stx RLTMP+2
        ldx #0                  ; five digits, by taking away powers of ten
.p      ldy #0
.s      lda RLTMP
        sec
        sbc RlPowLo,x
        sta t0
        lda RLTMP+1
        sbc RlPowHi,x
        bcc .d
        sta RLTMP+1
        lda t0
        sta RLTMP
        iny
        bne .s
.d      sty RLDIG,x
        inx
        cpx #4
        bne .p
        lda RLTMP
        sta RLDIG+4
        ldy #0                  ; the first digit that is not a zero in front
.z      lda RLDIG,y
        bne .g
        iny
        cpy #4
        bne .z
.g      sty t0
        ldx RLTMP+2
        ldy #4                  ; from the last digit back, a comma before the thousands
.w      lda RLDIG,y
        ora #"0"
        dex
        sta RLBUF,x
        cpy t0
        beq .pad
        dey
        cpy #1
        bne .w
        dex
        lda #","
        sta RLBUF,x
        jmp .w
.pad    lda #" "
.sp     dex
        bmi .out
        sta RLBUF,x
        jmp .sp
.out    rts

RlPowLo .byte <10000, <1000, <100, <10
RlPowHi .byte >10000, >1000, >100, >10
