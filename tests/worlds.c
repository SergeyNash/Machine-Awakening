// Build like sync.c. Launch each world from a valid save with 0..7 completed levels.
#define main sync_test
#include "sync.c"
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
#include "mill.h"
#include "shaft.h"
#include "beatway.h"
int main(int argc,char **argv){
    int levels=argc>1?atoi(argv[1]):1;
    assert(levels>=0 && levels<8);
    if(argc>2){movie=fopen("world.raw","wb");audio=fopen("world.pcm","wb");}
    static char data[1048576];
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
    unsigned char *save=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    unsigned char *ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    unsigned char fixture[69]={'M',2,levels};
    for(int i=0;i<levels;i++){
        fixture[3+i*8]=0x55;
        fixture[9+i*8]=0xaa;
        if(argc>2 && !i){fixture[9]=0x55;fixture[5]=0x44;}
    }
    uint16_t sum=0x4d41;
    for(int i=0;i<67;i++) sum=sum*33+fixture[i];
    fixture[67]=sum;fixture[68]=sum>>8;
    memcpy(save,fixture,69);
    int room=symbol("room"),energy=symbol("energy"),configured=symbol("configured");
    int paused=symbol("paused"),tick=symbol("rotorTick");
    int frozen=0;
    int rows=symbol("rows"), need=symbol("need"), steps=symbol("steps");
    int input[1060]={0};
    input[180]=8;
    if(!levels) input[211]=8;
    input[260]=2;
    input[280]=1;
    input[300]=512;
    input[360]=256;
    input[400]=2;
    input[700]=512;
    input[800]=2;
    input[950]=input[1000]=8;
    // Record a full interlude, with no skip input. For later scenes the
    // existing section fixture below supplies the pre-scene world state.
    int film=getenv("FILM")!=NULL;
    if(film && !levels){
        movie=fopen("film0.raw","wb");
        for(frames=0;frames<660;frames++){
            keys=frames==180?8:0;
            retro_run();
        }
        assert(ram[room]==1);
        fclose(movie);
        retro_unload_game();retro_deinit();return 0;
    }
    for(frames=0;frames<1060;frames++){
        keys=input[frames];
        retro_run();
        if(frames>300) assert(ram[room]==1+3*levels);
        if(frames==345 || frames==760 || frames==900) assert(ram[energy]==16);
        if(frames==390) assert(!ram[energy]);
        if(frames==410){
            int t=420;
            for(int r=0;r<ram[rows];r++){
                for(int i=0;i<ram[steps];i++){
                    if((i%2==r%2 && i/2<ram[need+r]) || (ram[need+r]==3 && ram[steps]==4 && i==1)){
                        input[t]=1;t+=6;
                    }
                    input[t]=128;t+=6;
                }
                input[t]=32;t+=6;
            }
            assert(t<700);
        }
        if(frames==900) assert(ram[configured]);
        if(frames==960) frozen=ram[tick];
        if(frames>=960 && frames<990) assert(ram[paused] && ram[tick]==frozen);
        if(frames==1030) assert(!ram[paused] && ram[tick]!=frozen);
    }
    // Optional rendering fixtures only. Skip traversal, place the robot at
    // both boundaries and at the final switch. Never use these for gameplay captures.
    if(getenv("CHECK_SECTIONS")){
        int x=symbol("x"),camera=symbol("camera");
        for(int part=1;part<=2;part++){
            ram[x]=0;ram[x+1]=2;
            ram[camera]=0;ram[camera+1]=2;
            for(int j=0;j<35;j++) retro_run();
            assert(ram[room]==1+3*levels+part);
        }
        ram[configured]=1;
        ram[x]=174;ram[x+1]=1;
        ram[camera]=0;ram[camera+1]=1;
        for(int j=0;j<40;j++){
            keys=j==2?2:0;
            retro_run();
        }
        assert(ram[energy]==32);
        if(film && levels%2){
            char file[32];
            snprintf(file,sizeof file,"film%d.raw",(levels+1)/2);
            movie=fopen(file,"wb");
            ram[symbol("puzzle")]=ram[symbol("volley")]=ram[symbol("recovery")]=0;
            ram[symbol("powered")]=ram[symbol("doorOpen")]=1;
            ram[x]=216;ram[x+1]=1;
            int cinema=symbol("cinema"),duration=0;
            keys=0;
            for(int j=0;j<470;j++){retro_run();duration+=!!ram[cinema];}
            fclose(movie);
            assert(duration>=416 && !ram[cinema]);
        }
        if(levels==3 && getenv("CHECK_BEATWAY")){
            unsigned char before[32];
            // The fixture skips the acceleration puzzle and its timed exit.
            ram[symbol("puzzle")]=0;
            ram[symbol("volley")]=0;ram[symbol("recovery")]=0;ram[symbol("powered")]=1;
            ram[symbol("doorOpen")]=1;ram[x]=216;ram[x+1]=1;
            memcpy(before,ram+symbol("mix"),32);
            keys=128;
            for(int j=0;j<600 && !ram[symbol("course")];j++) retro_run();
            crossBeatway(ram,1);
            assert(!memcmp(before,ram+symbol("mix"),32));
        }
        if(levels==2 && getenv("CHECK_SHAFT")){
            unsigned char before[24];
            // The fixture skips the foundry puzzle and its timed exit.
            ram[symbol("puzzle")]=0;
            ram[symbol("volley")]=0;ram[symbol("recovery")]=0;ram[symbol("powered")]=1;
            ram[symbol("doorOpen")]=1;ram[x]=216;ram[x+1]=1;
            memcpy(before,ram+symbol("mix"),24);
            keys=128;
            for(int j=0;j<600 && !ram[symbol("course")];j++) retro_run();
            crossShaft(ram,1);
            assert(!memcmp(before,ram+symbol("mix"),24));
        }
        if(levels==1 && getenv("CHECK_MILL")){
            keys=128;
            for(int j=0;j<600 && !ram[symbol("course")];j++) retro_run();
            crossMill(ram,1);
        }
    }
    retro_unload_game();
    retro_deinit();
}
