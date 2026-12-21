// pulse/frameInBeat are the only transport. Change the duration on an edge.
static u8 period, queuedHit, lastHit, chase, echoSlot;
static s16 trainX, waveX, echoX[16], echoY[16];
static void resetRun(void)
{
    u16 i;
    period=BEAT;
    lastHit=255;
    trainX=20;
    queuedHit=0;
    chase=echoSlot=0;
    for (i=0;i<16;i++) echoX[i]=-64;
}
static u8 bassOn(void) { return (pulse&3)==0; }
static void beatStep(void)
{
    u8 phase=pulse&3;
    if (++frameInBeat>=period)
    {
        frameInBeat=0;
        pulse=(pulse+1)&15;
        phase=pulse&3;
        period=partIndex!=2?BEAT:(x<240?20:16);
        lastHit=255;
        if (!recovery)
        {
            if (partIndex==1 && !phase) spcEffect(3,2,0xbc);
            else if (!partIndex && !phase && x>240) spcEffect(7,12,0xa0);
            else if (!partIndex && !(pulse&1)) spcEffect(phase?8:5,14,0xa0);
            else if (partIndex==2 && !(pulse&1)) spcEffect(4,5,0xac);
            else spcEffect(phase==3?7:5,12,0x80);
        }
    }
    if (frameInBeat==8 && !recovery && (course==8?(mix[24]&bit[pulse&7]):(pulse&1)))
        spcEffect(4,0,0x68);
    waveX=448-2*(phase*BEAT+frameInBeat);
    if (partIndex!=2 || recovery) return;
    echoX[echoSlot]=x;
    echoY[echoSlot]=y/8;
    echoSlot=(echoSlot+1)&15;
    if (x>=64) chase=1;
    if (chase) trainX+=period==16?2:2-((frameInBeat&7)==7);
}

static void beatControl(u16 pressed)
{
    if (partIndex!=1) { queuedHit=0; return; }
    if (crosses(240,32) && y==FLOOR_Y && speed>=0)
    {
        speed=-68;
        spcEffect(8,6,0xa0);
    }
    if (strikes>=2) return;
    if (x>400) x=400;
    // Buffer a slightly early strike. Both sound and damage wait for the edge.
    if (x<352) { queuedHit=0; return; }
    if ((pressed&(KEY_A|KEY_B)) && frameInBeat>=period-6) queuedHit=1;
    else if ((pressed&(KEY_A|KEY_B)) || (queuedHit && !frameInBeat))
    {
        if (frameInBeat<=6 && lastHit!=pulse)
        {
            queuedHit=0;
            lastHit=pulse;
            strikes++;
            spcEffect(strikes==2?8:5,5,0xc0);
        }
        else spcEffect(3,1,0x50);
    }
}
static void beatLand(s16 prev)
{
    s16 pos=(pulse&2)?192:128;
    if (!partIndex)
    {
        catchDeck(prev,pos,184,184,GROUND);
        catchDeck(prev,pos+16,184,184,GROUND);
    }
    if (partIndex==2 && crosses(200,48) && y<156*8)
    {
        y=156*8;
        if (speed<0) speed=0;
    }
}
static u8 beatHit(void)
{
    if (!partIndex) return waveX>=300 && crosses(waveX+2,12) && y/8>163;
    if (partIndex==1) return (bassOn() && crosses(115,9)) ||
        (crosses(276,12) && y/8>115);
    return (chase && x+3<trainX) ||
        (y/8>163 && (crosses(146,12)||crosses(330,12)||crosses(418,12)));
}

static void beatDraw(void)
{
    u16 i,id=4,gear=64+2*((tick>>2)&3);
    s16 off=-(s16)(partIndex<<9);
    u16 flash=frameInBeat<=4;
#define NOTE(X,Y,T) { part(id,off+(X),Y,T); id+=4; }
    for (i=0;i<3;i++)
    {
        NOTE(128+16*i,184,(pulse&2)?78:106)
        NOTE(192+16*i,184,(pulse&2)?106:78)
    }
    if (waveX>=300) { NOTE(waveX,176,110) }
    if ((pulse&3)==3) { NOTE(448,176,76) }
    off+=512;
    NOTE(112,80,74)
    if (bassOn())
    {
        for (i=0;i<6;i++) { NOTE(112,96+i*16,108) }
    }
    else if ((pulse&3)==3) { NOTE(112,176,76) }
    for (i=0;i<2;i++) { NOTE(240+i*16,184,flash?100:106) }
    for (i=0;i<4;i++) { NOTE(272,128+16*i,gear) }
    if (strikes<2)
    {
        for (i=0;i<6;i++) { NOTE(416,96+16*i,strikes?132:98) }
        // Same step tiles as a panel. Only the next empty slot pulses.
        u16 ready=partIndex==1 && x>=352 && (frameInBeat<=6 || frameInBeat>=period-6);
        NOTE(364,136,strikes?42:(ready?44:40))
        NOTE(388,136,(strikes && ready)?44:40)
        NOTE(377,112,strikes?136:134)
    }
    off+=512;
    NOTE(144,176,gear) NOTE(328,176,gear) NOTE(416,176,gear)
    for (i=0;i<3;i++) { NOTE(200+i*16,140,98) }
    if (partIndex==2)
    {
        if (echoX[echoSlot]>=0) { NOTE(echoX[echoSlot],echoY[echoSlot],128) }
        if (chase)
        {
            for (i=0;i<4;i++)
            {
                NOTE(trainX-64+i*16,160,130)
                NOTE(trainX-64+i*16,176,gear)
            }
            NOTE(trainX-32,144,74)
            NOTE(trainX-16,144,flash?76:130)
            if (trainX<camera) { NOTE(camera+2,160,76) }
        }
    }
#undef NOTE
    id=rhythmRow(id,4,bit[pulse&3],flash);
    for (i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
