// Build like sync.c. Replay the first level from boot with no SRAM or RAM edits.
// Optional CAPTURE=1 writes service.raw and service.pcm from frame 140.
#define main sync_test
#include "sync.c"
#include "../build/hero.h"
#undef main
static FILE *movie,*audio;
static void capture(const void *p,unsigned w,unsigned h,size_t pitch){
    if(movie && p && frames>=140){
        assert(w==256 && h==224 && fmt==RETRO_PIXEL_FORMAT_RGB565);
        for(unsigned i=0;i<h;i++) fwrite((char*)p+i*pitch,2,w,movie);
    }
}
static size_t sound(const int16_t *d,size_t n){
    if(audio && frames>=140) fwrite(d,4,n,audio);
    return batch(d,n);
}
static int symbol(char *name){
    FILE *f=fopen("machine-awakening.sym","r");
    char line[256],label[128]; unsigned addr;
    assert(f);
    while(fgets(line,sizeof line,f))
        if(sscanf(line,"%x tccs_src/main.asm_%127s",&addr,label)==2 && !strcmp(label,name)){
            fclose(f);return addr-0x7e0000;
        }
    abort();
}
#include "cross.h"
#include "workshop.h"
#include "campaign.h"
// AWAKEN=1 also tests stopping the preview, undo, reopening and powering up.
// The extended route stops at the switch to show the completed skyline.
int main(void){
    if(getenv("CAPTURE")){ movie=fopen("service.raw","wb"); audio=fopen("service.pcm","wb"); }
    static char data[2097152];
    FILE *f=fopen("machine-awakening.sfc","rb");
    assert(f && fread(data,1,sizeof data,f)==sizeof data);
    fclose(f);
    retro_set_environment(env);
    retro_set_video_refresh(capture);
    retro_set_audio_sample(sample);
    retro_set_audio_sample_batch(sound);
    retro_set_input_poll(poll);
    retro_set_input_state(pad);
    retro_init();
    retro_set_controller_port_device(0,1);
    struct retro_game_info rom={realpath("machine-awakening.sfc",NULL),data,sizeof data,NULL};
    assert(retro_load_game(&rom));
    unsigned char *ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    int room=symbol("room"), recovery=symbol("recovery");
    if(getenv("MAPS")){
        int open=symbol("navOpen"),global=symbol("navGlobal"),clock=symbol("frameInBeat");
        int frozen=0;
        for(frames=0;frames<940;frames++){
            keys=0;
            if(frames==180||frames==210||frames==790||frames==900)keys=8;
            if(frames==640)keys=4;
            if(frames==680||frames==820)keys=1024;
            if(frames==720)keys=2048;
            if(frames==760||frames==860)keys=256;
            retro_run();
            if(frames==270)assert(ram[open] && ram[global]);
            if(frames==480)assert(ram[open] && !ram[global]);
            if(frames==620)assert(!ram[open] && ram[room]==1);
            if(frames==650)frozen=ram[clock];
            if(frames>=650 && frames<760)assert(ram[open] && ram[clock]==frozen);
            if(frames==700)assert(ram[global]);
            if(frames==740)assert(!ram[global]);
            if(frames==840)assert(ram[open] && ram[symbol("paused")]);
            if(frames==880)assert(!ram[open] && ram[symbol("paused")]);
        }
        assert(!ram[symbol("paused")] && !ram[open]);
        puts("PASS maps");return 0;
    }
    int gain=symbol("gain");
    static const int inputs[][2]={
        {0,0}, {180,8}, {181,0}, {210,8}, {211,0}, {230,8}, {231,0}, {260,2}, {261,0},
        {310,1}, {311,0}, {340,128}, {341,0}, {355,128}, {356,0},
        {370,1}, {371,0}, {420,512}, {421,0}, {755,2}, {756,0},
        {806,128}, {936,129}, {937,128}, {1095,0}, {1203,129},
        {1204,128}, {1223,0}, {1294,129}, {1295,128}, {1329,0},
        {1368,129}, {1369,128}, {1508,0}, {1523,128}, {1563,0},
        {1601,128}, {1702,130}, {1703,128}, {2100,0}
    };
    int index=0,seen=0,extended=getenv("AWAKEN")!=NULL;
    int energy=symbol("energy");
    int shown=symbol("shownPose"),seenPoses=0;
    FILE *trace=getenv("TRACE")?fopen("hero.csv","w"):NULL;
    int px=symbol("x"),py=symbol("y"),camera=symbol("camera");
    static const int preview[][2]={
        {520,512}, {521,0}, {555,512}, {556,0}, {600,256}, {601,0},
        {645,2}, {646,0}, {670,1}, {671,0}, {690,128}, {691,0},
        {705,128}, {706,0}, {730,1}, {731,0}, {1703,0}, {1911,128},
        {2100,0}
    };
    // Check the actual nine-bit X in the SNES sprite shadow table.
    unsigned addr=0,oam=0;char line[256],name[128];
    FILE *symbols=fopen("machine-awakening.sym","r");
    assert(symbols);
    while(fgets(line,sizeof line,symbols))
        if(sscanf(line,"%x %127s",&addr,name)==2 && !strcmp(name,"oamMemory"))
            oam=addr-0x7e0000;
    fclose(symbols);
    assert(oam && oam+544<131072);
    int clipped=0,extra=0;
    for(frames=0;frames<2400;frames++){
        if(frames==inputs[index][0]) keys=inputs[index++][1];
        if(extended && frames==preview[extra][0]) keys=preview[extra++][1];
        retro_run();
        if(frames<250)continue;
        assert(!ram[recovery]);
        if(ram[room]==4){seen |= 1<<4; break;} // New room invalidates the OBJ cache.
        assert(ram[shown]<=HERO_START);
        seenPoses |= 1<<ram[shown];
        if(ram[room]==1 && frames>900){
            int scroll=ram[camera]+256*ram[camera+1];
            for(int j=0;j<2;j++){
                int left=176+j*16-scroll,id=4+j*4;
                if(left<=-16 || left>=0)continue;
                int high=(ram[oam+512+id/16]>>((id/4%4)*2))&1;
                assert(ram[oam+id]+256*high==512+left);
                clipped|=1<<j;
            }
        }
        if(trace) fprintf(trace,"%d,%d,%d,%d\n",frames,
            (int16_t)(ram[px]+256*ram[px+1]-ram[camera]-256*ram[camera+1]),
            (ram[py]+256*ram[py+1])/8,ram[shown]);
        assert(ram[room]>=1 && ram[room]<=4);
        if(frames>=260 && frames<900) assert(!ram[gain]);
        if(frames==1160) assert(ram[gain]==5);
        if(frames==1690) assert(ram[gain]==6);
        if(extended && frames==1880) assert(ram[gain]==8);
        if(frames==255 || frames==390) assert(ram[energy]==0);
        if(frames==480) assert(ram[energy]==16);
        if(extended && (frames==548 || frames==640)) assert(ram[energy]==0);
        if(extended && frames==590) assert(ram[energy]==16);
        if(frames==790 || frames==1160 || frames==1690) assert(ram[energy]==16);
        if(frames==1722 || frames==1880) assert(ram[energy]==32);
        seen |= 1<<ram[room];
    }
    assert(seen==30 && clipped==3);
    if(trace) fclose(trace);
    for(int pose=HERO_RUN0;pose<=HERO_NOD;pose++) assert(seenPoses & (1<<pose));
    if(extended) assert(seenPoses & (1<<HERO_START));
    frames++;workshop(ram);crossTunnel(ram,1);
    if(getenv("CAMPAIGN"))finishCampaign(ram);
    printf("Total frames %d\n",frames);
    puts("PASS SERVICE to REACTOR");
    retro_unload_game();
    retro_deinit();
    return 0;
}
