; This cartridge's own routines for the fixed slice.
; Put here only what must run while cartridge RAM or another slice is in the
; window. The fixed slice is 2K for everything, so it is the scarcest space.

; SortBar: Sorting race's bars. The bar two dots wide at dot column X (even),
; standing on picture row 63, from A rows tall to Y rows tall: only the rows
; between change. 22 cycles a row. Uses g1, g2, gy, wp, t0 and mb.
        SUBROUTINE
SortBar sta mb                  ; the old height
        sty t0                  ; the new
        txa
        lsr
        lsr
        lsr
        tay                     ; the column of bytes
        lda ColWLo,y
        sta wp
        sta g1
        lda ColWHi,y
        sta wp+1                ; (wp): the write port
        and #$FB
        sta g2                  ; (g1): the read port
        txa
        and #6
        lsr
        tax                     ; which pair of dots in the byte
        lda #RAM_PIC
        sta $3E
        lda t0                  ; index 16 is row 63, and a bar h tall is indexes 16 to 15 + h
        cmp mb
        beq .done
        bcc .shrink
        adc #15                 ; carry set: + 16
        sta t0                  ; one past the top
        lda mb
        clc
        adc #16
        tay
        lda SortMask,x
        sta gy
.grow   lda (g1),y
        ora gy
        sta (wp),y
        iny
        cpy t0
        bne .grow
        beq .done
.shrink adc #16                 ; carry clear
        tay
        lda mb
        clc
        adc #16
        sta mb
        lda SortMask,x
        eor #$FF
        sta gy
.cut    lda (g1),y
        and gy
        sta (wp),y
        iny
        cpy mb
        bne .cut
.done   lda curslice
        sta $3F
        rts

SortMask .byte $C0, $30, $0C, $03

; PicOr: light the dots of byte A in column of bytes X (0-11), picture row Y
; (0-79), leaving those already lit. About 70 cycles. Uses g1, g2, wp and t0.
        SUBROUTINE
PicOr   sta t0
        lda ColWLo,x
        sta wp
        sta g1
        lda ColWHi,x
        sta wp+1
        and #$FB
        sta g2                  ; (g1): the read port
        tya
        eor #$FF
        sec
        adc #79                 ; 79 - row
        tay
        lda #RAM_PIC
        sta $3E
        lda (g1),y
        ora t0
        sta (wp),y
        lda curslice
        sta $3F
        rts

; PicSpan: dots X to Y (X <= Y) of picture row A: lit if carry is set, put out
; if clear. About 60 cycles, and 45 for each column of bytes it touches.
; Uses g1, g2, gy, wp, mb and the low bytes of pSL, pSH, pDL and pDH.
        SUBROUTINE
PicSpan ror pDH                 ; bit 7: light
        eor #$FF
        sec
        adc #79
        sta gy                  ; the row as the kernel counts
        tya
        and #7
        sta mb                  ; the last dot's place in its byte
        tya
        lsr
        lsr
        lsr
        sta pSH                 ; the last column of bytes
        txa
        and #7
        tay
        lda SpanL,y
        sta pDL                 ; the first byte's dots
        txa
        lsr
        lsr
        lsr
        sta pSL                 ; the first column of bytes, and then the one being done
        lda #RAM_PIC
        sta $3E
.col    ldx pSL
        cpx pSH
        bne .mid
        ldy mb                  ; the last byte: only its dots up to the last
        lda pDL
        and SpanR,y
        sta pDL
.mid    lda ColWLo,x
        sta wp
        sta g1
        lda ColWHi,x
        sta wp+1
        and #$FB
        sta g2                  ; (g1): the read port
        ldy gy
        lda pDL
        bit pDH
        bpl .out
        ora (g1),y
        bmi .put
        bpl .put
.out    eor #$FF
        and (g1),y
.put    sta (wp),y
        lda #$FF
        sta pDL
        inc pSL
        lda pSH
        cmp pSL
        bcs .col
        lda curslice
        sta $3F
        rts

SpanL   .byte $FF, $7F, $3F, $1F, $0F, $07, $03, $01
SpanR   .byte $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF

; PicVert: light dot column X from picture row A down to row Y. 22 cycles a row.
; Uses g1, g2, gy, wp, mb and t0.
        SUBROUTINE
PicVert sta mb                  ; the top row
        sty t0                  ; the bottom row
        txa
        and #7
        tay
        lda BitMask,y
        sta gy
        txa
        lsr
        lsr
        lsr
        tax
        lda ColWLo,x
        sta wp
        sta g1
        lda ColWHi,x
        sta wp+1
        and #$FB
        sta g2
        lda #79                 ; from the bottom row up: indexes 79 - bottom to 79 - top
        sec
        sbc mb
        sta mb
        lda #79
        sec
        sbc t0
        tay
        lda #RAM_PIC
        sta $3E
.r      lda (g1),y
        ora gy
        sta (wp),y
        cpy mb
        beq .done
        iny
        bne .r
.done   lda curslice
        sta $3F
        rts

; PicGet: A = the byte of the picture in column of bytes X (0-11), picture
; row Y (0-79). About 50 cycles. Uses g1 and g2.
        SUBROUTINE
PicGet  lda ColWLo,x
        sta g1
        lda ColWHi,x
        and #$FB
        sta g2                  ; (g1): the read port
        tya
        eor #$FF
        sec
        adc #79                 ; 79 - row
        tay
        lda #RAM_PIC
        sta $3E
        lda (g1),y
        tax
        lda curslice
        sta $3F
        txa
        rts

; HelpHere: as the kit's HelpStep, for a help page in the room's own slice
; (rooms past the help slice's eleven: decision 25). Half line A (0-13) of
; the page at X (low byte) and Y (high byte), which tools/rooms.py writes as
; help_xx.inc. The room counts the half lines and stops at 14.
        SUBROUTINE
HelpHere
        stx tptr
        sty tptr+1
        lsr                     ; the line. Carry: the right half
        tay
        lda #0
        bcc .l
        lda #12
.l      sta tcol
        lda (tptr),y            ; the line's row
        sta trow
        lda tcol
        clc
        adc HelpOff,y           ; where the line's characters are in the page
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      lda #12
        sta tlen
        jmp DrawStr

; SndPlay: start a sound on channel 1: AUDF1 = A, AUDC1 = X, Y frames long
; (src/cart_sound.inc). SndTick: once a frame, those frames counted; at
; the last, quiet.
        SUBROUTINE
SndPlay sta AUDF1
        stx AUDC1
        sty SNDT
        lda #SND_VOL
        sta AUDV1
        rts
SndTick lda SNDT
        beq .o
        dec SNDT
        bne .o
        lda #0
        sta AUDV1
.o      rts
