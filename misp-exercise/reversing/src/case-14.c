#include "lab.h"

const Event events[] = {
    {1, 16, 6, 200, 19},
    {2, 20, 6, 201, 3},
    {3, 19, 6, 202, 5},
    {4, 19, 3, 203, 4},
    {6, 16, 3, 210, 20},
    {8, 19, 3, 211, 4},
    {9, 20, 6, 212, 1},
    {10, 20, 3, 213, 3},
    {11, 18, 3, 214, 3},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    unsigned batch = size;
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        switch (rows[i].kind) {
        case 16:
            batch = i;
            break;
        case 19:
        case 20:
            if (batch < size && rows[batch].desk == rows[i].desk &&
                rows[batch].value == rows[i].kind)
                mask |= ROW(batch) | ROW(i);
            break;
        }
    }
    return mask;
}
