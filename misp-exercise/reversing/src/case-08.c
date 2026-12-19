#include "lab.h"

const Event events[] = {
    {1, 24, 1, 11, 902},
    {3, 24, 2, 51, 901},
    {4, 28, 6, 901, 9},
    {6, 29, 2, 901, 8},
    {8, 28, 2, 901, 7},
    {12, 25, 2, 901, 2},
    {13, 28, 2, 902, 8},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    for (unsigned i = 0; i < size; ++i) {
        if (rows[i].kind != 24)
            continue;
        for (unsigned j = i + 1; j < size; ++j) {
            Event e = rows[j];
            if (e.kind == 28 && e.ref == rows[i].value && e.desk == rows[i].desk)
                return ROW(i) | ROW(j);
        }
    }
    return 0;
}
