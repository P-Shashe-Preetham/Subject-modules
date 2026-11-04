#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

#define MAX_CMD_LEN 256
#define MAX_ARGS 32

void display_hardware_abstraction_info(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] OS Hardware Abstraction Summary\n");
    printf("============================================================\n");
    printf("The OS Kernel acts as an abstraction layer between user applications\n");
    printf("and physical hardware resources:\n\n");
    printf(" 1. CPU Abstraction     : Process Scheduler, Time-slices, Context Switching\n");
    printf(" 2. Memory Abstraction  : Virtual Memory, Page Tables, MMU, Demand Paging\n");
    printf(" 3. Storage Abstraction : Virtual File System (VFS), Block device drivers\n");
    printf(" 4. I/O Abstraction     : Character & Block device drivers, uniform file descriptors\n\n");
    printf("Common Investigation Commands:\n");
    printf(" - uname -a : Kernel release, architecture, OS name\n");
    printf(" - lscpu    : CPU cores, threads, cache sizes, architecture\n");
    printf(" - lsblk    : Storage devices, partitions, mount points\n");
    printf(" - ps aux   : Active process table, states, memory usage\n");
    printf(" - top      : Real-time interactive CPU, memory, and task monitor\n");
    printf("============================================================\n\n");
}

int main(void) {
    char input[MAX_CMD_LEN];
    char *args[MAX_ARGS];
    int status;

    printf("============================================================\n");
    printf(" Practical 01: User Command Execution via fork() & exec()\n");
    printf("============================================================\n");

    display_hardware_abstraction_info();

    printf("Enter a Linux command with arguments (e.g., 'uname -a', 'ls -l', 'lscpu'):\n> ");
    if (fgets(input, sizeof(input), stdin) == NULL) {
        perror("Failed to read user input");
        return EXIT_FAILURE;
    }

    input[strcspn(input, "\r\n")] = '\0';

    if (strlen(input) == 0) {
        printf("Error: No command entered. Exiting.\n");
        return EXIT_FAILURE;
    }

    int argc = 0;
    char *token = strtok(input, " \t");
    while (token != NULL && argc < MAX_ARGS - 1) {
        args[argc++] = token;
        token = strtok(NULL, " \t");
    }
    args[argc] = NULL;

    printf("\n[Parent Process] PID  : %d\n", getpid());
    printf("[Parent Process] Forking child process to execute: '%s'...\n", args[0]);

    pid_t pid = fork();

    if (pid < 0) {

        perror("fork() failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {

        printf("\n>>> [Child Process Running]\n");
        printf("    Child PID        : %d\n", getpid());
        printf("    Parent PID (PPID): %d\n", getppid());
        printf("    Executing command: %s\n", args[0]);
        printf("----------------- Command Output -----------------\n");

        execvp(args[0], args);

        perror("execvp() failed to execute command");
        exit(EXIT_FAILURE);
    } else {

        printf("[Parent Process] Waiting for child (PID %d) to finish...\n", pid);

        pid_t waited_pid = wait(&status);

        printf("--------------------------------------------------\n");
        printf("[Parent Process] Child process (PID %d) terminated.\n", waited_pid);

        if (WIFEXITED(status)) {
            printf("[Parent Process] Exit status : %d (Normal termination)\n",
                   WEXITSTATUS(status));
        } else if (WIFSIGNALED(status)) {
            printf("[Parent Process] Terminated by signal: %d\n",
                   WTERMSIG(status));
        }
        printf("============================================================\n");
    }

    return EXIT_SUCCESS;
}
