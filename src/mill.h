// One 156-frame cycle, with ten frames at each station.
static s16 shuttle(u16 t)
{
    if (t>78) t=156-t;
    if (t<5) return 112;
    if (t>73) return 248;
    return 112+(t-5)*2;
}
// The magnet rail extends 24 pixels past the cart stop.
static s16 magnet(void)
{
    s16 pos=shuttle(tick);
    return pos>200 ? pos+((pos-200)>>1) : pos;
}
static s16 liftTop(u16 t)
{
    return 192-((shuttle(t)-112)>>1);
}
static u8 hot(void){return tick>=52 && tick<104;}

static void millStep(void)
{
    if (!partIndex && support==RIDING) x+=shuttle(tick)-shuttle(lastOrbit);
    if (recovery) return;
    if (!frameInBeat && (course==4 ? (mix[8]&bit[pulse&7]) : !(pulse&1)))
        spcEffect(4,0,0x78);
    if (frameInBeat==9 && support==RIDING) spcEffect(3,4,0x78);
    if (partIndex<2 && x>224 && tick==32) spcEffect(6,9,0x86);
    if (partIndex<2 && x>224 && tick==52) spcEffect(partIndex?5:6,partIndex?12:2,0xa0);
    if (partIndex==2 && x<240 && tick==73) spcEffect(4,4,0xa0);
}

static void millForce(void)
{
    if (partIndex==1)
    {
        if (support==FAR_RIDE || (speed<0 && tick<73 && y<=144*8 && crosses(magnet(),48)))
        {
            if (support!=FAR_RIDE) spcEffect(5,8,0x98);
            x=magnet()+16;
            y=144*8;
            speed=0;

        }
    }
    if (partIndex==2 && support==RIDING && speed>=0) speed=(liftTop(tick)-liftTop(lastOrbit))*8;
    if (partIndex==2 && crosses(320,48) && y>88*8)
    {
        if (support) spcEffect(6,6,0x92);
        speed=-39;
    }
}

static void millLand(s16 prev)
{
    s16 pos=shuttle(tick);
    if (!partIndex)
    {
        catchDeck(prev,pos,190,190,RIDING);
        catchDeck(prev,pos+16,190,190,RIDING);
    }
    if (partIndex==1 && tick<73 && y==144*8 && speed==3 && x==magnet()+16)
        support=FAR_RIDE;
    if (partIndex==2)
    {
        catchDeck(prev,128,liftTop(lastOrbit),liftTop(tick),RIDING);
        catchDeck(prev,184,136,136,GROUND);
        catchDeck(prev,216,136,136,GROUND);
    }
}

static u8 millHit(void)
{
    s16 feet=y/8+15;
    if (crosses(128,partIndex==2?120:160) && feet>204) return 1;
    if (partIndex==2) return crosses(394,12) && feet>129;
    if (!partIndex && crosses(66,12) && feet>178) return 1;
    if (partIndex==1 && crosses(368,32) && feet>boxY+2 && y/8<boxY+15) return 1;
    return hot() && crosses(partIndex?378:370,partIndex?10:28) && feet>(partIndex?boxY+15:127);
}

static void millDraw(void)
{
    u16 i,id=4,gear=64+2*((tick>>2)&3);
    s16 off=-(s16)(partIndex<<9), pos=shuttle(tick), top=liftTop(tick);
#define M(X,Y,T) { part(id,off+(X),Y,T); id+=4; }
    if (off-camera>-512 && off-camera<256)
    {
        M(64,176,gear)
        for (i=0;i<10;i++) { M(128+16*i,202,108+2*((tick>>3)&1)) }
        M(pos,190,74) M(pos+16,190,74) M(pos+32,190,74)
        M(pos+4,200,gear) M(pos+28,200,gear)
        M(368,192,98) M(384,192,98)
        if (hot()) for (i=0;i<4;i++)
        {
            M(368,128+i*16,100+2*((tick>>2)&1))
            M(384,128+i*16,102-2*((tick>>2)&1))
        }
        if (tick>=32 && tick<52) { M(368,176,96) M(384,176,96) }
    }
    off+=512;
    if (off-camera>-512 && off-camera<256)
    {
        for (i=0;i<10;i++) { M(128+16*i,202,108+2*((tick>>3)&1)) M(128+16*i,106,106) }
        pos=magnet();
        M(pos+16,104,gear)
        M(pos,128,72) M(pos+16,128,72) M(pos+32,128,72)
        for (i=96;i<boxY;i+=16) { M(376,i,98) }
        M(368,boxY,74) M(384,boxY,74)
        if (hot()) for (i=boxY+16;i<192;i+=16) { M(376,i,104) }
        if (tick>=32 && tick<52) { M(376,176,96) }
    }
    off+=512;
    if (off-camera>-512 && off-camera<256)
    {
        for (i=0;i<8;i++) { M(128+i*16,202,108+2*((tick>>3)&1)) }
        for (i=top+16;i<208;i+=16) { M(136,i,98) }
        M(128,top,74) M(144,top,74)
        for (i=0;i<4;i++) { M(184+16*i,136,106) M(392,128+16*i,gear) }
        for (i=0;i<3;i++)
        {
            M(320+16*i,186,136+2*((tick>>2)&1))
            M(320+i*16,164-((tick+i*24)&63),78)
        }
    }
#undef M
    for (i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
