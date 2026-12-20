// Phase 192 : module de l'essai du chargeur (tests/test_zone192.py) : données, bss, pointeurs internes et externes.
// @flags -O4
extern "C" {
extern long ext192t_counter;                             // résident
static long twice(long x) { return 2 * x; }
static long (*const fp[2])(long) = { twice, 0 };
static long seen[8];                                     // bss
static long *const where = &seen[3];
long ext192t_value = 5;

long ext192t_mod_a(long x) {
    *where += x;
    ext192t_counter++;
    return fp[0](x) + ext192t_value;
}

long ext192t_mod_b(void) {
    return seen[3] + 100 * ext192t_counter;
}
}
