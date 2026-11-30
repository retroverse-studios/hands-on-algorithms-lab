; Fair shuffle's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/fs_model.py keeps the same things under the names in brackets.
FST     ds 1                    ; [state] 0 the help page, 1 ready, 2 shuffling, 3 paused, 4 done
FHELP   ds 1                    ; help half lines drawn
FCLR    ds 1                    ; columns of the picture still to clear
FFIX    ds 1                    ; pieces drawn once still to draw: text, and the two lines at a fair share
FSEED   ds 2                    ; [dice] the xorshift, low byte first
FW      ds 2                    ; [dice.w] the Weyl count, low byte first
FSEL    ds 1                    ; [sel] the order the knob line shows, 0-5
FT      ds 2                    ; [total] pairs of shuffles done, low byte first
FCL     ds 12                   ; [counts] low bytes: the obvious way's six orders, then Fisher-Yates's
FCH     ds 12                   ; and high bytes
FH      ds 12                   ; the rows each bar is drawn to
FBD     ds 1                    ; not 0: a bar may be shorter than its count
FTXT    ds 1                    ; changing text to draw, a bit a piece: 0 the shuffles, 1 the order's name, 2-3 its counts, 4 the state's word
FSND    ds 1                    ; frames of the riffle's noise left
FREF    ds 1                    ; frames to the next redraw of the numbers, while shuffling
FSTEP   ds 1                    ; the roll of the pair it is at: 0-2 the obvious way's, 3-4 Fisher-Yates's
FBITS   ds 1                    ; [dice.bits] what is left of the last roll
FNB     ds 1                    ; [dice.left] draws of two bits left in it
FD      ds 3                    ; the three cards, 0 A, 1 B, 2 C
FOBV    ds 1                    ; the order the obvious way came out in, counted with Fisher-Yates's
FBUF    ds 6                    ; a number as text: five places and a space
FTMP    ds 2                    ; scratch for a unit
