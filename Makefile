# Hands-on Algorithms Lab. `make` builds the cartridge; `make test` runs every
# check that needs no person; `make release` copies the ROM to downloads/ for
# the browser player; `make run ARGS="..."` runs it frame by frame.
# The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := hands-on-algorithms-lab
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc) $(GEN)/sr_tab.inc $(GEN)/fs_tab.inc $(GEN)/bs_tab.inc $(GEN)/tw_tab.inc $(GEN)/cr_tab.inc $(GEN)/st_tab.inc $(GEN)/pb_tab.inc $(GEN)/sq_tab.inc $(GEN)/qu_tab.inc $(GEN)/sw_tab.inc $(GEN)/qj_tab.inc $(GEN)/dk_tab.inc $(GEN)/help_dk.inc $(GEN)/rd_tab.inc $(GEN)/help_rd.inc $(GEN)/sv_tab.inc $(GEN)/help_sv.inc $(GEN)/eu_tab.inc $(GEN)/help_eu.inc
TABLES   := $(GEN)/font.inc $(GEN)/help.inc $(GEN)/map_tables.inc $(GEN)/sr_tab.inc $(GEN)/fs_tab.inc $(GEN)/bs_tab.inc $(GEN)/tw_tab.inc $(GEN)/cr_tab.inc $(GEN)/st_tab.inc $(GEN)/pb_tab.inc $(GEN)/sq_tab.inc $(GEN)/qu_tab.inc $(GEN)/sw_tab.inc $(GEN)/qj_tab.inc $(GEN)/dk_tab.inc $(GEN)/help_dk.inc $(GEN)/rd_tab.inc $(GEN)/help_rd.inc $(GEN)/sv_tab.inc $(GEN)/help_sv.inc $(GEN)/eu_tab.inc $(GEN)/help_eu.inc

all: $(ROM)

# The kit's tables.
$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@

# The help pages, from the list of rooms.
$(GEN)/help.inc: tools/rooms.py
	@mkdir -p $(GEN)
	$(PY) tools/rooms.py $(GEN)
$(GEN)/help_dk.inc $(GEN)/help_rd.inc $(GEN)/help_sv.inc $(GEN)/help_eu.inc: $(GEN)/help.inc
	@true

# The map's tables and picture, from its description and the kit's model.
$(GEN)/map_tables.inc: sims/map_spec.py tools/rooms.py $(KIT)/tools/map_model.py
	@mkdir -p $(GEN)
	$(PY) sims/map_spec.py $(GEN)

# Sorting race's tables and text, from its model.
$(GEN)/sr_tab.inc: tools/make_sr.py sims/sr_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_sr.py $@

# Fair shuffle's tables and text, from its model.
$(GEN)/fs_tab.inc: tools/make_fs.py sims/fs_model.py sims/sr_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_fs.py $@

# Higher or lower's tables and text, from its model.
$(GEN)/bs_tab.inc: tools/make_bs.py sims/bs_model.py sims/sr_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_bs.py $@

# Tower of discs' tables and text, from its model.
$(GEN)/tw_tab.inc: tools/make_tw.py sims/tw_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_tw.py $@

# Cloakroom's tables and text, from its model.
$(GEN)/cr_tab.inc: tools/make_cr.py sims/cr_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_cr.py $@

# When to stop's tables and text, from its model.
$(GEN)/st_tab.inc: tools/make_st.py sims/st_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_st.py $@

# Pack the bag's tables and text, from its model.
$(GEN)/pb_tab.inc: tools/make_pb.py sims/pb_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_pb.py $@

# Squeeze the picture's tables and text, from its model.
$(GEN)/sq_tab.inc: tools/make_sq.py sims/sq_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_sq.py $@

# One queue or many's tables and text, from its model.
$(GEN)/qu_tab.inc: tools/make_qu.py sims/qu_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_qu.py $@

# Shortest way home's tables and text, from its model.
$(GEN)/sw_tab.inc: tools/make_sw.py sims/sw_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_sw.py $@

# Quick jobs first's tables and text, from its model.
$(GEN)/qj_tab.inc: tools/make_qj.py sims/qj_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_qj.py $@

# The desk's tables and text, from its model.
$(GEN)/dk_tab.inc: tools/make_dk.py sims/dk_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_dk.py $@

# Cheapest roads' tables and text, from its model.
$(GEN)/rd_tab.inc: tools/make_rd.py sims/rd_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_rd.py $@

# The sieve's tables and text, from its model.
$(GEN)/sv_tab.inc: tools/make_sv.py sims/sv_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_sv.py $@

# Euclid's tiles' tables and text, from its model.
$(GEN)/eu_tab.inc: tools/make_eu.py sims/eu_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_eu.py $@

# The ROM must be exactly 128K: 64 slices of 2K.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 131072 ]; then echo "FAIL: ROM is $$size bytes, not 131072"; exit 1; fi

# Every check. The first is that kit/ is as it was copied.
test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) sims/map_spec.py
	$(PY) tests/test_map.py
	$(PY) sims/sr_model.py
	$(PY) tests/test_sr.py
	$(PY) sims/fs_model.py
	$(PY) tests/test_fs.py
	$(PY) sims/bs_model.py
	$(PY) tests/test_bs.py
	$(PY) sims/tw_model.py
	$(PY) tests/test_tw.py
	$(PY) sims/cr_model.py
	$(PY) tests/test_cr.py
	$(PY) sims/st_model.py
	$(PY) tests/test_st.py
	$(PY) sims/pb_model.py
	$(PY) tests/test_pb.py
	$(PY) sims/sq_model.py
	$(PY) tests/test_sq.py
	$(PY) sims/qu_model.py
	$(PY) tests/test_qu.py
	$(PY) sims/sw_model.py
	$(PY) tests/test_sw.py
	$(PY) sims/qj_model.py
	$(PY) tests/test_qj.py
	$(PY) sims/dk_model.py
	$(PY) tests/test_dk.py
	$(PY) sims/rd_model.py
	$(PY) tests/test_rd.py
	$(PY) sims/sv_model.py
	$(PY) tests/test_sv.py
	$(PY) sims/eu_model.py
	$(PY) tests/test_eu.py
	$(PY) tests/test_sound.py

# Copy the ROM to downloads/ for the browser player in play/.
release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME).bin

# Frame by frame in the 6507 model, with the longest time of each watched routine:
#   make run ARGS="--frames 300 fire@60 fire@120"
WATCH := MPic@0,MHuts@0,MWalk@0,MMove@0,MText@0,MInput@0,SrInput@4,SrClock@4,SrDeal@4,SrStep@4,SrBar@4,SrText@4,SrNamesHalf@4,FsInput@5,FsClock@5,FsRoll@5,FsCount@5,FsOrder@5,FsBar@5,FsText@5,FsFixed@5,BsInput@6,BsPick@6,BsBuild@6,BsBarPiece@6,TwInput@7,TwMove@7,TwText@7,TwFirst@7,TwBoard@7,CrHang@8,CrGridRow@8,CrSearch@8,CrText@8,StArrive@9,StDeal@9,StText@9,StLine@9,PbGreedy@10,PbTry@10,PbThingRow@10,PbBag@10,PbSortStep@10,PbBestSeg@10,PbText@10,RlInput@11,RlMake@11,RlCount@11,RlText@11,QuMinute@12,QuDraw@12,QuText@12,QuName@12,QuClock@12,SwSettle@13,SwPlace@13,SwRoute@13,SwText@13,SwTown@13,QjInput@14,QjSort@14,QjBox@14,QjFill@14,QjAvg@14,QjText@14,DkInput@15,DkDeal@15,DkStep@15,DkText@15,RdGen@16,RdBox@16,RdScan@16,RdDecide@16,RdLine@16,RdText@16,SvGrid@17,SvFind@17,SvCross@17,SvRest@17,SvText@17,EuInput@18,EuSide@18,EuCut@18,EuGrid@18,EuText@18,HelpHere,DrawStr,HelpStep
run: $(ROM)
	$(PY) $(KIT)/tools/run_rom.py $(ROM) build/$(NAME).sym --watch $(WATCH) $(ARGS)

.PHONY: all test release run
