#include <snes.h>

extern u8 room_tiles, room_tiles_end, room_palette, room_map;
extern u8 robot_tiles, robot_tiles_end, robot_palette;

#define ROBOT_WIDTH 16
#define ROBOT_HEIGHT 16
#define ROOM_LEFT 8
#define ROOM_RIGHT (248 - ROBOT_WIDTH)
#define SUBPIXELS 8
#define FLOOR_Y ((192 - ROBOT_HEIGHT) * SUBPIXELS)
#define INDICATOR_COLOR 8

int main(void)
{
    s16 x = 56;
    s16 y = FLOOR_Y;
    s16 verticalSpeed = 0;
    u8 facingLeft = 0;
    u8 paused = 0;
    u8 powerOn = 0;
    u16 held;
    u16 pressed;

    setMode(BG_MODE1, 0);
    bgInitTileSet(0, &room_tiles, &room_palette, 0,
                  &room_tiles_end - &room_tiles, 32, BG_16COLORS, 0x2000);
    bgInitMapSet(0, &room_map, 2048, SC_32x32, 0x6000);
    bgSetScroll(0, 0, 0);
    bgSetDisable(1);
    bgSetDisable(2);
    oamInitGfxSet(&robot_tiles, &robot_tiles_end - &robot_tiles,
                  &robot_palette, 32, 0, 0x0000, OBJ_SIZE16_L32);
    oamSet(0, x, y / SUBPIXELS, 3, 0, 0, 0, 0);
    oamSetEx(0, OBJ_SMALL, OBJ_SHOW);
    setScreenOn();

    while (1)
    {
        WaitForVBlank();
        held = padsCurrent(0);
        pressed = padsDown(0);

        if (pressed & KEY_START)
        {
            paused = !paused;
            setBrightness(paused ? 7 : 15);
        }

        if (paused)
            continue;

        if (pressed & KEY_Y)
        {
            powerOn = !powerOn;
            setPaletteColor(INDICATOR_COLOR,
                            (powerOn ? RGB5(9, 28, 19) : RGB5(29, 13, 3)));
        }

        switch (held & (KEY_LEFT | KEY_RIGHT))
        {
        case KEY_LEFT:
            facingLeft = 1;
            if (x > ROOM_LEFT)
                x -= 2;
            break;
        case KEY_RIGHT:
            facingLeft = 0;
            if (x < ROOM_RIGHT)
                x += 2;
            break;
        }

        if ((pressed & KEY_B) && y == FLOOR_Y)
            verticalSpeed = -45;

        if (y < FLOOR_Y || verticalSpeed < 0)
        {
            y += verticalSpeed;
            verticalSpeed += 3;
            if (y >= FLOOR_Y)
            {
                y = FLOOR_Y;
                verticalSpeed = 0;
            }
        }

        oamSet(0, x, y / SUBPIXELS, 3, facingLeft, 0, 0, 0);
    }

    return 0;
}
