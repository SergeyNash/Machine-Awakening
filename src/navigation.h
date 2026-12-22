// BG1 borrows the BG3 art/map while the transport and simulation are stopped.
// The live maps, OAM, hero animation and edited patterns remain in place.
static u8 navOpen, navWorld, navArea, navGlobal;
static void scrollLevel(void);
static void navigate(u16 world,u16 area,u16 manual)
{
    u16 frame=0,keys,row,stage=0,prev=0;
    u16 automatic=!manual;
    u8 *pages=navData(world);
    navWorld=world;
    navArea=area;
    navGlobal=!area && !manual;
    navOpen=cinema=1;
    setScreenOff();
    REG_HDMAEN=0;
    REG_CGADSUB=0;
    REG_TM=1;
    bgSetScroll(0,0,0);
    bgSetGfxPtr(0,0x1000);
    bgSetMapPtr(0,0x7400,SC_32x32);
    dmaCopyCGram(&navTiles,64,96);
    dmaCopyVram(&navTiles+96,0x1000,NAV_BYTES);
    for (;;)
    {
        if (!frame)
        {
            setScreenOff();
            dmaCopyVram(pages+(navGlobal?0:(area+1)*2048),0x7400,2048);
            if (!navGlobal && manual)
                dmaCopyVram(&navDetails+((area*3+partIndex)<<6),0x7400+22*32,64);
            stage=0;
            if (automatic && area && !navGlobal)
            {
                // Start one room below the destination, then climb the pipe.
                row=17-area*4;
                REG_VMAIN=0x80;
                REG_VMADDLH=0x7403+row*32;
                REG_VMDATALH=NAV_BOLT|(6<<10);
                prev=row+4;
                REG_VMADDLH=0x7403+prev*32;
                REG_VMDATALH=NAV_BOT|(6<<10);
            }
            setScreenOn();
            setBrightness(0);
        }
        spcProcess();
        WaitForVBlank();
        if (frame<16) setBrightness(frame);
        if (automatic && area && !navGlobal && stage<4 && frame==30+stage*12)
        {
            REG_VMAIN=0x80;
            REG_VMADDLH=0x7403+prev*32;
            REG_VMDATALH=stage?(NAV_RAIL|(6<<10)):(NAV_BOLT|(5<<10));
            prev--;
            REG_VMADDLH=0x7403+prev*32;
            REG_VMDATALH=NAV_BOT|(6<<10);
            stage++;
            if (stage==4) spcEffect(6,7,0x68);
        }
        keys=padsDown(0);
        if (keys&(KEY_START|KEY_B|KEY_A|KEY_SELECT)) break;
        if (keys&(KEY_L|KEY_R))
        {
            automatic=0;
            navGlobal^=1;
            frame=0;
            continue;
        }
        if (frame<200) frame++;
        if (automatic && frame==180)
        {
            if (!navGlobal) break;
            navGlobal=0;
            frame=0;
        }
    }
    setScreenOff();
    bgSetGfxPtr(0,0x2000);
    REG_TM=0x17;
    if (manual)
    {
        if (district) loadDistrict(course<=8 ? (course-1)>>1 : course-5);
        else backdrop(bank>>3);
        if (room<=3)
        {
            energyPalette();
            startLights();
            REG_CGADSUB=energy>=4?0x24:0;
        }
        else if (!district)
        {
            dmaCopyCGram(&cityLight+lightBase+(energy<<5),20,24);
            dmaCopyVram(&cityFrames+frameBase+((rotorTick&28)<<7),0x1ee0,512);
            dmaCopyVram(&cityMotion+motionBase+((rotorTick&28)<<4),0x1fe0,64);
        }
        scrollLevel();
        if (paused) REG_TM=7;
        setScreenOn();
        setBrightness(paused?11:15);
    }
    navOpen=cinema=0;
}
static void openRoute(void)
{
    u16 w=bank>>3,a=0;
    if (course>=11) a=course-pathStart[w-1]+1;
    else if (course>=9) {w=0;a=course-8;}
    else if (course) {w=(course-1)>>1;a=3;}
    navigate(w,a,1);
}
