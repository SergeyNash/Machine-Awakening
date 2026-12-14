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

#define SPAWN_X 56
#define PRESS_LEFT 104
#define PRESS_RIGHT 152
#define WARNING 90
#define DROP 144
#define IMPACT 152
#define LIFT 174
#define CYCLE 206

static u16 pressTop(u16 tick)
{
    if (tick < DROP)
        return 112;
    if (tick < IMPACT)
        return 112 + (tick - DROP) * 8;
    if (tick < LIFT)
        return 176;
    return 176 - (tick - LIFT) * 2;
}

static void drawPress(u16 top)
{
    u16 i;
    for (i = 0; i < 3; i++)
        oamSet(4 + i * 4, PRESS_LEFT + i * 16, top, 3, 0, 0, 2, 0);
    for (i = 0; i < 4; i++)
        oamSet(16 + i * 4, 120, top - 16 - i * 16, 3, 0, 0, 4, 0);
}

int main(void)
{
    s16 x = SPAWN_X;
    u16 tick = 0;
    u16 top;
    u16 id;
    u8 recovery = 0;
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
    for (id = 4; id <= 28; id += 4)
        oamSetEx(id, OBJ_SMALL, OBJ_SHOW);
    drawPress(112);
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

        if (++tick == CYCLE)
            tick = 0;
        if (tick == WARNING)
        {
            setPaletteColor(13, RGB5(31, 30, 2));
        }
        if (tick == DROP)
        {
            setPaletteColor(13, RGB5(31, 4, 2));
        }
        if (tick == 0)
        {
            setPaletteColor(13, RGB5(7, 28, 17));
        }
        top = pressTop(tick);
        drawPress(top);
        if (recovery)
        {
            if (--recovery)
                continue;
            x = SPAWN_X;
            y = FLOOR_Y;
            verticalSpeed = 0;
            facingLeft = 0;
            oamSet(0, x, y / SUBPIXELS, 3, 0, 0, 0, 0);
            continue;
        }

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

        // Ignore the transparent margins on either side of the robot.
        if (x + ROBOT_WIDTH - 2 > PRESS_LEFT && x + 2 < PRESS_RIGHT
            && y / SUBPIXELS + 1 < top + 16)
        {
            recovery = 24;
            oamSet(0, x, y / SUBPIXELS, 3, 0, 0, 6, 0);
        }
        else
            oamSet(0, x, y / SUBPIXELS, 3, facingLeft, 0, 0, 0);
    }

    return 0;
}
