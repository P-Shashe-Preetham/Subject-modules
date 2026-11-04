# Practical 1 & 2: Process Control, System Calls, and System Inspection

This directory contains programs and scripts covering **Practical 1 & 2** from `practical -1& 2.docx`.

## Contents

1. **`p1_command_exec.c`**:
   - Demonstrates process creation and program execution using `fork()`, `execlp()`, and `wait()`.
   - Displays Child PID, Parent PID, and ensures the parent synchronizes and waits for child termination.
   - Recommended test commands: `uname`, `lscpu`, `lsblk`, `ps`, `date`, `whoami`.

2. **`p2_file_copy.c`**:
   - Demonstrates low-level Unix file I/O using the system calls:
     - `open()`: Requests file descriptor from the OS kernel.
     - `read()`: Copies chunks from kernel disk cache to user-space buffer.
     - `write()`: Transfers bytes from user buffer to destination file descriptor.
     - `close()`: Releases kernel file table descriptors.
   - Includes custom input file `input.txt` and writes to `output.txt`.

3. **`sys_info_commands.sh`**:
   - A helper script demonstrating the 5 requested terminal commands:
     - `uname`: Operating system and Linux kernel release.
     - `lscpu`: CPU architecture, cores, sockets, caches, threads.
     - `lsblk`: Storage block devices, mount points, partition trees.
     - `ps`: Active process table snapshot with PIDs and states.
     - `top`: Real-time interactive CPU, memory, and task manager.

---

## Compilation & Execution

```bash
# Practical 1: Command Execution
gcc p1_command_exec.c -o p1_command_exec
./p1_command_exec

# Practical 2: File Copy
gcc p2_file_copy.c -o p2_file_copy
./p2_file_copy input.txt output.txt
cat output.txt

# Run System Info Script
bash sys_info_commands.sh
```
