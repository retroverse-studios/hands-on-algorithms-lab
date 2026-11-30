; Cloakroom's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/cr_model.py keeps the same things under the names in brackets.
CRST    ds 1                    ; [state] 0 the help page, 1 ready, 2 hanging, 3 a clash
CRHLP   ds 1                    ; help half lines drawn
CRCLR   ds 1                    ; columns of the picture still to clear
CRGRID  ds 1                    ; rows of pegs still to draw
CRP     ds 1                    ; [p] which number of pegs, 0-3
CRSPD   ds 1                    ; [speed] 0 one run, 1 nonstop
CRSEED  ds 2                    ; [seed] the dice
CRSTEP  ds 1                    ; [step] the step through the names, odd
CRNEXT  ds 1                    ; [next] the next coat's name
CRFIRST ds 1                    ; [first] this run's first coat's name
CRJ     ds 1                    ; [len(coats)] coats hung this run
CRLAST  ds 1                    ; [coats[-1]] the last coat's name
CRPEG   ds 2                    ; its peg, from 0
CRWHO   ds 1                    ; [who] at a clash, the name already on the peg
CRSRCH  ds 1                    ; at a clash: earlier coats still to look at, 0 when found
CRSN    ds 1                    ; the name being looked at
CRRUNS  ds 1                    ; [runs]
CRTOT   ds 2                    ; [total] coats, over all runs counted
CRSTART ds 1                    ; [started] runs started since fresh
CRTCK   ds 1                    ; frames to the next coat, or nonstop, to the next run
CRDUE   ds 1                    ; 1: a coat is due
CRTXT   ds 1                    ; half lines of text to draw, a bit each
CRBUF   ds 12                   ; a half line, built
CRTMP   ds 4                    ; scratch for a unit
CRNM    ds 1                    ; the name being hashed
