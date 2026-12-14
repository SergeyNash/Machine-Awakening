#include <snes.h>

extern u8 room_tiles, room_tiles_end, room_palette, room_map;
extern u8 robot_tiles, robot_tiles_end, robot_palette;

#define ROBOT_WIDTH 16
#define ROBOT_HEIGHT 16
#define ROOM_LEFT 8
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

#define PIT_LEFT 264
#define PIT_RIGHT 416
#define DECK_Y (FLOOR_Y - 16 * SUBPIXELS)
#define DECK_WIDTH 48
#define DOOR_X 464
#define AIR 0
#define GROUND 1
#define RIDING 2

static s16 x, y, speed, deck, camera;
static s16 direction;
static u16 tick;
static u8 support, grace, buffer, recovery, facingLeft, paused, powered, cleared;

static void spawn(s16 start)
{
    x = start;
    y = FLOOR_Y;
    speed = 0;
    support = GROUND;
    grace = buffer = facingLeft = recovery = 0;
}

static void resetRoom(void)
{
    spawn(SPAWN_X);
    deck = 284;
    direction = 1;
    camera = tick = powered = cleared = paused = 0;
    setPaletteColor(13, RGB5(7, 28, 17));
    setPaletteColor(14, RGB5(10, 15, 19));
    setPaletteColor(15, RGB5(1, 2, 4));
    setPaletteColor(INDICATOR_COLOR, RGB5(29, 13, 3));
}

// Hide off-screen sprites before their nine-bit hardware coordinates wrap.
static void part(u16 id, s16 worldX, u16 screenY, u16 tile)
{
    s16 left = worldX - camera;
    if (left <= -16 || left >= 256)
    {
        oamSetVisible(id, OBJ_HIDE);
        return;
    }
    oamSet(id, left & 511, screenY, 3, 0, 0, tile, 0);
    oamSetEx(id, OBJ_SMALL, OBJ_SHOW);
}

static void drawRoom(void)
{
    u16 i;
    u16 top = pressTop(tick);
    camera = x - 96;
    if (camera < 0)
        camera = 0;
    if (camera > 256)
        camera = 256;
    for (i = 0; i < 3; i++)
    {
        part(4 + i * 4, PRESS_LEFT + i * 16, top, 2);
        part(32 + i * 4, deck + i * 16, 176, 8);
    }
    for (i = 0; i < 4; i++)
        part(16 + i * 4, 120, top - 16 - i * 16, 4);
    oamSet(0, x - camera, y / SUBPIXELS, 3, facingLeft, 0, recovery ? 6 : 0, 0);
}

static void advanceMachines(void)
{
    if (++tick == CYCLE)
    {
        tick = 0;
        setPaletteColor(13, RGB5(7, 28, 17));
    }
    if (tick == WARNING)
    {
        setPaletteColor(13, RGB5(31, 30, 2));
    }
    if (tick == DROP)
    {
        setPaletteColor(13, RGB5(31, 4, 2));
    }
    if (deck == 352)
        direction = -1;
    if (deck == 284)
        direction = 1;
    deck += direction;
    if (support == RIDING)
        x += direction;
}

static void moveRobot(u16 held, u16 pressed)
{
    s16 previousY = y;
    if ((held & (KEY_LEFT | KEY_RIGHT)) == KEY_LEFT)
    {
        facingLeft = 1;
        x -= 2;
    }
    if ((held & (KEY_LEFT | KEY_RIGHT)) == KEY_RIGHT)
    {
        facingLeft = 0;
        x += 2;
    }
    if (x < ROOM_LEFT)
        x = ROOM_LEFT;
    if (x > 488)
        x = 488;
    if (!powered && x > DOOR_X - ROBOT_WIDTH)
        x = DOOR_X - ROBOT_WIDTH;

    if (support)
        grace = 5;
    else if (grace)
        grace--;
    if (pressed & KEY_B)
        buffer = 6;
    else if (buffer)
        buffer--;
    if (grace && buffer)
    {
        speed = -45;
        grace = buffer = 0;
    }
    y += speed;
    speed += 3;
    support = AIR;
    // Land only on a downward crossing, including the stationary case.
    if (previousY <= DECK_Y && y >= DECK_Y &&
        x + 13 > deck && x + 3 < deck + DECK_WIDTH)
    {
        support = RIDING;
        y = DECK_Y;
        speed = 0;
    }
    else if (previousY <= FLOOR_Y && y >= FLOOR_Y &&
             (x + 3 < PIT_LEFT || x + 13 > PIT_RIGHT))
    {
        support = GROUND;
        y = FLOOR_Y;
        speed = 0;
    }
    if (y > FLOOR_Y && (x + 3 < PIT_LEFT || x + 13 > PIT_RIGHT))
        x = x < 340 ? PIT_LEFT - 3 : PIT_RIGHT - 13;
    if (y >= 220 * SUBPIXELS)
        spawn(220);
    if (x + 14 > PRESS_LEFT && x + 2 < PRESS_RIGHT &&
        y / SUBPIXELS + 1 < pressTop(tick) + 16)
        recovery = 24;
}

int main(void)
{
    u16 pressed;
    setMode(BG_MODE1, 0);
    bgInitTileSet(0, &room_tiles, &room_palette, 0,
                  &room_tiles_end - &room_tiles, 32, BG_16COLORS, 0x2000);
    bgInitMapSet(0, &room_map, 4096, SC_64x32, 0x6000);
    bgSetScroll(0, 0, 0);
    bgSetDisable(1);
    bgSetDisable(2);
    oamInitGfxSet(&robot_tiles, &robot_tiles_end - &robot_tiles,
                  &robot_palette, 32, 0, 0x0000, OBJ_SIZE16_L32);
    oamSetEx(0, OBJ_SMALL, OBJ_SHOW);
    resetRoom();
    drawRoom();
    setScreenOn();
    while (1)
    {
        WaitForVBlank();
        bgSetScroll(0, camera, 0);
        pressed = padsDown(0);
        if (cleared)
        {
            if (pressed & KEY_START)
            {
                resetRoom();
                drawRoom();
            }
            continue;
        }
        if (pressed & KEY_START)
        {
            paused = !paused;
            setBrightness(paused ? 7 : 15);
        }
        if (paused)
            continue;
        advanceMachines();
        if (recovery)
        {
            if (--recovery == 0)
                spawn(SPAWN_X);
        }
        else
            moveRobot(padsCurrent(0), pressed);

        if ((pressed & KEY_Y) && support == GROUND && x >= 414 && x <= 448)
        {
            powered = 1;
            setPaletteColor(INDICATOR_COLOR, RGB5(9, 28, 19));
            setPaletteColor(14, RGB5(1, 2, 4));
        }
        if (powered && x >= DOOR_X + 8 && support == GROUND)
        {
            cleared = 1;
            setPaletteColor(15, RGB5(12, 31, 23));
        }
        drawRoom();
    }
    return 0;
}
