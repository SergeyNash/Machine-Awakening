#include "record.h"
#include "beatway.h"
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
    unsigned char *ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    if(getenv("CAPTURE")){ movie=fopen("course.raw","wb"); audio=fopen("course.pcm","wb"); }
    unsigned char *save=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM), original[69];
    for(frames=0;frames<185;frames++) retro_run();
    memcpy(original,save,69);
    keys=4;retro_run();frames++;
    keys=0;
    if(getenv("PAUSE")){
        int timer=symbol("tick"),paused=symbol("paused");
        for(int i=0;i<50;i++,frames++) retro_run();
        keys=8;retro_run();frames++;
        keys=0;
        int phase=ram[timer];
        for(int i=0;i<40;i++,frames++)retro_run();
        assert(ram[paused] && ram[timer]==phase);
        keys=4;retro_run();frames++;
        keys=0;
        for(int i=0;i<40;i++,frames++) retro_run();
        assert(!ram[symbol("course")] && !ram[symbol("room")]);
        keys=4;retro_run();frames++;
        keys=0;
    }
    crossBeatway(ram,0);
    assert(!memcmp(original,save,69));
    puts("PASS training and return to menu");
    retro_unload_game();retro_deinit();
}
