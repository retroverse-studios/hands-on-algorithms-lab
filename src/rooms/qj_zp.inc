; Quick jobs first's variables. A room has 85 bytes, from ROOMZP to $F3.
; sims/qj_model.py keeps the same things under the names in brackets.
QJST    ds 1                    ; [state] 0 the help page, 1 ready, 2 working, 3 paused, 4 done
QJHLP   ds 1                    ; help half lines drawn
QJCLR   ds 1                    ; columns of the picture still to clear
QJN     ds 1                    ; [n] which number of jobs, 0-4
QJLEN   ds 7                    ; [jobs] each job's minutes, as they came
QJO1    ds 7                    ; longest first: the jobs in order
QJO2    ds 7                    ; shortest first
QJSORT  ds 1                    ; 1: the orders, the total and the scale still to work out
QJTOT   ds 1                    ; [total] minutes of work
QJS     ds 1                    ; dots a minute
QJT     ds 1                    ; [t] the minute
QJTCK   ds 1                    ; frames to the next minute
QJFILL  ds 1                    ; ways still to fill for this minute, 3 to 0
QJAVGD  ds 1                    ; 1: the averages still to work out
QJBX    ds 1                    ; the boxes: the way being drawn; 3 when all are
QJBK    ds 1                    ; and its next job
QJBM    ds 1                    ; and that job's start, in minutes
QJCUR   ds 3                    ; each way: jobs done
QJBEG   ds 3                    ; and the start of the job it is doing
QJEND   ds 3                    ; and its end
QJSUM   ds 3                    ; and the sum of the minutes its jobs were done
QJAVG   ds 3                    ; done: ten times the average wait
QJTXT   ds 1                    ; lines of text to draw, a bit each
QJHALF  ds 1                    ; 1: the right half of line QJLN still to draw
QJLN    ds 1                    ; the line being drawn
QJSEED  ds 2                    ; the dice
QJLINE  ds 24                   ; a line, built
QJTMP   ds 4                    ; scratch for a unit
