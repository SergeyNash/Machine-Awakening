// Service tunnel, 3 x 512 pixels. Draw and collide from the same clock.
// Dedicated sprite slots 16..39 replace unused editor tiles during the run.
static u8 cracks[3];
static s16 sawX, boxY, gateY, gap, lavaY;
static u16 lastOrbit;

static u8 crosses(s16 left,s16 width);
static void catchDeck(s16 previous,s16 left,s16 oldTop,s16 top,u8 ride);
#include "mill.h"
#include "shaft.h"
// Shared editor tiles: orange frame = current step, turquoise = active.
static u16 rhythmRow(u16 id,u8 n,u8 mask,u8 flash)
{
    u16 i;
    for (i=0;i<n;i++)
    {
        u16 t=(i==(pulse&(n-1)) && flash)?44:40;
        if (mask&bit[i]) t+=2;
        part(id,camera+(n==4?156+i*24:124+i*16),16,t);
        id+=4;
    }
    return id;
}
#include "beatway.h"
#include "workshop.h"
#include "routes.h"

static void resetTunnel(void)
{
    cracks[0]=cracks[1]=cracks[2]=0;
    if (course>=7) resetRun();
    tick=0;
    downbeat();
}

static void tunnelStep(void)
{
    u16 i;
    lastOrbit=tick;
    if (++tick==CYCLE) tick=0;
    if (course==9 || course==10) { advanceClock(); shopStep(); return; }
    if (course==7 || course==8) { beatStep(); return; }
    advanceClock();
    sawX=128+(orbitX[tick]>>2);
    boxY=80;
    if (tick>=64 && tick<80) boxY=80+(tick-64)*6;
    if (tick>=80 && tick<108) boxY=176;
    if (tick>=108 && tick<140) boxY=176-(tick-108)*3;

    if (course>=11) { routeStep(); return; }
    if (course>=5) { shaftStep(); return; }
    if (course>=3) { millStep(); return; }
    // The pair descends, squeezes together and retracts above the path.
    gateY=72;
    gap=34;
    if (tick>=60 && tick<78) gateY=72+(tick-60)*4;
    if (tick>=78 && tick<130) gateY=144;
    if (tick>=130 && tick<148) gateY=144-(tick-130)*4;
    if (tick>=78 && tick<104) gap=34-(tick-78);
    if (tick>=104 && tick<130) gap=8+(tick-104);
    lavaY=206;
    if (tick>=70 && tick<92) lavaY=206-(tick-70)*2;
    if (tick>=92 && tick<121) lavaY=162;
    if (tick>=121 && tick<143) lavaY=162+(tick-121)*2;
    for (i=0;i<3;i++)
        if (cracks[i] && ++cracks[i]>=140) cracks[i]=0;
    if (partIndex==2)
    {
        if (support==RIDING) x+=orbitX[tick]-orbitX[lastOrbit];
        if (support==FAR_RIDE) x-=orbitX[tick]-orbitX[lastOrbit];
    }
    if (recovery) return;
    if (course==2)
    {
        if (frameInBeat==4 && (mix[1]&bit[pulse&7])) instrument(1,0x64);
        if (frameInBeat==10 && (mix[4]&bit[pulse&7])) instrument(4,0x64);
        if (frameInBeat==16 && (mix[3]&bit[pulse&7])) instrument(3,0x60);
        if (frameInBeat==21 && (mix[5]&bit[pulse&7])) instrument(5,0x60);
    }
    // Keep the first press pattern in campaign play, even in the tunnel.
    if (!frameInBeat && (course==2 ? (mix[0] & bit[pulse&7]) : !(pulse&1)))
        spcEffect(4,0,0x78);
    if (frameInBeat==6 && partIndex && !(pulse&1))
        spcEffect((pulse&2)?3:4,2,0x68);
    if (frameInBeat==13 && (pulse&1)) spcEffect(6,12,0x48);
    if (!partIndex && x>240 && tick==38) spcEffect(6,3,0x9a);
    if (!partIndex && x>240 && tick==80) spcEffect(4,5,0xba);
    if (partIndex==1 && x>120 && x<355 && tick==42) spcEffect(5,3,0x98);
    if (partIndex==1 && x>120 && x<355 && tick==104) spcEffect(3,5,0xc8);
    if (partIndex==2 && x>160 && tick==56) spcEffect(4,6,0xa9);
}

static u8 crosses(s16 left,s16 width)
{
    return x+13>left && x+3<left+width;
}

static u8 tunnelFloor(void)
{
    if (course>=11) { return routeFloor(); }
    if (course>=9) { return partIndex!=1 || x+3<112 || x+13>400; }
    if (course>=7) { return partIndex || x+3<112 || x+13>256; }
    if (course>=5) { return shaftFloor(); }
    if (course>=3) return x+3<128 || x+13>(partIndex==2?248:288);
    if (partIndex==1) return x+3<352 || x+13>448;
    if (partIndex==2) return (x+3<112 || x+13>248) && (x+3<304 || x+13>432);
    return 1;
}

// Top-only platforms. The previous and current heights bracket a landing,
// including when a rotating platform moves up under the character.
static void catchDeck(s16 previous,s16 left,s16 oldTop,s16 top,u8 ride)
{
    if (crosses(left,32) && previous<=(oldTop-16)*8 && y>=(top-16)*8)
    {
        support=ride;
        y=(top-16)*8;
        speed=0;
    }
}

static void tunnelLand(s16 previous)
{
    u16 i;
    if (course>=11) { routeLand(previous); return; }
    if (course>=9) { shopLand(previous); return; }
    if (course>=7) { beatLand(previous); return; }
    if (course>=5) { shaftLand(previous); return; }
    if (course>=3) { millLand(previous); return; }
    if (partIndex==1)
    {
        for (i=0;i<3;i++)
        {
            if (cracks[i]>=30 || !crosses(352+i*32,32)) continue;
            catchDeck(previous,352+i*32,192,192,GROUND);
            if (support && !cracks[i])
            {
                cracks[i]=1;
                spcEffect(6,1,0x88);
            }
        }
    }
    if (partIndex==2)
    {
        catchDeck(previous,164+orbitX[tick],168+orbitY[lastOrbit],168+orbitY[tick],RIDING);
        catchDeck(previous,164-orbitX[tick],168-orbitY[lastOrbit],168-orbitY[tick],FAR_RIDE);
        catchDeck(previous,320,180,180,GROUND);
        catchDeck(previous,328,180,180,GROUND);
        catchDeck(previous,376,180,180,GROUND);
        catchDeck(previous,384,180,180,GROUND);
    }
}

static u8 tunnelHit(void)
{
    s16 top=y/8,feet=top+15;
    if (course>=11) { return routeHit(); }
    if (course>=9) { return shopHit(); }
    if (course>=7) { return beatHit(); }
    if (course>=5) { return shaftHit(); }
    if (course>=3) return millHit();
    if (!partIndex)
    {
        if (crosses(sawX-6,12) && feet>178) return 1;
        if (crosses(234,28) && feet>179) return 1;
        return crosses(378,28) && feet>boxY+1 && top+1<boxY+16;
    }
    if (partIndex==1)
    {
        if (crosses(89+bobX[tick],14) && feet>112+bobY[tick] && top<126+bobY[tick]) return 1;
        return top+1<gateY+48 && feet>gateY &&
            (crosses(233-gap,14) || crosses(233+gap,14));
    }
    return crosses(304,128) && feet>lavaY+2;
}

static void tunnelDraw(void)
{
    u16 i,j,id=4;
    s16 off=-(s16)(partIndex<<9);
    s16 left;
    u16 frame=(tick>>2)&3;
    if (course>=11) { routeDraw(); return; }
    if (course>=9) { shopDraw(); return; }
    if (course>=7) { beatDraw(); return; }
    if (course>=5) { shaftDraw(); return; }
    if (course>=3) { millDraw(); return; }
    // Allocate sequentially. The screen may straddle two sections.
#define PIECE(X,Y,T) { part(id,off+(X),Y,T); id+=4; }
    if (off-camera>-512 && off-camera<256)
    {
        PIECE(sawX-8,176,64+2*frame)
        PIECE(232,176,72)
        PIECE(248,176,72)
        PIECE(376,boxY,74)
        PIECE(392,boxY,74)
        if (tick>=38 && tick<80)
        {
            PIECE(376,176,((tick&4)?96:78))
            PIECE(392,176,((tick&4)?96:78))
        }
    }
    off+=512;
    if (off-camera>-512 && off-camera<256)
    {
        PIECE(88,111,134)
        for (i=1;i<8;i++)
        {
            PIECE(88+((bobX[tick]*(s16)i)>>3),111+((bobY[tick]*i)>>3),134)
        }
        PIECE(88+bobX[tick],111+bobY[tick],64+2*frame)
        for (i=0;i<3;i++)
        {
            PIECE(232-gap,gateY+i*16,98)
            PIECE(232+gap,gateY+i*16,98)
        }
        if (tick>=42 && tick<78)
        {
            PIECE(198,176,((tick&4)?96:78))
            PIECE(266,176,((tick&4)?96:78))
        }
        for (i=0;i<3;i++)
        {
            u16 tile=cracks[i]>18?104:(cracks[i]?102:100);
            if (cracks[i]>=30) continue;
            left=352+i*32;
            PIECE(left,192,tile)
            PIECE(left+16,192,tile)
        }
    }
    off+=512;
    if (off-camera>-512 && off-camera<256)
    {
        PIECE(172,160,134)
        for (i=1;i<4;i++)
        {
            s16 dx=(orbitX[tick]*(s16)i)>>2;
            s16 dy=(orbitY[tick]*(s16)i)>>2;
            PIECE(172+dx,160+dy,134)
            PIECE(172-dx,160-dy,134)
        }
        PIECE(320,180,106)
        PIECE(400,180,106)
        for (i=0;i<2;i++)
        {
            PIECE(164+orbitX[tick]+16*i,168+orbitY[tick],106)
            PIECE(164-orbitX[tick]+16*i,168-orbitY[tick],106)
            PIECE(328+16*i,180,106)
            PIECE(376+16*i,180,106)
        }
        if (tick>=56 && tick<80)
        {
            PIECE(288,176,((tick&4)?96:78))
        }
        for (i=0;i<8;i++)
        {
            left=304+16*i;
            PIECE(left,lavaY,frame<2?108+frame*2:124+frame*2)
            for (j=lavaY+16;j<224;j+=16)
            {
                PIECE(left,j,132)
            }
        }
    }
#undef PIECE
    for (i=id;i<lastPiece;i+=4) oamSetVisible(i,OBJ_HIDE);
    lastPiece=id;
}
