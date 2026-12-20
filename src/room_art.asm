.include "hdr.asm"

.section ".room_art" superfree
.include "build/art.inc"
.ends
.include "build/maps.inc"

.section "heroFrames" superfree
heroFrames:
.incbin "build/hero.bin"
.ends
