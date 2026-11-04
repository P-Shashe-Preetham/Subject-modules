# OSSP Skill Delivery Concepts — Standalone Programs (Skills 01 – 24)

**Course:** Operating Systems and Systems Programming (25CS2104E)  
**Document:** `OSSP_Skill.docx`  
**Architecture:** 24 Standalone, Clean, Self-Contained C Programs

Each program strictly corresponds to the numbered item specified in `OSSP_Skill.docx`.

---

## Directory Structure

```text
ossp_skill/
├── Makefile                        # Multi-target build and automated test script
├── README.md                       # Comprehensive guide and reference
├── skill01.c                       # Skill 01: Process Abstraction, fork(), execvp()
├── skill02.c                       # Skill 02: Shell REPL Loop, Input Buffer & Backspace
├── skill03.c                       # Skill 03: Dynamic Command History Buffer & Navigation
├── skill04.c                       # Skill 04: Token Stream Lexer & Syntax Validation
├── skill05.c                       # Skill 05: Single Quotes vs Double Quotes & Var Expansion
├── skill06.c                       # Skill 06: Escape Sequences & Command Launching
├── skill07.c                       # Skill 07: PATH Resolution & waitpid() Monitoring
├── skill08.c                       # Skill 08: Environment Variable Expansion & Built-in Table
├── skill09.c                       # Skill 09: Built-in cd, pwd, and OLDPWD State Tracking
├── skill10.c                       # Skill 10: Environment Variable Export & Child Inheritance
├── skill11.c                       # Skill 11: Pipeline Structures & Execution Layout Planning
├── skill12.c                       # Skill 12: Anonymous Pipes & Multi-Stage Pipelines
├── skill13.c                       # Skill 13: Standard I/O Redirection (< and >)
├── skill14.c                       # Skill 14: Append Redirection (>>) & Stderr Redirection (2>)
├── skill15.c                       # Skill 15: Merged Streams (2>&1) & Pipeline Integration
├── skill16.c                       # Skill 16: Background Jobs (&) & Job Table Management
├── skill17.c                       # Skill 17: Job Listing (jobs) & Foreground Switching (fg)
├── skill18.c                       # Skill 18: Resuming Stopped Jobs (bg) & SIGCONT Delivery
├── skill19.c                       # Skill 19: SIGINT (Ctrl+C) Protection & Signal Forwarding
├── skill20.c                       # Skill 20: SIGTSTP Process Suspension & State Preservation
├── skill21.c                       # Skill 21: Syntax Error Handling & Graceful Loop Recovery
├── skill22.c                       # Skill 22: Dynamic Memory Lifecycle & Valgrind Leak Hygiene
├── skill23.c                       # Skill 23: Large 5-Stage Pipeline Benchmark & Diagnostics
└── skill24.c                       # Skill 24: Integrated Standalone Mini-Shell Demonstration
```

---

## Index of 24 Skill Deliverables

| # | Source File | Core Concepts & System Calls | Description from `OSSP_Skill.docx` |
|---|---|---|---|
| **01** | `skill01.c` | `fork()`, `execvp()`, `waitpid()`, `getpid()`, `getppid()` | Process abstraction, child execution, hierarchy and inspection. |
| **02** | `skill02.c` | REPL loop, prompt, `fgets()`, keystroke buffer, backspace | Interactive loop, input buffer, exit conditions (`exit`/`quit`). |
| **03** | `skill03.c` | `malloc()`, `realloc()`, `free()`, history recall | Dynamic buffer allocation, resizing array, arrow navigation recall. |
| **04** | `skill04.c` | Lexical tokenization, delimiters, syntax validation | Token structures, whitespace separation, syntax tree validation. |
| **05** | `skill05.c` | Quote lexer, `getenv()`, literal preservation | Single quotes `'...'` vs Double quotes `"..."` with variable expansion. |
| **06** | `skill06.c` | Escape sequences `\ `, argument parsing, `execvp()` | Handling escaped spaces and symbols, child launching and error handling. |
| **07** | `skill07.c` | `getenv("PATH")`, `strtok_r()`, `access(X_OK)`, `waitpid()` | Resolving executables across PATH directories and process monitoring. |
| **08** | `skill08.c` | Variable expansion `$VAR`/`$?`, dispatch table | Built-in dispatch table (`echo`, `status`, `help`, `set`), in-process exec. |
| **09** | `skill09.c` | `chdir()`, `getcwd()`, `setenv()`, OLDPWD | Directory navigation: relative, absolute, `cd ~`, `cd -`, error handling. |
| **10** | `skill10.c` | `setenv()`, identifier validation, child `fork()` | Export syntax validation, environment variables, child inheritance. |
| **11** | `skill11.c` | Command node structs, pipeline layout, AST | Pipeline data structures, stage execution planning and order. |
| **12** | `skill12.c` | `pipe()`, `dup2()`, descriptor arrays, `waitpid()` | Anonymous multi-stage pipeline coordination and deadlock prevention. |
| **13** | `skill13.c` | `open(O_RDONLY/O_WRONLY/O_TRUNC)`, `dup2()` | Standard input `<` and output `>` redirection, missing file handling. |
| **14** | `skill14.c` | `open(O_APPEND)`, `dup2(STDERR_FILENO)` | Append output redirection `>>` and standard error redirection `2>`. |
| **15** | `skill15.c` | `dup2(1, 2)`, merged streams, pipeline integration | Combined redirection (`2>&1`), stream ordering, pipeline integration. |
| **16** | `skill16.c` | Background execution `&`, `setpgid()`, `WNOHANG` | Non-blocking child launch, Job Table management, asynchronous reaping. |
| **17** | `skill17.c` | Job table, `kill(-pgid, SIGCONT)`, `waitpid(WUNTRACED)` | `jobs` status listing and `fg <id>` foreground transfer with terminal sync. |
| **18** | `skill18.c` | `kill(-pgid, SIGCONT)`, `kill(SIGSTOP)`, process groups | Resuming stopped jobs in background via `bg <id>` and signal delivery. |
| **19** | `skill19.c` | `sigaction()`, `SA_RESTART`, `SIGINT`, signal forwarding | Intercepting Ctrl+C, protecting shell loop, forwarding to foreground job. |
| **20** | `skill20.c` | `sigaction()`, `SIGTSTP`, `WIFSTOPPED`, `WSTOPSIG` | Suspending jobs on Ctrl+Z, updating Job Table state, resuming later. |
| **21** | `skill21.c` | Syntax error parsing, recovery, quote validation | Detecting unclosed quotes, misplaced pipes, missing targets, recovery. |
| **22** | `skill22.c` | AST node allocation, deep cleanup, leak verification | Heap memory lifecycle, zero Valgrind leaks, block deallocation audit. |
| **23** | `skill23.c` | 5-stage pipeline, `clock_gettime()`, metrics | Large pipeline benchmark, descriptor monitoring, throughput diagnostics. |
| **24** | `skill24.c` | Integrated REPL, built-ins, pipes, redirection, signals | Comprehensive single-file mini-shell architecture demonstrating all skills. |

---

## Building and Testing

### 1. Build All Programs
```bash
make all
```
*Compiles all 24 standalone binaries with `-Wall -Wextra -pedantic -std=c11 -O2` with zero warnings and zero errors.*

### 2. Build an Individual Program
```bash
make skill01
make skill12
make skill24
```

### 3. Run the Automated Test Suite
```bash
make test
```
*Executes all 24 programs sequentially in batch validation mode, reporting stage diagnostic outputs.*

### 4. Clean Build Artifacts
```bash
make clean
```
