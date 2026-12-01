; Quick jobs first. A few jobs, each a few minutes, done one at a time; each
; waits from the start until it is done. The same jobs three ways, a row
; each: as they came, longest first, shortest first. A clock fills all three
; together; they end at the same minute, and shortest first waits least.
; docs/rooms/quick-jobs-first.md is the spec, and sims/qj_model.py the
; answer key the test compares this with. Every global label starts with Qj.

        include "qj_tab.inc"

QJ_T_SORT       = 38            ; the orders, the total, the scale: measured 30.2, with seven jobs; more for a worse order
QJ_T_BOX        = 36            ; a job's box: 29.0, at 7 dots a minute; more for the widest
QJ_T_FILL       = 27            ; a way's minute filled, and its tick: 23.1
QJ_T_AVG        = 26            ; the three averages: 23.8
QJ_T_TEXT       = 38            ; half a line, built and drawn: 35.8

; ================================================================ start and work
        SUBROUTINE
QjInit  lda #0
        sta QJST
        sta QJHLP
        rts

        SUBROUTINE
QjWork
        SND_TICK                ; the sound's frames (decision 26)
        ldx QJST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp QjEnter             ; fire: into the room
.help   lda QJHLP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda QJHLP
        ldx #HELP_QJ
        jsr HelpStep
        inc QJHLP
        jmp .help
.out    rts
.room   cmp #0
        bne .clr
        jsr QjInput
        jsr QjClock
.clr    lda QJCLR               ; clearing, a column a unit
        beq .sort
        TIME_LEFT 16
        bcc .out
        dec QJCLR
        ldx QJCLR
        jsr ClearCol
        jmp .clr
.sort   lda QJSORT              ; the orders
        beq .box
        TIME_LEFT QJ_T_SORT
        bcc .out
        jsr QjSort
.box    lda QJBX                ; the boxes, a job a unit
        cmp #3
        bcs .fill
        TIME_LEFT QJ_T_BOX
        bcc .out
        jsr QjBox
        jmp .box
.fill   lda QJFILL              ; a minute of each way
        beq .avg
        TIME_LEFT QJ_T_FILL
        bcc .out2
        jsr QjFill
        jmp .fill
.avg    lda QJAVGD              ; done: the averages
        beq .text
        TIME_LEFT QJ_T_AVG
        bcc .out2
        jsr QjAvg
.text   lda QJTXT               ; then the text, half a line a unit
        ora QJHALF
        beq .out2
        TIME_LEFT QJ_T_TEXT
        bcc .out2
        jsr QjText
        jmp .text
.out2   rts

; QjEnter: from the help page: the first jobs, five of them.
        SUBROUTINE
QjEnter lda #QJ_START_N
        sta QJN
        lda frame
        sta QJSEED
        ora #1
        sta QJSEED+1
; QjReset: RESET's jobs, as many as chosen, ready.
QjReset ldx QJN
        ldy QjJobs,x
        dey
.c      lda QjFirst,y
        sta QJLEN,y
        dey
        bpl .c
; QjStart: these jobs, ready. QjFresh: and the state left as it is.
QjStart lda #QJ_READY
        sta QJST
QjFresh lda #0
        sta QJT
        sta QJFILL
        sta QJAVGD
        sta QJBX
        sta QJBK
        sta QJBM
        sta QJHALF
        lda #1
        sta QJSORT
        lda #12
        sta QJCLR
        lda #QJ_MINUTE
        sta QJTCK
        lda #$3F
        sta QJTXT
        rts

; QjDeal: new jobs from the dice, 1-6 minutes each.
        SUBROUTINE
QjDeal  ldx QJN
        lda QjJobs,x
        sta QJTMP+3
        ldx #0
.j      stx QJTMP+2
.r      jsr QjRoll
        and #7
        cmp #6
        bcs .r
        adc #1                  ; carry clear
        ldx QJTMP+2
        sta QJLEN,x
        inx
        cpx QJTMP+3
        bne .j
        rts

; QjRoll: John Metcalf's 16-bit xorshift (7, 9, 8), as Sorting race's. A: the new high byte.
        SUBROUTINE
QjRoll  lda QJSEED+1
        lsr
        lda QJSEED
        ror
        eor QJSEED+1
        sta QJSEED+1
        ror
        eor QJSEED
        sta QJSEED
        eor QJSEED+1
        sta QJSEED+1
        rts

; ================================================================ the controls
; RESET first, then fire, then up and down: as the model.
        SUBROUTINE
QjInput lda btnNew
        and #$01
        beq .nr
        jmp QjReset
.nr     lda btnNew
        bpl .stick
        lda QJST
        cmp #QJ_DONE
        beq .new
        cmp #QJ_RUN
        beq .pause
        lda #QJ_RUN             ; ready or paused: go
        bne .set
.pause  lda #QJ_PAUSED
.set    sta QJST
        lda QJTXT
        ora #$10                ; the status line
        sta QJTXT
        rts
.new    jsr QjDeal              ; done: new jobs, and go
        jsr QjFresh
        lda #QJ_RUN
        sta QJST
        rts
.stick  lda joyNew
        and #$30
        beq .out
        ldx QJST                ; only when ready or done
        cpx #QJ_READY
        beq .ok
        cpx #QJ_DONE
        bne .out
.ok     and #$10
        beq .down
        ldx QJN                 ; up: more jobs
        cpx #QJ_NJOBS-1
        bcs .out
        inc QJN
        bne .deal
.down   ldx QJN
        beq .out
        dec QJN
.deal   jsr QjDeal
        jmp QjStart
.out    rts

; QjClock: once a frame while working and nothing is left to draw: a minute
; every QJ_MINUTE frames, for each way to fill.
        SUBROUTINE
QjClock lda QJST
        cmp #QJ_RUN
        bne .out
        lda QJCLR
        ora QJSORT
        ora QJFILL
        ora QJAVGD
        bne .out
        lda QJBX
        cmp #3
        bcc .out
        dec QJTCK
        bne .out
        lda #QJ_MINUTE
        sta QJTCK
        lda #3
        sta QJFILL
.out    rts

; ================================================================ the jobs
; QjJob: A = the job at place Y of way X.
        SUBROUTINE
QjJob   cpx #1
        beq .l
        bcs .s
        tya
        rts
.l      lda QJO1,y
        rts
.s      lda QJO2,y
        rts

; QjAt: A = the dot where minute A starts: QJ_X0 + A times the scale. Uses
; Y and QJTMP.
        SUBROUTINE
QjAt    sta QJTMP
        lda #QJ_X0
        ldy QJS
.m      clc
        adc QJTMP
        dey
        bne .m
        rts

; QjSort: the orders, by insertion: a job moves ahead only of one strictly
; shorter (longest first) or longer (shortest first). The total, the scale,
; and each way at its first job.
        SUBROUTINE
QjSort  ldx QJN
        lda QjJobs,x
        sta QJTMP+3             ; the jobs
        ldx #0
        stx QJTOT
.i      txa
        sta QJO1,x
        sta QJO2,x
        lda QJTOT
        clc
        adc QJLEN,x
        sta QJTOT
        inx
        cpx QJTMP+3
        bne .i
        ldx #1
.k      stx QJTMP+2
.j1     lda QJO1,x              ; longest first: ahead of a shorter one
        tay
        lda QJLEN,y
        sta QJTMP
        lda QJO1-1,x
        tay
        lda QJLEN,y
        cmp QJTMP
        bcs .d1
        lda QJO1,x
        pha
        lda QJO1-1,x
        sta QJO1,x
        pla
        sta QJO1-1,x
        dex
        bne .j1
.d1     ldx QJTMP+2
.j2     lda QJO2,x              ; shortest first: ahead of a longer one
        tay
        lda QJLEN,y
        sta QJTMP
        lda QJO2-1,x
        tay
        lda QJLEN,y
        cmp QJTMP
        beq .d2
        bcc .d2
        lda QJO2,x
        pha
        lda QJO2-1,x
        sta QJO2,x
        pla
        sta QJO2-1,x
        dex
        bne .j2
.d2     ldx QJTMP+2
        inx
        cpx QJTMP+3
        bne .k
        lda #92                 ; the scale: 92 dots over the total, 8 at most
        ldx #0
.q      inx
        sec
        sbc QJTOT
        bcs .q
        dex
        cpx #QJ_MAXS+1
        bcc .sc
        ldx #QJ_MAXS
.sc     stx QJS
        ldx #2                  ; each way at its first job
.w      stx QJTMP+2
        ldy #0
        jsr QjJob
        tay
        ldx QJTMP+2
        lda QJLEN,y
        sta QJEND,x
        lda #0
        sta QJCUR,x
        sta QJBEG,x
        sta QJSUM,x
        dex
        bpl .w
        lda #0
        sta QJSORT
        rts

; QjBox: job QJBK of way QJBX, a box from its start to its end less a dot,
; on the way's five rows.
        SUBROUTINE
QjBox   ldx QJBX
        ldy QJBK
        jsr QjJob
        tay
        lda QJLEN,y
        clc
        adc QJBM
        sta QJTMP+1             ; its end, in minutes
        jsr QjAt
        sec
        sbc #2
        sta QJTMP+3             ; its last dot
        lda QJBM
        jsr QjAt
        sta QJTMP+2             ; its first
        ldx QJBX
        lda QjTop,x
        sta QJTMP               ; its top row
        ldx QJTMP+2
        ldy QJTMP+3
        sec
        jsr PicSpan
        lda QJTMP
        clc
        adc #4
        ldx QJTMP+2
        ldy QJTMP+3
        sec
        jsr PicSpan
        lda QJTMP
        clc
        adc #4
        tay
        lda QJTMP
        ldx QJTMP+2
        jsr PicVert
        lda QJTMP
        clc
        adc #4
        tay
        lda QJTMP
        ldx QJTMP+3
        jsr PicVert
        lda QJTMP+1             ; the next job starts where this ends
        sta QJBM
        inc QJBK
        ldx QJN
        lda QJBK
        cmp QjJobs,x
        bne .out
        lda #0
        sta QJBK
        sta QJBM
        inc QJBX
.out    rts

; QjFill: minute QJT of way QJFILL - 1: the inside of its job's box filled
; for the minute, and if the job is done, a tick under it and the next job.
; The last way's fill moves the clock on; at the end, done.
        SUBROUTINE
QjFill  ldx QJFILL
        dex
        stx QJTMP+2             ; the way
        lda QJT
        jsr QjAt
        sta QJTMP+3             ; the first dot: the minute's
        ldx QJTMP+2
        lda QJT
        cmp QJBEG,x
        bne .lo
        inc QJTMP+3             ; or inside the box, its first minute
.lo     lda QJT
        clc
        adc #1
        sta QJTMP+1
        jsr QjAt
        sec
        sbc #1
        sta QJTMP               ; the last: the minute's
        ldx QJTMP+2
        lda QJTMP+1
        cmp QJEND,x
        bne .hi
        dec QJTMP               ; or inside the box, its last minute
        dec QJTMP
.hi     lda QJTMP
        cmp QJTMP+3
        bcc .mark               ; nothing inside
        lda QjTop,x
        sta QJTMP+1
.r      inc QJTMP+1             ; the three rows inside
        lda QJTMP+1
        ldx QJTMP+3
        ldy QJTMP
        sec
        jsr PicSpan
        ldx QJTMP+2
        lda QjTop,x
        clc
        adc #3
        cmp QJTMP+1
        bne .r
.mark   ldx QJTMP+2
        lda QJT
        clc
        adc #1
        cmp QJEND,x
        bne .next
        jsr QjAt                ; the job is done: a tick under its last dot
        sec
        sbc #2
        tax
        ldy QJTMP+2
        lda QjTop,y
        clc
        adc #4+QJ_MARK
        sta QJTMP+1
        adc #1
        tay
        lda QJTMP+1
        jsr PicVert
        CLICK                   ; a job done
        ldx QJTMP+2
        lda QJSUM,x             ; its wait counted
        clc
        adc QJEND,x
        sta QJSUM,x
        inc QJCUR,x
        lda QjBit,x             ; the way's line
        ora QJTXT
        sta QJTXT
        ldy QJCUR,x             ; and its next job, if any
        ldx QJN
        tya
        cmp QjJobs,x
        bcs .next
        ldx QJTMP+2
        jsr QjJob
        tay
        ldx QJTMP+2
        lda QJEND,x
        sta QJBEG,x
        clc
        adc QJLEN,y
        sta QJEND,x
.next   dec QJFILL
        bne .out
        inc QJT                 ; every way filled: the next minute
        lda QJTXT
        ora #$08                ; the clock
        sta QJTXT
        lda QJT
        cmp QJTOT
        bne .out
        CHIME
        lda #QJ_DONE            ; the end
        sta QJST
        lda #1
        sta QJAVGD
        lda QJTXT
        ora #$10                ; the status line
        sta QJTXT
.out    rts

; QjAvg: each way's average wait, times ten, rounded down: its sum of
; minutes times ten, over the jobs.
        SUBROUTINE
QjAvg   ldx #2
.w      stx QJTMP+2
        lda QJSUM,x
        sta QJTMP
        lda #0
        sta QJTMP+1
        asl QJTMP               ; times 2
        rol QJTMP+1
        lda QJTMP
        ldy QJTMP+1
        asl QJTMP               ; times 8
        rol QJTMP+1
        asl QJTMP
        rol QJTMP+1
        clc                     ; times 10
        adc QJTMP
        sta QJTMP
        tya
        adc QJTMP+1
        sta QJTMP+1
        ldx QJN
        lda QjJobs,x
        sta QJTMP+3
        lda #0                  ; over the jobs: 16 bits by 8
        ldy #16
.d      asl QJTMP
        rol QJTMP+1
        rol
        cmp QJTMP+3
        bcc .n
        sbc QJTMP+3
        inc QJTMP
.n      dey
        bne .d
        ldx QJTMP+2
        lda QJTMP
        sta QJAVG,x
        dex
        bpl .w
        lda #0
        sta QJAVGD
        lda QJTXT
        ora #$07                ; the three ways' lines
        sta QJTXT
        rts

; ================================================================ the text
; QjText: the right half of the line being drawn, or the next line waiting,
; built, and its left half. 0-2 the ways, 3 the clock, 4 status, 5 knob.
        SUBROUTINE
QjText  lda QJHALF
        beq .new
        lda #0
        sta QJHALF
        lda #12
        ldy #<(QJLINE+12)
        bne .draw
.new    lda QJTXT
        ldx #0
.f      lsr
        bcs .hit
        inx
        bne .f
.hit    stx QJLN
        lda QjBit,x
        eor #$FF
        and QJTXT
        sta QJTXT
        jsr .go
        lda #1
        sta QJHALF
        lda #0
        ldy #<QJLINE
.draw   sta tcol
        sty tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx QJLN
        lda QjRow,x
        sta trow
        jmp DrawStr
.go     txa
        asl
        tax
        lda QjBuild+1,x
        pha
        lda QjBuild,x
        pha
        rts

QjBuild .word QjBWay-1, QjBWay-1, QjBWay-1, QjBClock-1, QjBStatus-1, QjBKnob-1

; QjBWay: the way's name, then DONE and its jobs done, or once all are done,
; WAIT and its average to a tenth.
        SUBROUTINE
QjBWay  lda QJLN
        jsr QjTpl
        ldx QJLN
        lda QJST
        cmp #QJ_DONE
        beq .w
        lda #"D"
        sta QJLINE+15
        lda #"O"
        sta QJLINE+16
        lda #"N"
        sta QJLINE+17
        lda #"E"
        sta QJLINE+18
        lda QJCUR,x
        ora #"0"
        sta QJLINE+23
        rts
.w      lda #"W"
        sta QJLINE+15
        lda #"A"
        sta QJLINE+16
        lda #"I"
        sta QJLINE+17
        lda #"T"
        sta QJLINE+18
        lda QJAVG,x
        ldx #20
        jsr QjNumA
        lda QJLINE+22           ; the tenths after a point
        sta QJLINE+23
        lda #"."
        sta QJLINE+22
        rts

QjBClock
        lda #QJ_L_CLOCK
        jsr QjTpl
        lda QJT
        ldx #7
        jsr QjNumA
        lda QJTOT
        ldx #14
        jmp QjNumA

QjBStatus
        lda QJST
        clc
        adc #QJ_L_READY-QJ_READY
        jmp QjTpl

QjBKnob lda #QJ_L_KNOB
        jsr QjTpl
        ldx QJN
        lda QjJobs,x
        ora #"0"
        sta QJLINE+6
        rts

; QjTpl: line A of the model's, into QJLINE.
        SUBROUTINE
QjTpl   tax
        lda QjTplLo,x
        sta QJTMP+2
        lda QjTplHi,x
        sta QJTMP+3
        ldy #23
.c      lda (QJTMP+2),y
        sta QJLINE,y
        dey
        bpl .c
        rts

; QjNumA: A (under 256) as three places, spaces in front, into QJLINE from X.
        SUBROUTINE
QjNumA  ldy #"0"-1
.h      iny
        sec
        sbc #100
        bcs .h
        adc #100                ; carry clear: back once
        sty QJLINE,x
        ldy #"0"-1
.t      iny
        sec
        sbc #10
        bcs .t
        adc #10+"0"             ; carry clear
        sta QJLINE+2,x
        sty QJLINE+1,x
        lda QJLINE,x            ; spaces for the zeros in front
        cmp #"0"
        bne .o
        lda #" "
        sta QJLINE,x
        lda QJLINE+1,x
        cmp #"0"
        bne .o
        lda #" "
        sta QJLINE+1,x
.o      rts
