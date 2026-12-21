// The 32 unused pixels below the foreground wrap above it on ascent.
static void shaftStep(void)
{
    if (recovery) return;
    if (!frameInBeat && (course==6 ? (mix[16]&bit[pulse&7]) : !(pulse&1)))
        spcEffect(4,0,0x78);
    if (frameInBeat==8 && secrets && (pulse&1))
        spcEffect(secrets==3?9:6,12,0x66);
    if (!partIndex && !frameInBeat && (pulse&1)) spcEffect(3,3,0x64);
}

static u8 shaftFloor(void)
{
    u16 i;
    for (i=partIndex*2;i<partIndex*2+2;i++)
        if (holeR[i] && x+3>=holeL[i] && x+13<=holeR[i]) return 0;
    return 1;
}

static void shaftLand(s16 prev)
{
    u16 i;
    s16 pos=partIndex?280:144;
    u8 key=partIndex?2:1;
    for (i=partIndex*7;i<partIndex*7+7;i++)
        catchDeck(prev,ledgeX[i],ledgeY[i],ledgeY[i],GROUND);
    if (partIndex!=1 && !(secrets & key) && crosses(pos+8,16) && y/8<=48 && y/8>=26)
    {
        secrets|=key;
        spcEffect(9,14,0xb0);
    }
    if (x>=248 && x<280 && partIndex!=1 && y<=FLOOR_Y && !(marked & bit[partIndex]))
    {
        marked|=bit[partIndex];
        spcEffect(6,9,0x92);
    }
}
static u8 shaftHit(void)
{
    if (y/8<=163) return 0;
    if (!partIndex) return crosses(138,12)||crosses(226,12)||crosses(354,12);
    return partIndex==2 && (crosses(218,12)||crosses(402,12));
}

static void shaftDraw(void)
{
    s16 off=-(s16)(partIndex<<9),goal=114-y/8;
    u16 id=4,i,gear=64+2*((tick>>2)&3);
    if (goal<0) goal=0;
    if (goal>32) goal=32;
    if (rise<goal) rise+=goal-rise>2?2:1;
    if (rise>goal) rise-=rise-goal>2?2:1;
#define OBJ(X,Y,T) { part(id,off+(X),(Y)+rise,T); id+=4; }
    OBJ(136,176,gear) OBJ(224,176,gear) OBJ(352,176,gear)
    if (!(secrets&1)) { OBJ(152,46,((tick&8)?72:74)) }
    OBJ(256,176,(marked&1?98:96))
    off+=512;
    OBJ(24,176,98)
    off+=512;
    OBJ(24,176,98)
    OBJ(216,176,gear) OBJ(400,176,gear)
    if (!(secrets&2)) { OBJ(288,46,((tick&8)?72:74)) }
    OBJ(256,176,(marked&4?98:96))
#undef OBJ
    part(id,camera+202,14,(secrets&1)?74:76); id+=4;
    part(id,camera+222,14,(secrets&2)?74:76); id+=4;
    for (i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
