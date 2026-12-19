#include "lab.h"

const Event events[] = {
    {2, 12, 8, 88, 7},
    {10, 15, 8, 82, 2},
    {12, 12, 8, 93, 1},
    {13, 14, 8, 21, 3},
    {15, 15, 7, 99, 6},
    {17, 15, 8, 21, 3},
    {20, 15, 8, 22, 1},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    unsigned last = size;
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].kind == 12)
            last = i;
        if (rows[i].kind == 15 && last < size && rows[i].desk == rows[last].desk &&
            rows[i].tick - rows[last].tick <= 5)
            return ROW(last) | ROW(i);
    }
    return 0;
}
