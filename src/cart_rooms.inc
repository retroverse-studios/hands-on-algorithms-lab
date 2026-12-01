; The rooms, in room-number order: the map is always room 0.
; Slice: the 2K slice the room's code is in.
; Init:  called once when the room is entered, with a clear picture.
; Work:  called twice a frame while the picture is off, with A = 0 the first
;        time (the controls are fresh) and 1 the second.
; Kern:  0 for the kit's 96 by 80 picture, or the room's own kernel.
RoomSlice  .byte SL_MAP, SL_SR, SL_BS, SL_PB, SL_ST, SL_QU, SL_CR, SL_SW, SL_SQ, SL_TW, SL_FS
RoomInitLo .byte <(MapInit-1), <(SrInit-1), <(BsInit-1), <(PbInit-1), <(StInit-1), <(QuInit-1), <(CrInit-1), <(SwInit-1), <(RlInit-1), <(TwInit-1), <(FsInit-1)
RoomInitHi .byte >(MapInit-1), >(SrInit-1), >(BsInit-1), >(PbInit-1), >(StInit-1), >(QuInit-1), >(CrInit-1), >(SwInit-1), >(RlInit-1), >(TwInit-1), >(FsInit-1)
RoomWorkLo .byte <(MapWork-1), <(SrWork-1), <(BsWork-1), <(PbWork-1), <(StWork-1), <(QuWork-1), <(CrWork-1), <(SwWork-1), <(RlWork-1), <(TwWork-1), <(FsWork-1)
RoomWorkHi .byte >(MapWork-1), >(SrWork-1), >(BsWork-1), >(PbWork-1), >(StWork-1), >(QuWork-1), >(CrWork-1), >(SwWork-1), >(RlWork-1), >(TwWork-1), >(FsWork-1)
RoomKernLo .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
RoomKernHi .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
