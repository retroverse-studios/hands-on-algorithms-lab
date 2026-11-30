; Settings: how the kit draws the picture, lines or flicker (kit/KIT.md,
; "Scanlines, not flicker"). The choice is the kit's variable flicker: 0
; for lines, as at power on, 1 for flicker. It takes effect on the next
; frame, here and in every room, until the console is switched off.
;
; The page is a help page (tools/rooms.py), drawn a half line a unit. Then
; the mark, "> ", in front of LINES or FLICKER. Up chooses lines, down
; flicker. SELECT goes back to the menu, as everywhere.

SET_T_MARK      = 11            ; ticks for the two marks: measured 9.9 (634 cycles)

        SUBROUTINE
SetInit lda #0
        sta XHALF
        lda #$FF
        sta XMARK
        rts

; Called twice a frame; the controls are read on the first call (A = 0).
        SUBROUTINE
SetWork cmp #0
        bne .page
        lda joyNew
        and #$30
        beq .page
        and #$10                ; up: lines (0); down: flicker (1)
        eor #$10
        beq .set
        lda #1
.set    sta flicker
.page   lda XHALF               ; the page first, 14 half lines
        cmp #14
        bcs .mark
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda XHALF
        ldx #HELP_SET
        jsr HelpStep
        inc XHALF
        jmp .page
.mark   lda flicker             ; then the mark, when it has moved
        cmp XMARK
        beq .out
        TIME_LEFT SET_T_MARK
        bcc .out
        jsr SetMarks
.out    rts

; SetMarks: "> " in front of the choice and "  " in front of the other.
        SUBROUTINE
SetMarks
        lda flicker
        sta XMARK
        lda #0
        sta tcol
        lda #24                 ; LINES
        sta trow
        ldx #0                  ; its mark: "> " when flicker is 0
        lda XMARK
        beq .l
        ldx #2
.l      jsr SetPair
        lda #0
        sta tcol
        lda #32                 ; FLICKER
        sta trow
        ldx #2
        lda XMARK
        beq .f
        ldx #0
.f
SetPair txa                     ; 2 characters from SetMk + X
        clc
        adc #<SetMk
        sta tptr
        lda #>SetMk
        adc #0
        sta tptr+1
        lda #2
        sta tlen
        jmp DrawStr

SetMk   .byte "> ", "  "
