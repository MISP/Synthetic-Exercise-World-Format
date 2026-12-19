#include "lab.h"

const Event events[] = {
    {1, 13, 1, 100, 6},
    {4, 16, 1, 350, 3},
    {5, 13, 1, 101, 8},
    {7, 13, 1, 102, 5},
    {10, 11, 1, 103, 6},
    {11, 13, 1, 104, 4},
    {13, 13, 1, 105, 6},
    {16, 13, 6, 106, 5},
};
END_TABLE;

uint32_t review(const Event *rows, unsigned size)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < size; ++i) {
        Event batch = rows[i];
        if (batch.kind != 16 || !batch.value)
            continue;
        for (unsigned j = i + 1; j < size; ++j) {
            Event reading = rows[j];
            if (reading.kind == 13 && reading.desk == batch.desk &&
                (reading.tick - batch.tick) % batch.value == 0)
                mask |= ROW(i) | ROW(j);
        }
    }
    return mask;
}
