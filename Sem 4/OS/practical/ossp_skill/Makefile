# ==============================================================================
# Makefile for OSSP Skill Delivery Codes (Skills 01 - 24)
# Course: OSSP (Operating Systems And Systems Programming) - 25CS2104E
# ==============================================================================

CC = gcc
CFLAGS = -Wall -Wextra -pedantic -std=c11 -O2

# 24 Standalone Skill Executables
TARGETS = skill01 skill02 skill03 skill04 skill05 skill06 \
          skill07 skill08 skill09 skill10 skill11 skill12 \
          skill13 skill14 skill15 skill16 skill17 skill18 \
          skill19 skill20 skill21 skill22 skill23 skill24

all: $(TARGETS)

skill01: skill01.c
	$(CC) $(CFLAGS) $< -o $@

skill02: skill02.c
	$(CC) $(CFLAGS) $< -o $@

skill03: skill03.c
	$(CC) $(CFLAGS) $< -o $@

skill04: skill04.c
	$(CC) $(CFLAGS) $< -o $@

skill05: skill05.c
	$(CC) $(CFLAGS) $< -o $@

skill06: skill06.c
	$(CC) $(CFLAGS) $< -o $@

skill07: skill07.c
	$(CC) $(CFLAGS) $< -o $@

skill08: skill08.c
	$(CC) $(CFLAGS) $< -o $@

skill09: skill09.c
	$(CC) $(CFLAGS) $< -o $@

skill10: skill10.c
	$(CC) $(CFLAGS) $< -o $@

skill11: skill11.c
	$(CC) $(CFLAGS) $< -o $@

skill12: skill12.c
	$(CC) $(CFLAGS) $< -o $@

skill13: skill13.c
	$(CC) $(CFLAGS) $< -o $@

skill14: skill14.c
	$(CC) $(CFLAGS) $< -o $@

skill15: skill15.c
	$(CC) $(CFLAGS) $< -o $@

skill16: skill16.c
	$(CC) $(CFLAGS) $< -o $@

skill17: skill17.c
	$(CC) $(CFLAGS) $< -o $@

skill18: skill18.c
	$(CC) $(CFLAGS) $< -o $@

skill19: skill19.c
	$(CC) $(CFLAGS) $< -o $@

skill20: skill20.c
	$(CC) $(CFLAGS) $< -o $@

skill21: skill21.c
	$(CC) $(CFLAGS) $< -o $@

skill22: skill22.c
	$(CC) $(CFLAGS) $< -o $@

skill23: skill23.c
	$(CC) $(CFLAGS) $< -o $@

skill24: skill24.c
	$(CC) $(CFLAGS) $< -o $@

clean:
	rm -f $(TARGETS) *.o *.txt *.log

test: all
	@for target in $(TARGETS); do \
		echo "========================================"; \
		echo "Testing $$target..."; \
		./$$target || exit 1; \
	done
	@echo "All 24 skill programs passed successfully!"

.PHONY: all clean test
