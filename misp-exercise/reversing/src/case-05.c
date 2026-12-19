#include "lab.h"

const Event events[] = {
    {2, 16, 5, 71, 2},
    {3, 11, 2, 72, 8},
    {5, 13, 5, 73, 4},
    {6, 11, 5, 74, 2},
    {8, 18, 5, 75, 3},
    {9, 11, 5, 76, 5},
    {11, 30, 5, 71, 0},
    {12, 11, 5, 77, 2},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    unsigned active = 0;
    for (unsigned i = 0; i < size; ++i) {
        Event e = rows[i];
        if (e.kind == 16) {
            active = e.desk;
            mask |= ROW(i);
        } else if (active && e.desk == active) {
            if (e.kind == 30)
                active = 0;
            if (e.kind == 11)
                mask |= ROW(i);
        }
    }
    return mask;
}
