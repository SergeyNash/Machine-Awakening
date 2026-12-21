// Build like sync.c, then run with 0, 1, 3 and 8 completed levels.
// With a second argument, capture RGB565 frames and signed stereo samples.
#include "record.h"
int main(int argc,char **argv){
    int levels=argc>1?atoi(argv[1]):1;
    assert(levels>=0 && levels<=8);
    if(argc>2){movie=fopen("studio.raw","wb");audio=fopen("studio.pcm","wb");}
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
    int room=symbol("room"),bank=symbol("bank"),solo=symbol("solo");
    int tick=symbol("frameInBeat"),pulse=symbol("pulse");
    for(frames=0;frames<1260;frames++){
        keys=frames==200?512:frames==620||frames==1040?1:frames==1100?2048:frames==1150?1024:frames==1200?8:0;
        peak=0;retro_run();
        if(frames==240) assert(ram[room]==(levels?25:0));
        if(!levels){if(frames==240) break;continue;}
        if(frames==250 || frames==1180) assert(ram[bank]==8*(levels-1));
        if(frames==1130) assert(!ram[bank]);
        if(frames==720) assert(ram[solo]);
        if(frames==1240) assert(!ram[room]);
        if(argc==2 && levels==1 && frames>680 && frames<1040 && ram[tick]==1)
            assert((peak>300)==(!(ram[pulse]&1)));
    }
    assert(!memcmp(save,fixture,69));
    retro_unload_game();retro_deinit();
    puts("PASS studio");
    return 0;
}
