# Practical 6b (and 5b): Shell Pipeline and Signals

This folder contains programs from `Practical6b.docx`.

## Programs

1. **`practical5b.c`**:
   - Executes the equivalent of shell command `ls -l | grep ".c"` using `pipe()`, `fork()`, `dup2()`, and `execlp()`.
   - First child redirects its stdout to the write end of the pipe and runs `ls -l`.
   - Second child redirects its stdin from the read end of the pipe and runs `grep .c`.
   - Parent closes pipe descriptors and waits for both children with `wait(NULL)`.

2. **`practical6b.c`**:
   - Captures POSIX signals: `SIGINT` (Ctrl+C), `SIGTERM` (termination request), and `SIGUSR1` (user-defined signal 1).
   - Runs an infinite loop printing `Running...` every 3 seconds while waiting for signals.

## How to Run

### Practical 5b (Pipeline `ls -l | grep .c`):
```bash
gcc practical5b.c -o practical5b
./practical5b
```

### Practical 6b (Signals):
```bash
gcc practical6b.c -o practical6b
./practical6b
```
While running:
- Press `Ctrl+C` to trigger `SIGINT`.
- Open another terminal and send signals using the PID:
  ```bash
  # Find PID: ps -ef | grep practical6b
  kill -SIGUSR1 <PID>
  kill -SIGTERM <PID>
  ```
