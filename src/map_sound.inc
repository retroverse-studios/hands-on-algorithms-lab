; The map's sound (decision 26), round the kit's map: a footstep when the
; walker moves, a note up when a list opens, and one down back to the map.
; The kit's map makes none; this is called in its place from the table of
; rooms, and calls it. Its three bytes follow the map's own (main.asm).
; The kit opens a list, and comes back from one, by starting the map again
; on that screen: so the notes are played as it starts.
        SUBROUTINE
CartMapInit
        jsr MapInit
        jsr MsSeen
        lda MSCREEN
        beq .map
        NOTE 14                 ; a list opens
        rts
.map    SOUND 12, 14, 8         ; the map: lower
        rts

CartMapWork
        cmp #0
        bne .w
        jsr SndTick
        jsr MsCheck
        lda #0
.w      jmp MapWork

; MsCheck: has the walker moved since the last frame?
        SUBROUTINE
MsCheck lda MAPX
        cmp MSX
        bne .step
        lda MAPY
        cmp MSY
        beq MsSeen
.step   STEP
; MsSeen: where the walker is now, to tell the next step by.
MsSeen  lda MAPX
        sta MSX
        lda MAPY
        sta MSY
        rts
