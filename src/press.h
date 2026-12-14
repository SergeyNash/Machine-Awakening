// The head and shaft form a solid wall from either side. Only a closing
// stroke over the robot's centre can trap it against the floor.
static u8 pressContact(s16 center, u16 time, s16 oldX, u16 oldTop)
{
    s16 half, left, right, bottom;
    if (!center)
        return 0;
    half = room == 1 ? 16 : 24;
    left = center - half;
    right = center + half;
    bottom = pressTop(time) + 16;
    if (x + 14 <= left || x + 2 >= right || y + SUBPIXELS >= bottom * SUBPIXELS)
        return 0;

    // Let a shallow overlap slide to the nearest edge. Never pull someone
    // under the head on the frame they approach it or jump beside it.
    if (oldX + 8 <= left + 2 || x + 8 <= left + 2)
        x = left - 14;
    else if (oldX + 8 >= right - 2 || x + 8 >= right - 2)
        x = right - 2;
    else if (bottom > FLOOR_Y / SUBPIXELS + 1)
    {
        if (bottom > oldTop + 16)
            return 1;
        x = x + 8 < center ? left - 14 : right - 2;
    }
    else
    {
        // The descending plate can cut a jump short before it reaches ground.
        y = bottom * SUBPIXELS;
        if (speed < 0)
            speed = 0;
    }
    return 0;
}
