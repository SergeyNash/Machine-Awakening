// Build like sync.c, then run with each of 1010 0101 1100 0110 0011 1001.
#define main original_sync
#include "sync.c"
#undef main

static const char *pattern;
static int checked;
static void checkWire(const void *p, unsigned w, unsigned h, size_t pitch){
    video(p,w,h,pitch);
    if(frames<421) return;
    assert(p);
    int preview=frames<756;
    int elapsed=frames-(preview?421:756);
    int step=(elapsed/26)%4, t=elapsed%26;
    // The white core must traverse both cables only on filled steps.
    static const int x[]={51,51,51,51,51,61,72,82,93,103,114,124,135,145,155,
                          155,155,155,155,155,155,155,162,169,169,169};
    static const int y[]={164,156,148,140,131,131,131,131,131,131,131,131,131,
                          131,131,122,113,104,95,86,77,67,67,67,67,67};
    int u=preview ? 152+2*(t<22?t:22) : x[t];
    int v=preview ? 75 : y[t];
    const uint16_t *row=(const uint16_t*)((const char*)p+pitch*v);
    int hit=pattern[step]=='1';
    assert((row[u]==0xffff)==hit);
    // The ear lights for the six frames of a nod, on the very same onset.
    const uint16_t *ear=(const uint16_t*)((const char*)p+pitch*181);
    assert((ear[27]==0x5fff)==(hit && t<6));
    if(preview) assert(cursor==step);
    checked++;
}

int main(int argc,char **argv){
    assert(argc==2 && strlen(argv[1])==4);
    pattern=argv[1];
    static char data[2097152];
    FILE *f=fopen("machine-awakening.sfc","rb");
    assert(f && fread(data,1,sizeof data,f)==sizeof data);
    fclose(f);
    retro_set_environment(env);
    retro_set_video_refresh(checkWire);
    retro_set_audio_sample(sample);
    retro_set_audio_sample_batch(batch);
    retro_set_input_poll(poll);
    retro_set_input_state(pad);
    retro_init();
    retro_set_controller_port_device(0,1);
    struct retro_game_info rom={realpath("machine-awakening.sfc",NULL),data,sizeof data,NULL};
    assert(retro_load_game(&rom));
    for(frames=0;frames<1060;frames++){
        keys=(frames==180||frames==210||frames==230)?8:(frames==260||frames==755)?2:frames==420?512:0;
        for(int i=0;i<4;i++){
            if(frames==290+30*i && pattern[i]=='1') keys=1;
            if(frames==305+30*i && i<3) keys=128;
        }
        peak=0;
        retro_run();
        if(frames>=421){
            int dt=frames-(frames<756?421:756);
            if(!(dt%26)) assert((peak>300)==(pattern[dt/26%4]=='1'));
        }
    }
    assert(checked==639);
    retro_unload_game();
    retro_deinit();
    printf("PASS %s, %d frames\n",pattern,checked);
}
