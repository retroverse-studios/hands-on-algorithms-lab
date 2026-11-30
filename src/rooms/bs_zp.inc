; Higher or lower's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/bs_model.py keeps the same things under the names in brackets.
BST     ds 1                    ; [state] 0 the help page, 1 guessing, 2 found
BHLP    ds 1                    ; help half lines drawn
BCLR    ds 1                    ; columns of the picture still to clear
BFIX    ds 1                    ; pieces of the pointer's bar still to draw
BSZ     ds 1                    ; [size] the book: 0 100 pages ... 4 four million
BSLOT   ds 1                    ; [slot] the pointer, 1-15
BCNT    ds 1                    ; [count] guesses made, at most 255
BLO     ds 3                    ; [lo] the first page still possible, low byte first
BHI     ds 3                    ; [hi] and the last
BSEC    ds 3                    ; [secret] the page
BG      ds 3                    ; [guess_page()] the page the pointer is on
BLOG    ds 18                   ; [log] the last six guesses' pages, oldest first, three bytes each
BLOGW   ds 6                    ; and what each was told: 0 higher, 1 lower, 2 found
BLN     ds 1                    ; [len(log)] guesses in the log, 0-6
BSEED   ds 2                    ; [dice] low byte first
BNEW    ds 1                    ; 1: a page is still to be picked
BTX     ds 2                    ; lines of text to draw, a bit each: 0-5 the guesses, 6 the range,
                                ; 7 pages left, then 8 the status line and 9 the knob line
BPC     ds 1                    ; the line being drawn
BPH     ds 1                    ; and how far: 0 its left half to build, 1 to draw, 2 its right half to build, 3 to draw
BBUF    ds 12                   ; a half line, built
BNUM    ds 3                    ; a number to write out
BDIG    ds 7                    ; its seven digits, highest first
BP      ds 4                    ; a product: the pages left times the slot
BTMP    ds 2                    ; scratch for a unit
