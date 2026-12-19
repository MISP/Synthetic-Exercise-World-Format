#include "lab.h"

const Event events[] = {
    {1, 23, 7, 311, 2},
    {3, 23, 2, 255, 42},
    {4, 31, 7, 311, 0},
    {6, 28, 2, 255, 42},
    {7, 28, 2, 251, 45},
    {8, 28, 2, 255, 45},
    {9, 31, 2, 255, 0},
    {10, 28, 2, 255, 48},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    unsigned start = size;
    for (unsigned i = 0; i < size; ++i) {
        Event e = rows[i];
        if (e.kind == 23) {
            start = i;
            continue;
        }
        if (start == size || e.desk != rows[start].desk || e.ref != rows[start].ref)
            continue;
        if (e.kind == 31)
            start = size;
        else if (e.kind == 28 && e.value != rows[start].value)
            mask |= ROW(start) | ROW(i);
    }
    return mask;
}
