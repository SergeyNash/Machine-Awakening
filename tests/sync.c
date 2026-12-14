// Run from the repository root with Snes9x libretro and a fresh SRAM.
// cc -I/path/to/libretro tests/sync.c /path/to/snes9x_libretro.so -o /tmp/sync
#include "libretro.h"
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
static int keys,fmt,frames,peak;

static bool env(unsigned cmd,void *arg){
    static const char *path="/tmp";
    if(cmd==RETRO_ENVIRONMENT_SET_PIXEL_FORMAT){fmt=*(int*)arg;return true;}
    if(cmd==RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY || cmd==RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY){
        *(const char**)arg=path;return true;
    }
    return false;
}
static int cursor, impact;
static void video(const void *p, unsigned w, unsigned h, size_t pitch){
    if (!p || frames < 421) return;
    assert(fmt == RETRO_PIXEL_FORMAT_RGB565 && w == 256 && h == 224);
    const uint16_t *stripe = (const uint16_t *)((const char *)p + 78*pitch);
    const uint16_t *plate = (const uint16_t *)((const char *)p + 185*pitch);
    cursor = -1;
    for (int i=0; i<4; i++)
        if (stripe[42+i*24] == 0xfca3) cursor=i;
    impact = plate[189] == 0xfca3;
}
static void poll(void){}
static void sample(int16_t l,int16_t r){if(abs(l)>peak)peak=abs(l);}
static size_t batch(const int16_t *d,size_t n){
    for(int i=0;i<2*n;i++)if(abs(d[i])>peak)peak=abs(d[i]);

    return n;
}
static int16_t pad(unsigned port,unsigned device,unsigned index,unsigned id){
    return !port && device==1 && id<16 && (keys & (1<<id));
}

int main(void){
    setbuf(stdout,NULL);

    static char data[524288];
    FILE *f=fopen("machine-awakening.sfc","rb");
    assert(f && fread(data,1,sizeof data,f)==sizeof data);
    fclose(f);
    retro_set_environment(env);
    retro_set_video_refresh(video);
    retro_set_audio_sample(sample);
    retro_set_audio_sample_batch(batch);
    retro_set_input_poll(poll);
    retro_set_input_state(pad);
    retro_init();
    retro_set_controller_port_device(0,1);
    struct retro_game_info rom={realpath("machine-awakening.sfc",NULL),data,sizeof data,NULL};
    assert(retro_load_game(&rom));
    struct retro_system_av_info av;retro_get_system_av_info(&av);printf("audio %.4f fps %.4f\n",av.timing.sample_rate,av.timing.fps);
    printf("RAM %zu\n",retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM));

    int previous=0;
    for(frames=0;frames<1060;frames++){
        keys=(frames==180||frames==210)?8:(frames==260||frames==765)?2:
            (frames==310||frames==370)?1:(frames==340||frames==355)?128:frames==420?512:0;
        peak=0;
        retro_run();
        // A fresh start, skip prologue, edit 1010, preview, then commit.
        if (frames>=300 && frames<421)
            assert((peak>300 && previous<=300) == (frames==311 || frames==371));
        previous=peak;
        if (frames>=421) {
            int elapsed = frames - (frames<766 ? 421 : 766);
            if (frames<766) assert(cursor == (elapsed/26)%4);
            if (!(elapsed%52)) assert(impact && peak>300);
            if (elapsed%52==51) assert(!impact);
            if (frames<766 && elapsed%52==26) assert(peak<300);
        }
    }
    puts("PASS: 1010 preview and playback");
    retro_unload_game();
    retro_deinit();
}
