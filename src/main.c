#include <snes.h>
#include "build/hero.h"

extern u8 heroFrames;
static u8 heroPose, shownPose, strideTime, idleTime, landing, airborne, salute;

extern u8 room_tiles, room_tiles_end, room_palette;
extern u8 SOUNDBANK__;
extern u8 robot_tiles, robot_tiles_end, robot_palette;

#define ROBOT_WIDTH 16
#define ROBOT_HEIGHT 16
#define SUBPIXELS 8
#define FLOOR_Y ((192 - ROBOT_HEIGHT) * SUBPIXELS)
#define INDICATOR_COLOR 8

#define SPAWN_X 24
#define CONDUCTOR 4
#define COMPLETE 25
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
// Route pairs 1..8 use odd IDs for practice. 9 and 10 extend world one.
static s16 rise;
static u8 marked, strikes;
static u8 editing, draft, cursor, previewOff;
static u16 routeId,baseHazard;
static u8 course, nextCourse, clearTime;
static u16 lastPiece;
static void resetTunnel(void);
static u8 rotorTick, wireHit, cityHit;
static u16 farTick, delay;
static u8 panelFlash;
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



static u8 support, grace, buffer, recovery, facingLeft, paused, powered;

static u16 partIndex, lead, leadTick;
static u8 locked, puzzle, hatches, volley;

static u8 rows, need[3];
#include "build/level.h"
static void part(u16, s16, u16, u16);
// Each bit is one beat. Counts constrain the score, never its rotation.
static u8 notes[3], col, lane, steps, playing, beat, sub, deckOn, doorOpen;
static s16 bolts[3];
static u8 bit[8] = {1,2,4,8,16,32,64,128};

static u8 edited[3], configured, hint;

static u8 hits(u8 r)
{
    u8 j, count = 0;
    for (j = 0; j < steps; j++)
        if (notes[r] & bit[j])
            count++;
    return count;
}

static void rewindScore(void)
{
    wireHit = 0;
    beat = steps - 1;
    sub = BEAT - 1;
    bolts[0] = bolts[1] = bolts[2] = -160;
}

// Hardware sprite sheets wrap after 8 pairs of tiles.
static u16 spriteSlot(u16 slot)
{
    return (slot >> 3)*32 + (slot & 7)*2;
}

// Each level owns eight instrument lanes. A four-step loop is repeated
// twice in its byte. Only Y writes the player's draft into the mix.
static u8 mix[64], bank, pulse, frameInBeat, layers, finished;
static u8 programmed, solo;
// Bits correspond to the lanes recorded by panels in each three-room zone.
static u8 playerLanes[8] = {1,64,63,255,15,220,51,255};
static s16 oldDeckY;
static u8 voice[8] = {0, 5, 10, 11, 12, 9, 2, 1};
static u8 pan[8] = {8, 5, 9, 11, 6, 9, 8, 10};
static u8 riff[16] = {4,4,6,4, 4,8,6,4, 3,3,6,3, 4,6,3,6};
// 4 corresponds to the sample root. Zero is a rest.
static u8 theme[128] = {
    4,0,6,0, 8,6,0,4, 3,0,6,0, 8,0,6,3,
    0,8,4,6, 0,4,3,0, 0,6,3,4, 0,3,6,0,
    8,6,4,0, 0,3,4,0, 6,4,3,0, 0,6,8,0,
    4,6,8,6, 4,3,6,0, 3,4,6,8, 6,4,3,0,
    3,0,4,0, 6,4,3,0, 4,0,6,0, 8,6,4,0,
    8,0,4,6, 8,0,4,3, 6,0,3,4, 6,0,8,4,
    3,3,0,6, 4,4,0,8, 6,3,0,6, 4,8,6,0,
    4,8,6,3, 6,4,8,0, 3,6,4,8, 6,3,4,0
};
static u8 route[75] = {
    0,0,0, 0,0,0, 0,0,0, 0,0,0,
    6,0,0, 0,0,0, 0,0,0, 0,1,0,
    2,3,0, 4,5,0, 0,1,0, 2,3,4, 6,7,5,
    2,3,0, 0,1,0, 0,0,0,
    6,7,0, 0,0,0, 2,3,4,
    0,1,0, 0,0,0, 4,5,0,
    0,1,4, 2,3,0, 6,7,5
};

static void downbeat(void)
{
    frameInBeat = BEAT-1;
    pulse = 15;
}

static void recordSection(void)
{
    u8 i, laneId, mask;
    for (i = 0; i < rows; i++)
    {
        laneId = route[room*3+i];
        mask = notes[i];
        if (steps == 4)
            mask |= mask << 4;
        mix[bank+laneId] = mask;
        layers |= bit[laneId];
    }
}

static void instrument(u8 id, u8 volume)
{
    u8 pitch = 4;
    if (id == 6)
        pitch = riff[(pulse+bank/2)&15];
    else if (id == 5)
        pitch = pulse < 8 ? 4 : 3;
    else if (id == 1 || id == 3)
        pitch = 6;
    else if (id == 4)
        pitch = (pulse & 1) ? 5 : 4;
    if ((bank == 24 || bank == 56) && id == 5)
        spcEffect(5, 12, volume + pan[id]);
    else
        spcEffect(pitch, voice[id], volume + pan[id]);
}

#include "music.h"

// A single clock drives the cursor, collision state and note attacks.
static void advanceClock(void)
{
    if (++frameInBeat == BEAT)
    {
        frameInBeat = 0;
        pulse = (pulse+1)&15;
    }
}

// Past sections belong to the arrangement, never to the live panel.
static u8 localScore(void)
{
    return room != 1 || x < 280;
}

static void soundtrack(u8 arrangement)
{
    u8 id, match, active, pos;
    if (!room) return;
    active = room != COMPLETE && puzzle && (locked ? playing : configured);
    // Draft rows loop at the panel width. Saved lanes have eight bits.
    if (!arrangement && !localScore())
    {
        wireHit = 0;
        return;
    }
    if (room > 3 && room < COMPLETE && !frameInBeat)
    {
        cityHit = 0;
        if (active)
        {
            for (id = 0; id < rows; id++)
                cityHit |= notes[id] & bit[pulse & (steps-1)];
        }
    }
    if (active && !frameInBeat)
    {
        pos = bit[pulse & (steps-1)];
        // Latch the same event as the audio. Mid-step edits affect the next pass.
        if (room == 1) wireHit = notes[0] & pos;
        for (id = 0; id < rows; id++)
            if (notes[id] & pos)
                instrument(route[room*3+id], 0xc0);
    }
    if (!arrangement) return;
    pos = bit[pulse & 7];
    if (room == COMPLETE)
    {
        // Queue the saved chord together with the cursor, including rests.
        if (!frameInBeat)
            for (id = 0; id < 8; id++)
                if ((mix[bank+id] & pos) && (!solo || (playerLanes[bank>>3] & bit[id])))
                    instrument(id, id ? 0x80 : 0xb0);
        if (solo) return;
    }
    else if (frameInBeat >= 3 && frameInBeat <= 10)
    {
        id = frameInBeat-3;
        match = mix[bank+id] & pos;
        if (match && !(room != COMPLETE && (layers & bit[id])))
            instrument(id, id == 0 ? 0xb0 : 0x80);
        return;
    }
    if (room == COMPLETE || finished) band(1);
}

// Eight selectors and eight columns of the recorded score on SYSTEM ONLINE.
static void listen(void)
{
    u8 i, j, mask;
    for (i = 0; i < 8; i++)
        part(128+4*i, 64+16*i, 100, i*8 == bank ? 46 : (i < nodes ? 42 : 40));
    for (i = 0; i < 8; i++)
    {
        mask = 0;
        for (j = 0; j < 8; j++)
            if ((mix[bank+j] & bit[i]) && (!solo || (playerLanes[bank>>3] & bit[j])))
                mask |= j < 2 ? 1 : (j < 5 ? 2 : 4);
        part(176+4*i, 64+i*16, 136, spriteSlot(19+mask));
    }
    part(212, solo ? 126 : 62, 67, 46);
    part(208, 64+(pulse&7)*16, 132, 68);
}

static void layoutPanel(void)
{
    u16 i, j, tile, count, slot;
    u16 start = rows == 1 ? 36 : (steps == 4 ? 36 : 32);
    u16 stride = steps == 4 ? 24 : 12;
    for (i = 0; i < rows; i++)
    {
        for (j = 0; j < steps; j++)
        {
            tile = (i == lane && j == col) ? 2 : 0;
            if (notes[i] & bit[j])
                tile++;
            part(160+i*32+j*4, camera+start+j*stride, 80+i*16,
                 steps == 4 ? 40+tile*2 : spriteSlot(39+tile));
        }
        count = hits(i);
        if (room == 1)
            hint = count;
        slot = need[i] == 2 ? 27 : (need[i] == 3 ? 30 : 34);
        part(256+i*4, camera+128, rows == 1 ? 48 : 84+i*16, spriteSlot(slot+count));
    }
}

// The editor stays in screen coordinates. Refresh only changed cells while
// the machines animate, so the 24-cell grid does not cost a second VBlank.
static void refreshCell(u16 r, u16 c)
{
    u16 tile = (lane == r && col == c) ? 2 : 0;
    if (notes[r] & bit[c]) tile++;
    oamMemory[162+r*32+c*4] = steps == 4 ? 40+tile*2 : spriteSlot(39+tile);
}

static void panel(void)
{
    u16 r;
    if (panelFlash && (!playing || sub == 6 || !sub))
    {
        for (r = 0; r < rows; r++)
            refreshCell(r, panelFlash-1);
        panelFlash = 0;
    }
    if (playing && !sub)
    {
        for (r = 0; r < rows; r++)
            if (notes[r] & bit[beat])
                oamMemory[162+r*32+beat*4] = steps == 4 ? 228 : 230;
        panelFlash = beat+1;
    }
    if (playing)
        part(268, camera+(steps == 4 ? 36+beat*24 : 32+beat*12), 77, steps == 4 ? 68 : 166);
    else
        oamSetVisible(268, OBJ_HIDE);
}

static void monitor(void)
{
    u16 i, mask;
    for (i = 0; i < steps; i++)
    {
        mask = (notes[0] & bit[i]) ? 1 : 0;
        if (notes[1] & bit[i])
            mask += 2;
        if (notes[2] & bit[i])
            mask += 4;
        if (rows==1)
            part(160+i*4,camera+64+i*16,29,(beat==i?44:40)+(mask?2:0));
        else
            part(160+i*4, camera+64+i*16, 29, mask < 5 ? 70+mask*2 : 96+(mask-5)*2);
    }
    if (rows==1) oamSetVisible(268,OBJ_HIDE);
    else part(268, camera+64+beat*16, 26, 68);
}

// Only the first row and editor controls are live at the SERVICE panel.
// Avoid clearing 75 OAM entries on the same frame as the first attack.
static void closePanel(void)
{
    u16 i;
    if (room==1)
    {
        for (i=160; i<176; i+=4) oamSetVisible(i, OBJ_HIDE);
        for (i=256; i<=268; i+=4) oamSetVisible(i, OBJ_HIDE);
    }
    else
        for (i=4; i<=300; i+=4) oamSetVisible(i, OBJ_HIDE);
}

static void editScore(u16 keys)
{
    u16 i;
    if (keys & KEY_A)
    {
        for (i = 0; i < 3; i++)
            notes[i] = edited[i];
        locked = playing = 0;
        rewindScore();
        downbeat();
        tick = CYCLE-1;
        closePanel();
        return;
    }
    if (keys & KEY_LEFT)
        col = (col + steps - 1) & (steps-1);
    if (keys & KEY_RIGHT)
        col = (col + 1) & (steps-1);
    if (keys & KEY_UP)
        lane = lane ? lane-1 : rows-1;
    if (keys & KEY_DOWN)
        lane = lane+1 == rows ? 0 : lane+1;
    if (keys & KEY_SELECT)
        notes[0] = notes[1] = notes[2] = 0;
    if (keys & KEY_B)
    {
        if (!(notes[lane] & bit[col]) && hits(lane) >= need[lane])
        {
            spcEffect(2, 3, 0x98);
            return;
        }
        notes[lane] ^= bit[col];
        if (!playing && (notes[lane] & bit[col]))
            instrument(route[room*3+lane], 0xc0);
    }
    if (keys & KEY_X)
    {
        playing = !playing;
        if (playing)
            downbeat();
        tick = CYCLE-1;
        rewindScore();
    }
    if (!(keys & KEY_Y))
        return;
    for (i = 0; i < rows; i++)
        if (hits(i) != need[i])
        {
            lane = i;
            spcEffect(2, 3, 0xb8);
            return;
        }
    programmed |= bit[partIndex];
    recordSection();
    downbeat();
    configured = 1;
    locked = 0;
    playing = 1;
    rewindScore();
    tick = CYCLE-1;
    closePanel();
}

// Convert note edges to the same animation clock used for collisions.
static u16 stroke(u8 r, u8 now, u8 next, u8 prev)
{
    if (notes[r] & now)
        return IMPACT + sub;
    if ((notes[r] & next) && sub >= 18)
        return DROP + sub-18;
    if ((notes[r] & prev) && sub < 8)
        return LIFT + sub*2;
    return (notes[r] & next) ? WARNING : 0;
}

static u8 shotDoor(void) { return room == 9 || room == 21; }
static u8 liftRoom(void) { return room == 5 || room == 15 || room == 20; }
static u8 twin(void) { return room == 16 || room == 22; }

static void sequence(void)
{
    u8 i, now, next, prev, shotRow;
    sub = frameInBeat;
    beat = pulse & (steps-1);
    now = bit[beat];
    next = bit[(beat+1) & (steps-1)];
    prev = bit[(beat+steps-1) & (steps-1)];
    if (!configured && !locked)
    {
        // Until powered, the actual mechanisms stop the player.
        leadTick = otherTick = IMPACT + 12;
        deckOn = 0;
        doorOpen = !shotDoor();
        return;
    }
    if (first)
    {
        leadTick = stroke(0, now, next, prev);
        if (second)
            otherTick = stroke(1, now, next, prev);
    }
    if (hatches)
    {
        leadTick = (notes[0] & now) ? ((notes[0] & next) ? 0 : 52) : IMPACT;
        otherTick = (notes[1] & now) ? ((notes[1] & next) ? 0 : 52) : IMPACT;
    }
    if (room == CONDUCTOR)
        deckOn = (notes[0] & now) != 0;
    if (shotDoor())
        doorOpen = (notes[1] & now) != 0;
    if (volley)
    {
        shotRow = shotDoor() ? 0 : 2;
        for (i = 0; i < 3; i++)
            if (bolts[i] > -160)
            {
                bolts[i] -= 4;
                if (bolts[i] < 104)
                    bolts[i] = -160;
            }
        if (!sub && (notes[shotRow] & now))
            for (i = 0; i < 3; i++)
                if (bolts[i] == -160)
                {
                    bolts[i] = 396;
                    break;
                }

    }
}

static u16 wrapBeat(u16 t)
{
    return t >= CYCLE ? t - CYCLE : t;
}

static void spawn(s16 start)
{
    x = start;
    y = FLOOR_Y;
    speed = 0;
    support = GROUND;
    grace = buffer = facingLeft = recovery = 0;
    heroPose = HERO_IDLE;
    strideTime = idleTime = landing = airborne = salute = 0;
}

static s16 travel(u16 time);
static s16 liftHeight(void)
{
    u16 t = tick;
    if (room == 20)
        t = wrapBeat(tick*2);
    return FLOOR_Y - travel(t)*(room == 15 ? 5 : 4);
}

static void section(u16 next, u16 index)
{
    u16 id;
    u8 j, instrumentId;
    for (id = 4; id <= 360; id += 4)
        oamSetVisible(id, OBJ_HIDE);
    room = next;
    partIndex = index;
    if (course>=11) baseHazard=routeId*9+index*3;
    layers = 0;
    if (course)
    {
        configure(0,0,0,0,0,0,0,0);
        rows = puzzle = locked = playing = configured = hatches = volley = 0;
        powered = doorOpen = 1;
        lastPiece = 4;
        return;
    }
    if (room == 15) mix[bank+6] = 0x93;
    if (room == 17) mix[bank] = 0x45;
    if (room == 20) mix[bank+2] = 0x92;
    if (room == 2) mix[bank+6] = 0x55;
    if (room == 3) mix[bank+2] = 0x44;
    if (room == 5) mix[bank] = 0x49;
    if (room == 15) mix[bank+4] = 0x49;
    if (room == 6) mix[bank+4] = 0xb6;
    geometry(room);
    delay = lead = 0;
    quotas(room);
    puzzle = rows != 0;
    locked = configured = 0;
    steps = room >= 9 ? 8 : 4;
    notes[0] = notes[1] = notes[2] = 0;
    col = lane = playing = 0;
    deckOn = doorOpen = 1;
    rewindScore();
    hatches = room == 8 || room == 11 || room == 13 || room == 18 || room == 23;
    volley = shotDoor() || room == 11 || room == 12 || room == 18 || room == 22 || room == 24;
    powered = index != 2 || finished;
    // The mix already contains every accepted pattern. Rehydrate the
    // local editor on re-entry without restarting the musical clock.
    if (programmed & bit[index])
    {
        configured = 1;
        for (j = 0; j < rows; j++)
        {
            instrumentId = route[room*3+j];
            layers |= bit[instrumentId];
            notes[j] = mix[bank+instrumentId] & (steps == 4 ? 15 : 255);
        }
        beat = pulse & (steps-1);
        sub = frameInBeat;
    }
    deck = pitLeft + 8;
    farDeck = pitRight - deckWidth - 8;
    leadTick = wrapBeat(tick + lead);
    otherTick = wrapBeat(tick + phase);
    farTick = wrapBeat(tick + delay);
    if (puzzle && !configured)
    {
        leadTick = otherTick = IMPACT + 12;
        deckOn = 0;
        doorOpen = !shotDoor();
    }
    if (liftRoom())
    {
        deck = 232;
        deckY = liftHeight();
    }
    else if (tracks)
        deck += travel(tick);
    if (tracks == 2)
        farDeck -= travel(farTick);
}

static u8 cinema;
#include "prologue.h"

// Use the level's VRAM during transitions. enterRoom reloads it on exit.
static void showFilm(u8 *data, u16 bytes, u16 scene)
{
    u16 i, frame, duration=scene==9?312:BEAT*16;
    cinema = 1;
    setScreenOff();
    for (i = 0; i <= 360; i += 4)
        oamSetVisible(i, OBJ_HIDE);
    bgSetDisable(1);
    bgSetDisable(2);
    bgSetScroll(0, 0, 0);
    bgSetGfxPtr(0, 0x3000);
    dmaCopyCGram(data, 0, 32);
    dmaCopyVram(data + 32, 0x5000, 8192);
    dmaCopyVram(data + 8224, 0x3000, bytes);
    bgSetMapPtr(0, 0x5000, SC_32x32);
    downbeat();
    setScreenOn();
    for (frame = 0; frame < duration; frame++)
    {
        spcProcess();
        WaitForVBlank();
        if (padsDown(0) & KEY_START)
        {
            skipFilm=1;
            break;
        }
        if (frame < 15)
            setBrightness(frame);
        else if (frame >= duration-15)
            setBrightness(duration-1-frame);
        else if (frame == 15)
            setBrightness(15);
        if (scene==9)
        {
            if (!(frame%78))
            {
                bgSetMapPtr(0,0x5000+((frame/78)<<10),SC_32x32);
                spcEffect(3+frame/78,frame==78?9:7,0x78);
            }
            continue;
        }
        advanceClock();
        soundtrack(1);
        if (!frameInBeat)
        {
            if (room == 6)
            {
                setPaletteColor(11, (mix[0] & bit[pulse & 7]) ? RGB5(31,30,20) : RGB5(5,10,16));
            }
            bgSetMapPtr(0, 0x5000 + ((pulse & 3) << 10), SC_32x32);
            if (room != 6 && (pulse & 7) < 4)
                spcEffect(2, 13, pulse & 1 ? 0x70 : 0xa0);
        }
    }
    setScreenOff();
    dmaCopyCGram(&room_palette, 0, 32);
    bgSetGfxPtr(0, 0x2000);
    bgSetEnable(1);
    cinema = 0;
}

// BG3 and backdrop only. The color window does not affect sprites, HUD or BG1.
typedef union { u8 *ptr; struct { u16 address; u8 bank; } bus; } LightAddress;

// One shared color for the diffuser and its reflection on the walkway.
static u16 diffuser[4] = {RGB5(16,31,31), RGB5(10,31,30), RGB5(6,28,27), RGB5(4,24,24)};

// Frames 0, 16 and 32 are standby, running and restored power.
// Leave the beat indicators at CGRAM 113..114 intact.
static u16 energy;
static void energyPalette(void)
{
    u16 offset = energy<<6;
    dmaCopyCGram(&wake+offset, 20, 24);
    dmaCopyCGram(&wake+offset+38, 115, 26);
}

static void updateEnergy(u16 phaseLight)
{
    u16 goal = 0;
    if (finished) goal = 32;
    else if ((programmed & 1) || (locked && playing && notes[0])) goal = 16;
    if (!paused && energy != goal)
    {
        if (energy < goal) energy++;
        else energy--;
        energyPalette();
    }
    REG_CGADSUB = energy >= 4 ? 0x24 : 0;
    if (energy == 16 || energy == 32)
    {
        setPaletteColor(124, diffuser[phaseLight]);
        if (energy == 32)
        {
            setPaletteColor(27, RGB5(31,28-phaseLight*2,12-phaseLight*2));
        }
    }
}

static void startLights(void)
{
    LightAddress gradient;
    gradient.ptr = &falloff;
    REG_WOBJSEL = 0xa0;
    REG_WOBJLOG = 0;
    REG_CGWSEL = 0x10;
    REG_CGADSUB = 0x24;
    REG_COLDATA = 0xe0;
    REG_DMAP4 = 4;
    REG_BBAD4 = 0x26;
    REG_DMAP5 = 0;
    REG_BBAD5 = 0x32;
    REG_A1T5LH = gradient.bus.address;
    REG_A1B5 = gradient.bus.bank;
}

static void scrollLights(u16 world)
{
    LightAddress mask;
    u16 center = (64-world)&255;
    u16 slot = center&127;
    mask.ptr = center < 128 ? &cones0 : &cones1;
    REG_A1T4LH = mask.bus.address + (slot<<8) - (slot<<5);
    REG_A1B4 = mask.bus.bank;
    REG_HDMAEN = HDMA_CHANNEL3 | HDMA_CHANNEL4 | HDMA_CHANNEL5;
}

// Each landscape owns 33 palette frames and eight 64-byte strips.
static u8 *district;
static u16 lightBase, motionBase, frameBase, train;
static void cityFrame(void)
{
    u16 goal = 0;
    if (finished) goal = 32;
    else if (course || programmed || (locked && playing && (notes[0] || notes[1] || notes[2]))) goal = 16;
    if (paused) return;
    if (energy < goal) energy++;
    else if (energy > goal) energy--;
    if (district)
    {
        u16 phase=course==7 || course==8 ? frameInBeat>>1 : (rotorTick>>2)&7;
        if (phase>7) phase=7;
        dmaCopyCGram(district+phase*24,20,24);
        return;
    }
    dmaCopyCGram(&cityLight + lightBase + (energy<<5), 20, 24);
    if (cityHit && puzzle && (locked ? playing : configured) && frameInBeat < 4)
    {
        setPaletteColor(31, RGB5(31,31,26));
    }
    if (bank == 24) train += energy ? 2 : 1;
    // Alternate the background animation with the vent transfer.
    if ((rotorTick & 3) == 2 && bank != 24)
    {
        dmaCopyVram(&cityFrames + frameBase + ((rotorTick & 28)<<7), 0x1ee0, 512);
    }
    if (!(rotorTick & 3))
    {
        dmaCopyVram(&cityMotion + motionBase + ((rotorTick & 28)<<4), 0x1fe0, 64);
    }
}

static void enterRoom(u16 next)
{
    setScreenOff();
    REG_HDMAEN = 0;
    REG_CGWSEL = REG_CGADSUB = REG_WOBJSEL = 0;
    REG_COLDATA = 0xe0;
    if (course)
        dmaCopyVram(&robot_tiles+2048,0x0400,3072);
    editing = rise = marked = strikes = 0;
    if (course>=7) REG_TM=0x17;
    course = nextCourse;
    nextCourse = clearTime = 0;
    loadMap(next);
    // Keep instructions legible against moving highlights in every world.
    if (next && next < COMPLETE)
        dmaCopyVram(&steel+288, 0x2370, 39*32);
    else
        dmaCopyVram(&room_tiles+55*32, 0x2370, 39*32);
    // OBJ tiles 2..5 and 18..21 hold the press head and piston.
    if (next == 1)
    {
        // The SNES starts drawing on line 1. Change offsets at tile rows 12 and 19.
        startLights();
        HDMATable16[0] = 95;
        HDMATable16[3] = 56;
        HDMATable16[6] = 73;
        HDMATable16[9] = 0;
        dmaCopyCGram(&steel, 112, 32);
        dmaCopyVram(&steel+32, 0x0020, 128);
        dmaCopyVram(&steel+160, 0x0120, 128);
        // Replace sprite slots 52..55 and 60..63 only during SERVICE.
        dmaCopyCGram(&steel+1536, 144, 64);
        dmaCopyVram(&steel+1600, 0x0c80, 256);
        dmaCopyVram(&steel+1856, 0x0d80, 256);
        dmaCopyVram(&steel+2112, 0x0e80, 256);
        dmaCopyVram(&steel+2368, 0x0f80, 256);
        dmaCopyCGram(&steel+2624, 176, 32);
        dmaCopyVram(&steel+2656, 0x0e00, 128);
        dmaCopyVram(&steel+2784, 0x0f00, 128);
    }
    else if (room >= 1 && room <= 3)
    {
        dmaCopyCGram(&steel, 112, 32);
        dmaCopyVram(&robot_tiles+128*32, 0x0800, 256);
        dmaCopyVram(&robot_tiles+144*32, 0x0900, 256);
        dmaCopyVram(&robot_tiles+64, 0x0020, 128);
        dmaCopyVram(&robot_tiles+576, 0x0120, 128);
        dmaCopyVram(&robot_tiles+200*32, 0x0c80, 256);
        dmaCopyVram(&robot_tiles+216*32, 0x0d80, 256);
        dmaCopyVram(&robot_tiles+232*32, 0x0e80, 256);
        dmaCopyVram(&robot_tiles+248*32, 0x0f80, 256);
        dmaCopyVram(&robot_tiles+224*32, 0x0e00, 128);
        dmaCopyVram(&robot_tiles+240*32, 0x0f00, 128);
    }
    bgSetMapPtr(0, 0x3000, SC_64x32);
    bgSetMapPtr(1, 0x5000, SC_32x32);
    bgSetScroll(0, 0, 0);
    camera = tick = paused = walking = panelFlash = partIndex = 0;
    spawn(SPAWN_X);
    if (next == 1)
    {
        u16 j;
        nodes = 0;
        for (j = 0; j < 64; j++)
            mix[j] = 0;
    }
    solo = 0;
    bank = next == COMPLETE ? (nodes-1)*8 : 0;
    while (next > 3 && next < COMPLETE && bank < 56 && next > 3 + (bank >> 3)*3)
        bank += 8;
    gain = finished = programmed = 0;
    downbeat();
    if (next && next < COMPLETE)
    {
        if (course)
        {
            u16 k;
            u8 *pages=0;
            bank=course==10?8:16;
            if (course>=11)
            {
                routeId=course-11;
                bank=pathWorld[routeId]*8;
                pages=pathData(routeId);
            }
            // Each route has three map/HUD pairs, an OBJ atlas and a completion HUD.
            for (k=0;k<3;k++)
            {
                if (course>=11)
                {
                    dmaCopyVram(pages+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(pages+k*6144+4096,0x5000+k*1024,2048);
                }
                else if (course==9)
                {
                    dmaCopyVram(&drive+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&drive+k*6144+4096,0x5000+k*1024,2048);
                }
                else if (course==10)
                {
                    dmaCopyVram(&relay+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&relay+k*6144+4096,0x5000+k*1024,2048);
                }
                else if (course>=7)
                {
                    dmaCopyVram(&beatway+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&beatway+k*6144+4096,0x5000+k*1024,2048);
                }
                else if (course>=5)
                {
                    dmaCopyVram(&shaft+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&shaft+k*6144+4096,0x5000+k*1024,2048);
                }
                else if (course>=3)
                {
                    dmaCopyVram(&mill+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&mill+k*6144+4096,0x5000+k*1024,2048);
                }
                else
                {
                    dmaCopyVram(&tunnel+k*6144,0x3000+k*2048,4096);
                    dmaCopyVram(&tunnel+k*6144+4096,0x5000+k*1024,2048);
                }
            }
            if (course>=11)
            {
                dmaCopyVram(&beatway+20480,0x0400,3072);
                dmaCopyVram(pages+18432,0x6000,2048);
            }
            else if (course==9)
            {
                dmaCopyVram(&beatway+20480,0x0400,3072);
                dmaCopyVram(&drive+18432,0x6000,2048);
                dmaCopyVram(&drive+20480,0x6400,2048);
            }
            else if (course==10)
            {
                dmaCopyVram(&beatway+20480,0x0400,3072);
                dmaCopyVram(&relay+18432,0x6000,2048);
                dmaCopyVram(&relay+20480,0x6400,2048);
            }
            else if (course>=7)
            {
                dmaCopyVram(&beatway+20480,0x0400,3072);
                dmaCopyVram(&beatway+18432,0x6000,2048);
            }
            else if (course>=5)
            {
                dmaCopyVram(&shaft+20480,0x0400,3072);
                dmaCopyVram(&shaft+18432,0x6000,2048);
            }
            else if (course>=3)
            {
                dmaCopyVram(&mill+18432,0x0400,3072);
                dmaCopyVram(&mill+21504,0x6000,2048);
            }
            else
            {
                dmaCopyVram(&tunnel+18432,0x0400,3072);
                dmaCopyVram(&tunnel+21504,0x6000,2048);
            }
            // Copy original editor counters into unused workshop slots 34..37.
            if (course==9)
            {
                dmaCopyVram(&robot_tiles+3264,0x840,64);
                dmaCopyVram(&robot_tiles+3776,0x940,64);
                dmaCopyVram(&robot_tiles+3328,0x860,64);
                dmaCopyVram(&robot_tiles+3840,0x960,64);
                dmaCopyVram(&robot_tiles+3392,0x880,64);
                dmaCopyVram(&robot_tiles+3904,0x980,64);
            }
            if (course==10)
            {
                dmaCopyVram(&robot_tiles+3456,0x840,64);
                dmaCopyVram(&robot_tiles+3968,0x940,64);
                dmaCopyVram(&robot_tiles+3520,0x860,64);
                dmaCopyVram(&robot_tiles+4032,0x960,64);
                dmaCopyVram(&robot_tiles+4096,0x880,64);
                dmaCopyVram(&robot_tiles+4608,0x980,64);
                dmaCopyVram(&robot_tiles+4160,0x8a0,64);
                dmaCopyVram(&robot_tiles+4672,0x9a0,64);
            }
            resetTunnel();
        }
        // Practice passages have no campaign checkpoint.
        if (course && course<=8 && (course&1))
            dmaCopyVram(&hudPause,0x7c00,2048);
        else
        {
            u16 current=course && course<=8 ? (course>>1)-1 : (course==9 || course==10 ? 0 : bank>>3);
            dmaCopyVram(&hudOverview+current*2048,0x7c00,2048);
        }
        district=0;
        if (course && course<=10)
            district=loadDistrict(course<=8 ? (course-1)>>1 : course-5);
        else backdrop(bank >> 3);
        if (next == 1)
        {
            energy = 0;
            energyPalette();
            REG_CGADSUB = 0;
            dmaCopyVram(&wake+2112, 0x0800, 256);
            dmaCopyVram(&wake+2368, 0x0900, 256);
        }
        else
        {
            HDMATable16[0] = 87;
            HDMATable16[3] = 64;
            HDMATable16[6] = 73;
            HDMATable16[9] = 0;
            lightBase = ((bank>>3)-1)*1056;
            motionBase = ((bank>>3)-1)<<9;
            frameBase = ((bank>>3)-1)<<12;
            train = energy = cityHit = 0;
            if (bank == 24)
            {
                HDMATable16[0] = 109;
                HDMATable16[3] = 25;
                HDMATable16[6] = 17;
                HDMATable16[9] = 73;
                HDMATable16[12] = 0;
            }
            dmaCopyVram(&cityFrames + frameBase, 0x1ee0, 512);
            if (!district) dmaCopyCGram(&cityLight + lightBase, 20, 24);
            dmaCopyVram(&cityMotion + motionBase, 0x1fe0, 64);
        }
        rotorTick = 0;
        dmaCopyVram(&rotors, 0x2fc0, 128);
        bgSetGfxPtr(2, 0x1000);
        bgSetMapPtr(2, 0x7400, SC_64x32);
        bgSetEnable(2);
        section(next, 0);
        shownPose = 255;
        oamSet(0, x, y / SUBPIXELS, 3, 0, 0, 0, 0);
        oamSetEx(0, OBJ_SMALL, OBJ_SHOW);
    }
    else
    {
        u16 id;
        for (id = 0; id <= 360; id += 4)
            oamSetVisible(id, OBJ_HIDE);
        bgSetDisable(2);
        room = next;
        tracks = puzzle = volley = 0;
    }
    if (room <= 3 || room == COMPLETE)
    {
        setPaletteColor(2, RGB5(4, 7, 11));
        setPaletteColor(4, RGB5(8, 12, 16));
    }
    setPaletteColor(14, RGB5(10,15,19));
    setPaletteColor(INDICATOR_COLOR, RGB5(29,13,3));
    setScreenOn();
}

// One record per cartridge. Only completed levels replace their eight tracks.
static u8 archive[69], selected;
static u16 signature(void)
{
    u16 i, sum = 0x4d41;
    for (i = 0; i < 67; i++)
        sum = (sum << 5) + sum + archive[i];
    return sum;
}

static void readArchive(void)
{
    u16 i;
    consoleLoadSram(archive, 69);
    if (archive[0] != 'M' || archive[1] != 2 || archive[2] > 8 ||
        signature() != (archive[67] | (archive[68] << 8)))
    {
        for (i = 0; i < 69; i++) archive[i] = 0;
        archive[0] = 'M';
        archive[1] = 2;
    }
    selected = archive[2] == 8 ? 7 : archive[2];
}

static void checkpoint(void)
{
    u16 i, sum;
    for (i = bank; i < bank+8; i++) archive[i+3] = mix[i];
    if (archive[2] < nodes) archive[2] = nodes;
    sum = signature();
    archive[67] = sum;
    archive[68] = sum >> 8;
    consoleCopySram(archive, 69);
}

#include "navigation.h"

static void choose(u16 keys)
{
    u16 i;
    u8 last = archive[2] == 8 ? 7 : archive[2];
    if (keys & (KEY_L | KEY_LEFT))
        selected = selected ? selected-1 : last;
    if (keys & (KEY_R | KEY_RIGHT))
        selected = selected == last ? 0 : selected+1;
    for (i = 0; i < 8; i++)
        part(128+4*i, 64+i*16, 104, i == selected ? 46 : (i <= last ? 42 : 40));
    if (keys & (KEY_A | KEY_B | KEY_Y | KEY_SELECT))
    {
        nextCourse=(keys & KEY_SELECT)?7:(keys & KEY_Y)?5:((keys & KEY_A)?3:1);
        enterRoom(4);
    }
    else if ((keys & KEY_X) && archive[2])
    {
        for (i = 0; i < 64; i++) mix[i] = archive[i+3];
        nodes = archive[2];
        enterRoom(COMPLETE);
        if (selected < nodes) bank = selected*8;
    }
    else if (keys & KEY_START)
    {
        nodes = selected;
        for (i = 0; i < 64; i++)
            mix[i] = i < selected*8 ? archive[i+3] : 0;
        if (!selected)
        {
            skipFilm=0;
            prologue();
        }
        navigate(selected,0,0);
        enterRoom(1+selected*3);
    }
}

// The SNES sees two adjacent 256-pixel pages at a time. Slide the
// map base by one page as the camera moves across the six pages.
static void scrollLevel(void)
{
    u16 world = partIndex * 512 + camera;

    bgSetMapPtr(0, 0x3000 + (world >> 8) * 1024, SC_64x32);
    bgSetScroll(0, world & 255, -rise);
    if (room && room < COMPLETE)
    {
        // BG3 is two pages wide. The pause screen lives beyond both at 0x7c00.
        *(u16 *)(HDMATable16+1) = world >> 3;
        *(u16 *)(HDMATable16+4) = world >> 2;
        *(u16 *)(HDMATable16+7) = world >> 1;
        if (bank == 24)
        {
            *(u16 *)(HDMATable16+4) = (world >> 2) - train;
            *(u16 *)(HDMATable16+7) = world >> 2;
            *(u16 *)(HDMATable16+10) = world >> 1;
        }
        else if (bank)
        {
            // Keep the crowns of the turbines and crystals attached.
            *(u16 *)(HDMATable16+1) = world >> 2;
        }
        setParallaxScrolling(2);
        if (room <= 3) scrollLights(world);
    }
    else
        bgSetScroll(2, (world >> 2) & 255, 0);
    if (!room)
        bgSetMapPtr(1, 0x5800 + selected*1024, SC_32x32);
    else if (clearTime)
        bgSetMapPtr(1, 0x6000, SC_32x32);
    else if (paused)
        bgSetMapPtr(1, 0x7c00, SC_32x32);
    else if (editing)
        bgSetMapPtr(1, 0x6400, SC_32x32);
    else if (locked && room == 1 && hint)
        bgSetMapPtr(1, hint == 1 ? 0x6c00 : 0x7000, SC_32x32);
    else
        bgSetMapPtr(1, (locked ? 0x6000 : 0x5000) + partIndex * 1024, SC_32x32);
}

// OBJ_SHOW clears the high X bit. Write position last so x=-15..-1
// remains on the left instead of wrapping to pixels 241..255 on the right.
static void part(u16 id, s16 worldX, u16 screenY, u16 tile)
{
    s16 left = worldX - camera;
    if (left <= -16 || left >= 256)
    {
        oamSetVisible(id, OBJ_HIDE);
        return;
    }
    oamSetEx(id, OBJ_SMALL, OBJ_SHOW);
    oamSet(id, left & 511, screenY, (locked && id < 160) ? 2 : 3, 0, 0, tile, 0);
}

#include "course.h"

// The shafts and warning lamps stay in front. These particles use the
// eight free OAM entries after the conveyor and scroll with their source.
static void mote(u16 id, s16 left, u16 top, u16 tile, u8 palette)
{
    if (left <= -16 || left >= 256)
    {
        oamSetVisible(id, OBJ_HIDE);
        return;
    }
    oamSetEx(id, OBJ_SMALL, OBJ_SHOW);
    oamSet(id, left & 511, top, 1, 0, 0, tile, palette);
}

static void atmosphere(void)
{
    static u16 stacks[4] = {20,117,288,389};
    static u8 height[4] = {106,106,108,112};
    u16 world = partIndex*512 + camera;
    u16 age, i;
    s16 left;
    // The second pair of stacks comes online with the main switch.
    for (i=0; i<(finished ? 4 : 2); i++)
    {
        age = (rotorTick + i*19) & 63;
        left = ((stacks[i] - (world>>2) + (age>>2) + 10) & 511) - 16;
        mote(332+i*4, left, height[i]-14-(age>>2), age<16 ? 232 : age<36 ? 234 : 236, 2);
    }
    // Dust descends in the cone, offset so the three clusters never reset together.
    for (i=0; i<3; i++)
    {
        age = (rotorTick + i*43) & 127;
        left = ((62 + i*9 - world - 7 + (age>>4)) & 255) - 8;
        mote(348+i*4, left, 78+(age>>1), 238, 1);
    }
    // A pressure valve at the edge of each solid landing.
    age = rotorTick & 63;
    left = room == 1 ? 244 : room == 2 ? 76 : 340;
    if (age < 36)
        mote(360, left-camera+(age>>3), 177-(age>>1),
             age<10 ? 232 : (age<22 ? 234 : 236), 1);
    else
        oamSetVisible(360, OBJ_HIDE);
}

static void drawPress(u16 base, s16 center, u16 time)
{
    u16 i;
    u16 top = pressTop(time);
    u16 fx = base == 4 ? 272 : 280;
    s16 half = room == 1 ? 16 : 24;
    if (room<=3 && time>=IMPACT && time<IMPACT+12 &&
        (room!=1 || ((configured || playing) && !(notes[0] & bit[(beat+3)&3]))))
    {
        u16 age = time-IMPACT;
        u16 tile = 200 + (age<3 ? 0 : age<6 ? 2 : age<9 ? 4 : 6);
        part(fx,center-half-15-age-(age>>1),176-age,tile);
        oamMemory[fx+3] |= 0x40;
        part(fx+4,center+half-1+age+(age>>1),176-age,tile);
    }
    else if (room<=3 && time>=LIFT)
    {
        u16 age = time-LIFT;
        u16 tile = age<5 ? 232 : age<10 ? 234 : 236;
        mote(fx,center-half-9-age-camera,175-age*2,tile,1);
        mote(fx+4,center+half-7+age-camera,175-age*2,tile,1);
    }
    else if (room>3 && time >= IMPACT && time < IMPACT+8)
    {
        s16 age = time - IMPACT;
        part(fx, center-half-10-age, 177-age, 168);
        part(fx+4, center+half-6+age, 177-age, 168);
    }
    else if (room>3 && time >= LIFT)
    {
        s16 age = time-LIFT;
        part(fx, center-half-10-age, 160-age*2, 170);
        part(fx+4, center+half-6+age, 160-age*2, 170);
    }
    else
    {
        oamSetVisible(fx, OBJ_HIDE);
        oamSetVisible(fx+4, OBJ_HIDE);
    }
    for (i = 0; i < 3; i++)
        if (room != 1 || i < 2)
            part(base + i * 4, center - (room == 1 ? 16 : 24) + i * 16, top, 2);
    for (i = 0; i < 6; i++)
    {
        u16 id = i < 4 ? base + 12 + i*4 : fx + i*4;
        if (top >= 64 + i * 16)
            part(id, center - 8, top - 16 - i * 16, 4);
        else
            oamSetVisible(id, OBJ_HIDE);
    }
}

static void hatch(u16 base, s16 left, u16 time)
{
    u16 i;
    for (i = 0; i < 6; i++)
    {
        if (time < IMPACT)
            part(base + i * 4, left + i * 16, 192, time < 2 * BEAT ? 34 : 36);
        else
            oamSetVisible(base + i * 4, OBJ_HIDE);
    }
}

// Each field follows its own sequencer row. Yellow precedes contact.
static u8 plate(void)
{
    return room == 7 || room == 19 || room == 21 || room == 23;
}

static s16 fieldX(void)
{
    if (room == 19) return 200;
    if (room == 21) return 216;
    if (room == 23) return 248;
    return 336;
}

static u8 fieldState(u8 row)
{
    u8 mask;
    if (locked ? !playing : !configured)
        return twin() && !locked ? 2 : 0;
    mask = notes[row];
    if (mask & bit[beat])
        return 2;
    if (sub >= 13 && (mask & bit[(beat+1)&(steps-1)]))
        return 1;
    return 0;
}

static u8 beamHit(s16 mid, u8 row)
{
    return x+13 > mid-2 && x+3 < mid+2 && fieldState(row) == 2;
}

static u8 fieldContact(void)
{
    if (twin())
        return beamHit(184,0) || beamHit(312,1);
    if (room == 10 || room == 24)
        return beamHit(360,1);
    if (plate() && fieldState(0)==2)
        return x+13 > fieldX() && x+3 < fieldX()+32 && y > 168*SUBPIXELS;
    return 0;
}

static void field(u16 base, s16 left, u8 row, u8 floorArc)
{
    u8 i, state = fieldState(row);
    for (i=0; i<(floorArc ? 2 : 6); i++)
    {
        if (!state)
            oamSetVisible(base+i*4, OBJ_HIDE);
        else if (floorArc)
            part(base+i*4,left+i*16,176,state == 1 ? 224 : 200+(tick & 2));
        else
            part(base+i*4,left,96+i*16,state == 1 ? 206 : 204);
    }
}

static void drawTraps(void)
{
    u16 i;

    if (room == 1 || room == 14 || room == 15)
        for (i=0; i<4; i++)
            part(312+i*4,(room == 1 ? 344 : (room == 14 ? 216 : 80))+i*16,
                 192, (room == 14 ? 232 : 192) + (tick & 6));
    if (twin())
    {
        field(312,176,0,0);
        field(340,304,1,0);
    }
    else if (plate())
        field(312,fieldX(),0,1);
    else if (room == 10 || room == 24)
        field(312,352,1,0);
    if (hatches)
    {
        hatch(84, 144, leadTick);
        hatch(108, 288, otherTick);
    }
    if (volley)
        for (i = 0; i < 3; i++)
            part(132+i*4, bolts[i], 176, 32);
    if (shotDoor())
        for (i = 0; i < 3; i++)
            if (!doorOpen)
                part(144+i*4, 464, 176-i*16, 38);
            else
                oamSetVisible(144+i*4, OBJ_HIDE);
}

// The editor exposes a short lead on BG2. The world cable follows the
// three bends in SERVICE's BG1 map. Both take one 26-frame step.
static u8 wireX[BEAT] = {
    51,51,51,51,51,61,72,82,93,103,114,124,135,145,155,
    155,155,155,155,155,155,155,162,169,169,169
};
static u8 wireY[BEAT] = {
    164,156,148,140,131,131,131,131,131,131,131,131,131,131,131,
    122,113,104,95,86,77,67,67,67,67,67
};

static void drawSignal(void)
{
    u16 i;
    s16 left;
    u8 t;
    // OAM 28..31 are unused in SIGNAL. Clip the trail at the left edge.
    oamMemory[519] = 0;
    if (!wireHit || (locked && !playing))
    {
        oamMemory[113] = oamMemory[117] = oamMemory[121] = oamMemory[125] = 240;
        return;
    }
    for (i=112; i<128; i+=4)
    {
        if (frameInBeat < ((i-112)>>2))
        {
            oamMemory[i+1] = 240;
            continue;
        }
        t = frameInBeat - ((i-112)>>2);
        left = (locked ? 152 + (t<22 ? t*2 : 44) : wireX[t]) - camera - 7;
        if (left<0)
        {
            oamMemory[i+1] = 240;
            continue;
        }
        oamMemory[i] = left;
        oamMemory[i+1] = (locked ? 75 : wireY[t])-7;
        oamMemory[i+2] = i==112 ? 224 : 226;
        oamMemory[i+3] = 0x36;
    }
}

// Upload only the four OBJ tiles of the hero. The lower pair is one row
// (16 tiles) below the upper pair in SNES sprite memory.
static void showHero(void)
{
    u16 offset = heroPose << 7;
    dmaCopyVram(&heroFrames + offset, 0x0000, 64);
    dmaCopyVram(&heroFrames + offset + 64, 0x0100, 64);
    shownPose = heroPose;
}

static u8 animateHero(void)
{
    // Same latched onset as the press cable and the city strip. A mid-beat
    // edit must not cause a second nod or turn a rest into a hit.
    u8 hit = puzzle && frameInBeat < 6 && (room == 1 ? wireHit : cityHit);
    if (locked)
    {
        if (!playing) return HERO_EDIT;
        return hit ? HERO_NOD : HERO_LISTEN;
    }
    if (!support)
    {
        airborne = 1;
        if (speed < -9) return HERO_RISE;
        if (speed <= 9) return HERO_HANG;
        return HERO_FALL;
    }
    if (airborne)
    {
        airborne = 0;
        landing = 4;
    }
    if (landing)
    {
        landing--;
        return HERO_LAND;
    }
    if (salute)
    {
        salute--;
        if (!walking) return HERO_START;
    }
    if (walking)
    {
        idleTime = 0;
        if (++strideTime >= 18) strideTime = 0;
        return HERO_RUN0 + strideTime / 3;
    }
    strideTime = 0;
    idleTime++;
    if (configured && hit) return HERO_PULSE;
    if (idleTime >= 150 && idleTime < 156) return HERO_BLINK;
    if (idleTime >= 210 && idleTime < 242) return HERO_LOOK;
    return HERO_IDLE;
}

static void drawRoom(void)
{
    s16 i;
    u16 pose = 0;
    s16 target = x - (room <= 3 ? 104 : (room <= 6 ? 96 : 112));
    // Clamp only at the two ends of the full 1536-pixel level.
    if (!partIndex && target < 0)
        target = 0;
    if (partIndex == 2 && target > 256)
        target = 256;
    if (locked)
    {
        target = 0;
        if (playing)
        {
            if ((room == 7 && !lane) || ((room == 10 || room == 24) && lane))
                target = 144;
            else if (twin() && lane == 1)
                target = 112;
            else if (room == CONDUCTOR)
                target = 128;
            else if (shotDoor())
                target = lane ? 256 : 184;
            else if (lane == 2)
                target = 184;
            else if (lane && hatches)
                target = 136;
            else if (lane && second)
                target = second - 192;
        }
    }
    if (target > camera + 5)
        camera += 5;
    else if (target < camera - 5)
        camera -= 5;
    else
        camera = target;
    // When approaching a bay, its moving deck is visible before entry.
    if (course)
        tunnelDraw();
    else if (room == 1 || room == 5)
    {
        s16 nearDeck = 512 + (room == 1 ? 104 : 88) + travel(tick);
        for (i = 0; i < 2; i++)
            part(304+i*4, nearDeck+i*16, room == 1 ? 176 : 160, 8);
    }
    if (!locked && puzzle && configured)
    {
        if (localScore())
            monitor();
        else
        {
            for (i = 160; i < 176; i += 4) oamSetVisible(i, OBJ_HIDE);
            oamSetVisible(268, OBJ_HIDE);
        }
    }
    if (locked)
        panel();
    oamSetVisible(0, OBJ_SHOW);
    if (room==1) drawSignal();
    if (room<=3 && !locked && (programmed & 1)) atmosphere();
    if (room==3 && finished)
    {
        // Replay the saved press pattern on the cabinet beside the power switch.
        u16 level = (mix[0] & bit[pulse & 7]) ? 3 : 1;
        if (frameInBeat > 12) level--;
        part(96, 352, 144, 128+2*level);
        part(100, 368, 144, 128+2*((level+pulse)&3));
        part(104, 384, 144, 128+2*level);
    }
    if (first)
        drawPress(4, first, leadTick);
    if (second)
        drawPress(32, second, otherTick);
    if (tracks)
    {
        for (i = 0; i < deckWidth; i += 16)
        {
            part(60 + i / 4, deck + i, deckY / SUBPIXELS + 16, liftRoom() ? 226 : 8);
            if (tracks == 2 && !deckOn)
                oamSetVisible(72+i/4, OBJ_HIDE);
            else if (tracks == 2)
                part(72 + i / 4, farDeck + i, deckY / SUBPIXELS + 16, 14);
        }
    }
    if (!course) drawTraps();
    if (recovery)
        pose = 6;
    else
        heroPose = animateHero();
    if (x + 16 <= camera)
        oamSetVisible(0, OBJ_HIDE);
    else
        oamSet(0, (x-camera) & 511, rise+y / SUBPIXELS, 3, facingLeft, 0, pose, 0);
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
    advanceClock();
    if (++tick == CYCLE)
    {
        tick = 0;
    }
    leadTick = wrapBeat(tick + lead);
    otherTick = wrapBeat(tick + phase);
    farTick = wrapBeat(tick + delay);
    if (puzzle)
        sequence();
    else
    {
        if (first && (!second || x < (first+second)/2))
            pressVoice(leadTick, 4);
        if (second && (!first || x >= (first+second)/2))
            pressVoice(otherTick, 6);
    }
    oldDeckY = deckY;
    if (liftRoom())
    {
        s16 nextY = liftHeight();
        if (support == RIDING)
            y += nextY - deckY;
        deckY = nextY;
        if (tick == BEAT || tick == 4*BEAT)
            spcEffect(tick == BEAT ? 6 : 3, 7, 0xb8);
    }
    else if (tracks)
    {
        deck = pitLeft + 8 + travel(tick);
        if (!puzzle && (tracks == 1 || x < (deck+farDeck)/2)) deckVoice(tick, 3, 5);
        if (support == RIDING)
            x += deck - previous;
    }
    if (tracks == 2)
    {
        farDeck = pitRight - deckWidth - 8 - travel(farTick);
        if (!puzzle && x >= (deck+farDeck)/2)
            deckVoice(farTick, 6, 11);
        if (support == FAR_RIDE)
            x += farDeck - previousFar;
    }
    if (room == 1 && x >= 330 && x <= 408 && (tick == 0 || tick == BEAT || tick == 2*BEAT ||
        tick == 3*BEAT || tick == 4*BEAT || tick == 5*BEAT))
        spcEffect(5, 1, 0x78);
    if (puzzle)
        soundtrack(0);
    if (!locked) band(0);
}

static void beatLights(u16 time, u8 entry, u16 color)
{
    // Only touch the two changed CGRAM entries during vertical blank.
    static u8 previous[3];
    u8 slot = entry - 17;
    while (time >= BEAT)
    {
        time -= BEAT;
        entry += 16;
    }
    if (previous[slot] == entry)
        return;
    if (previous[slot])
    {
        setPaletteColor(previous[slot], RGB5(6, 8, 10));
    }
    setPaletteColor(entry, color);
    previous[slot] = entry;
}

#include "press.h"

static u8 hitBolt(void)
{
    u8 i;
    for (i = 0; i < 3; i++)
        if (x + 13 > bolts[i] && x + 3 < bolts[i]+16)
            return 1;
    return 0;
}

static u8 solidFloor(void)
{
    if (course) return tunnelFloor();
    if (hatches)
    {
        if (x + 3 >= 144 && x + 13 <= 240)
            return leadTick < IMPACT;
        if (x + 3 >= 288 && x + 13 <= 384)
            return otherTick < IMPACT;
        return 1;
    }
    return x + 3 < pitLeft || x + 13 > pitRight;
}

static void moveRobot(u16 held, u16 pressed, s16 oldX, u16 topA, u16 topB)
{
    s16 previousY = y;
    if (room == 14 && support == GROUND && x >= 208 && x < 272)
        x--;
    if (room == 15 && support == GROUND && x >= 72 && x < 136)
        x++;
    if (room == 1 && support == GROUND && x+8 >= 344 && x+8 < 408)
        x++;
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
    if (!partIndex && x < 0)
        x = 0;
    if (shotDoor() && !doorOpen && x > 448)
        x = 448;
    if (partIndex == 2 && x > 488)
        x = 488;
    if (!powered && x > DOOR_X - ROBOT_WIDTH)
        x = DOOR_X - ROBOT_WIDTH;

    if (support)
        grace = 5;
    else if (grace)
        grace--;
    // At the bass gate either physical face button can strike without jumping.
    if ((course==7 || course==8) && partIndex==1 && x>=352 && strikes<2)
        buffer=0;
    else if (pressed & KEY_B)
        buffer = 6;
    else if (buffer)
        buffer--;
    if (grace && buffer)
    {
        speed = -45;
        grace = buffer = 0;
    }
    if (course>=11) routeForce();
    else if (course>=9) shopMove();
    else if (course>=7) beatControl(pressed);
    if (course==3 || course==4) millForce();
    y += speed;
    speed += 3;
    support = AIR;
    // Land only on a downward crossing, including the stationary case.
    if (tracks && (previousY <= oldDeckY || previousY == deckY) && y >= deckY)
    {
        if (x + 13 > deck && x + 3 < deck + deckWidth)
            support = RIDING;
        else if (tracks == 2 && deckOn && x + 13 > farDeck && x + 3 < farDeck + deckWidth)
            support = FAR_RIDE;
        if (support)
        {
            y = deckY;
            speed = 0;
        }
    }
    if (course) tunnelLand(previousY);
    if (previousY <= FLOOR_Y && y >= FLOOR_Y && solidFloor())
    {
        support = GROUND;
        y = FLOOR_Y;
        speed = 0;
    }
    if (!course && !hatches && y > FLOOR_Y && (x + 3 < pitLeft || x + 13 > pitRight))
        x = x < (pitLeft + pitRight) / 2 ? pitLeft - 3 : pitRight - 13;
    if (y >= 214 * SUBPIXELS || (course && tunnelHit()) || fieldContact() || pressContact(first, leadTick, oldX, topA) ||
        pressContact(second, otherTick, oldX, topB) ||
        (volley && hitBolt() && y > 165 * SUBPIXELS))
    {
        recovery = 24;
        spcEffect(4, 4, 0xb8);
    }
}

int main(void)
{
    u16 pressed, topA, topB;
    s16 oldX;
    u16 i, color;
    spcBoot();
    spcSetBank(&SOUNDBANK__);
    spcStop();
    for (i = 0; i < 16; i++)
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
    for (i = 17; i <= 97; i += 16)
    {
        setPaletteColor(i, RGB5(6, 8, 10));
        setPaletteColor(i+1, RGB5(6, 8, 10));
        setPaletteColor(i+2, RGB5(6, 8, 10));
    }
    dmaCopyVram(&hudPause, 0x7c00, 2048);
    readArchive();
    enterRoom(0);
    while (1)
    {
        WaitForVBlank();
        if (room && room != COMPLETE)
        {
            u16 phaseLight = frameInBeat >> 2;
            if (heroPose != shownPose) showHero();
            // Update four shared tiles during VBlank, independently of the beat.
            if (!paused && (room>3 || energy) && !(++rotorTick & 3))
                dmaCopyVram(&rotors + ((rotorTick & 28) << 5), 0x2fc0, 128);
            if (phaseLight > 3)
                phaseLight = 3;
            color = glow[(bank >> 1) + phaseLight];
            if (room <= 3)
                updateEnergy(phaseLight);
            else
            {
                cityFrame();
            }
            setPaletteColor(15, color);
            setPaletteColor(INDICATOR_COLOR, ((puzzle && configured) || (partIndex == 2 && powered)) ? RGB5(9,28,19) : RGB5(29,13,3));
            if (partIndex == 2 && powered)
            {
                setPaletteColor(14, RGB5(1,2,4));
            }
        }
        if ((course==7 || course==8) && !paused) REG_TM=(partIndex==2 && (pulse&2))?0x13:0x17;
        scrollLevel();
        if (volley)
        {
            setPaletteColor(113, (sub >= 13 && (notes[shotDoor() ? 0 : 2] & bit[(beat+1)&7])) ? RGB5(31,4,0) : RGB5(24,17,5));
        }
        color = lamp(leadTick);
        setPaletteColor(13, color);
        color = lamp(otherTick);
        setPaletteColor(11, color);
        if (tracks && !puzzle)
            beatLights(leadTick, 17, RGB5(4, 31, 26));
        if (tracks == 2 && !puzzle)
            beatLights(farTick, 18, RGB5(31, 19, 3));
        // Dispatch queued audio after OAM transfer for the same visible frame.
        spcProcess();
        // A second SPC service window per extra row covers the command
        // acknowledgement without blocking the next controller poll.
        if (puzzle && !sub && (locked || configured))
            for (i = 1; i < rows; i++)
            {
                spcProcess();
                spcProcess();
            }
        pressed = padsDown(0);
        if (!room || room == COMPLETE)
        {
            if (room == COMPLETE)
            {
                if (pressed & (KEY_L | KEY_R))
                {
                    if (pressed & KEY_L)
                        bank = bank ? bank-8 : (nodes-1)*8;
                    else
                        bank = bank+8 < nodes*8 ? bank+8 : 0;
                    downbeat();
                }
                if (pressed & KEY_B) solo ^= 1;
                advanceClock();
                soundtrack(1);
                listen();
            }
            if (!room)
                choose(pressed);
            else if (pressed & KEY_START)
            {
                enterRoom(0);
            }
            continue;
        }
        if (clearTime)
        {
            if (clearTime==52) spcEffect(6,14,0x98);
            if (clearTime==39) spcEffect(8,14,0x98);
            if (!--clearTime || (pressed & KEY_START))
            {
                if (course>=11)
                {
                    u16 world=pathWorld[routeId];
                    if (!pathEnd[routeId]) nextCourse=course+1;
                    else
                    {
                        checkpoint();
                        room=(world+1)*3;
                        if (world>=4) ascent(world+1);
                        if (!(room%6)) film(room/6);
                        if (world<=3) nextCourse=2+world*2;
                    }
                    if (nextCourse)
                    {
                        clearTime=1;
                        navigate(world,nextCourse>=11?nextCourse-pathStart[world-1]+1:3,0);
                    }
                    enterRoom(nextCourse?4:world*3+4);
                }
                else if (course==9 || course==10)
                {
                    if (course==10) { bank=0; checkpoint(); }
                    nextCourse=course==9?10:2;
                    clearTime=1;
                    navigate(0,course==9?2:3,0);
                    enterRoom(4);
                }
                else
                {
                    if (!(course&1)) ascent(course>>1);
                    enterRoom(course==8 ? 13 : course==6 ? 10 : (course==4 ? 7 : (course==2 ? 4 : 0)));
                }
            }
            continue;
        }
        if (!locked && !editing && ((!paused && (pressed&KEY_SELECT)) || (paused && (pressed&(KEY_L|KEY_R)))))
        {
            openRoute();
            continue;
        }
        if (!locked && (pressed & KEY_START))
        {
            paused = !paused;
            REG_TM = paused ? 0x07 : 0x17; // Keep sprites clear of the pause text.
            setBrightness(paused ? 11 : 15);
        }
        if (paused)
        {
            if (pressed & KEY_SELECT)
            {
                if (!course) selected = bank >> 3;
                REG_TM = 0x17;
                enterRoom(0);
            }
            continue;
        }
        if (locked)
        {
            u16 oldLane = lane, oldCol = col;
            editScore(pressed);
            if (locked && pressed)
            {
                if (pressed & KEY_SELECT)
                    layoutPanel();
                else
                {
                    refreshCell(oldLane, oldCol);
                    refreshCell(lane, col);
                    if (pressed & KEY_B)
                    {
                        u16 count = hits(lane);
                        u16 slot = need[lane] == 2 ? 27 : (need[lane] == 3 ? 30 : 34);
                        oamMemory[258+lane*4] = spriteSlot(slot+count);
                        if (room == 1) hint = count;
                    }
                }
            }
            if (locked)
            {
                if (playing)
                    advanceMachines();
                drawRoom();
                continue;
            }
            pressed = 0;
        }
        else if (puzzle && ((configured && (pressed & KEY_R)) || ((pressed & KEY_Y) && x <= 56 && support == GROUND && !recovery)))
        {
            u16 id;
            for (id = 4; id <= 360; id += 4)
                oamSetVisible(id, OBJ_HIDE);
            if (pressed & KEY_R)
            {
                spawn(SPAWN_X);
                camera = 0;
            }
            for (id = 0; id < 3; id++)
                edited[id] = notes[id];
            col = lane = 0;
            gain = 0;
            locked = 1;
            playing = 0;
            rewindScore();
            panelFlash = 0;
            layoutPanel();
            drawRoom();
            continue;
        }
        if ((course==9 || course==10) && shopEdit(pressed))
        {
            tunnelStep();
            drawRoom();
            continue;
        }
        oldX = x;
        topA = pressTop(leadTick);
        topB = pressTop(otherTick);
        if (course) tunnelStep();
        else advanceMachines();
        if (recovery)
        {
            if (--recovery == 0)
            {
                spawn(SPAWN_X);
                if (course) resetTunnel();
                camera = rise = 0;
                if ((course==5 || course==6) && (marked & bit[partIndex]))
                {
                    spawn(256);
                    camera=160;
                }
            }
        }
        else
            moveRobot(padsCurrent(0), pressed, oldX, topA, topB);

        if (!powered && (!puzzle || configured) && (pressed & KEY_Y) && support == GROUND && x >= 414 && x <= 448)
        {
            finished = 1;
            salute = 24;
            nodes++;
            powered = 1;
            spcEffect(4, 3, 0xc8);
        }
        if (partIndex < 2 && x >= 512)
        {
            x -= 512;
            camera -= 512;
            section(room + 1, partIndex + 1);
        }
        else if (partIndex && x < 0)
        {
            x += 512;
            camera += 512;
            section(room - 1, partIndex - 1);
        }
        if (partIndex == 2 && powered && doorOpen && x >= DOOR_X + 8 && support == GROUND)
        {
            if (course)
            {
                clearTime=(course>=11 && pathEnd[routeId])?160:65;
                spcEffect(4,9,0xa8);
                drawRoom();
                heroPose=HERO_START;
                continue;
            }
            nextCourse=room==3?9:pathStart[bank/8-1];
            navigate(bank>>3,1,0);
            enterRoom(4);
            continue;
        }
        drawRoom();
    }
    return 0;
}
