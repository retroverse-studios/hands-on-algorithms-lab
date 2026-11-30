; One queue or many's variables. A room has 85 bytes, from ROOMZP to $F3,
; and this one uses all of them. sims/qu_model.py keeps the same things
; under the names in brackets.
QUST    ds 1                    ; [state] 0 the help page, 1 ready, 2 open, 3 paused, 4 closed
QUCLR   ds 1                    ; on the help page, its half lines drawn; then the picture's
QUHLP   = QUCLR                 ; columns still to clear, plus 4, and the words that do not change
QUTXT   ds 1                    ; half lines of text to draw, a bit each
QULVL   ds 1                    ; [level] 0-2: 80, 90, 95% busy
QUSPD   ds 1                    ; [speed] 0-2
QUSEED  ds 2                    ; [dice]
QUTCK   ds 1                    ; frames to the next minute
QUREF   ds 1                    ; frames to the next redraw of the numbers
QUOFF   ds 1                    ; [off] where the table of kinds of shopper starts
QUZERO                          ; from here to QUZEND, cleared for a fresh day
QUTIME  ds 2                    ; [t] minutes open
QUN     ds 2                    ; [n] shoppers so far
QUWA    ds 3                    ; [wait_a] minutes waited in shop A's line, all told
QUWB    ds 3                    ; [wait_b] and in shop B's lines. QUWB must follow QUWA
QUAL    ds 1                    ; [a_line] shop A's line: the last QUAL shoppers to come
QUAT    ds 4                    ; [a_till] minutes left at each till of shop A
QUBT    ds 4                    ; [b_till] and of shop B
QUBL    ds 4                    ; [len(b_line)] shop B's lines
QUBQ    ds 32                   ; [b_line] each line's kinds of shopper, 16 to a line, 4 bits each, first in the low half of the first byte
QUDA    ds 1                    ; shop A's line as drawn: shoppers, up to QU_SEEN
QUDB    ds 4                    ; shop B's lines as drawn
QUZEND
QUDT    ds 1                    ; the tills as drawn: bit k shop A's till k busy, bit 4 + k shop B's
QUBUF   ds 12                   ; a half line, built
QUTMP   ds 2                    ; scratch for a unit
