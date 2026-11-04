#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <signal.h>
#include <sys/types.h>
#include <sys/wait.h>

static volatile pid_t g_foreground_pgid = 0;

static void sigint_handler(int sig) {
    (void)sig;
    if (g_foreground_pgid > 0) {

        kill(-g_foreground_pgid, SIGINT);
    } else {

        ssize_t ret = write(STDOUT_FILENO, "\n[SIGINT Caught] Shell protected. Type 'exit' to quit.\nossp_shell$ ", 68);
        (void)ret;
    }
}

static void setup_sigint(void) {
    struct sigaction sa;
    sa.sa_handler = sigint_handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART;
    if (sigaction(SIGINT, &sa, NULL) < 0) {
        perror("sigaction SIGINT failed");
        exit(EXIT_FAILURE);
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 19: SIGINT (Ctrl+C) Protection & Signal Forwarding\n");
    printf("============================================================\n");

    setup_sigint();
    printf("[1] SIGINT signal handler registered with SA_RESTART flag.\n");

    printf("\n[Test 1] Simulating SIGINT (Ctrl+C) when shell is idling:\n");
    raise(SIGINT);
    usleep(100000);

    printf("\n\n[Test 2] Launching long-running foreground child process...\n");
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {

        setpgid(0, 0);
        printf("  >>> [Child %d] Running long operation (sleeping 10s)...\n", getpid());
        for (int i = 1; i <= 10; i++) {
            sleep(1);
        }
        exit(0);
    } else {

        setpgid(pid, pid);
        g_foreground_pgid = pid;

        printf("[Parent Shell] Foreground PGID set to %d. Child is running.\n", pid);
        usleep(300000);

        printf("[Parent Shell] Simulating user pressing Ctrl+C (Sending SIGINT)...\n");
        kill(getpid(), SIGINT);

        int status;
        waitpid(pid, &status, 0);
        g_foreground_pgid = 0;

        if (WIFSIGNALED(status)) {
            printf("[Parent Shell] Child %d terminated by Signal %d (%s).\n",
                   pid, WTERMSIG(status),
                   WTERMSIG(status) == SIGINT ? "SIGINT" : "Other");
        } else if (WIFEXITED(status)) {
            printf("[Parent Shell] Child exited with code: %d\n", WEXITSTATUS(status));
        }

        printf("[Parent Shell] Shell survived without crashing!\n");
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
