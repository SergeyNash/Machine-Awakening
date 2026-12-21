// Shots last twelve beats. BG1 has four poses, BG2 travels behind it.
// Keep the pause screen at 7c00 and the gameplay tiles below 3000 intact.
#define CUT_TIME 360
static u8 skipFilm;
static void scoreCut(u16 s,u16 t,u16 beat,u16 sub)
{
    u16 note=beat&3;
    if (s<=2 || s==11)
    {
        if (!sub)
        {
            if (!(beat&1)) spcEffect(4,0,0x98);
            else spcEffect(5,1,0x66);
            if (s==1 && note==2) spcEffect(4,5,0xa9);
        }
        if (sub==4 && s && !(beat&1)) spcEffect((beat&2)?5:3,2,0x68);
        if (sub==15 && s) spcEffect(6,12,0x48);
        if (sub==8 && s>=10) spcEffect(note==3?8:4+note,14,0x89);
        if (sub==20 && s==11 && !note) spcEffect(4,9,0x68);
    }
    else if (s==10)
    {
        if (beat>=4 && beat<8 && !sub) spcEffect(2,5,0xb8);
        if (beat>=4 && sub==6) spcEffect(3,0,0x68);
        if (beat>=8 && sub==12) spcEffect(4+note,14,0x78);
    }
    else if (s==3)
    {
        if (t<180 && !(t%60)) spcEffect(3,5,0xb8);
        if (t==207) spcEffect(1,4,0x78);
    }
    else if (s==4 || s==5)
    {
        if (t%90==0) spcEffect(1,6,0x34);
        if (t%120==50) spcEffect(2,7,0x2b);
    }
    else if (s==6 || s==7 || s==8)
    {
        if (beat>=4 && beat<8)
        {
            if (!sub) spcEffect(3,5,s==6?0xa8:0x76);
            if (sub==12) spcEffect(3,5,0x2b);
        }
    }
    else
    {
        if (t==60) spcEffect(8,3,0x78);
        if (t>=120 && !sub) spcEffect(note?4:2,note?1:2,0x88);
        if (t>=180 && sub==10) spcEffect(4+note,14,0x58);
    }
}
static void shot(u16 s,u8 *map,u8 *art,u16 size)
{
    u16 t,i,beat,sub,pose,light,alpha,pan;
    cinema=1;
    setScreenOff();
    for(i=0;i<=360;i+=4) oamSetVisible(i,OBJ_HIDE);
    bgSetDisable(2);
    bgSetGfxPtr(0,0x3000);
    bgSetGfxPtr(1,0x3000);
    bgSetScroll(0,0,0);
    bgSetScroll(1,0,0);
    dmaCopyCGram(map,0,32);
    dmaCopyVram(map+32,0x6800,10240);
    dmaCopyVram(art,0x3000,size);
    bgSetMapPtr(0,0x6800,SC_32x32);
    bgSetMapPtr(1,0x7800,SC_32x32);
    setPaletteColor(15,0);
    setScreenOn();
    setBrightness(0);
    for(t=0;t<CUT_TIME;t++)
    {
        beat=t/30;
        sub=t%30;
        pose=(t/10)&3;
        pan=t>>3;
        if (s==1) pose=beat&3;
        if (s==3) {pan=0;pose=t<180?(t/60):3;}
        if (s==4) pan=45-pan;
        if (s==5 || s==8 || s==9) pan=0;
        if (s==6) pose=t<120?2:(t>=240?0:(sub<7?1:sub<17?3:2));
        if (s==7) pose=(sub>>3)&3;
        if (s==9) pose=t<90?0:(t<120?1:2);
        if (s==10) pose=t<120?3:(t>=240?2:(sub<6?0:sub<16?1:2));
        if (s==8 && t>=120 && t<240 && sub<4) pan=2;
        light=t<30?t>>1:(t>=330?(359-t)>>1:15);
        alpha=t<36?0:(t<67?t-36:(t<302?31:(t<333?333-t:0)));
        if (s==3 && t<180) alpha=0;
        if (s==3 && t>=180 && t<211) alpha=t-180;
        // The SPC attack precedes the displayed pose by one frame.
        if (t) scoreCut(s,t-1,(t-1)/30,(t-1)%30);
        spcProcess();
        WaitForVBlank();
        if (padsDown(0)&KEY_START) {skipFilm=1;break;}
        setBrightness(light);
        setPaletteColor(15,RGB5(alpha,alpha,alpha));
        bgSetMapPtr(0,0x6800+(pose<<10),SC_32x32);
        bgSetScroll(1,pan,s==5?t>>3:0);
        if (s==3 && t>=180)
        {
            if (t==180) { setPaletteColor(13,RGB5(2,4,6)); }
            if (t==192) { setPaletteColor(12,RGB5(2,4,6)); }
            if (t==204) { setPaletteColor(9,RGB5(2,4,6)); }
            if (t==216) { setPaletteColor(10,RGB5(5,6,9)); }
            if (t==228) { setPaletteColor(14,RGB5(2,4,6)); }
            if (t>=207 && t<223) bgSetScroll(0,(t&2)?2:-2,0);
            if (t==223) bgSetScroll(0,0,0);
        }
        if (s==7 && (!t || t==240))
        {
            setPaletteColor(13,RGB5(2,5,8));
            setPaletteColor(14,RGB5(2,5,8));
        }
        if (s==7 && t==120) { setPaletteColor(13,RGB5(3,26,24)); }
        if (s==7 && t==120) { setPaletteColor(14,RGB5(24,31,31)); }
        if (s==9 && !t) {setPaletteColor(12,0);setPaletteColor(13,0);setPaletteColor(14,0);}
        if (s==9 && t==60) {setPaletteColor(12,RGB5(2,12,16));setPaletteColor(13,RGB5(3,26,24));setPaletteColor(14,RGB5(24,31,31));}
    }
    setScreenOff();
    dmaCopyCGram(&room_palette,0,32);
    bgSetGfxPtr(0,0x2000);
    bgSetGfxPtr(1,0x2000);
    bgSetScroll(0,0,0);
    bgSetScroll(1,0,0);
    cinema=0;
}
#include "build/cuts.h"
