#include <stdio.h>
#include "lab.h"

int main(void)
{
    uint32_t result = review(events, count);
    unsigned selected = 0;
    for (unsigned i = 0; i < count; ++i) {
        if (result & ROW(i)) {
            ++selected;
#ifdef INSTRUCTOR
            printf("%u ", i + 1);
#endif
        }
    }
#ifdef INSTRUCTOR
    puts("");
#else
    printf("NACRE-04 / %u of %u observations selected\n", selected, count);
#endif
    return selected == 0;
}
