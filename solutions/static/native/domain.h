#pragma once
#include <math.h>
#include <stdbool.h>

typedef struct {
    double lo, hi;
} Range;
typedef struct {
    Range r;
    unsigned signs;
} Scalar;
enum Mode { CONSTANT, SIGN, INTERVAL, PRODUCT };
enum Condition { EQ, NE, LT, GE, LE, GT };
extern enum Mode mode;
extern bool lists;
extern const Range all, empty;
Range hull(Range a, Range b);
Range intersect(Range a, Range b);
Range widening(Range a, Range b);
Scalar scalar(Range r, unsigned signs);
Scalar join(Scalar a, Scalar b, bool widen);
Scalar assume(Scalar a, Scalar b, enum Condition c);
Scalar arithmetic(Scalar a, Scalar b, const char *op);
Scalar reference(void);
