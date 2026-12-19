#include "lab.h"

const Event events[] = {
    {8, 23, 4, 50, 1},
    {15, 22, 4, 61, 1},
    {16, 23, 4, 50, 0},
    {17, 31, 4, 50, 1},
    {20, 21, 4, 60, 2},
    {24, 22, 4, 61, 2},
    {25, 23, 4, 51, 0},
    {26, 22, 5, 61, 3},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        const Event *e = &rows[i];
        if (e->tick < 16 || e->tick > 24 || e->desk != 4)
            continue;
        if (e->kind == 23 || e->kind == 22)
            mask |= ROW(i);
    }
    return mask;
}
