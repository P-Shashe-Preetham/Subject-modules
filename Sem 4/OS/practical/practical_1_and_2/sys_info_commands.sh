#!/usr/bin/env bash
# Practical 1 & 2 - System Information & Monitoring Commands Script
# Explores: uname, lscpu, lsblk, ps, top

echo "============================================================"
echo "    OS System Information & Hardware Inspection Commands   "
echo "============================================================"

echo -e "\n--- 1. uname (Kernel & Operating System Info) ---"
echo "Running: uname -a"
uname -a

echo -e "\n--- 2. lscpu (CPU Architecture & Hardware Info) ---"
echo "Running: lscpu | head -n 15"
lscpu | head -n 15

echo -e "\n--- 3. lsblk (Block Storage & Partitions) ---"
echo "Running: lsblk"
lsblk

echo -e "\n--- 4. ps (Process Status Snapshot) ---"
echo "Running: ps -eo pid,ppid,stat,%cpu,%mem,cmd | head -n 10"
ps -eo pid,ppid,stat,%cpu,%mem,cmd | head -n 10

echo -e "\n--- 5. top (Real-time Process & Resource Monitor - 1 iteration snapshot) ---"
echo "Running: top -b -n 1 | head -n 15"
top -b -n 1 | head -n 15

echo -e "\n============================================================"
echo "All system checks completed successfully."
echo "============================================================"
