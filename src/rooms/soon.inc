; Soon: the room every menu entry opens until its own room is built. It
; shows the help page of the room that will be there: what it will be, and
; that it is not built yet. SELECT goes back to the menu, as everywhere.
;
; Help page n belongs to menu entry n. The menu leaves its chosen entry in
; msel, the first byte of the rooms' variables, which is SITEM here, so
; SoonInit only has to leave it alone.

        SUBROUTINE
SoonInit
        lda #0
        sta SHALF
        rts

; Called twice a frame: a half line of the page a unit, while there is time.
        SUBROUTINE
SoonWork
.help   lda SHALF               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda SHALF
        ldx SITEM
        jsr HelpStep
        inc SHALF
        jmp .help
.out    rts
