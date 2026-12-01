; Cheapest roads' variables. A room has 85 bytes, from ROOMZP to $F3: all of them.
; sims/rd_model.py keeps the same things under the names in brackets.
RDST    ds 1                    ; [state] 0 the help page, 1 ready, 2 building, 3 paused, 4 done
RDHLP   ds 1                    ; help half lines drawn
RDCLR   ds 1                    ; columns of the picture still to clear
RDN     ds 1                    ; [n] which number of villages, 0-3
RDX     ds 8                    ; [all] the villages: columns
RDY     ds 8                    ; and rows
RDC     ds 8                    ; each village's group: villages joined have the same
RDGEN   ds 1                    ; villages made so far; 8 when made
RDBOX   ds 1                    ; villages still to draw
RDPH    ds 1                    ; the road: 0 none, 1 looking for the shortest, 2 to build or skip, 3 drawing
RDLD    ds 2                    ; the last road looked at: its squared length
RDLP    ds 1                    ; and its villages, 8 i + j
RDBD    ds 2                    ; looking: the shortest found so far, squared
RDBP    ds 1                    ; and its villages
RDSI    ds 1                    ; looking: the next road's first village
RDSJ    ds 1                    ; and its second
RDBUILT ds 1                    ; roads built
RDREJ   ds 1                    ; loops skipped
RDLEN   ds 2                    ; length built, in dots
RDTCK   ds 1                    ; frames to the next road
RDPX    ds 1                    ; drawing a road: the dot's column
RDPY    ds 1                    ; its row
RDPE    ds 1                    ; what has built up along the shorter way, signed
RDPMN   ds 1                    ; the shorter way's length
RDPMJ   ds 1                    ; the longer way's
RDPD    ds 1                    ; bit 0 left, 1 up, 2 the longer way across, 6 a dot to skip, 7 dotted: a loop
RDPK    ds 1                    ; dots still to draw
RDTXT   ds 1                    ; lines of text to draw, a bit each; bit 7: the right half of line RDLN
RDLN    ds 1                    ; the line being drawn
RDSEED  ds 2                    ; the dice
RDLINE  ds 24                   ; a line, built
RDTMP   ds 4                    ; scratch for a unit
