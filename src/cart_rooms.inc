; The rooms, in room-number order: the menu is always room 0.
; Slice: the 2K slice the room's code is in.
; Init:  called once when the room is entered, with a clear picture.
; Work:  called twice a frame while the picture is off, with A = 0 the first
;        time (the controls are fresh) and 1 the second.
; Kern:  0 for the kit's 96 by 80 picture, or the room's own kernel.
RoomSlice  .byte SL_MENU, SL_SOON, SL_SR, SL_FS, SL_BS, SL_TW, SL_SET, SL_CR, SL_ST, SL_PB, SL_SQ, SL_QU, SL_SW
RoomInitLo .byte <(MenuInit-1), <(SoonInit-1), <(SrInit-1), <(FsInit-1), <(BsInit-1), <(TwInit-1), <(SetInit-1), <(CrInit-1), <(StInit-1), <(PbInit-1), <(RlInit-1), <(QuInit-1), <(SwInit-1)
RoomInitHi .byte >(MenuInit-1), >(SoonInit-1), >(SrInit-1), >(FsInit-1), >(BsInit-1), >(TwInit-1), >(SetInit-1), >(CrInit-1), >(StInit-1), >(PbInit-1), >(RlInit-1), >(QuInit-1), >(SwInit-1)
RoomWorkLo .byte <(MenuWork-1), <(SoonWork-1), <(SrWork-1), <(FsWork-1), <(BsWork-1), <(TwWork-1), <(SetWork-1), <(CrWork-1), <(StWork-1), <(PbWork-1), <(RlWork-1), <(QuWork-1), <(SwWork-1)
RoomWorkHi .byte >(MenuWork-1), >(SoonWork-1), >(SrWork-1), >(FsWork-1), >(BsWork-1), >(TwWork-1), >(SetWork-1), >(CrWork-1), >(StWork-1), >(PbWork-1), >(RlWork-1), >(QuWork-1), >(SwWork-1)
RoomKernLo .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
RoomKernHi .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
