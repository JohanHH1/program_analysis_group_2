CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra
LDLIBS = -ljson-c

.PHONY: all
all: ../build/static-analysis-native ../build/static-analysis-c

../build/static-analysis-native: analysis.c
	mkdir -p ../build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c11 $< $(LDFLAGS) $(LDLIBS) -o $@

../build/static-analysis-c: standalone.c domain.c domain.h
	mkdir -p ../build
	$(CC) $(CPPFLAGS) $(CFLAGS) -D_POSIX_C_SOURCE=200809L -std=c11 standalone.c domain.c $(LDFLAGS) $(LDLIBS) -lm -o $@
