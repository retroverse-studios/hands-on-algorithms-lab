; Hands-on Algorithms Lab: a menu of rooms, each an everyday problem and the
; algorithm that solves it. Built on the lab kit (kit/KIT.md explains every
; part). A room not built yet is opened as Soon, which shows the help page
; of the room that will be there.

        processor 6502

SLICES          = 64            ; 128K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; the menu, room 0
SL_SET          = 1             ; Settings: lines or flicker
SL_DATA         = 2             ; help pages: the kit reads them from this slice
SL_SOON         = 3
SL_SR           = 4             ; Sorting race
SL_FS           = 5             ; Fair shuffle
SL_BS           = 6             ; Higher or lower
SL_TW           = 7             ; Tower of discs
SL_CR           = 8             ; Cloakroom
SL_ST           = 9             ; When to stop
SL_PB           = 10            ; Pack the bag
SL_SQ           = 11            ; Squeeze the picture
SL_QU           = 12            ; One queue or many
SL_SW           = 13            ; Shortest way home
KIT_DISPLAY_SWITCH = 1          ; lines or flicker, the player chooses in Settings (kit/KIT.md)
KIT_NO_MULTIPLY = 1             ; no room multiplies: no tables, and slice 1 is free
KIT_NO_CELLS    = 1             ; no room shades squares
ROOMTAB_SLICE   = SL_MENU       ; the table of rooms in the menu's slice, not the fixed one

        include "kit_defs.inc"

NITEMS          = 11            ; entries on the menu, 1 to 36, four to a page
ROOM_SOON       = 1             ; room numbers: the order of the tables in cart_rooms.inc
ROOM_SR         = 2
ROOM_FS         = 3
ROOM_BS         = 4
ROOM_TW         = 5
ROOM_SET        = 6
ROOM_CR         = 7
ROOM_ST         = 8
ROOM_PB         = 9
ROOM_SQ         = 10
ROOM_QU         = 11
ROOM_SW         = 12
HELP_SR         = 0             ; help page numbers: a room's place on the menu, from 0
HELP_FS         = 9
HELP_BS         = 1
HELP_TW         = 8
HELP_SET        = 10
HELP_CR         = 5
HELP_ST         = 3
HELP_PB         = 2
HELP_SQ         = 7
HELP_QU         = 4
HELP_SW         = 6

; Each room's variables, laid over one another from ROOMZP. Only one room
; runs at a time. Each block must end by $F4, to leave the stack 12 bytes.
        org ROOMZP
        include "kit_menu_zp.inc"
MENUZP_END
        org ROOMZP
        include "rooms/soon_zp.inc"
SOONZP_END
        org ROOMZP
        include "rooms/sr_zp.inc"
SRZP_END
        org ROOMZP
        include "rooms/fs_zp.inc"
FSZP_END
        org ROOMZP
        include "rooms/bs_zp.inc"
BSZP_END
        org ROOMZP
        include "rooms/tw_zp.inc"
TWZP_END
        org ROOMZP
        include "rooms/set_zp.inc"
SETZP_END
        org ROOMZP
        include "rooms/cr_zp.inc"
CRZP_END
        org ROOMZP
        include "rooms/st_zp.inc"
STZP_END
        org ROOMZP
        include "rooms/pb_zp.inc"
PBZP_END
        org ROOMZP
        include "rooms/sq_zp.inc"
SQZP_END
        org ROOMZP
        include "rooms/qu_zp.inc"
QUZP_END
        org ROOMZP
        include "rooms/sw_zp.inc"
SWZP_END
        ECHO "zero page: rooms from", ROOMZP, "- menu to", MENUZP_END-1, "- Soon to", SOONZP_END-1, "- Sorting race to", SRZP_END-1, "- Fair shuffle to", FSZP_END-1, "- Higher or lower to", BSZP_END-1, "- Tower of discs to", TWZP_END-1, "- Settings to", SETZP_END-1, "- Cloakroom to", CRZP_END-1, "- When to stop to", STZP_END-1, "- Pack the bag to", PBZP_END-1, "- Squeeze the picture to", SQZP_END-1, "- One queue or many to", QUZP_END-1, "- Shortest way home to", SWZP_END-1
        IF MENUZP_END > $F4 || SOONZP_END > $F4 || SRZP_END > $F4 || FSZP_END > $F4 || BSZP_END > $F4 || TWZP_END > $F4 || SETZP_END > $F4 || CRZP_END > $F4 || STZP_END > $F4 || PBZP_END > $F4 || SQZP_END > $F4 || QUZP_END > $F4 || SWZP_END > $F4
            ECHO "a room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = QUZP_END              ; the deepest block, for the tests' stack check

        seg code

        org SL_MENU * $800
        rorg $F000
        include "kit_menu.inc"
        include "cart_rooms.inc"
        ECHO "slice 0, the menu:", [$F800 - *]d, "bytes free"

        org SL_SET * $800
        rorg $F000
        include "rooms/set.inc"
        ECHO "slice 1, Settings:", [$F800 - *]d, "bytes free"

        org SL_DATA * $800
        rorg $F000
        include "help.inc"
        ECHO "slice 2, help pages:", [$F800 - *]d, "bytes free"

        org SL_SOON * $800
        rorg $F000
        include "rooms/soon.inc"
        ECHO "slice 3, Soon:", [$F800 - *]d, "bytes free"

        org SL_SR * $800
        rorg $F000
        include "rooms/sr.inc"
        ECHO "slice 4, Sorting race:", [$F800 - *]d, "bytes free"

        org SL_FS * $800
        rorg $F000
        include "rooms/fs.inc"
        ECHO "slice 5, Fair shuffle:", [$F800 - *]d, "bytes free"

        org SL_BS * $800
        rorg $F000
        include "rooms/bs.inc"
        ECHO "slice 6, Higher or lower:", [$F800 - *]d, "bytes free"

        org SL_TW * $800
        rorg $F000
        include "rooms/tw.inc"
        ECHO "slice 7, Tower of discs:", [$F800 - *]d, "bytes free"

        org SL_CR * $800
        rorg $F000
        include "rooms/cr.inc"
        ECHO "slice 8, Cloakroom:", [$F800 - *]d, "bytes free"

        org SL_ST * $800
        rorg $F000
        include "rooms/st.inc"
        ECHO "slice 9, When to stop:", [$F800 - *]d, "bytes free"

        org SL_PB * $800
        rorg $F000
        include "rooms/pb.inc"
        ECHO "slice 10, Pack the bag:", [$F800 - *]d, "bytes free"

        org SL_SQ * $800
        rorg $F000
        include "rooms/sq.inc"
        ECHO "slice 11, Squeeze the picture:", [$F800 - *]d, "bytes free"

        org SL_QU * $800
        rorg $F000
        include "rooms/qu.inc"
        ECHO "slice 12, One queue or many:", [$F800 - *]d, "bytes free"

        org SL_SW * $800
        rorg $F000
        include "rooms/sw.inc"
        ECHO "slice 13, Shortest way home:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 14 * $800
        rorg $F000
        ds (SLICES - 15) * $800, $FF

        SUBROUTINE              ; the kit's local labels (.s) apart from the last room's
        include "kit_fixed.inc"
