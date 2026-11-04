# OSSP Practicals (Operating Systems & Systems Programming) - 25CS2104E

This directory contains the complete, production-grade source code for all **12 Practicals** prescribed in the course curriculum (`OSSP_Practical.docx`).

---

## Index of the 12 Practicals

| Practical | Source File | Core Topics & System Calls | Description |
|:---:|---|---|---|
| **01** | [`practical01.c`](file:///d:/College/OS/practical/ossp_practical/practical01.c) | `fork()`, `execvp()`, `wait()`, PID/PPID | User command execution with argument parsing and OS hardware abstraction report (`uname`, `lscpu`, `lsblk`, `ps`, `top`). |
| **02** | [`practical02.c`](file:///d:/College/OS/practical/ossp_practical/practical02.c) | `open()`, `read()`, `write()`, `close()` | Low-level file copying, user/kernel space (Ring 3 vs Ring 0) transition explanation, and `strace cat sample.txt` analysis. |
| **03** | [`practical03.c`](file:///d:/College/OS/practical/ossp_practical/practical03.c) | `fork()`, `/proc/<pid>/stat`, `ps` | Process hierarchy (PID/PPID) and real-time state transitions: Ready, Running (R), Waiting (S), Zombie (Z), and Terminated. |
| **04** | [`practical04.c`](file:///d:/College/OS/practical/ossp_practical/practical04.c) | `wait()`, `waitpid()`, `SIGCHLD`, `WNOHANG` | Multiple child process synchronization (deterministic vs non-deterministic) and zombie process creation & elimination. |
| **05** | [`practical05.c`](file:///d:/College/OS/practical/ossp_practical/practical05.c) | `pipe()`, `dup2()`, `execlp()` | Inter-Process Communication via anonymous pipes: Producer-Consumer throughput test and shell pipeline simulation (`ls -l \| grep ".c"`). |
| **06** | [`practical06.c`](file:///d:/College/OS/practical/ossp_practical/practical06.c) | `mkfifo()`, `sigaction()`, `SIGINT`, `SIGUSR1` | Client-Server bidirectional application using Named Pipes (FIFOs) and asynchronous event handling via POSIX signals. |
| **07** | [`practical07.c`](file:///d:/College/OS/practical/ossp_practical/practical07.c) | `/proc/self/maps`, `mmap()` | Memory layout analysis: Code, Initialized Data (.data), BSS, Heap, and Stack address segments, plus kernel virtual memory maps. |
| **08** | [`practical08.c`](file:///d:/College/OS/practical/ossp_practical/practical08.c) | `malloc()`, `calloc()`, `realloc()`, `free()` | Dynamic memory management, Valgrind leak checking, and Copy-on-Write (COW) physical memory page duplication analysis after `fork()`. |
| **09** | [`practical09.c`](file:///d:/College/OS/practical/ossp_practical/practical09.c) | `lseek()`, `dup()`, `dup2()`, `clock_gettime()` | Performance benchmark of low-level system calls vs buffered C standard I/O library (`fopen`/`fread`), and shell I/O redirection. |
| **10** | [`practical10.c`](file:///d:/College/OS/practical/ossp_practical/practical10.c) | `stat()`, `link()`, `symlink()`, `mmap()` | Inode structures, hard vs symbolic links, and zero-copy memory-mapped file reading and writing using `mmap()` and `msync()`. |
| **11** | [`practical11.c`](file:///d:/College/OS/practical/ossp_practical/practical11.c) | `pthread_create()`, `pthread_mutex_lock()` | Multithreaded counter demonstrating concurrent race conditions and data corruption vs mutual exclusion with POSIX mutex locks. |
| **12** | [`practical12.c`](file:///d:/College/OS/practical/ossp_practical/practical12.c) | `sem_t`, `sem_wait()`, `sem_post()`, Coffman | Bounded-buffer Producer-Consumer implementation using counting semaphores, and deadlock demonstration with prevention via resource ordering. |

---

## How to Build

All 12 practicals are compiled cleanly with strict `-Wall -Wextra` flags via the included `Makefile`:

```bash
# Build all 12 practical programs:
make

# Clean all binaries and generated files:
make clean
```

---

## How to Run Each Practical

```bash
# Practical 01: User Command Execution & Hardware Abstraction
./practical01

# Practical 02: File Copy via Syscalls & strace Analysis
./practical02 [source_file] [dest_file]

# Practical 03: Process States & Transitions
./practical03

# Practical 04: Process Synchronization & Zombie Elimination
./practical04

# Practical 05: Anonymous Pipes & Shell Pipeline
./practical05

# Practical 06: FIFO Client-Server & POSIX Signals
./practical06
./practical06 --signals

# Practical 07: Process Address Space & /proc/maps
./practical07

# Practical 08: Dynamic Memory & Copy-on-Write (COW)
./practical08
# To run Valgrind leak check:
valgrind --leak-check=full ./practical08

# Practical 09: File I/O Benchmark & Redirection
./practical09

# Practical 10: Inodes, Links, & Memory-Mapped I/O (mmap)
./practical10

# Practical 11: Multithreaded Race Conditions vs Mutex
./practical11

# Practical 12: Counting Semaphores & Deadlock Prevention
./practical12
```
