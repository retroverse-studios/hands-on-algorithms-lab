; The sieve's variables. A room has 85 bytes, from ROOMZP to $F3. The sieve
; itself is the picture: a number's top dots are lit until it is crossed out.
; sims/sv_model.py keeps the same things under the names in brackets.
SVST    ds 1                    ; [state] 0 the help page, 1 ready, 2 sieving, 3 paused, 4 done
SVHLP   ds 1                    ; help half lines drawn
SVCLR   ds 1                    ; columns of the picture still to clear
SVW     ds 1                    ; [w] which width of row, 0-3
SVN     ds 2                    ; [n] the last number
SVPH    ds 1                    ; 0 waiting, 1 drawing the numbers, 2 finding the next prime, 3 crossing out, 4 the rest prime
SVK     ds 2                    ; the number being worked on
SVKR    ds 1                    ; its row
SVKC    ds 1                    ; and column
SVP     ds 1                    ; [p] the prime being crossed out, 0 none yet
SVCNT   ds 1                    ; primes found
SVTCK   ds 1                    ; frames to the next prime
SVTXT   ds 1                    ; lines of text to draw, a bit each; bit 7: the right half of line SVLN
SVLN    ds 1                    ; the line being drawn
SVLINE  ds 24                   ; a line, built
SVTMP   ds 4                    ; scratch for a unit
