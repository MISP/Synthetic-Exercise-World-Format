#include "lab.h"

const Event events[] = {
    {1, 12, 9, 420, 1},
    {3, 12, 9, 420, 2},
    {4, 12, 2, 420, 3},
    {5, 11, 9, 420, 4},
    {6, 17, 9, 462, 421},
    {9, 17, 9, 463, 420},
    {10, 12, 9, 420, 5},
    {11, 17, 1, 464, 420},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].kind != 17)
            continue;
        unsigned j = i;
        while (j > 0) {
            --j;
            if (rows[j].kind == 12 && rows[j].desk == rows[i].desk &&
                rows[j].ref == rows[i].value)
                return ROW(j) | ROW(i);
        }
    }
    return 0;
}
