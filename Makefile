ifndef PVSNESLIB_HOME
$(error Set PVSNESLIB_HOME to your PVSnesLib 4.8.0 installation directory)
endif

export ROMNAME := machine-awakening
ROMTITLE := MACHINE AWAKENING

AUDIOFILES := build/pulse.it
export SOUNDBANK := build/soundbank
SMCONVFLAGS = -s -o $(SOUNDBANK) -V -b 6
ROMBANKS := 64
ROMSIZE := 0B
CARTRIDGETYPE := 02
SRAMSIZE := 01

include $(PVSNESLIB_HOME)/devkitsnes/snes_rules

.PHONY: all clean
all: $(ROMNAME).sfc

src/main.ps: build/art.inc src/navigation.h src/press.h src/music.h src/course.h src/routes.h src/mill.h src/shaft.h src/beatway.h src/workshop.h
src/room_art.obj: build/art.inc
build/art.inc: tools/draw_room.py tools/hero.py tools/course.py tools/routes.py tools/workshop.py tools/beatway.py tools/mill.py tools/shaft.py tools/russian.py tools/level.py tools/depth.py tools/districts.py tools/ascent.py tools/navigation.py tools/worlds.py tools/story.py tools/prologue.py tools/title.py tools/service.py tools/skyline.py tools/lighting.py tools/atmosphere.py tools/awakening.py
	python3 -B $< $@

build/pulse.it: tools/sound.py
	python3 -B $<

clean: cleanBuildRes cleanRom cleanAudio
	rm -f build/art.inc build/pulse.it build/maps.inc build/level.h build/map*.bin build/hud*.bin build/nav*.bin build/liftMap*.bin build/district*.bin build/far*.bin build/sky*.bin build/film*.bin build/cut*.bin build/cuts.h build/title.bin build/rotors.bin build/steel.bin build/cones*.bin build/falloff.bin build/wake.bin build/city*.bin build/hero.bin build/hero.h build/world-*.pcm build/course.bin build/path*.bin
