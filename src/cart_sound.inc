; The cartridge's sound (decision 26). One sound at a time, on channel 1:
; SndPlay (src/cart_fixed.inc) starts it and SNDT counts its frames down,
; once a frame from each room's work (SND_TICK) and the map's (map_sound.inc);
; at 0, quiet. Fair shuffle's riffle is its own, on channel 0. The kit makes
; none, and quiets both channels whenever a room starts.
SNDT            = pDH+1         ; the sound's frames left: the multiply's pointer, spare with KIT_NO_MULTIPLY
SND_VOL         = 6             ; every sound's volume, of 15

; SOUND tone, pitch, frames: AUDC1, AUDF1, and how long. Uses A, X and Y.
        MAC SOUND
        lda #{2}
        ldx #{1}
        ldy #{3}
        jsr SndPlay
        ENDM

        MAC CLICK               ; something happens: a tap of noise
        SOUND 8, 2, 2
        ENDM
        MAC STEP                ; the walker's footstep
        SOUND 8, 28, 2
        ENDM
        MAC NOTE                ; NOTE pitch: a short clear note, 4 a high one, 31 a low
        SOUND 4, {1}, 8
        ENDM
        MAC CHIME               ; done: the moment to look
        SOUND 4, 12, 30
        ENDM
        MAC BUZZ                ; it went wrong, or the obvious lost
        SOUND 1, 24, 16
        ENDM

; SND_TICK: at the top of a room's work, A = 0 once a frame: the sound's
; frames counted. A is 0 again after.
        MAC SND_TICK
        cmp #0
        bne *+7
        jsr SndTick
        lda #0
        ENDM
