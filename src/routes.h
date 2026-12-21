// One entry for each authored bay. Coordinates are local to the current bay.
static s16 tide, oldTide, drift;
static u8 sounding;
static void routeStep(void)
{
    u16 pos=bit[pulse&7];
    oldTide=tide;
    tide=172+(orbitY[tick]>>1);
    drift=orbitX[tick]>>1;
    sounding=(pathMask[routeId]&pos)!=0;
    if (recovery) return;
    if (!frameInBeat && sounding) instrument(pathWorld[routeId],0xa0);
    if (frameInBeat>=3 && frameInBeat<=10 && (mix[bank+frameInBeat-3]&pos))
        instrument(frameInBeat-3,0x78);
    if (frameInBeat==16 && (pickups&bit[(pulse&7)%3])) spcEffect(6+(pulse&3),14,0x70);
}

static u8 routeFloor(void)
{
    u16 j;
    for (j=baseHazard;j<baseHazard+3;j++)
    {
        s16 c=pathCenter[j],w=pathKind[j]==4?40:24;
        if ((pathKind[j]==4 || pathKind[j]==8) && x+3>=c-w && x+13<=c+w) return 0;
    }
    return 1;
}
static void routeForce(void)
{
    u16 j;
    for (j=baseHazard;j<baseHazard+3;j++)
    {
        s16 c=pathCenter[j];
        if (pathKind[j]==9 && crosses(c-40,32) && y==FLOOR_Y && speed>=0)
        {
            speed=-68;
            spcEffect(8,6,0xa0);
        }
        if (pathKind[j]==4 && support==RIDING && speed>=0) speed=(tide-oldTide)*8;
    }
}
static void routeLand(s16 prev)
{
    u16 j;
    for (j=baseHazard;j<baseHazard+3;j++)
        if (pathKind[j]==4) catchDeck(prev,pathCenter[j]-16,oldTide,tide,RIDING);
    if (partIndex==1 && !(pickups&bit[routeId%3]) && crosses(432,16) && y/8<143)
    {
        pickups|=bit[routeId%3];
        spcEffect(9,14,0xa0);
    }
}
static u8 routeHit(void)
{
    u16 j;
    s16 top=y/8;
    for (j=baseHazard;j<baseHazard+3;j++)
    {
        s16 c=pathCenter[j];
        switch(pathKind[j])
        {
        case 0: if (crosses(c-6,12) && top>163) return 1; break;
        case 1: if (sounding && crosses(c-4,8)) return 1; break;
        case 2: if (crosses(c-14,28) && top+15>boxY+2 && top<boxY+15) return 1; break;
        case 3: if (crosses(c+drift-7,14) && top>163) return 1; break;
        case 5: if (sounding && crosses(c+drift-4,8)) return 1; break;
        case 6: if (sounding && crosses(c-14,28) && top>149) return 1; break;
        case 7: if (sounding && (crosses(c-16,8)||crosses(c+8,8))) return 1; break;
        case 9: if (crosses(c-4,12) && top>115) return 1; break;
        case 10: if (crosses(c-14,28) && top>163) return 1; break;
        }
    }
    return 0;
}

static void routeDraw(void)
{
    u16 id=4,i,j,gear=64+2*((tick>>2)&3);
    s16 c;
    u8 warn=pathMask[routeId]&bit[(pulse+1)&7];
#define R(X,Y,T) { part(id,X,Y,T); id+=4; }
    for (j=0;j<9;j++)
    {
        u16 h=routeId*9+j,k=pathKind[h];
        c=(s16)pathCenter[h]+((s16)(j/3)-(s16)partIndex)*512;
        if (c-camera < -56 || c-camera>312) continue;
        if (k==0) { R(c-8,176,gear) }
        if (k==10) { R(c-16,176,gear) R(c,176,gear) }
        if (k==2)
        {
            R(c-16,boxY,74) R(c,boxY,74)
            if (tick>=34 && tick<80) { R(c-8,176,76) }
        }
        if (k==3) { R(c+drift-8,164,130) R(c+drift-8,176,gear) }
        if (k==4)
        {
            R(c-16,tide,106) R(c,tide,106)
            for(i=0;i<5;i++) { R(c-40+i*16,tide+14,110) }
        }
        if (k==9)
        {
            R(c-40,184,106) R(c-24,184,106)
            for(i=0;i<4;i++) { R(c-6,128+i*16,gear) }
        }
        if (k==6)
        {
            R(c-16,192,74) R(c,192,74)
            if (sounding) { R(c-16,176,110) R(c,176,110) R(c-8,162,110) }
            else if (warn) { R(c-8,176,76) }
        }
        if (k==1 || k==5 || k==7)
        {
            if (k==5) c+=drift;
            if (k==7) c-=12;
            R(c-8,80,74)
            if (k==7) { R(c+16,80,74) }
            if (sounding)
            {
                for (i=0;i<6;i++)
                {
                    R(c-8,96+i*16,108)
                    if (k==7) { R(c+16,96+i*16,108) }
                }
            }
            else if (warn) { R(c-8,176,76) }
        }
    }
    if (!(pickups&bit[routeId%3])) { R(432+512-(s16)partIndex*512,134,102) }
    id=rhythmRow(id,8,pathMask[routeId],1);
    for(i=0;i<(pathWorld[routeId]<=3?2:3);i++)
    {
        u16 slot=(pathStart[pathWorld[routeId]-1]-11+i)%3;
        R(camera+8+16*i,17,(pickups&bit[slot])?102:104)
    }
#undef R
    for(i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
