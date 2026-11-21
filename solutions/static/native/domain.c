#include "domain.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum Mode mode;
bool lists;
const Range all = {-INFINITY, INFINITY}, empty = {1, 0};
Range hull(Range a, Range b) {
    if (a.lo > a.hi)
        return b;
    if (b.lo > b.hi)
        return a;
    return (Range){fmin(a.lo, b.lo), fmax(a.hi, b.hi)};
}
Range intersect(Range a, Range b) { return (Range){fmax(a.lo, b.lo), fmin(a.hi, b.hi)}; }
Range widening(Range a, Range b) {
    if (a.lo > a.hi)
        return b;
    return (Range){b.lo < a.lo ? -INFINITY : a.lo, b.hi > a.hi ? INFINITY : a.hi};
}
static unsigned signs(Range r) {
    return r.lo > r.hi ? 0 : (r.lo < 0) | ((r.lo <= 0 && r.hi >= 0) << 1) | ((r.hi > 0) << 2);
}
static Range sign_range(unsigned s) {
    if (!s)
        return empty;
    return (Range){s & 1 ? -INFINITY : s & 2 ? 0 : 1, s & 4 ? INFINITY : s & 2 ? 0 : -1};
}
Scalar scalar(Range r, unsigned s) {
    if (mode == INTERVAL || mode == CONSTANT)
        s = signs(r);
    s &= signs(r);
    if (!s)
        return (Scalar){empty, 0};
    if (mode == SIGN)
        r = sign_range(s);
    if (mode == PRODUCT)
        r = intersect(r, sign_range(s));
    if (mode == CONSTANT && r.lo != r.hi)
        return (Scalar){all, 7};
    return (Scalar){r, s};
}
Scalar reference(void) { return (Scalar){{1, INFINITY}, 4}; }
Scalar join(Scalar a, Scalar b, bool widen) {
    if (!a.signs)
        return b;
    if (!b.signs)
        return a;
    if (mode == CONSTANT && a.r.lo == b.r.lo && a.r.hi == b.r.hi)
        return a;
    Range r = hull(a.r, b.r);
    return scalar(widen ? widening(a.r, r) : r, a.signs | b.signs);
}
static Range narrow(Range a, Range b, enum Condition c) {
    if (a.lo > a.hi || b.lo > b.hi)
        return empty;
    switch (c) {
    case EQ:
        return intersect(a, b);
    case NE:
        if (b.lo == b.hi) {
            if (a.lo == b.lo)
                a.lo++;
            if (a.hi == b.lo)
                a.hi--;
        }
        break;
    case LT:
        a.hi = fmin(a.hi, b.hi - 1);
        break;
    case LE:
        a.hi = fmin(a.hi, b.hi);
        break;
    case GT:
        a.lo = fmax(a.lo, b.lo + 1);
        break;
    case GE:
        a.lo = fmax(a.lo, b.lo);
        break;
    }
    return a;
}
Scalar assume(Scalar a, Scalar b, enum Condition c) {
    Range r = narrow(a.r, b.r, c);
    unsigned s = 0;
    for (unsigned x = 1; x <= 4; x *= 2)
        if (a.signs & x)
            for (unsigned y = 1; y <= 4; y *= 2)
                if (b.signs & y) {
                    Range possible = narrow(sign_range(x), sign_range(y), c);
                    if (possible.lo <= possible.hi)
                        s |= x;
                }
    if (mode == CONSTANT && r.lo <= r.hi && a.signs != 7)
        return a;
    return scalar(r, s);
}
static double product(double a, double b) { return a == 0 || b == 0 ? 0 : a * b; }
static Range operation(Range a, Range b, const char *op) {
    if (a.lo > a.hi || b.lo > b.hi)
        return empty;
    if (!strcmp(op, "add"))
        return (Range){a.lo + b.lo, a.hi + b.hi};
    if (!strcmp(op, "sub"))
        return (Range){a.lo - b.hi, a.hi - b.lo};
    if (!strcmp(op, "mul")) {
        double p[] = {product(a.lo, b.lo), product(a.lo, b.hi), product(a.hi, b.lo),
                      product(a.hi, b.hi)};
        Range r = empty;
        for (int i = 0; i < 4; i++)
            r = hull(r, (Range){p[i], p[i]});
        return r;
    }
    if (b.lo == 0 && b.hi == 0)
        return empty;
    if (!strcmp(op, "rem")) {
        if (mode == CONSTANT && a.lo == a.hi && b.lo == b.hi) {
            double v = fmod(a.lo, b.lo);
            return (Range){v, v};
        }
        double bound = fmax(fabs(b.lo), fabs(b.hi)) - 1;
        return (Range){a.lo >= 0 ? 0 : -bound, a.hi <= 0 ? 0 : bound};
    }
    if (strcmp(op, "div")) {
        fprintf(stderr, "Unsupported arithmetic: %s\n", op);
        exit(2);
    }
    if (!isfinite(a.lo) || !isfinite(a.hi) || !isfinite(b.lo) || !isfinite(b.hi))
        return all;
    double ds[] = {b.lo, b.hi, -1, 1};
    Range r = empty;
    for (int i = 0; i < 4; i++)
        if (ds[i] && ds[i] >= b.lo && ds[i] <= b.hi) {
            double x = trunc(a.lo / ds[i]), y = trunc(a.hi / ds[i]);
            r = hull(r, (Range){fmin(x, y), fmax(x, y)});
        }
    return r;
}
Scalar arithmetic(Scalar a, Scalar b, const char *op) {
    Range r = operation(a.r, b.r, op);
    unsigned s = 0;
    for (unsigned x = 1; x <= 4; x *= 2)
        if (a.signs & x)
            for (unsigned y = 1; y <= 4; y *= 2)
                if (b.signs & y) {
                    if (!strcmp(op, "div")) {
                        if (y != 2)
                            s |= x == 2 ? 2 : x == y ? 6 : 3;
                    } else if (!strcmp(op, "rem")) {
                        if (y != 2)
                            s |= x | 2;
                    } else
                        s |= signs(operation(sign_range(x), sign_range(y), op));
                }
    if (mode != SIGN &&
        ((isfinite(r.lo) && fabs(r.lo) >= 0x1p52) || (isfinite(r.hi) && fabs(r.hi) >= 0x1p52))) {
        fputs("Native integer precision exceeded\n", stderr);
        exit(2);
    }
    return scalar(r, s);
}
