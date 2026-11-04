#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

int main()
{
    char cmd[100];

    printf("===================================================\n");
    printf(" Practical 1: Command Execution via fork() & exec()\n");
    printf("===================================================\n");

    printf("Enter Linux command (e.g., uname, lscpu, lsblk, ps, date, ls): ");
    if (scanf("%99s", cmd) != 1) {
        printf("Failed to read command.\n");
        return 1;
    }

    pid_t pid = fork();

    if (pid == 0)
    {

        printf("[Child Process] PID: %d, Parent PID: %d\n", getpid(), getppid());
        printf("[Child Process] Executing command: '%s'\n", cmd);
        printf("---------------- Output ----------------\n");
        execlp(cmd, cmd, NULL);

        perror("Execution Failed");
        exit(EXIT_FAILURE);
    }
    else if (pid > 0)
    {

        printf("[Parent Process] PID: %d, spawned Child PID: %d\n", getpid(), pid);
        wait(NULL);
        printf("----------------------------------------\n");
        printf("[Parent Process] Child process completed successfully.\n");
    }
    else
    {

        perror("Fork Failed");
        return 1;
    }

    return 0;
}
