// Standalone worklist analysis over JPAMB's decompiled JVM instructions.
#include "domain.h"
#include <ctype.h>
#include <json-c/json.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/utsname.h>

typedef json_object Json;
#define field json_object_object_get
#define item json_object_array_get_idx
#define eq(a, b) (!strcmp(a, b))
static void fail(const char *s) {
    fprintf(stderr, "static-analysis-c: %s\n", s);
    exit(2);
}
static int size(Json *a) {
    if (!json_object_is_type(a, json_type_array))
        fail("expected JSON array");
    return json_object_array_length(a);
}
static const char *str(Json *a, const char *k) {
    Json *v = field(a, k);
    return json_object_is_type(v, json_type_string) ? json_object_get_string(v) : "";
}
static int num(Json *a, const char *k) {
    Json *v = field(a, k);
    if (!json_object_is_type(v, json_type_int))
        fail(k);
    return json_object_get_int(v);
}
static void *alloc(size_t n) {
    void *p = calloc(1, n);
    if (!p)
        fail("out of memory");
    return p;
}

enum { SLOTS = 96, SITES = 24, ITEMS = 64 };
#define UNKNOWN (~0u)
typedef struct {
    Scalar s;
    unsigned refs;
    int origin;
    Scalar length;
} Value;
typedef struct {
    Range length, element, items[ITEMS];
    int slots;
} Array;
typedef struct {
    Value locals[SLOTS], stack[SLOTS];
    int sp;
    unsigned sites;
    Array heap[SITES];
} Frame;
typedef struct Method Method;
typedef struct Node {
    Method *m;
    int pc, site;
    unsigned back_edges;
    bool found_bounds;
    Range index, length;
    Frame *in;
    struct Node *next;
    bool pending;
} Node;
struct Method {
    char *id, *owner;
    Json *cl, *ops;
    int n, params, locals;
    Node *nodes;
    Method *next;
};
static Method *methods;
static Node *first, *last;
static int sites;
static bool outcomes[7];
enum { DIVERGE, ASSERT, DIVIDE, NUL, OK, BOUNDS, NEGATIVE };
static Value value(Scalar s) { return (Value){s, s.r.hi <= 0 ? 0 : UNKNOWN, -1, {empty, 0}}; }
static Value integer(double n) { return value(scalar((Range){n, n}, 7)); }
static Value top(void) { return value(scalar(all, 7)); }
static bool identical(Range a, Range b) { return a.lo == b.lo && a.hi == b.hi; }
static bool equal_scalar(Scalar a, Scalar b) { return a.signs == b.signs && identical(a.r, b.r); }
static Range merge_range(Range a, Range b, bool w) {
    return w ? widening(a, hull(a, b)) : hull(a, b);
}
static Array array(Range length, Range element) {
    Array a = {.length = length, .element = element};
    if (length.lo == length.hi && length.lo >= 0 && length.lo <= ITEMS)
        a.slots = (int)length.lo;
    for (int i = 0; i < a.slots; i++)
        a.items[i] = element;
    if (length.hi == 0)
        a.element = empty;
    return a;
}
static bool merge_array(Array *a, const Array *b, bool w) {
    Array r = array(merge_range(a->length, b->length, w), merge_range(a->element, b->element, w));
    if (r.slots && r.slots == a->slots && r.slots == b->slots)
        for (int i = 0; i < r.slots; i++)
            r.items[i] = merge_range(a->items[i], b->items[i], w);
    bool changed =
        !identical(a->length, r.length) || !identical(a->element, r.element) || a->slots != r.slots;
    for (int i = 0; i < r.slots; i++)
        changed |= !identical(a->items[i], r.items[i]);
    *a = r;
    return changed;
}
static bool merge_value(Value *a, Value b, bool w) {
    Value r = *a;
    r.s = join(a->s, b.s, w);
    r.refs = !a->s.signs ? b.refs : !b.s.signs ? a->refs : a->refs | b.refs;
    if (a->origin != b.origin)
        r.origin = -1;
    r.length =
        a->length.signs && b.length.signs ? join(a->length, b.length, false) : (Scalar){empty, 0};
    bool changed = !equal_scalar(r.s, a->s) || r.refs != a->refs || r.origin != a->origin ||
                   !equal_scalar(r.length, a->length);
    *a = r;
    return changed;
}
static void emit(Method *m, int pc, const Frame *f, bool back) {
    if (pc < 0 || pc >= m->n)
        fail("invalid target");
    Node *n = &m->nodes[pc];
    bool changed = false;
    if (!n->in) {
        n->in = alloc(sizeof(Frame));
        *n->in = *f;
        changed = true;
    } else {
        Frame *old = n->in;
        // The Python interval-only loop can ascend indefinitely. Allow 16
        // ordinary back-edge joins before dropping expanding bounds.
        bool w = back && (lists || (++n->back_edges > 16 && mode != SIGN));
        if (old->sp != f->sp)
            fail("incompatible stack heights");
        for (int i = 0; i < m->locals; i++)
            changed |= merge_value(&old->locals[i], f->locals[i], w);
        for (int i = 0; i < f->sp; i++)
            changed |= merge_value(&old->stack[i], f->stack[i], w);
        for (int i = 0; i < sites; i++)
            if (f->sites & (1u << i)) {
                if (old->sites & (1u << i))
                    changed |= merge_array(&old->heap[i], &f->heap[i], w);
                else {
                    old->heap[i] = f->heap[i];
                    changed = true;
                }
            }
        old->sites |= f->sites;
    }
    if (changed && !n->pending) {
        n->pending = true;
        n->next = NULL;
        if (last)
            last->next = n;
        else
            first = n;
        last = n;
    }
}
static void append(char *dest, size_t cap, const char *s) {
    if (strlen(s) >= cap - strlen(dest))
        fail("descriptor too long");
    strcat(dest, s);
}
static void descriptor(Json *t, char *dst, size_t cap) {
    const char *base =
        json_object_is_type(t, json_type_string) ? json_object_get_string(t) : str(t, "base");
    const char *names[] = {"boolean", "byte", "char", "short", "int", "long", "float", "double"};
    if (!t) {
        append(dst, cap, "V");
        return;
    }
    for (int i = 0; i < 8; i++)
        if (eq(base, names[i])) {
            append(dst, cap, (char[]){"ZBCSIJFD"[i], 0});
            return;
        }
    if (eq(str(t, "kind"), "array")) {
        append(dst, cap, "[");
        descriptor(field(t, "type"), dst, cap);
        return;
    }
    if (eq(str(t, "kind"), "class")) {
        append(dst, cap, "L");
        append(dst, cap, str(t, "name"));
        append(dst, cap, ";");
        return;
    }
    fail("unsupported descriptor");
}
static Method *method(const char *owner, const char *name, const char *sig) {
    char id[2048] = "";
    append(id, sizeof id, owner);
    append(id, sizeof id, ".");
    append(id, sizeof id, name);
    append(id, sizeof id, ":");
    append(id, sizeof id, sig);
    for (Method *m = methods; m; m = m->next)
        if (eq(m->id, id))
            return m;
    char path[2048];
    if (strstr(owner, "..") || *owner == '/' ||
        snprintf(path, sizeof path, "target/decompiled/%s.json", owner) >= (int)sizeof path)
        fail("invalid class path");
    Json *cl = json_object_from_file(path);
    if (!cl)
        fail(path);
    Json *ms = field(cl, "methods");
    for (int i = 0; i < size(ms); i++) {
        Json *j = item(ms, i);
        if (!eq(str(j, "name"), name))
            continue;
        char d[1024] = "(";
        Json *params = field(j, "params");
        for (int k = 0; k < size(params); k++)
            descriptor(field(item(params, k), "type"), d, sizeof d);
        append(d, sizeof d, ")");
        descriptor(field(field(j, "returns"), "type"), d, sizeof d);
        if (!eq(d, sig))
            continue;
        Method *m = alloc(sizeof *m);
        m->id = strdup(id);
        m->owner = strdup(owner);
        m->cl = cl;
        m->params = size(params);
        Json *code = field(j, "code");
        m->locals = num(code, "max_locals");
        m->ops = field(code, "bytecode");
        m->n = size(m->ops);
        if (m->locals > SLOTS || m->params > m->locals || num(code, "max_stack") > SLOTS)
            fail("native frame limit");
        m->nodes = alloc(sizeof(Node) * m->n);
        for (int k = 0; k < m->n; k++)
            m->nodes[k] = (Node){.m = m, .pc = k, .site = -1};
        m->next = methods;
        return methods = m;
    }
    fail(id);
    return NULL;
}
static void push(Frame *f, Value x) {
    if (f->sp >= SLOTS)
        fail("stack overflow");
    f->stack[f->sp++] = x;
}
static Value pop(Frame *f) {
    if (!f->sp)
        fail("stack underflow");
    return f->stack[--f->sp];
}
static void store(Frame *f, int idx, Value v) {
    for (int i = 0; i < f->sp; i++)
        if (f->stack[i].origin == idx)
            f->stack[i].origin = -1;
    v.origin = -1;
    f->locals[idx] = v;
}
static bool refine(Frame *f, Value original, Scalar narrowed) {
    if (!narrowed.signs)
        return false;
    if (original.origin >= 0) {
        Value *v = &f->locals[original.origin];
        v->s = narrowed;
        if (narrowed.r.hi <= 0)
            v->refs = 0;
        for (int i = 0; i < f->sp; i++)
            if (f->stack[i].origin == original.origin)
                f->stack[i] = *v, f->stack[i].origin = original.origin;
    }
    return true;
}
static void branch(Node *n, Frame *f, Value a, Value b, enum Condition c, int target) {
    static const enum Condition reverse[] = {EQ, NE, GT, LE, GE, LT};
    if (a.origin >= 0 && a.origin == b.origin && (c == NE || c == LT || c == GT))
        return;
    Scalar x = assume(a.s, b.s, c), y = assume(b.s, x, reverse[c]);
    if (refine(f, a, x) && refine(f, b, y))
        emit(n->m, target, f, target <= n->pc);
}
static Array summary(const Frame *f, Value ref) {
    Array r = array((Range){0, INFINITY}, all);
    if (ref.refs == UNKNOWN || !ref.refs)
        return r;
    bool seen = false;
    for (int i = 0; i < sites; i++)
        if (ref.refs & (1u << i)) {
            if (!(f->sites & (1u << i)))
                return array((Range){0, INFINITY}, all);
            if (seen)
                merge_array(&r, &f->heap[i], false);
            else
                r = f->heap[i];
            seen = true;
        }
    return r;
}
static void array_access(Node *n, Frame *f, const char *op, const char *type) {
    bool write = eq(op, "array_store"), len = eq(op, "arraylength");
    Value v = write ? pop(f) : top(), idx = len ? integer(0) : pop(f), ref = pop(f);
    if (ref.s.signs & 2)
        outcomes[NUL] = true;
    if (!(ref.s.signs & 4))
        return;
    Array a = summary(f, ref);
    Scalar length = ref.length.signs ? ref.length : scalar((Range){0, INFINITY}, 6);
    if (lists && ref.refs && ref.refs != UNKNOWN)
        length = scalar(a.length, 7);
    if (len) {
        push(f, value(length));
        emit(n->m, n->pc + 1, f, false);
        return;
    }
    if (!idx.s.signs || !v.s.signs)
        return;
    Range bounds = lists ? a.length : length.r;
    Range valid = intersect(idx.s.r, (Range){0, bounds.hi - 1});
    bool may_fail = lists ? idx.s.r.lo < 0 || idx.s.r.hi >= bounds.lo
                          : (idx.s.signs & 1) || assume(idx.s, length, GE).signs;
    bool may_succeed = lists ? valid.lo <= valid.hi
                             : (idx.s.signs & 6) && assume(idx.s, length, LT).signs;
    if (may_fail) {
        outcomes[BOUNDS] = true;
        if (!write) {
            n->found_bounds = true;
            n->index = idx.s.r;
            n->length = bounds;
        }
    }
    if (!may_succeed)
        return;
    if (!write) {
        Range r = lists ? a.element : all;
        if (lists && a.slots) {
            r = empty;
            for (int i = 0; i < a.slots; i++)
                if (i >= valid.lo && i <= valid.hi)
                    r = hull(r, a.items[i]);
        }
        push(f, value(scalar(r, 7)));
    } else if (lists) {
        Range r = v.s.r;
        if (eq(type, "char") && (r.lo < 0 || r.hi > 65535))
            r = (Range){0, 65535};
        for (int k = 0; k < sites; k++)
            if ((f->sites & ref.refs) & (1u << k)) {
                Array *dst = &f->heap[k];
                Range ix = intersect(idx.s.r, (Range){0, dst->length.hi - 1});
                if (ix.lo > ix.hi)
                    continue;
                dst->element = hull(dst->element, r);
                for (int i = 0; i < dst->slots; i++)
                    if (i >= ix.lo && i <= ix.hi)
                        dst->items[i] = hull(dst->items[i], r);
            }
    }
    emit(n->m, n->pc + 1, f, false);
}
static Frame initial(Method *m) {
    Frame f = {0};
    for (int i = 0; i < m->locals; i++)
        f.locals[i] = i < m->params ? top() : value(scalar(empty, 0));
    return f;
}
static void call(Node *n, Json *ins, Frame *f) {
    Json *r = field(ins, "method"), *args = field(r, "args");
    int argc = size(args);
    bool virt = eq(str(ins, "access"), "virtual");
    if (!virt && !eq(str(ins, "access"), "static"))
        fail("unsupported invocation");
    if (f->sp < argc + virt)
        fail("missing call arguments");
    f->sp -= argc;
    char ret[512] = "";
    descriptor(field(r, "returns"), ret, sizeof ret);
    if (!virt) {
        char sig[1024] = "(";
        for (int i = 0; i < argc; i++)
            descriptor(item(args, i), sig, sizeof sig);
        append(sig, sizeof sig, ")");
        append(sig, sizeof sig, ret);
        Method *callee = method(str(field(r, "ref"), "name"), str(r, "name"), sig);
        Frame entry = initial(callee);
        entry.sites = f->sites;
        memcpy(entry.heap, f->heap, sizeof entry.heap);
        for (int i = 0; i < argc; i++) {
            entry.locals[i] = f->stack[f->sp + i];
            entry.locals[i].origin = -1;
        }
        emit(callee, 0, &entry, false);
        if (!eq(ret, "V") && !eq(ret, "I"))
            return;
    } else {
        Value recv = pop(f);
        if (recv.s.signs & 2)
            outcomes[NUL] = true;
        if (!(recv.s.signs & 4))
            return;
    }
    for (int i = 0; i < sites; i++)
        if (f->sites & (1u << i))
            f->heap[i] = array(f->heap[i].length, all);
    if (!eq(ret, "V"))
        push(f, eq(ret, "I") ? top() : value(scalar((Range){0, INFINITY}, 6)));
    emit(n->m, n->pc + 1, f, false);
}
static void step(Node *n) {
    Frame f = *n->in;
    Method *m = n->m;
    int pc = n->pc;
    Json *ins = item(m->ops, pc);
    const char *op = str(ins, "opr"), *type = str(ins, "type");
    if (eq(op, "return")) {
        outcomes[OK] = true;
        return;
    }
    if (eq(op, "new") && eq(str(ins, "class"), "java/lang/AssertionError")) {
        outcomes[ASSERT] = true;
        return;
    }
    if (eq(op, "push")) {
        Json *v = field(ins, "value");
        if (!v)
            push(&f, integer(0));
        else if (eq(str(v, "type"), "integer"))
            push(&f, integer(num(v, "value")));
        else if (eq(str(v, "type"), "string"))
            push(&f, value(reference()));
        else
            fail("unsupported literal");
    } else if (eq(op, "load") || eq(op, "store") || eq(op, "incr")) {
        int i = num(ins, "index");
        if (i < 0 || i >= m->locals)
            fail("invalid local");
        if (eq(op, "load")) {
            Value v = f.locals[i];
            v.origin = i;
            push(&f, v);
        } else if (eq(op, "store"))
            store(&f, i, pop(&f));
        else
            store(&f, i, value(arithmetic(f.locals[i].s, integer(num(ins, "amount")).s, "add")));
    } else if (eq(op, "binary") || eq(op, "negate")) {
        Value y = pop(&f), x = eq(op, "negate") ? integer(0) : pop(&f);
        const char *oper = eq(op, "negate") ? "sub" : str(ins, "operant");
        if ((eq(oper, "div") || eq(oper, "rem")) && (y.s.signs & 2) && x.s.signs)
            outcomes[DIVIDE] = true;
        Scalar z = arithmetic(x.s, y.s, oper);
        if (!z.signs)
            return;
        push(&f, value(z));
    } else if (eq(op, "get") && json_object_get_boolean(field(ins, "static")) &&
               eq(str(field(ins, "field"), "name"), "$assertionsDisabled"))
        push(&f, integer(0));
    else if (eq(op, "cast"))
        push(&f, value(pop(&f).s));
    else if (eq(op, "dup") && num(ins, "words") == 1) {
        Value x = pop(&f);
        push(&f, x);
        push(&f, x);
    } else if (eq(op, "goto")) {
        int t = num(ins, "target");
        emit(m, t, &f, t <= pc);
        return;
    } else if (eq(op, "if") || eq(op, "ifz")) {
        Value b = eq(op, "ifz") ? integer(0) : pop(&f), a = pop(&f);
        const char *names[] = {"eq", "ne", "lt", "ge", "le", "gt"};
        int c = 0;
        while (c < 6 && !eq(names[c], str(ins, "condition")))
            c++;
        if (c == 6)
            fail("unknown comparison");
        Frame taken = f;
        branch(n, &f, a, b, c ^ 1, pc + 1);
        branch(n, &taken, a, b, c, num(ins, "target"));
        return;
    } else if (eq(op, "newarray") && num(ins, "dim") == 1 &&
               (eq(type, "int") || (lists && eq(type, "char")))) {
        Value k = pop(&f);
        if (k.s.signs & 1)
            outcomes[NEGATIVE] = true;
        if (!(k.s.signs & 6))
            return;
        Scalar len = assume(k.s, integer(0).s, GE);
        Value ref = value(reference());
        ref.length = len;
        if (lists) {
            if (n->site < 0) {
                if (sites == SITES)
                    fail("allocation-site limit");
                n->site = sites++;
            }
            unsigned bit = 1u << n->site;
            Array a = array(intersect(len.r, (Range){0, INFINITY}), (Range){0, 0});
            if (f.sites & bit)
                merge_array(&f.heap[n->site], &a, false);
            else
                f.heap[n->site] = a;
            f.sites |= bit;
            ref.refs = bit;
        }
        push(&f, ref);
    } else if (eq(op, "arraylength") || ((eq(op, "array_load") || eq(op, "array_store")) &&
                                         (eq(type, "int") || eq(type, "char")))) {
        array_access(n, &f, op, type);
        return;
    } else if (eq(op, "invoke")) {
        call(n, ins, &f);
        return;
    } else
        fail(op);
    emit(m, pc + 1, &f, false);
}
int main(int argc, char **argv) {
    const char *d = getenv("JPAMB_DOMAIN");
    if (!d)
        d = "combined";
    const char *selectors[] = {"sign",          "interval",  "combined",
                               "sign+interval", "list-only", "sign+list",
                               "interval+list", "list",      "sign+interval+list"};
    enum Mode modes[] = {SIGN, INTERVAL, PRODUCT, PRODUCT, CONSTANT,
                         SIGN, INTERVAL, PRODUCT, PRODUCT};
    const char *tags[] = {"SignSet",      "Interval",         "SignInterval",
                          "SignInterval", "ListOnly",         "SignList",
                          "IntervalList", "SignIntervalList", "SignIntervalList"};
    int i = 0;
    while (i < 9 && strcasecmp(d, selectors[i]))
        i++;
    if (i == 9)
        fail("unknown JPAMB_DOMAIN");
    mode = modes[i];
    lists = i >= 4;
    if (argc != 2)
        fail("expected info or a method descriptor");
    if (eq(argv[1], "info")) {
        struct utsname u;
        if (uname(&u))
            fail("uname");
        printf("static-c\n1.0\nsuper duper cool gruppen\nstatic,c,%s\n%s %s %s\n", tags[i],
               u.sysname, u.release, u.machine);
        return 0;
    }
    char *id = strdup(argv[1]), *colon = strchr(id, ':');
    if (!colon)
        fail("missing descriptor");
    *colon++ = 0;
    char *name = strrchr(id, '.');
    if (!name)
        fail("missing class");
    *name++ = 0;
    for (char *p = id; *p; p++)
        if (*p == '.')
            *p = '/';
    Method *m = method(id, name, colon);
    Frame f = initial(m);
    emit(m, 0, &f, false);
    unsigned steps = 0;
    while (first) {
        if (++steps > 1000000)
            fail("worklist limit exceeded");
        Node *n = first;
        first = first->next;
        if (!first)
            last = NULL;
        n->pending = false;
        step(n);
    }
    outcomes[DIVERGE] = !(outcomes[ASSERT] || outcomes[DIVIDE] || outcomes[NUL] || outcomes[OK] ||
                          outcomes[BOUNDS] || outcomes[NEGATIVE]);
    const char *queries[] = {"*",  "assertion error", "divide by zero", "null pointer",
                             "ok", "out of bounds"};
    for (int k = 0; k < 6; k++)
        printf("%s;%s\n", queries[k], outcomes[k] ? "maybe" : "no");
    while (methods) {
        Method *next = methods->next;
        for (int k = 0; k < methods->n; k++) {
            Node *n = &methods->nodes[k];
            if (n->found_bounds) {
                fprintf(stderr,
                        "Possible array-read bounds error at %s instruction %d: index=[%g,%g], "
                        "length=[%g,%g]\n",
                        methods->id, k, n->index.lo, n->index.hi, n->length.lo, n->length.hi);
                if (eq(methods->id, "jpamb/cases/Arrays.unsafeExample:(I)I") &&
                    n->length.lo == n->length.hi && n->length.lo >= 0 &&
                    n->length.lo <= 2147483647) {
                    int len = (int)n->length.lo;
                    fprintf(stderr, "Candidate boundary inputs (not executed): [-1, 0");
                    if (len > 1)
                        fprintf(stderr, ", %d", len - 1);
                    if (len > 0)
                        fprintf(stderr, ", %d", len);
                    fprintf(stderr, "]\n");
                }
            }
            free(n->in);
        }
        json_object_put(methods->cl);
        free(methods->nodes);
        free(methods->owner);
        free(methods->id);
        free(methods);
        methods = next;
    }
    free(id);
    return 0;
}
