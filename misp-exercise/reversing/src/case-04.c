#include "lab.h"

const Event events[] = {
    {2, 18, 3, 101, 1},
    {4, 18, 6, 501, 2},
    {6, 15, 6, 501, 8},
    {9, 14, 3, 501, 8},
    {11, 11, 6, 501, 2},
    {13, 14, 6, 500, 2},
    {17, 14, 6, 501, 8},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].kind != 18)
            continue;
        for (unsigned j = i + 1; j < size; ++j)
            if (rows[j].kind == 14 && rows[i].desk == rows[j].desk &&
                rows[i].ref == rows[j].ref)
                return ROW(i) | ROW(j);
    }
    return 0;
}
