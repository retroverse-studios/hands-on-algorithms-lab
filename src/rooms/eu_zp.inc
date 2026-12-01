; Euclid's tiles' variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/eu_model.py keeps the same things under the names in brackets.
EUST    ds 1                    ; [state] 0 the help page, 1 ready, 2 cutting, 3 paused, 4 done
EUHLP   ds 1                    ; help half lines drawn
EUCLR   ds 1                    ; columns of the picture still to clear
EUA     ds 1                    ; [a] the floor across
EUB     ds 1                    ; [b] and down
EUREP   ds 1                    ; [rep] frames to the next step of the stick held
EUX     ds 1                    ; what is left of the floor: its left, from the floor's
EUY     ds 1                    ; its top
EUW     ds 1                    ; its width
EUH     ds 1                    ; its height
EUK     ds 1                    ; Euclid's step
EUQ     ds 1                    ; its squares
EUS     ds 1                    ; and their side
EUC     ds 1                    ; cuts made
EUCUT   ds 1                    ; 1: a cut due
EUTCK   ds 1                    ; frames to the next cut
EUPH    ds 1                    ; drawing: 0 none, 1 the floor's outline, 2 the tiles' corners
EUPART  ds 1                    ; the outline: sides still to draw
EUGI    ds 1                    ; the corners: the next one's column, from the floor's left
EUGJ    ds 1                    ; and row
EUTXT   ds 1                    ; lines of text to draw, a bit each; bit 7: the right half of line EULN
EULN    ds 1                    ; the line being drawn
EULINE  ds 24                   ; a line, built
EUTMP   ds 4                    ; scratch for a unit
