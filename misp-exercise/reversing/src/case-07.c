#include "lab.h"

const Event events[] = {
    {1, 26, 4, 810, 1},
    {3, 27, 4, 810, 25},
    {5, 26, 1, 812, 1},
    {6, 27, 1, 813, 95},
    {7, 29, 1, 812, 90},
    {8, 27, 1, 812, 74},
    {10, 27, 6, 812, 90},
    {11, 28, 1, 812, 90},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].kind != 27 || rows[i].value < 75)
            continue;
        for (unsigned j = 0; j < i; ++j)
            if (rows[j].kind == 26 && rows[j].ref == rows[i].ref)
                mask |= ROW(j) | ROW(i);
    }
    return mask;
}
