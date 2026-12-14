#include <snes.h>

extern u8 room_tiles, room_tiles_end, room_palette;
extern u8 SOUNDBANK__;
extern u8 robot_tiles, robot_tiles_end, robot_palette;

#define ROBOT_WIDTH 16
#define ROBOT_HEIGHT 16
#define ROOM_LEFT 8
#define SUBPIXELS 8
#define FLOOR_Y ((192 - ROBOT_HEIGHT) * SUBPIXELS)
#define INDICATOR_COLOR 8

#define SPAWN_X 24
#define FIRST_NODE 3
#define CONDUCTOR 4
#define SECOND_NODE 6
#define COMPLETE 7
#define BEAT 26
#define CYCLE (6 * BEAT)
#define IMPACT (3 * BEAT)
#define WARNING (IMPACT - 2 * BEAT)
#define DROP (IMPACT - 8)
#define LIFT (CYCLE - 16)

static u16 pressTop(u16 tick)
{
    if (tick < DROP)
        return 80;
    if (tick < IMPACT)
        return 80 + (tick - DROP) * 12;
    if (tick < LIFT)
        return 176;
    return 176 - (tick - LIFT) * 6;
}

#define DOOR_X 464
#define AIR 0
#define GROUND 1
#define RIDING 2

static s16 x, y, speed, deck, camera;
static s16 farDeck;
static u16 tick, otherTick, room, phase;
static s16 first, second, pitLeft, pitRight, deckY, deckWidth;
static u8 tracks, walking, nodes;
static u16 farTick, delay;
static u8 bar;
#define FAR_RIDE 3

static u16 lamp(u16 time)
{
    if (time < WARNING)
        return RGB5(7, 28, 17);
    if (time < DROP)
        return RGB5(31, 30, 2);
    return RGB5(31, 4, 2);
}

static void configure(s16 a, s16 b, s16 left, s16 right, s16 height, s16 width,
                      u8 trackCount, u16 offset)
{
    first = a;
    second = b;
    pitLeft = left;
    pitRight = right;
    deckY = FLOOR_Y - height * SUBPIXELS;
    deckWidth = width;
    tracks = trackCount;
    phase = offset;
}

#include "build/level.h"

static u8 support, grace, buffer, recovery, facingLeft, paused, powered;

static void spawn(s16 start)
{
    x = start;
    y = FLOOR_Y;
    speed = 0;
    support = GROUND;
    grace = buffer = facingLeft = recovery = 0;
}

static void enterRoom(u16 next)
{
    u16 id;
    setScreenOff();
    for (id = 0; id <= 80; id += 4)
        oamSetVisible(id, OBJ_HIDE);
    room = next;
    loadMap(room);
    bgSetScroll(0, 0, 0);
    camera = tick = paused = walking = bar = 0;
    spawn(SPAWN_X);
    if (room == 1)
        nodes = 0;
    if (room == FIRST_NODE + 1)
        nodes &= 1;
    if (room && room < COMPLETE)
    {
        geometry(room);
        delay = room == CONDUCTOR ? 2 * BEAT : 0;
        farTick = delay;
        deck = pitLeft + 8;
        farDeck = pitRight - deckWidth - 8;
        powered = room != FIRST_NODE && room != SECOND_NODE;
        otherTick = phase;
        oamSet(0, x, y / SUBPIXELS, 3, 0, 0, 0, 0);
        oamSetEx(0, OBJ_SMALL, OBJ_SHOW);
    }
    if (room <= 2)
    {
        setPaletteColor(2, RGB5(4, 7, 11));
        setPaletteColor(4, RGB5(8, 12, 16));
    }
    else if (room <= CONDUCTOR)
    {
        setPaletteColor(2, RGB5(2, 8, 9));
        setPaletteColor(4, RGB5(5, 15, 14));
    }
    else
    {
        setPaletteColor(2, RGB5(8, 3, 8));
        setPaletteColor(4, RGB5(17, 7, 9));
    }
    setPaletteColor(14, (powered ? RGB5(1,2,4) : RGB5(10,15,19)));
    setPaletteColor(INDICATOR_COLOR, RGB5(29, 13, 3));
    setScreenOn();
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

static void drawPress(u16 base, s16 center, u16 time)
{
    u16 i;
    u16 top = pressTop(time);
    for (i = 0; i < 3; i++)
        part(base + i * 4, center - 24 + i * 16, top, 2);
    for (i = 0; i < 4; i++)
    {
        if (top >= 64 + i * 16)
            part(base + 12 + i * 4, center - 8, top - 16 - i * 16, 4);
        else
            oamSetVisible(base + 12 + i * 4, OBJ_HIDE);
    }
}

static void drawRoom(void)
{
    s16 i;
    u16 pose = 0;
    camera = x - 96;
    if (camera < 0)
        camera = 0;
    if (camera > 256)
        camera = 256;
    if (first)
        drawPress(4, first, tick);
    if (second)
        drawPress(32, second, otherTick);
    if (tracks)
    {
        for (i = 0; i < deckWidth; i += 16)
        {
            part(60 + i / 4, deck + i, deckY / SUBPIXELS + 16, 8);
            if (tracks == 2)
                part(72 + i / 4, farDeck + i, deckY / SUBPIXELS + 16, 14);
        }
    }
    if (recovery)
        pose = 6;
    else if (!support)
        pose = 12;
    else if (walking && (tick & 4))
        pose = 10;
    oamSet(0, x - camera, y / SUBPIXELS, 3, facingLeft, 0, pose, 0);
}

// Two approach clicks lead into the downstroke. The vent marks the lift.
static void pressVoice(u16 time, u8 pitch)
{
    if (time == WARNING || time == IMPACT - BEAT)
        spcEffect(pitch, 8, 0xb8);
    if (time == IMPACT)
        spcEffect(pitch, 5, 0xf8);
    if (time == LIFT)
        spcEffect(pitch, 6, 0x98);
}

// Each half cycle has one beat at rest and two beats in motion.
static s16 travel(u16 time)
{
    if (time < BEAT)
        return 0;
    if (time < 3 * BEAT)
        return (time - BEAT) * 2;
    if (time < 4 * BEAT)
        return 4 * BEAT;
    return (CYCLE - time) * 2;
}

static void deckVoice(u16 time, u8 pitch, u8 pan)
{
    if (time >= 3 * BEAT)
        time -= 3 * BEAT;
    if (time == BEAT)
        spcEffect(pitch, 0, 0x90 + pan);
    if (time == 2 * BEAT || time == 2 * BEAT + 13 || time == 0)
    {
        if (!time)
            pitch += 2;
        else if (time > 2 * BEAT)
            pitch++;
        spcEffect(pitch, 7, 0xa0 + pan);
    }
}

static void advanceMachines(void)
{
    s16 previous = deck;
    s16 previousFar = farDeck;
    if (++tick == CYCLE)
    {
        tick = 0;
        bar = (bar + 1) & 3;
    }
    otherTick = tick + phase;
    if (otherTick >= CYCLE)
        otherTick -= CYCLE;
    farTick = tick + delay;
    if (farTick >= CYCLE)
        farTick -= CYCLE;
    if (first)
        pressVoice(tick, 4);
    if (second)
        pressVoice(otherTick, 6);
    if (tracks)
    {
        deck = pitLeft + 8 + travel(tick);
        deckVoice(tick, 3, 5);
        if (support == RIDING)
            x += deck - previous;
    }
    if (tracks == 2)
    {
        farDeck = pitRight - deckWidth - 8 - travel(farTick);
        deckVoice(farTick, 6, 11);
        if (support == FAR_RIDE)
            x += farDeck - previousFar;
    }
    // Leave the downbeats free for the machines.
    if (tick == 6 || tick == 84)
        spcEffect(bar == 3 ? 6 : (room <= 2 ? 4 : 3), 9, 0x68);
    if (tick == 39 || tick == 117)
        spcEffect(tick == 39 ? 4 : (bar & 1 ? 5 : 6), 2, 0x78);
    if (tick == 19 || tick == 97)
        spcEffect(4, 1, 0x48);
}

static void beatLights(u16 time, u8 entry, u16 color)
{
    u8 i;
    for (i = 0; i < 6; i++)
    {
        setPaletteColor(entry, (time < BEAT ? color : RGB5(6, 8, 10)));
        if (time < BEAT)
            time = CYCLE;
        else
            time -= BEAT;
        entry += 16;
    }
}

static u8 crushed(s16 center, u16 time)
{
    return center && x + 14 > center - 24 && x + 2 < center + 24 &&
           y / SUBPIXELS + 1 < pressTop(time) + 16;
}

static void moveRobot(u16 held, u16 pressed)
{
    s16 previousY = y;
    walking = (held & (KEY_LEFT | KEY_RIGHT)) != 0;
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
    if (tracks && previousY <= deckY && y >= deckY)
    {
        if (x + 13 > deck && x + 3 < deck + deckWidth)
            support = RIDING;
        else if (tracks == 2 && x + 13 > farDeck && x + 3 < farDeck + deckWidth)
            support = FAR_RIDE;
        if (support)
        {
            y = deckY;
            speed = 0;
        }
    }
    if (previousY <= FLOOR_Y && y >= FLOOR_Y &&
             (x + 3 < pitLeft || x + 13 > pitRight))
    {
        support = GROUND;
        y = FLOOR_Y;
        speed = 0;
    }
    if (y > FLOOR_Y && (x + 3 < pitLeft || x + 13 > pitRight))
        x = x < (pitLeft + pitRight) / 2 ? pitLeft - 3 : pitRight - 13;
    if (y >= 214 * SUBPIXELS || crushed(first, tick) || crushed(second, otherTick))
    {
        recovery = 24;
        spcEffect(4, 4, 0xb8);
    }
}

int main(void)
{
    u16 pressed;
    u16 i, color;
    spcBoot();
    spcSetBank(&SOUNDBANK__);
    spcStop();
    for (i = 0; i < 10; i++)
        spcLoadEffect(i);
    setMode(BG_MODE1, 0);
    bgInitTileSet(0, &room_tiles, &room_palette, 0,
                  &room_tiles_end - &room_tiles, 32, BG_16COLORS, 0x2000);

    bgSetScroll(0, 0, 0);
    bgSetGfxPtr(1, 0x2000);
    bgSetScroll(1, 0, 0);
    bgSetEnable(1);
    bgSetDisable(2);
    oamInitGfxSet(&robot_tiles, &robot_tiles_end - &robot_tiles,
                  &robot_palette, 32, 0, 0x0000, OBJ_SIZE16_L32);
    enterRoom(0);
    while (1)
    {
        spcProcess();
        WaitForVBlank();
        bgSetScroll(0, camera, 0);
        color = lamp(tick);
        setPaletteColor(13, color);
        color = lamp(otherTick);
        setPaletteColor(11, color);
        if (tracks)
            beatLights(tick, 17, RGB5(4, 31, 26));
        if (tracks == 2)
            beatLights(farTick, 18, RGB5(31, 19, 3));
        pressed = padsDown(0);
        if (!room || room == COMPLETE)
        {
            if (pressed & KEY_START)
                enterRoom(1);
            continue;
        }
        if (pressed & KEY_START)
        {
            paused = !paused;
            setBrightness(paused ? 7 : 15);
        }
        if (paused)
            continue;
        if (room == CONDUCTOR && support == GROUND && x < pitLeft && (pressed & KEY_Y))
        {
            delay = delay ? delay - BEAT : CYCLE - BEAT;
            setPaletteColor(INDICATOR_COLOR, (delay ? RGB5(29,13,3) : RGB5(9,28,19)));
            spcEffect(delay ? 3 : 6, 3, 0xb8);
        }
        advanceMachines();
        if (recovery)
        {
            if (--recovery == 0)
            {
                spawn(SPAWN_X);
            }
        }
        else
            moveRobot(padsCurrent(0), pressed);

        if (!powered && (pressed & KEY_Y) && support == GROUND && x >= 414 && x <= 448)
        {
            nodes |= room == FIRST_NODE ? 1 : 2;
            powered = 1;
            setPaletteColor(INDICATOR_COLOR, RGB5(9, 28, 19));
            setPaletteColor(14, RGB5(1, 2, 4));
            spcEffect(4, 3, 0xc8);
        }
        if (powered && x >= DOOR_X + 8 && support == GROUND)
        {
            enterRoom(room + 1);
            continue;
        }
        drawRoom();
    }
    return 0;
}
