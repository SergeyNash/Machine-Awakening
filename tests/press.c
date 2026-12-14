// Run with cc -std=c99 tests/press.c -o /tmp/test-press && /tmp/test-press
#include <assert.h>
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef int16_t s16;
#define SUBPIXELS 8
#define FLOOR_Y (176 * SUBPIXELS)
static s16 x,y,speed;
static u16 room;
// Drive the contact routine directly with plate height in pixels.
static u16 pressTop(u16 top) { return top; }
#include "../src/press.h"

int main(void)
{
    for (room=1; room<=12; ++room) {
        int half=room==1?16:24, left=192-half, right=192+half;
        for(int side=-1;side<=1;side+=2) {
            int edge=side<0 ? left-14 : right-2;
            for(int t=0;t<120;t++){
                x=edge-side*2;
                y=FLOOR_Y;
                assert(!pressContact(192,176,edge,176));
                assert(x==edge);
            }
            y=130*SUBPIXELS;
            x=edge-side*2;
            assert(!pressContact(192,176,edge,176) && x==edge);
            y=FLOOR_Y;
            assert(!pressContact(192,170,edge,176) && x==edge);
            x=edge-side*2;
            assert(!pressContact(192,152,edge,158) && x==edge-side*2);
            x=(side<0?left:right)-8;
            assert(!pressContact(192,164,x,152) && x==edge);
        }
        x=184;
        y=FLOOR_Y;
        assert(pressContact(192,164,x,152));
        assert(!pressContact(192,80,x,80));
        y=130*SUBPIXELS;
        speed=-12;
        assert(!pressContact(192,128,x,116) && y==144*SUBPIXELS && !speed);
    }
}
