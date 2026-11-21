CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra
LDLIBS = -ljson-c

../build/static-analysis-native: analysis.c
	mkdir -p ../build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c11 $< $(LDFLAGS) $(LDLIBS) -o $@
