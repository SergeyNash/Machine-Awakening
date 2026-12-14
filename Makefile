ifndef PVSNESLIB_HOME
$(error Set PVSNESLIB_HOME to your PVSnesLib 4.8.0 installation directory)
endif

export ROMNAME := machine-awakening
ROMTITLE := MACHINE AWAKENING

include $(PVSNESLIB_HOME)/devkitsnes/snes_rules

.PHONY: all clean
all: $(ROMNAME).sfc

src/room_art.obj: build/art.inc
build/art.inc: tools/draw_room.py
	python3 $< $@

clean: cleanBuildRes cleanRom
	rm -f build/art.inc
