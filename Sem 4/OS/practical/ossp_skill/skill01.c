#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

int main(void) {
    printf("============================================================\n");
    printf(" Skill 01: Process Abstraction & Parent-Child Relationship\n");
    printf("============================================================\n");

    pid_t parent_pid = getpid();
    pid_t parent_ppid = getppid();
    printf("[Parent Process] Initialized successfully.\n");
    printf("  PID  : %d\n", parent_pid);
    printf("  PPID : %d\n", parent_ppid);
    printf("------------------------------------------------------------\n");

    printf("[Parent Process] Spawning child process via fork()...\n");
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {

        printf("  >>> [Child Process Running]\n");
        printf("      Child PID        : %d\n", getpid());
        printf("      Parent PID (PPID): %d\n", getppid());
        printf("      Invoking execvp() with 'uname -a'...\n");
        printf("------------------------------------------------------------\n");

        char *args[] = {"uname", "-a", NULL};
        execvp(args[0], args);

        perror("execvp failed");
        exit(EXIT_FAILURE);
    } else {

        printf("[Parent Process] Child process created with PID: %d.\n", pid);
        printf("[Parent Process] Waiting for child to terminate via waitpid()...\n");

        int status;
        pid_t waited_pid = waitpid(pid, &status, 0);

        printf("------------------------------------------------------------\n");
        printf("[Parent Process] Reaped Child PID: %d\n", waited_pid);
        if (WIFEXITED(status)) {
            printf("[Parent Process] Child exited normally with code: %d\n",
                   WEXITSTATUS(status));
        } else if (WIFSIGNALED(status)) {
            printf("[Parent Process] Child killed by signal: %d\n",
                   WTERMSIG(status));
        }
        printf("============================================================\n");
    }

    return EXIT_SUCCESS;
}
