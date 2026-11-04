# ==============================================================================
# Makefile for OSSP Practicals (Operating Systems & Systems Programming)
# Course Code: 25CS2104E
# Contains exactly 12 Practicals corresponding to OSSP_Practical.docx
# ==============================================================================

CC      := gcc
CFLAGS  := -Wall -Wextra -O2 -g -D_GNU_SOURCE
LDFLAGS := -pthread

# Targets corresponding to the 12 practicals
TARGETS := practical01 \
           practical02 \
           practical03 \
           practical04 \
           practical05 \
           practical06 \
           practical07 \
           practical08 \
           practical09 \
           practical10 \
           practical11 \
           practical12

.PHONY: all clean run-all

all: $(TARGETS)

practical01: practical01.c
	$(CC) $(CFLAGS) $< -o $@

practical02: practical02.c
	$(CC) $(CFLAGS) $< -o $@

practical03: practical03.c
	$(CC) $(CFLAGS) $< -o $@

practical04: practical04.c
	$(CC) $(CFLAGS) $< -o $@

practical05: practical05.c
	$(CC) $(CFLAGS) $< -o $@

practical06: practical06.c
	$(CC) $(CFLAGS) $< -o $@

practical07: practical07.c
	$(CC) $(CFLAGS) $< -o $@

practical08: practical08.c
	$(CC) $(CFLAGS) $< -o $@

practical09: practical09.c
	$(CC) $(CFLAGS) $< -o $@

practical10: practical10.c
	$(CC) $(CFLAGS) $< -o $@

practical11: practical11.c
	$(CC) $(CFLAGS) $< $(LDFLAGS) -o $@

practical12: practical12.c
	$(CC) $(CFLAGS) $< $(LDFLAGS) -o $@

clean:
	rm -f $(TARGETS) *.o *.dat *.txt /tmp/ossp_*_fifo
