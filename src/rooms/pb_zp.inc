; Pack the bag's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/pb_model.py keeps the same things under the names in brackets.
PBST    ds 1                    ; [state] 0 the help page, 1 greedy packing, 2 trying every bag, 3 done
PBHLP   ds 1                    ; help half lines drawn
PBCLR   ds 1                    ; columns of the picture still to clear
PBIROW  ds 1                    ; rows of the things still to draw
PBBAGS  ds 1                    ; bags still to draw
PBSORT  ds 1                    ; the next thing to put in order, 1-7; 8 when in order
PBGI    ds 1                    ; things greedy has looked at, in order
PBGTCK  ds 1                    ; frames to greedy's next step
PBGDUE  ds 1                    ; 1: greedy's step is due
PBGW    ds 1                    ; greedy's kilos
PBGV    ds 1                    ; greedy's worth
PBTRY   ds 2                    ; bags tried, 0-256
PBSDUE  ds 1                    ; 1: some bags to try this frame
PBBM    ds 1                    ; the best bag so far, a bit a thing
PBBW    ds 1                    ; its kilos
PBBV    ds 1                    ; its worth
PBBDR   ds 1                    ; done: the next thing of the best bag to draw; 8 when drawn
PBBU    ds 1                    ; kilos of the best bag drawn so far
PBLIM   ds 1                    ; [limit] which bag, 0-2
PBLOST  ds 1                    ; [lost] packings greedy lost
PBN     ds 1                    ; [packed] packings counted
PBTXT   ds 1                    ; lines of text to draw, a bit each
PBHALF  ds 1                    ; 1: the right half of line PBLN still to draw
PBLN    ds 1                    ; the line being drawn
PBREF   ds 1                    ; frames to the next count of bags tried
PBSEED  ds 2                    ; the dice
PBW     ds 8                    ; [things] the kilos of each
PBV     ds 8                    ; and the worth
PBORD   ds 8                    ; the things, best buy first
PBLINE  ds 24                   ; a line, built
PBTMP   ds 4                    ; scratch for a unit
