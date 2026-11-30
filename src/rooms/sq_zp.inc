; Squeeze the picture's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/sq_model.py keeps the same things under the names in brackets.
RLST    ds 1                    ; 0 the help page, 1 the room
RLHLP   ds 1                    ; help half lines drawn
RLCLR   ds 1                    ; columns of the picture still to clear
RLMK    ds 1                    ; units still to do to make the picture
RLPIC   ds 1                    ; [pic] the ready-made picture, 0-4
RLX     ds 1                    ; [x] the cursor: dots 0-94, even
RLY     ds 1                    ; [y] rows 0-47
RLHOLD  ds 1                    ; [hold] frames a direction has been held
RLMODE  ds 1                    ; [mode] 1: fire paints; 0: it rubs out
RLSEED  ds 2                    ; [dice]
RLDIRTY ds 1                    ; 1: the picture changed, count it again
RLROW   ds 1                    ; the half row being counted, 0-95; $FF: not counting
RLC     ds 1                    ; the colour of the run being counted: 0 dark, 1 light
RLL     ds 1                    ; its length so far, 0-255
RLB     ds 1                    ; the byte being counted
RLN     ds 2                    ; the bytes so far
RLSHOWN ds 2                    ; the last full count
RLPCT   ds 2                    ; its percent of the raw size
RLPDUE  ds 1                    ; 1: the percent is still to work out
RLHAVE  ds 1                    ; 1: there is a full count to show
RLTXT   ds 1                    ; half lines of text to draw, a bit each
RLBUF   ds 12                   ; a half line, built
RLTMP   ds 4                    ; scratch for a unit
RLDIG   ds 5                    ; a number's five digits, highest first; scratch for the percent
