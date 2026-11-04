#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

char get_process_state(pid_t pid) {
    char path[64];
    char state = '?';
    snprintf(path, sizeof(path), "/proc/%d/stat", pid);

    FILE *f = fopen(path, "r");
    if (f) {
        int unused_pid;
        char comm[256];
        if (fscanf(f, "%d %s %c", &unused_pid, comm, &state) != 3) {
            state = '?';
        }
        fclose(f);
    }
    return state;
}

const char *state_description(char state) {
    switch (state) {
        case 'R': return "Running / Runnable (on runqueue)";
        case 'S': return "Interruptible Sleep (Waiting for event/timer)";
        case 'D': return "Uninterruptible Sleep (Waiting for Disk/IO)";
        case 'Z': return "Zombie / Defunct (Terminated, uncollected exit status)";
        case 'T': return "Stopped (Job control signal or debugger)";
        default:  return "Unknown / Terminated";
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 03: Process Hierarchy & State Transitions\n");
    printf("============================================================\n\n");

    pid_t parent_pid = getpid();
    printf("[Stage 1: Pre-Fork Initial State]\n");
    printf("  Process   : Parent\n");
    printf("  PID       : %d\n", parent_pid);
    printf("  PPID      : %d (Shell/Terminal)\n", getppid());
    printf("  Kernel State: %c (%s)\n\n",
           get_process_state(parent_pid), state_description(get_process_state(parent_pid)));

    printf("Forking child process...\n");
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork() failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {

        pid_t my_pid = getpid();
        printf("\n>>> [Child Process Running]\n");
        printf("    Child PID  : %d\n", my_pid);
        printf("    Parent PPID: %d\n", getppid());

        printf("\n    [Child Stage A: CPU Intensive Work -> State: RUNNING (R)]\n");
        volatile unsigned long long count = 0;
        for (unsigned long long i = 0; i < 200000000ULL; i++) {
            count += i;
        }
        printf("    Child Current State: %c (%s)\n",
               get_process_state(my_pid), state_description(get_process_state(my_pid)));

        printf("\n    [Child Stage B: Sleeping for 3s -> State: WAITING/SLEEP (S)]\n");
        printf("    (During this sleep, run: 'ps -o pid,state,cmd -p %d')\n", my_pid);
        sleep(3);
        printf("    Child Awakened! Transitioning to TERMINATED...\n");

        printf("    Child exiting with status 42.\n");
        exit(42);
    } else {

        printf("[Parent] Created child process with PID: %d\n\n", pid);

        usleep(100000);

        printf("[Stage 2: Monitoring Child Process States from Parent]\n");
        printf("  Child PID: %d | State: %c (%s)\n",
               pid, get_process_state(pid), state_description(get_process_state(pid)));

        printf("\n[Stage 3: Parent sleeping 4 seconds, allowing child to terminate first...]\n");
        sleep(4);

        printf("\n[Stage 4: Observing Child in ZOMBIE (Z) State]\n");
        printf("  Child PID: %d | State: %c (%s)\n",
               pid, get_process_state(pid), state_description(get_process_state(pid)));
        printf("  Notice: Child is now dead but retains an entry in the kernel process table!\n");

        printf("\n[Stage 5: Parent calling wait() to reap child]\n");
        int status;
        pid_t reaped_pid = wait(&status);

        printf("  Reaped Child PID: %d\n", reaped_pid);
        if (WIFEXITED(status)) {
            printf("  Child Exit Code : %d\n", WEXITSTATUS(status));
        }

        printf("  Child PID: %d after wait() -> State: %c (%s)\n",
               pid, get_process_state(pid), state_description(get_process_state(pid)));

        printf("\n============================================================\n");
        printf(" State Transition Cycle Complete: Ready -> Running -> Waiting -> Zombie -> Terminated\n");
        printf("============================================================\n");
    }

    return EXIT_SUCCESS;
}
