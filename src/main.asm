; Hands-on Algorithms Lab: everyday problems and the algorithms that solve
; them, a room each, on a map of four regions. Built on the lab kit
; (kit/KIT.md explains every part); the map is the kit's (KIT_MAP), its
; picture and regions are sims/map_spec.py.

        processor 6502

SLICES          = 64            ; 128K. Each slice is 2K; the last is the kit's fixed slice
SL_MAP          = 0             ; the map, room 0
SL_MENU         = SL_MAP        ; the kit starts in room 0's slice by this name
SL_MAPPIC       = 1             ; the map's picture, and the table of rooms
SL_DATA         = 2             ; help pages: the kit reads them from this slice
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
SL_QJ           = 14            ; Quick jobs first
SL_DK           = 15            ; The desk
SL_RD           = 16            ; Cheapest roads
SL_SV           = 17            ; The sieve
SL_EU           = 18            ; Euclid's tiles
KIT_MAP         = 1             ; the cartridge opens on a map (kit/KIT.md, "Opening on a map")
MAP_PIC_SLICE   = SL_MAPPIC
KIT_DISPLAY_SWITCH = 1          ; lines or flicker, the player chooses at the map's aerial
KIT_NO_MULTIPLY = 1             ; no room multiplies: no tables
KIT_NO_CELLS    = 1             ; no room shades squares
ROOMTAB_SLICE   = SL_MAPPIC     ; the table of rooms beside the map's picture, not in the fixed slice

        include "kit_defs.inc"
        include "cart_sound.inc"

ROOM_SR         = 1             ; room numbers: a room's place in tools/rooms.py, from 1,
ROOM_BS         = 2             ; and the order of the tables in cart_rooms.inc
ROOM_PB         = 3
ROOM_ST         = 4
ROOM_QU         = 5
ROOM_CR         = 6
ROOM_SW         = 7
ROOM_SQ         = 8
ROOM_TW         = 9
ROOM_FS         = 10
ROOM_QJ         = 11
ROOM_DK         = 12            ; from here, a room's help page is in its own slice (decision 25)
ROOM_RD         = 13
ROOM_SV         = 14
ROOM_EU         = 15
HELP_SR         = ROOM_SR - 1   ; help page numbers: the same place, from 0
HELP_BS         = ROOM_BS - 1
HELP_PB         = ROOM_PB - 1
HELP_ST         = ROOM_ST - 1
HELP_QU         = ROOM_QU - 1
HELP_CR         = ROOM_CR - 1
HELP_SW         = ROOM_SW - 1
HELP_SQ         = ROOM_SQ - 1
HELP_TW         = ROOM_TW - 1
HELP_FS         = ROOM_FS - 1
HELP_QJ         = ROOM_QJ - 1

; Each room's variables, laid over one another from ROOMZP. Only one room
; runs at a time. Each block must end by $F4, to leave the stack 12 bytes.
        org ROOMZP
        include "kit_map_zp.inc"
MSX     ds 1                    ; the map's sound: where the walker was (src/map_sound.inc)
MSY     ds 1
MAPZP_END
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
        org ROOMZP
        include "rooms/qj_zp.inc"
QJZP_END
        org ROOMZP
        include "rooms/dk_zp.inc"
DKZP_END
        org ROOMZP
        include "rooms/rd_zp.inc"
RDZP_END
        org ROOMZP
        include "rooms/sv_zp.inc"
SVZP_END
        org ROOMZP
        include "rooms/eu_zp.inc"
EUZP_END
        ECHO "zero page: rooms from", ROOMZP, "- map to", MAPZP_END-1, "- Sorting race to", SRZP_END-1, "- Fair shuffle to", FSZP_END-1, "- Higher or lower to", BSZP_END-1, "- Tower of discs to", TWZP_END-1, "- Cloakroom to", CRZP_END-1, "- When to stop to", STZP_END-1, "- Pack the bag to", PBZP_END-1, "- Squeeze the picture to", SQZP_END-1, "- One queue or many to", QUZP_END-1, "- Shortest way home to", SWZP_END-1, "- Quick jobs first to", QJZP_END-1, "- The desk to", DKZP_END-1, "- Cheapest roads to", RDZP_END-1, "- The sieve to", SVZP_END-1, "- Euclid's tiles to", EUZP_END-1
        IF MAPZP_END > $F4 || SRZP_END > $F4 || FSZP_END > $F4 || BSZP_END > $F4 || TWZP_END > $F4 || CRZP_END > $F4 || STZP_END > $F4 || PBZP_END > $F4 || SQZP_END > $F4 || QUZP_END > $F4 || SWZP_END > $F4 || QJZP_END > $F4 || DKZP_END > $F4 || RDZP_END > $F4 || SVZP_END > $F4 || EUZP_END > $F4
            ECHO "a room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = DKZP_END              ; the deepest block, for the tests' stack check

        seg code

        org SL_MAP * $800
        rorg $F000
        include "kit_map.inc"
        include "map_sound.inc"
        ECHO "slice 0, the map:", [$F800 - *]d, "bytes free"

        org SL_MAPPIC * $800
        rorg $F000
        include "map_pic.inc"
        include "cart_rooms.inc"
        ECHO "slice 1, the map's picture and the rooms:", [$F800 - *]d, "bytes free"

        org SL_DATA * $800
        rorg $F000
        include "help.inc"
        ECHO "slice 2, help pages:", [$F800 - *]d, "bytes free"

        org 3 * $800            ; slice 3: empty
        rorg $F000
        ds $800, $FF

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

        org SL_QJ * $800
        rorg $F000
        include "rooms/qj.inc"
        ECHO "slice 14, Quick jobs first:", [$F800 - *]d, "bytes free"

        org SL_DK * $800
        rorg $F000
        include "rooms/dk.inc"
        ECHO "slice 15, The desk:", [$F800 - *]d, "bytes free"

        org SL_RD * $800
        rorg $F000
        include "rooms/rd.inc"
        ECHO "slice 16, Cheapest roads:", [$F800 - *]d, "bytes free"

        org SL_SV * $800
        rorg $F000
        include "rooms/sv.inc"
        ECHO "slice 17, The sieve:", [$F800 - *]d, "bytes free"

        org SL_EU * $800
        rorg $F000
        include "rooms/eu.inc"
        ECHO "slice 18, Euclid's tiles:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 19 * $800
        rorg $F000
        ds (SLICES - 20) * $800, $FF

        SUBROUTINE              ; the kit's local labels (.s) apart from the last room's
        include "kit_fixed.inc"
