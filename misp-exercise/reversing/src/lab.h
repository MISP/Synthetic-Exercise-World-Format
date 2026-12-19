#ifndef NACRE_LAB_H
#define NACRE_LAB_H

#include <stdint.h>

/* Each record describes an observation from a fictional exercise.
 * A set bit in the result selects one row of evidence. */
typedef struct {
    uint16_t tick;
    uint8_t kind;
    uint8_t desk;
    uint16_t ref;
    uint16_t value;
} Event;

_Static_assert(sizeof(Event) == 8, "Unexpected event layout");
#define ROW(i) (UINT32_C(1) << (i))
#define END_TABLE \
    _Static_assert(sizeof(events) / sizeof(Event) <= 32, "Too many rows"); \
    const unsigned count = sizeof(events) / sizeof(Event)

extern const Event events[];
extern const unsigned count;
uint32_t review(const Event *rows, unsigned size);

#endif
