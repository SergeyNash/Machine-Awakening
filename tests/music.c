// Build like sync.c. Record a 16-step studio phrase per world using a
// prepared SRAM fixture. No game RAM edits or host-side instruments.
#include "record.h"

static unsigned char score[8][8] = {
    {0x55,0,0x44,0,0,0,0x55,0},
    {0x49,0,0,0,0xb6,0,0xbb,0},
    {0x55,0xaa,0x33,0xcc,0x42,0x18,0,0},
    {0x55,0x96,0x33,0xcc,0x24,0x81,0x59,0xa6},
    {0x69,0x92,0x49,0x26,0x49,0,0x93,0},
    {0x45,0,0x49,0x92,0x54,0,0x55,0xaa},
    {0x53,0xa6,0x92,0,0x49,0x24,0,0},
    {0x55,0xaa,0x49,0x92,0x24,0x52,0x69,0x96}
};

int main(void){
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
    unsigned char fixture[69]={'M',2,8};
    memcpy(fixture+3,score,64);
    uint16_t sum=0x4d41;
    for(int i=0;i<67;i++) sum=sum*33+fixture[i];
    fixture[67]=sum;fixture[68]=sum>>8;
    memcpy(save,fixture,69);
    int room=symbol("room"),bank=symbol("bank"),tick=symbol("frameInBeat");
    for(frames=0;frames<250;frames++){
        keys=frames==200?512:0;
        retro_run();
    }
    assert(ram[room]==25 && ram[bank]==56);
    for(int z=0;z<8;z++){
        int attacks=0,maximum=0;
        char path[40];
        snprintf(path,sizeof path,"build/world-%d.pcm",z+1);
        audio=fopen(path,"wb");
        assert(audio);
        for(int i=0;i<416;i++,frames++){
            keys=i==0?2048:0;
            peak=0;
            retro_run();
            if(i==2) assert(ram[bank]==z*8);
            if(peak>maximum) maximum=peak;
            if(peak>300 && ram[tick]==1) attacks++;
        }
        fclose(audio);
        audio=NULL;
        printf("World %d peak %d, active steps %d\n",z+1,maximum,attacks);
        assert(maximum>1000 && maximum<32760 && attacks>=4);
    }
    assert(!memcmp(save,fixture,69));
    retro_unload_game();
    retro_deinit();
}
