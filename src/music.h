// One 16-step phrase per world. Masks run least significant step first.
// Keep the accents between local onsets. No second metronome or timer.
static u8 lowVoice[8]  = {2,2,15,2,9,2,15,2};
static u8 highVoice[8] = {14,14,15,3,7,14,3,9};
static u8 snareVoice[8] = {10,11,5,10,6,11,10,5};
static u8 hatMask[8]   = {0xaa,0xd2,0x88,0xee,0x44,0x92,0xba,0xa4};
static u8 backbeat[8]  = {0x44,0x48,0x42,0x24,0x10,0x44,0x54,0x48};
static u8 roots[32] = {
    4,4,3,4, 4,6,3,4, 4,3,4,6, 4,4,6,3,
    4,3,6,4, 4,6,8,6, 3,4,3,6, 4,3,6,8
};
static u8 guide[8] = {0,6,0,0,2,6,0,0};
static u8 gain;

// Fade the next attacks. Existing one-shots have their own release envelope.
static void band(u8 full)
{
    u8 z = bank >> 3;
    u8 step = pulse & 7;
    u8 pos = bit[step];
    u8 part = full ? 2 : partIndex;
    u8 target = full || finished ? 8 : 4 + part;
    u8 mask = mix[bank+guide[z]];
    u8 root = roots[(bank>>1)+(pulse>>2)];
    u8 pitch, id;
    if (!full)
    {
        if (locked || recovery || !programmed || (puzzle && !configured))
        {
            gain = 0;
            return;
        }
        // Keep the entire first press and its visible cable acoustically isolated.
        if (room == 1 && x < 280)
        {
            gain = 0;
            return;
        }
        if (puzzle && x < 112) target = 0;
        if (!(frameInBeat & 3))
        {
            if (gain < target) gain++;
            else if (gain > target) gain--;
        }
        if (!gain || (puzzle && x < 64)) return;
    }
    else gain = target;

    // The local mechanism owns frame zero. Carry one earlier player lane
    // quietly into the next room, never duplicating the active panel.
    if (frameInBeat == 2 && !full && part && (mask & pos) &&
        !(layers & bit[guide[z]]))
        instrument(guide[z], gain<<4);

    // Bass follows the first pattern. In the alternate spaces, answer with
    // the previous step at a fifth. A native bass lane has priority.
    if (frameInBeat == 5 && mask && (full || !(layers & 64)) &&
        !(full && mix[bank+6]) && (mask & (pos | bit[(step+7)&7])))
    {
        pitch = (mask & pos) ? root : (root==4 ? 6 : 4);
        spcEffect(pitch,lowVoice[z],(gain<<4)+8);
    }
    if (!part) return;
    if (frameInBeat == 8 && (backbeat[z] & pos) && !(mix[bank+2] & pos))
        spcEffect(4,snareVoice[z],((gain-1)<<4)+6);
    if (frameInBeat == 13 && (hatMask[z] & pos))
        spcEffect(z==3 ? 8 : 6,12,((gain>>1)<<4)+11);
    if (part != 2) return;

    // Rotate the tune with the first programmed accents, retaining the
    // world's melody. At the switch expand it to the full 16-step phrase.
    if (frameInBeat == 16 && (full || finished || (mask & pos)))
    {
        id = (pulse + ((mask ^ (mask>>2)) & 3)*2 + (mask & 3)) & 15;
        pitch = theme[bank*2+id];
        if (pitch) spcEffect(pitch,highVoice[z],(gain<<4)+((pulse & 1) ? 5 : 10));
    }
    if (frameInBeat == 21 && !(pulse & 3) && (full || finished))
        spcEffect(root, z==7 ? 14 : 9, 0x58);
}
