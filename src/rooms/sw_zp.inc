; Shortest way home's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/sw_model.py keeps the same things under the names in brackets.
WHST    ds 1                    ; [state] 0 the help page, 1 ready, 2 spreading, 3 paused, 4 done
WHDRAW  ds 1                    ; on the help page, half lines drawn; then places of the town still to draw
WHHLP   = WHDRAW
WHCLR   ds 1                    ; columns of the picture still to clear
WHTXT   ds 1                    ; half lines of text to draw, a bit each
WHDEST  ds 1                    ; [dest] the place to find the way to
WHCUR   ds 1                    ; [last] the last place settled; when done, the shortest way still to draw from here
WHSEED  ds 2                    ; [dice]
WHDONE  ds 1                    ; [done] places settled
WHTCK   ds 1                    ; frames to the next place settled: 0, one is due
WHMK    ds 1                    ; reached places whose mark is still to draw
WHTMP   ds 4                    ; scratch for a unit
WHBUF   ds 12                   ; a half line, built
WHX     ds 6                    ; [x] each column's place across
WHY     ds 4                    ; [y] each row's place down
WHF     ds 24                   ; [f] each place: roads (bits 0-1), the way reached (2-4), reached (6), settled (7)
WHD     ds 24                   ; [d] each place's distance from home, 255 not reached
