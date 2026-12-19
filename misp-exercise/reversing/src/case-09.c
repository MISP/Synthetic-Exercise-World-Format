#include "lab.h"

const Event events[] = {
    {1, 12, 3, 111, 12},
    {2, 12, 5, 121, 7},
    {4, 11, 3, 101, 4},
    {5, 12, 3, 114, 8},
    {6, 17, 3, 155, 27},
    {7, 17, 3, 156, 24},
    {8, 17, 3, 157, 20},
    {9, 17, 5, 158, 20},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    unsigned units = 0;
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        Event e = rows[i];
        if (e.desk != 3)
            continue;
        if (e.kind == 12) {
            units += e.value;
            mask |= ROW(i);
        } else if (e.kind == 17 && units != 0 && units == e.value) {
            return mask | ROW(i);
        }
    }
    return 0;
}
