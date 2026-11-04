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

typedef enum {
    STATE_RUNNING,
    STATE_STOPPED,
    STATE_DONE
} ProcessState;

typedef struct {
    int id;
    pid_t pid;
    pid_t pgid;
    ProcessState state;
    char command[128];
} TrackedJob;

static TrackedJob g_job;

static void print_job_status(void) {
    const char *state_str = "Unknown";
    if (g_job.state == STATE_RUNNING) state_str = "Running";
    else if (g_job.state == STATE_STOPPED) state_str = "Stopped";
    else if (g_job.state == STATE_DONE) state_str = "Done";

    printf("  [Job %d] PID: %-6d PGID: %-6d Status: %-10s Cmd: %s\n",
           g_job.id, g_job.pid, g_job.pgid, state_str, g_job.command);
}

static int resume_in_background(int job_id) {
    if (g_job.id != job_id) {
        fprintf(stderr, "bg: job [%d] not found\n", job_id);
        return -1;
    }

    if (g_job.state != STATE_STOPPED) {
        printf("bg: job [%d] already running in background\n", job_id);
        return 0;
    }

    printf("[bg Command] Sending SIGCONT to process group %d...\n", g_job.pgid);
    if (kill(-g_job.pgid, SIGCONT) < 0) {
        perror("kill(SIGCONT) failed");
        return -1;
    }

    g_job.state = STATE_RUNNING;
    printf("[bg Command] [%d]+ %s &\n", g_job.id, g_job.command);
    return 0;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 18: Signal Delivery & Resuming Stopped Jobs (bg)\n");
    printf("============================================================\n");

    pid_t pid = fork();
    if (pid < 0) {
        perror("fork failed");
        return EXIT_FAILURE;
    } else if (pid == 0) {
        setpgid(0, 0);
        printf("  >>> [Child %d] Active, performing task...\n", getpid());
        for (int i = 1; i <= 3; i++) {
            sleep(1);
            printf("  >>> [Child %d] Heartbeat tick %d/3\n", getpid(), i);
        }
        printf("  >>> [Child %d] Finished task.\n", getpid());
        exit(0);
    }

    setpgid(pid, pid);
    g_job.id = 1;
    g_job.pid = pid;
    g_job.pgid = pid;
    g_job.state = STATE_RUNNING;
    strncpy(g_job.command, "sleep_task 3", sizeof(g_job.command) - 1);

    printf("\n[Step 1] Child Running in Foreground / Background:\n");
    print_job_status();

    usleep(500000);
    printf("\n[Step 2] Sending SIGSTOP to pause child process group (%d)...\n", pid);
    kill(-pid, SIGSTOP);
    g_job.state = STATE_STOPPED;
    print_job_status();

    printf("  Pausing parent for 1 second (child is frozen in stopped state)...\n");
    sleep(1);

    printf("\n[Step 3] Invoking 'bg 1' to resume stopped process with SIGCONT:\n");
    resume_in_background(1);
    print_job_status();

    printf("\n[Step 4] Waiting for resumed background process to finish execution...\n");
    int status;
    waitpid(pid, &status, 0);
    if (WIFEXITED(status)) {
        g_job.state = STATE_DONE;
        printf("[Process Terminated] Child reaped normally with exit status: %d\n",
               WEXITSTATUS(status));
    }
    print_job_status();

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
