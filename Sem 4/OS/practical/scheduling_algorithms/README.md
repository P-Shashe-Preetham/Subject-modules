# CPU Scheduling Algorithms

This folder contains C implementations of standard CPU Scheduling Algorithms as specified in `scheduling algorithms.docx`.

## Included Algorithms

1. **First-Come, First-Served (FCFS)** (`fcfs.c`):
   - Non-preemptive scheduling where the process that requests the CPU first is allocated the CPU first.
   - Computes Waiting Time ($WT$) and Turnaround Time ($TAT$).

2. **Shortest Job First (SJF - Non-Preemptive)** (`sjf.c`):
   - Selects the process with the smallest execution/burst time.
   - Implements sorting of burst times while preserving original Process IDs.

3. **Priority Scheduling (Non-Preemptive)** (`priority.c`):
   - Selects processes based on their priority level (where a lower numerical value represents higher priority).
   - Computes waiting time and turnaround time for all processes.

4. **Round Robin (RR)** (`round_robin.c`):
   - Preemptive cyclic scheduling algorithm designed for time-sharing systems.
   - Takes a configurable time quantum and allocates fixed CPU slices cyclically until all processes complete.

---

## Compilation and Execution

### Using GCC (Linux / WSL / MinGW):
```bash
# Compile FCFS
gcc fcfs.c -o fcfs
./fcfs

# Compile SJF
gcc sjf.c -o sjf
./sjf

# Compile Priority Scheduling
gcc priority.c -o priority
./priority

# Compile Round Robin
gcc round_robin.c -o round_robin
./round_robin
```

---

## Formula Reference
- **Turnaround Time ($TAT$)** = $\text{Completion Time} - \text{Arrival Time} = WT + BT$ (assuming Arrival Time = 0)
- **Waiting Time ($WT$)** = $TAT - BT$
- **Average Waiting Time ($AWT$)** = $\frac{\sum WT}{n}$
- **Average Turnaround Time ($ATAT$)** = $\frac{\sum TAT}{n}$
