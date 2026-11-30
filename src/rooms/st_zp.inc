; When to stop's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/st_model.py keeps the same things under the names in brackets.
STST    ds 1                    ; [state] 0 the help page, 1 ready, 2 flats coming, 3 done
STHLP   ds 1                    ; help half lines drawn
STCLR   ds 1                    ; columns of the picture still to clear
STBRK   ds 1                    ; 1: the line over the flats looked at still to draw
STDEAL  ds 1                    ; places still to shuffle, from the last down
STF     ds 1                    ; [f] which number of flats, 0-2
STL     ds 1                    ; [l] which look, 0-5
STN     ds 1                    ; [n] flats a run
STK     ds 1                    ; [k] flats looked at
STSEED  ds 2                    ; [dice] the dice
STARR   ds 1                    ; [arrived] flats come so far
STTAKE  ds 1                    ; [taken] the flat taken, $FF none yet
STSEEN  ds 1                    ; [seen] the best rank so far
STRUNS  ds 1                    ; [runs]
STBEST  ds 1                    ; [best] runs that took the best
STSTART ds 1                    ; [started] runs started since fresh
STTCK   ds 1                    ; frames to the next flat, or after a run to the next
STDUE   ds 1                    ; 1: a flat is due
STTXT   ds 1                    ; half lines of text to draw, a bit each
STBUF   ds 12                   ; a half line, built
STTMP   ds 4                    ; scratch for a unit
STR     ds 48                   ; [ranks] the flats' ranks in the order they come, 1 the worst
