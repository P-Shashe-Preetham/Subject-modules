# Practical 3rd & 4th: Process Creation and Synchronization

This folder contains programs from `PRACTICAL 3rd & 4th.docx`.

## Programs

1. **`practical3_fork_states.c`**:
   - Demonstrates process creation using `fork()`.
   - Displays child and parent process IDs (`PID` and `PPID`) using `getpid()` and `getppid()`.
   - Child sleeps for 10 seconds while parent waits via `wait(NULL)`.

2. **`practical4_multiple_children.c`**:
   - Creates 3 child processes using a loop with `fork()`.
   - Each child prints its index and PID.
   - Parent synchronizes all 3 children using `wait(NULL)`.

3. **`practical4_waitpid.c`**:
   - Demonstrates specific process synchronization using `waitpid()`.

## Compilation & Execution

```bash
# Compile Practical 3
gcc practical3_fork_states.c -o practical3
./practical3

# Compile Practical 4 (wait)
gcc practical4_multiple_children.c -o practical4
./practical4

# Compile Practical 4 (waitpid)
gcc practical4_waitpid.c -o practical4_waitpid
./practical4_waitpid
```
