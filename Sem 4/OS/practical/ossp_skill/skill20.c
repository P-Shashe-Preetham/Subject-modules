#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <signal.h>
#include <sys/types.h>
#include <sys/wait.h>

typedef struct {
    int job_id;
    pid_t pid;
    pid_t pgid;
    int is_stopped;
    char cmd[128];
} SuspendedJob;

static SuspendedJob g_saved_job;

static void handle_sigtstp(int sig) {
    (void)sig;
    ssize_t ret = write(STDOUT_FILENO, "\n[SIGTSTP Caught (Ctrl+Z)] Shell caught suspension event.\n", 58);
    (void)ret;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 20: SIGTSTP Process Suspension & Job State Preservation\n");
    printf("============================================================\n");

    struct sigaction sa;
    sa.sa_handler = handle_sigtstp;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART;
    sigaction(SIGTSTP, &sa, NULL);

    printf("[1] Registered SIGTSTP handler for interactive shell.\n");

    printf("\n[2] Launching child process in separate process group...\n");
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {

        setpgid(0, 0);
        printf("  >>> [Child PID %d | PGID %d] Performing work...\n", getpid(), getpgrp());
        for (int i = 1; i <= 10; i++) {
            sleep(1);
            printf("  >>> [Child] Loop iteration %d\n", i);
        }
        exit(0);
    } else {

        setpgid(pid, pid);

        usleep(300000);
        printf("\n[3] Simulating user pressing Ctrl+Z (Sending SIGTSTP to child PGID %d)...\n", pid);
        kill(-pid, SIGTSTP);

        int status;

        waitpid(pid, &status, WUNTRACED);

        if (WIFSTOPPED(status)) {
            printf("\n[4] Detected Child Suspension via WIFSTOPPED!\n");
            printf("    Stopped by Signal: %d (%s)\n",
                   WSTOPSIG(status),
                   WSTOPSIG(status) == SIGTSTP ? "SIGTSTP" : "SIGSTOP");

            g_saved_job.job_id = 1;
            g_saved_job.pid = pid;
            g_saved_job.pgid = pid;
            g_saved_job.is_stopped = 1;
            strncpy(g_saved_job.cmd, "work_loop 10", sizeof(g_saved_job.cmd) - 1);

            printf("  [Job Table Updated] [1]+ Stopped (PID: %d, PGID: %d) '%s'\n",
                   g_saved_job.pid, g_saved_job.pgid, g_saved_job.cmd);
        }

        printf("\n[5] Resuming suspended job with SIGCONT (like 'bg' or 'fg')...\n");
        kill(-pid, SIGCONT);
        g_saved_job.is_stopped = 0;

        kill(-pid, SIGKILL);
        waitpid(pid, &status, 0);
        printf("  Job reaped cleanly. Job table cleared.\n");
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
