// Optional fresh-process fast path for the reduced sign/interval analysis.
// Any unsupported instruction or state abandons the entire native result.
#include <ctype.h>
#include <json-c/json.h>
#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef struct json_object Json;
#define field json_object_object_get
#define item json_object_array_get_idx
#define count json_object_array_length
#define same(a, b) (strcmp((a), (b)) == 0)

static const char *str(Json *obj, const char *key) {
    Json *v = field(obj, key);
    return json_object_is_type(v, json_type_string) ? json_object_get_string(v) : "";
}

static int number(Json *obj, const char *key) {
    Json *v = field(obj, key);
    return json_object_is_type(v, json_type_int) ? json_object_get_int(v) : -1;
}

enum { LIMIT = 16, MAX_CODE = 128, MAX_CALLS = 16 };
enum Kind { UNSET, EXACT, TOP, NONZERO, OPAQUE, ARRAY, NIL };
typedef struct {
    enum Kind kind;
    int n;
    int origin;
} Value;
typedef struct {
    Value locals[LIMIT], stack[LIMIT];
    int sp;
} Frame;
typedef struct {
    Json *methods, *called[MAX_CALLS];
    int calls;
    bool ok, assertion, division, null_pointer, bounds, negative_size;
} Analysis;
typedef struct {
    Json *ops;
    Frame frames[MAX_CODE];
    bool seen[MAX_CODE];
} Method;

static Value val(enum Kind k, int n) { return (Value){k, n, -1}; }

// The native subset accepts only unambiguous static scalar signatures.
static char scalar(Json *type) {
    if (!type)
        return 'V';
    const char *name = json_object_is_type(type, json_type_string) ? json_object_get_string(type)
                                                                   : str(type, "base");
    return same(name, "int") ? 'I' : same(name, "boolean") ? 'Z' : '?';
}

static Json *lookup(Analysis *a, const char *name, const char *sig) {
    Json *found = NULL;
    for (size_t i = 0; i < count(a->methods); i++) {
        Json *m = item(a->methods, i);
        if (!same(str(m, "name"), name))
            continue;
        if (found)
            return NULL; // Python only supports unique method names.
        Json *params = field(m, "params"), *access = field(m, "access");
        if (!json_object_is_type(params, json_type_array) ||
            !json_object_is_type(access, json_type_array) || count(params) > LIMIT)
            return NULL;
        bool is_static = false;
        for (size_t j = 0; j < count(access); j++)
            if (same(json_object_get_string(item(access, j)), "static"))
                is_static = true;
        char desc[LIMIT + 4] = "(";
        int n = (int)count(params);
        for (int j = 0; j < n; j++)
            desc[j + 1] = scalar(field(item(params, j), "type"));
        desc[n + 1] = ')';
        desc[n + 2] = scalar(field(field(m, "returns"), "type"));
        if (!is_static || strchr(desc, '?') || !same(desc, sig))
            return NULL;
        found = m;
    }
    return found;
}

static bool run(Analysis *, Json *, Frame, const char *);

// Only the six integer comparison operators enter this function.
static bool compare(int x, int y, const char *op) {
    if (same(op, "eq"))
        return x == y;
    if (same(op, "ne"))
        return x != y;
    if (same(op, "lt"))
        return x < y;
    if (same(op, "le"))
        return x <= y;
    if (same(op, "gt"))
        return x > y;
    return x >= y;
}

static bool walk(Analysis *a, Method *m, int pc, Frame f, const char *owner) {
    while (pc >= 0 && pc < (int)count(m->ops)) {
        Json *ins = item(m->ops, pc);
        const char *op = str(ins, "opr");
        if (same(op, "return")) {
            a->ok = true;
            return true;
        }
        if (same(op, "new") && same(str(ins, "class"), "java/lang/AssertionError")) {
            a->assertion = true;
            return true;
        }
        // Identical states need no further work. Delegate joins and widening.
        if (m->seen[pc]) {
            Frame *prior = &m->frames[pc];
            // Opaque values and array references omit facts used by Python's join.
            for (int j = 0; j < LIMIT; j++)
                if (f.locals[j].kind == OPAQUE || f.locals[j].kind == ARRAY)
                    return false;
            for (int j = 0; j < f.sp; j++)
                if (f.stack[j].kind == OPAQUE || f.stack[j].kind == ARRAY)
                    return false;
            return prior->sp == f.sp && memcmp(prior->locals, f.locals, sizeof f.locals) == 0 &&
                   memcmp(prior->stack, f.stack, f.sp * sizeof(Value)) == 0;
        }
        m->seen[pc] = true;
        m->frames[pc++] = f;
        if (f.sp >= LIMIT)
            return false;
        Value *s = f.stack;
        int index = number(ins, "index");
        if (same(op, "push")) {
            Json *v = field(ins, "value");
            if (!v)
                s[f.sp++] = val(NIL, 0);
            else if (same(str(v, "type"), "integer"))
                s[f.sp++] = val(EXACT, number(v, "value"));
            else
                return false;
        } else if (same(op, "load") || same(op, "store")) {
            if (index < 0 || index >= LIMIT)
                return false;
            if (same(op, "load")) {
                if (!f.locals[index].kind)
                    return false;
                s[f.sp] = f.locals[index];
                s[f.sp++].origin = index;
            } else {
                if (!f.sp)
                    return false;
                f.locals[index] = s[--f.sp];
                f.locals[index].origin = -1;
                for (int j = 0; j < f.sp; j++)
                    if (s[j].origin == index)
                        s[j].origin = -1;
            }
        } else if (same(op, "get") && json_object_get_boolean(field(ins, "static")) &&
                   same(str(field(ins, "field"), "name"), "$assertionsDisabled")) {
            s[f.sp++] = val(EXACT, 0);
        } else if (same(op, "dup") && number(ins, "words") == 1 && f.sp) {
            s[f.sp] = s[f.sp - 1];
            f.sp++;
        } else if (same(op, "goto")) {
            pc = number(ins, "target");
        } else if (same(op, "cast") && f.sp && same(str(ins, "from"), "int")) {
            s[f.sp - 1].origin = -1; // Python preserves the value through a cast.
        } else if (same(op, "binary") && f.sp >= 2 && same(str(ins, "type"), "int")) {
            Value y = s[--f.sp], x = s[--f.sp], result = val(OPAQUE, 0);
            const char *oper = str(ins, "operant");
            long long n = 0;
            if (same(oper, "div")) {
                if (y.kind == TOP || (y.kind == EXACT && !y.n))
                    a->division = true;
                if (y.kind == EXACT && !y.n)
                    return true;
                if (y.kind != EXACT && y.kind != NONZERO && y.kind != TOP)
                    return false;
                if (y.kind == EXACT)
                    n = (long long)x.n / y.n;
            } else if (same(oper, "add"))
                n = (long long)x.n + y.n;
            else if (same(oper, "mul"))
                n = (long long)x.n * y.n;
            else if (same(oper, "sub")) {
                n = (long long)x.n - y.n;
                if (x.kind == TOP && y.kind == EXACT)
                    result = val(TOP, 0);
            } else
                return false;
            if (x.kind == EXACT && y.kind == EXACT) {
                if (n < INT_MIN || n > INT_MAX)
                    return false;
                result = val(EXACT, (int)n);
            }
            s[f.sp++] = result;
        } else if (same(op, "if") || same(op, "ifz")) {
            bool unary = same(op, "ifz");
            if (f.sp < (unary ? 1 : 2))
                return false;
            Value y = unary ? val(EXACT, 0) : s[--f.sp];
            Value x = s[--f.sp];
            const char *cmp = str(ins, "condition");
            if (!same(cmp, "eq") && !same(cmp, "ne") && !same(cmp, "lt") && !same(cmp, "le") &&
                !same(cmp, "gt") && !same(cmp, "ge"))
                return false;
            int target = number(ins, "target");
            if (x.kind == EXACT && y.kind == EXACT) {
                if (compare(x.n, y.n, cmp))
                    pc = target;
            } else if (x.kind == TOP && y.kind == EXACT) {
                Frame branch = f;
                if (x.origin >= 0) {
                    // If another stack slot aliases the local, Python refines it too.
                    for (int j = 0; j < f.sp; j++)
                        if (s[j].origin == x.origin)
                            return false;
                    Value yes = val(OPAQUE, 0), no = yes;
                    if (same(cmp, "eq") || same(cmp, "ne")) {
                        Value unequal = val(y.n == 0 ? NONZERO : OPAQUE, 0);
                        yes = same(cmp, "eq") ? y : unequal;
                        no = same(cmp, "eq") ? unequal : y;
                    }
                    branch.locals[x.origin] = yes;
                    f.locals[x.origin] = no;
                }
                if (!walk(a, m, target, branch, owner))
                    return false;
            } else
                return false;
        } else if (same(op, "newarray") && same(str(ins, "type"), "int") &&
                   number(ins, "dim") == 1 && f.sp && s[f.sp - 1].kind == EXACT) {
            int size = s[f.sp - 1].n;
            if (size < 0) {
                a->negative_size = true;
                return true;
            }
            s[f.sp - 1] = val(ARRAY, size);
        } else if (same(op, "arraylength") && f.sp) {
            Value ref = s[f.sp - 1];
            if (ref.kind == NIL) {
                a->null_pointer = true;
                return true;
            }
            if (ref.kind != ARRAY)
                return false;
            s[f.sp - 1] = val(EXACT, ref.n);
        } else if ((same(op, "array_store") || same(op, "array_load")) &&
                   same(str(ins, "type"), "int")) {
            bool store = same(op, "array_store");
            if (f.sp < (store ? 3 : 2))
                return false;
            if (store)
                f.sp--;
            Value idx = s[--f.sp], ref = s[--f.sp];
            if (ref.kind == NIL) {
                a->null_pointer = true;
                return true;
            }
            if (ref.kind != ARRAY || idx.kind != EXACT)
                return false;
            if (idx.n < 0 || idx.n >= ref.n) {
                if (!store)
                    return false; // Python emits an array-read diagnostic.
                a->bounds = true;
                return true;
            }
            if (!store)
                s[f.sp++] = val(OPAQUE, 0);
        } else if (same(op, "invoke") && same(str(ins, "access"), "static")) {
            Json *ref = field(ins, "method"), *args = field(ref, "args");
            if (!same(str(field(ref, "ref"), "name"), owner) || !args || count(args) > (size_t)f.sp)
                return false;
            int n = (int)count(args);
            char sig[LIMIT + 4] = "(";
            Frame callee = {0};
            f.sp -= n;
            for (int i = 0; i < n; i++) {
                sig[i + 1] = scalar(item(args, i));
                callee.locals[i] = s[f.sp + i];
                callee.locals[i].origin = -1;
            }
            sig[n + 1] = ')';
            sig[n + 2] = scalar(field(ref, "returns"));
            if (sig[n + 2] != 'V')
                return false;
            if (!run(a, lookup(a, str(ref, "name"), sig), callee, owner))
                return false;
        } else
            return false;
    }
    return false;
}

static bool run(Analysis *a, Json *method, Frame frame, const char *owner) {
    if (!method || a->calls == MAX_CALLS)
        return false;
    for (int i = 0; i < a->calls; i++)
        if (a->called[i] == method)
            return false;
    a->called[a->calls++] = method;
    Json *ops = field(field(method, "code"), "bytecode");
    if (!json_object_is_type(ops, json_type_array) || count(ops) > MAX_CODE)
        return false;
    Method *m = calloc(1, sizeof *m);
    if (!m)
        return false;
    m->ops = ops;
    bool success = walk(a, m, 0, frame, owner);
    free(m);
    return success;
}

static bool analyse(const char *id) {
    char path[1024], owner[512], name[256];
    const char *colon = strchr(id, ':');
    if (!colon || colon - id >= (int)sizeof owner)
        return false;
    memcpy(owner, id, colon - id);
    owner[colon - id] = 0;
    char *method = strrchr(owner, '.');
    if (!method || strlen(method + 1) >= sizeof name)
        return false;
    strcpy(name, method + 1);
    *method = 0;
    for (char *p = owner; *p; p++) {
        if (*p == '.')
            *p = '/';
        else if (!isalnum((unsigned char)*p) && *p != '_' && *p != '$')
            return false;
    }
    snprintf(path, sizeof path, "target/decompiled/%s.json", owner);
    Json *cl = json_object_from_file(path);
    if (!cl)
        return false;
    Analysis a = {.methods = field(cl, "methods")};
    Frame start = {0};
    Json *m = json_object_is_type(a.methods, json_type_array) ? lookup(&a, name, colon + 1) : NULL;
    if (m)
        for (size_t i = 0; i < count(field(m, "params")); i++)
            start.locals[i] = val(TOP, 0);
    bool done = same(str(cl, "name"), owner) && run(&a, m, start, owner);
    if (done) {
        bool any =
            a.ok || a.assertion || a.division || a.null_pointer || a.bounds || a.negative_size;
        const char *queries[] = {"*",  "assertion error", "divide by zero", "null pointer",
                                 "ok", "out of bounds"};
        bool results[] = {!any, a.assertion, a.division, a.null_pointer, a.ok, a.bounds};
        for (int i = 0; i < 6; i++)
            printf("%s;%s\n", queries[i], results[i] ? "maybe" : "no");
    }
    json_object_put(cl);
    return done;
}

int main(int argc, char **argv) {
    const char *domain = getenv("JPAMB_DOMAIN");
    if (argc == 2 &&
        (!domain || same(domain, "combined") || same(domain, "sign+interval") ||
         same(domain, "list") || same(domain, "sign+interval+list")) &&
        analyse(argv[1]))
        return 0;
    argv[0] = "static-analysis";
    execvp(argv[0], argv);
    perror("static-analysis");
    return 1;
}
