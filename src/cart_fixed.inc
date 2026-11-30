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
