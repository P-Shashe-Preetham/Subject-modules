#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <signal.h>

#define NUM_CHILDREN 3

static volatile sig_atomic_t zombies_reaped = 0;

void sigchld_handler(int sig) {
    (void)sig;
    int status;
    pid_t pid;

    while ((pid = waitpid(-1, &status, WNOHANG)) > 0) {
        zombies_reaped++;

        const char msg[] = " [SIGCHLD Handler] Asynchronously reaped zombie child!\n";
        if (write(STDOUT_FILENO, msg, sizeof(msg) - 1) < 0) {

        }
    }
}

void demo_wait_vs_waitpid(void) {
    pid_t pids[NUM_CHILDREN];
    int sleep_times[NUM_CHILDREN] = {3, 1, 2};

    printf("\n------------------------------------------------------------\n");
    printf(" [PART 1] Synchronizing Multiple Children: wait() vs waitpid()\n");
    printf("------------------------------------------------------------\n");
    printf("Parent PID: %d is creating %d child processes...\n\n", getpid(), NUM_CHILDREN);

    for (int i = 0; i < NUM_CHILDREN; i++) {
        pids[i] = fork();
        if (pids[i] < 0) {
            perror("fork failed");
            exit(EXIT_FAILURE);
        } else if (pids[i] == 0) {
            printf("  -> Child #%d (PID %d) started (sleeping %d seconds)...\n",
                   i + 1, getpid(), sleep_times[i]);
            sleep(sleep_times[i]);
            printf("  <- Child #%d (PID %d) finished work.\n", i + 1, getpid());
            exit(100 + i);
        }
    }

    printf("\nChildren spawned:\n");
    for (int i = 0; i < NUM_CHILDREN; i++) {
        printf("  Child #%d: PID %d (sleep %ds)\n", i + 1, pids[i], sleep_times[i]);
    }

    printf("\n[Testing waitpid()]: Explicitly waiting for Child #3 (PID %d)...\n", pids[2]);
    int status;
    pid_t w = waitpid(pids[2], &status, 0);
    printf("  waitpid() target child #3 (PID %d) joined! Exit code: %d\n",
           w, WEXITSTATUS(status));

    printf("\n[Testing wait()]: Reaping remaining children in order of completion...\n");
    for (int i = 0; i < NUM_CHILDREN - 1; i++) {
        pid_t reaped = wait(&status);
        printf("  wait() reaped PID %d with exit code: %d\n", reaped, WEXITSTATUS(status));
    }

    printf("\nSummary Comparison:\n");
    printf(" - wait(NULL)        : Blocks until ANY child exits (non-deterministic).\n");
    printf(" - waitpid(pid, ...) : Waits for a SPECIFIC child PID (deterministic),\n");
    printf("                       or polls without blocking using WNOHANG.\n");
}

void demo_zombie_and_elimination(void) {
    printf("\n------------------------------------------------------------\n");
    printf(" [PART 2] Zombie Process Creation & Elimination\n");
    printf("------------------------------------------------------------\n");

    printf("\n--- SCENARIO 1: Creating a Zombie Process ---\n");
    pid_t z_pid = fork();

    if (z_pid < 0) {
        perror("fork failed");
        return;
    } else if (z_pid == 0) {
        printf("  [Child PID %d] Exiting immediately while parent is sleeping...\n", getpid());
        exit(0);
    } else {
        printf("  [Parent PID %d] Child PID %d created. Parent sleeping 3s WITHOUT wait()...\n",
               getpid(), z_pid);
        printf("  Check process table now using: 'ps aux | grep defunct' or 'ps -o pid,stat,cmd -p %d'\n", z_pid);
        sleep(3);

        char path[64];
        snprintf(path, sizeof(path), "/proc/%d/stat", z_pid);
        FILE *f = fopen(path, "r");
        if (f) {
            char comm[64], state;
            int dummy_pid;
            if (fscanf(f, "%d %s %c", &dummy_pid, comm, &state) == 3) {
                printf("  [Observation] Child PID %d state in /proc: '%c' (Z = ZOMBIE!)\n",
                       z_pid, state);
            }
            fclose(f);
        }

        printf("\n  Now eliminating zombie via waitpid()...\n");
        int status;
        waitpid(z_pid, &status, 0);
        printf("  Zombie PID %d successfully reaped and eliminated from process table!\n", z_pid);
    }

    printf("\n--- SCENARIO 2: Asynchronous Zombie Prevention using SIGCHLD ---\n");

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = sigchld_handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART | SA_NOCLDSTOP;
    sigaction(SIGCHLD, &sa, NULL);

    printf("  Registered SIGCHLD signal handler with SA_RESTART.\n");
    printf("  Creating another child...\n");

    pid_t c2 = fork();
    if (c2 == 0) {
        printf("  [Child PID %d] Running brief task and exiting...\n", getpid());
        usleep(500000);
        exit(0);
    } else {
        printf("  [Parent] Continuing to do work without blocking...\n");
        sleep(2);
        printf("  [Parent] Done sleeping. Total zombies reaped by handler: %d\n", zombies_reaped);
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 04: Process Synchronization & Zombie Elimination\n");
    printf("============================================================\n");

    demo_wait_vs_waitpid();
    demo_zombie_and_elimination();

    printf("\n============================================================\n");
    printf(" Practical 04 Execution Complete\n");
    printf("============================================================\n");
    return EXIT_SUCCESS;
}
