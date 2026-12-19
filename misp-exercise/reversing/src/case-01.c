#include "lab.h"

const Event events[] = {
    {1, 21, 5, 92, 42},
    {2, 21, 3, 95, 42},
    {4, 29, 3, 95, 42},
    {8, 22, 3, 96, 41},
    {9, 18, 3, 95, 42},
    {12, 22, 3, 96, 42},
    {16, 21, 3, 99, 43},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        Event e = rows[i];
        if (e.desk == 3 && e.value == 42 && (e.kind == 21 || e.kind == 22))
            mask |= ROW(i);
    }
    return mask;
}
