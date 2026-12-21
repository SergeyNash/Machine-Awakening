// The two service wings store their accepted rows in tracks 1 and 4.
static u8 shopEdit(u16 keys)
{
    u8 i,count=0,limit=course==9?4:8;
    if (recovery || partIndex || x>80 || !support) return 0;
    if (!editing)
    {
        if (!(keys&KEY_Y)) return 0;
        draft=mix[course==9?1:4];
        cursor=previewOff=0;
        editing=1;
        return 1;
    }
    if (keys&KEY_A) { editing=0; return 1; }
    if (keys&KEY_X)
    {
        previewOff^=1;
        if (!previewOff) downbeat();
    }
    if (keys&KEY_RIGHT) cursor=(cursor+1)&(limit-1);
    if (keys&KEY_LEFT) cursor=(cursor+limit-1)&(limit-1);
    if (keys&KEY_B)
    {
        for (i=0;i<limit;i++) if (draft&bit[i]) count++;
        if (!(draft&bit[cursor]) && count>=(course==9?2:3))
            spcEffect(2,3,0x88);
        else draft^=bit[cursor];
    }
    if (keys&KEY_SELECT) draft=0;
    if (keys&KEY_Y)
    {
        for (i=0;i<limit;i++) if (draft&bit[i]) count++;
        if (count!=(course==9?2:3)) spcEffect(2,3,0x88);
        else
        {
            if (course==9) mix[1]=(draft&15)|(draft<<4);
            else mix[4]=draft;
            editing=0;
            downbeat();
        }
    }
    return 1;
}

static u8 shopMask(void)
{
    if (editing) return previewOff?0:draft;
    return mix[course==9?1:4];
}
static u8 shopOpen(void)
{
    return shopMask() & bit[pulse & (course==9?3:7)];
}

static void shopStep(void)
{
    u8 pos=bit[pulse&7];
    waveX=250-2*((pulse&3)*BEAT+frameInBeat);
    if (recovery) return;
    if (!frameInBeat)
    {
        if (shopOpen()) instrument(course==9?1:4,0xab);
        if (!editing && (mix[0]&pos)) instrument(0,0x78);
    }
    if (editing) return;
    if (frameInBeat==7 && course==10 && (mix[1]&pos)) instrument(1,0x62);
    if (frameInBeat==10 && (mix[3]&pos)) instrument(3,0x60);
    if (frameInBeat==21 && (mix[5]&pos)) instrument(5,0x60);
    if (frameInBeat==13 && (mix[6]&pos)) instrument(6,0x64);
    if (frameInBeat==18 && (mix[2]&pos)) instrument(2,0x60);
    if (!frameInBeat && partIndex==2 && !(pulse&3)) spcEffect(7,12,0x8c);
}

static void shopMove(void)
{
    if (!partIndex && !shopOpen())
    {
        // The shutters stop movement at their faces, never crush a crossing.
        if (x==182 || x==342) x-=2;
        if (x==204 || x==364) x+=2;
    }
    if (partIndex==2 && course==10 && crosses(112,32) && y==FLOOR_Y && speed>=0)
    {
        speed=-68;
        spcEffect(8,6,0xa0);
    }
}

static void shopLand(s16 prev)
{
    u16 i,start=course==9?0:7;
    s16 cache=course==9?152:40;
    if (partIndex!=1) return;
    for (i=start;i<start+7;i++)
        catchDeck(prev,shopX[i],shopY[i],shopY[i],GROUND);
    if (course==10) catchDeck(prev,32,128,128,GROUND);
    if (crosses(cache,16) && y/8<=(course==9?48:112) && y/8>=(course==9?26:90) && !mix[course==9?3:5])
    {
        mix[course==9?3:5]=course==9?0x22:0x88;
        spcEffect(9,14,0xb0);
    }
}
static u8 shopHit(void)
{
    if (!partIndex) return crosses(266,12) && y/8>163;
    if (partIndex==1) return 0;
    if (crosses(320,10) && shopOpen()) return 1;
    if (course==9) return waveX>=64 && crosses(waveX+2,12) && y/8>163;
    return crosses(150,12) && y/8>115;
}
static void shopDraw(void)
{
    u16 i,id=4,count=0,gear=64+2*((tick>>2)&3);
    u8 limit=course==9?4:8,mask=editing?draft:shopMask();
    s16 off=-(s16)(partIndex<<9),goal=114-y/8;
    if (goal<0) goal=0;
    if (goal>32) goal=32;
    if (rise<goal) rise+=goal-rise>2?2:1;
    if (rise>goal) rise-=rise-goal>2?2:1;
#define W(X,Y,T) { part(id,off+(X),(Y)+rise,T); id+=4; }
    W(48,176,130)
    W(264,176,gear)
    for (i=0;i<(shopOpen()?1:6);i++)
    {
        W(192,96+i*16,98)
        W(352,96+i*16,98)
    }
    off+=512;
    W(24,176,72)
    if (!mix[course==9?3:5]) { W((course==9?152:40),(course==9?46:110),((tick&8)?72:76)) }
    off+=512;
    W(24,176,72)
    if (course==9)
    {
        if (waveX>=64) { W(waveX,176,110) }
    }
    else
    {
        W(112,184,106) W(128,184,106)
        for (i=0;i<4;i++) { W(148,128+i*16,gear) }
    }
    W(317,80,74)
    if (shopOpen())
    {
        for (i=0;i<6;i++) { W(317,96+16*i,108) }
    }
    else if (mask&bit[(pulse+1)&(limit-1)]) { W(317,176,76) }
#undef W
    for (i=0;i<limit;i++)
    {
        s16 left=camera+(editing?(limit==4?36:20):120)+i*(editing && limit==4?24:16);
        u16 selectedTile=(i==cursor)?44:40;
        if (mask&bit[i]) { count++; selectedTile+=2; }
        if (editing)
        {
            part(id,left,80,selectedTile); id+=4;
            if (!previewOff && (pulse&(limit-1))==i)
            {
                part(id,left+3,97,166); id+=4;
            }
        }
        else
        {
            part(id,left,25,(mask&bit[i])?72:96); id+=4;
            if ((pulse&(limit-1))==i) { part(id,left,38,78); id+=4; }
        }
    }
    if (editing) { part(id,camera+128,48,132+count*2); id+=4; }
    for (i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
