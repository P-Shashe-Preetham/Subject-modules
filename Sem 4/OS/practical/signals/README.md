# POSIX Signals in Linux

This folder contains programs from `SIGNALS.docx`.

## Programs

1. **`signal.c`** (SIGINT):
   - Catches `SIGINT` (Signal 2, triggered by `Ctrl+C`).
   - Runs in a loop; prints signal number when interrupted.

2. **`sigterm.c`** (SIGTERM):
   - Catches `SIGTERM` (Signal 15, default termination request).
   - Prints PID and waits; test with `kill -SIGTERM <PID>`.

3. **`sigchld.c`** (SIGCHLD):
   - Catches `SIGCHLD` (Signal 17), sent to parent when child terminates.
   - Reaps child using `wait(NULL)` to eliminate zombie process.

4. **`sigpipe.c`** (SIGPIPE):
   - Catches `SIGPIPE` (Signal 13), triggered when writing to a pipe whose reading end is closed.

5. **`sigsegv.c`** (SIGSEGV):
   - Catches `SIGSEGV` (Signal 11, Segmentation Fault) when accessing invalid memory (dereferencing `NULL` pointer).

## How to Compile & Run

```bash
# 1. SIGINT
gcc signal.c -o signal
./signal
# Press Ctrl+C while running

# 2. SIGTERM
gcc sigterm.c -o sigterm
./sigterm
# In another terminal: kill -SIGTERM <PID>

# 3. SIGCHLD
gcc sigchld.c -o sigchld
./sigchld

# 4. SIGPIPE
gcc sigpipe.c -o sigpipe
./sigpipe

# 5. SIGSEGV
gcc sigsegv.c -o sigsegv
./sigsegv
```
