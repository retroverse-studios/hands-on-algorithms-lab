; The desk's variables. A room has 85 bytes, from ROOMZP to $F3: all of them.
; sims/dk_model.py keeps the same things under the names in brackets.
DKST    ds 1                    ; [state] 0 the help page, 1 ready, 2 reading, 3 paused, 4 done
DKHLP   ds 1                    ; help half lines drawn
DKCLR   ds 1                    ; columns of the picture still to clear
DKD     ds 1                    ; [d] which desk size, 0-2
DKREQ   ds 20                   ; [req] the 40 books asked for, two a byte: an even ask low
DKI     ds 1                    ; [i] asks done
DKDESK  ds 12                   ; each desk's 4 places: a book 0-11, or $FF empty
DKFIFO  ds 1                    ; oldest out: the place to send back next
DKTRIP  ds 3                    ; each desk's trips
DKNEW   ds 3                    ; each desk's place changed at the last ask, $FF none
DKTCK   ds 1                    ; frames to the next ask
DKSTEP  ds 1                    ; desks still to step for this ask, 3 to 0
DKSCAN  ds 1                    ; 1: the desk stepping is part way through a look along the asks
DKTXT   ds 2                    ; lines of text to draw, a bit each: lines 0-7, then 8-9
DKHALF  ds 1                    ; 1: the right half of line DKLN still to draw
DKLN    ds 1                    ; the line being drawn
DKSEED  ds 2                    ; the dice
DKLINE  ds 24                   ; a line, built
DKTMP   ds 4                    ; a look along the asks: places found, places not found, -, the ask
DKTOP   ds 3                    ; dealing: the three books of the topic
DKGEN   ds 1                    ; dealing: asks made so far; 40 when done
