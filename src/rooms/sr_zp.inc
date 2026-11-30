; Sorting race's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/sr_model.py keeps the same things under the names in brackets.
SST     ds 1                    ; [state] 0 the help page, 1 ready, 2 racing, 3 paused, 4 done
SHELP   ds 1                    ; help half lines drawn. In the room: halves of the names line still to draw
SCLR    ds 1                    ; columns of the picture still to clear
SKIND   ds 1                    ; [kind] 0 shuffled, 1 nearly sorted, 2 backwards
SSEED   ds 2                    ; [dice] low byte first
SDEAL   ds 1                    ; dealing a new shelf: 1 to start, 2 shuffling, 3 copying. 0 dealt
SDI     ds 1                    ; the bar the shuffle is at
STCK    ds 1                    ; [tck] frames to the next tick
STP     ds 1                    ; sorts still to make this tick's comparison, a bit each
SFIN0   ds 1                    ; sorts that had finished before this tick
STXT    ds 1                    ; text to draw, a bit a piece: 0-2 the counts, 3-4 the status line, 5-6 the knob line
SBD     ds 1                    ; shelves whose bars may not be drawn as they are, a bit each
STMP    ds 2                    ; scratch for a unit
SA      ds 45                   ; [sorts[n].a] the three shelves, fifteen each: a bar's worth in the low
                                ; four bits, and the worth it is drawn at in the high four
SCNT    ds 3                    ; [count] comparisons made
SPL     ds 3                    ; [place] 1-3 when finished, 0 before
SBI     ds 1                    ; [Bubble.i] the bar compared with the next
SBEND   ds 1                    ; [Bubble.end] where this pass stops
SBSW    ds 1                    ; [Bubble.swapped] a swap in this pass
SII     ds 1                    ; [Insertion.i] the bar being put in its place
SIJ     ds 1                    ; [Insertion.j] where it is now
SQLO    ds 1                    ; [Quick.lo] the stretch being split; its first bar is the pivot
SQHI    ds 1                    ; [Quick.hi]
SQK     ds 1                    ; [Quick.k] the bar compared with the pivot
SQM     ds 1                    ; [Quick.m] the last bar found smaller than the pivot
SQSP    ds 1                    ; [len(Quick.stack)]
SQS     ds 3                    ; [Quick.stack] stretches waiting: first bar in the high four bits, last in the low
SBUF    ds 4                    ; a count, as text
