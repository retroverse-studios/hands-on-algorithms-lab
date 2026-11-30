; Tower of discs' variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/tw_model.py keeps the same things under the names in brackets.
TST     ds 1                    ; [state] 0 the help page, 1 ready, 2 moving, 3 paused, 4 done
THLP    ds 1                    ; help half lines drawn
TCLR    ds 1                    ; columns of the picture still to clear
TFIX    ds 1                    ; pieces of the board still to draw: the base and three poles
TDR     ds 1                    ; discs of a fresh tower still to draw
TN      ds 1                    ; [n] discs, 1-15
TSPD    ds 1                    ; [speed] 0-3
TTCK    ds 1                    ; frames to the next move
TDUE    ds 1                    ; 1: a move is due this frame
TMOV    ds 2                    ; [moved] moves made, low byte first
TPEG    ds 15                   ; [pegs] the peg each disc is on, the smallest first
THT     ds 3                    ; discs on each peg
TSP     ds 1                    ; [len(jobs)]
TSTK    ds 30                   ; [jobs] towers still to move: discs in the high four bits, from in the next two, to in the low two
TTXT    ds 1                    ; half lines of text to draw, a bit each
TREF    ds 1                    ; frames to the next redraw of the count, flat out
TBUF    ds 12                   ; a half line, built
TTMP    ds 4                    ; scratch for a unit
TDIG    ds 5                    ; a number's five digits, highest first
