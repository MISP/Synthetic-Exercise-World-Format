#include "lab.h"

const Event events[] = {
    {1, 24, 6, 71, 71},
    {2, 24, 6, 72, 93},
    {3, 25, 6, 71, 2},
    {4, 25, 7, 93, 4},
    {6, 25, 6, 93, 8},
    {7, 25, 6, 93, 3},
    {8, 28, 6, 93, 7},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        Event claim = rows[i];
        if (claim.kind != 24 || claim.ref == claim.value)
            continue;
        for (unsigned j = i + 1; j < size && rows[j].tick <= claim.tick + 4; ++j)
            if (rows[j].kind == 25 && rows[j].desk == claim.desk && rows[j].ref == claim.value)
                mask |= ROW(i) | ROW(j);
    }
    return mask;
}
