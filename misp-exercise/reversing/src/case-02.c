#include "lab.h"

const Event events[] = {
    {1, 11, 2, 318, 7},
    {4, 11, 7, 317, 9},
    {5, 12, 7, 317, 9},
    {6, 19, 7, 317, 3},
    {7, 18, 2, 317, 4},
    {8, 18, 7, 318, 4},
    {9, 15, 2, 317, 3},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].ref != 317)
            continue;
        switch (rows[i].kind) {
        case 11:
        case 18:
            mask |= ROW(i);
            break;
        }
    }
    return mask;
}
