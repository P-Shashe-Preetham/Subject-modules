#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>

int main()
{
    pid_t pids[3];
    int i;

    for (i = 0; i < 3; i++)
    {
        pids[i] = fork();
        if (pids[i] == 0)
        {
            printf("Child %d (PID: %d) running\n", i + 1, getpid());
            sleep(i + 1);
            return 0;
        }
    }

    for (i = 2; i >= 0; i--)
    {
        waitpid(pids[i], NULL, 0);
        printf("Reaped Child %d with waitpid (PID: %d)\n", i + 1, pids[i]);
    }

    printf("All children synchronized.\n");
    return 0;
}
