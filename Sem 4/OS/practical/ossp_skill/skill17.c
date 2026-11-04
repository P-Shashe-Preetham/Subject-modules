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

#define MAX_JOBS 16

typedef enum {
    JOB_RUNNING,
    JOB_STOPPED
} JobStatus;

typedef struct {
    int id;
    pid_t pid;
    pid_t pgid;
    JobStatus status;
    char command[128];
} Job;

static Job g_jobs[MAX_JOBS];
static int g_job_count = 0;

static void list_jobs(void) {
    printf("--- Active Jobs Listing (%d total) ---\n", g_job_count);
    if (g_job_count == 0) {
        printf("  (No active background or stopped jobs)\n");
    }
    for (int i = 0; i < g_job_count; i++) {
        printf("  [%d]%c %-10s PID: %-6d PGID: %-6d %s\n",
               g_jobs[i].id,
               (i == g_job_count - 1) ? '+' : '-',
               g_jobs[i].status == JOB_RUNNING ? "Running" : "Stopped",
               g_jobs[i].pid,
               g_jobs[i].pgid,
               g_jobs[i].command);
    }
    printf("---------------------------------------\n");
}

static void remove_job(int index) {
    for (int i = index; i < g_job_count - 1; i++) {
        g_jobs[i] = g_jobs[i + 1];
    }
    g_job_count--;
}

static int bring_to_foreground(int job_id) {
    int idx = -1;
    for (int i = 0; i < g_job_count; i++) {
        if (g_jobs[i].id == job_id) {
            idx = i;
            break;
        }
    }

    if (idx == -1) {
        fprintf(stderr, "fg: job [%d] not found\n", job_id);
        return -1;
    }

    Job *target = &g_jobs[idx];
    printf("[Foreground Switch] Bringing [%d] '%s' (PID %d) to foreground...\n",
           target->id, target->command, target->pid);

    kill(-target->pgid, SIGCONT);
    target->status = JOB_RUNNING;

    int status;
    waitpid(target->pid, &status, WUNTRACED);

    if (WIFEXITED(status)) {
        printf("[Foreground Process Finished] Exit code: %d\n", WEXITSTATUS(status));
        remove_job(idx);
    } else if (WIFSIGNALED(status)) {
        printf("[Foreground Process Killed] Signal: %d\n", WTERMSIG(status));
        remove_job(idx);
    } else if (WIFSTOPPED(status)) {
        printf("[Foreground Process Stopped] Signal: %d\n", WSTOPSIG(status));
        target->status = JOB_STOPPED;
    }

    return 0;
}

static void add_job(pid_t pid, const char *cmd) {
    if (g_job_count < MAX_JOBS) {
        g_jobs[g_job_count].id = g_job_count + 1;
        g_jobs[g_job_count].pid = pid;
        g_jobs[g_job_count].pgid = pid;
        g_jobs[g_job_count].status = JOB_RUNNING;
        strncpy(g_jobs[g_job_count].command, cmd, sizeof(g_jobs[g_job_count].command) - 1);
        g_jobs[g_job_count].command[sizeof(g_jobs[g_job_count].command) - 1] = '\0';
        g_job_count++;
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 17: Job Control - jobs Listing & fg Foreground Switch\n");
    printf("============================================================\n");

    pid_t pid = fork();
    if (pid == 0) {
        setpgid(0, 0);
        execlp("sleep", "sleep", "1", (char *)NULL);
        exit(0);
    }
    setpgid(pid, pid);
    add_job(pid, "sleep 1 &");

    printf("\n[Step 1] Initial Jobs Listing:\n");
    list_jobs();

    printf("\n[Step 2] Executing 'fg 1':\n");
    bring_to_foreground(1);

    printf("\n[Step 3] Post-fg Jobs Listing (Job reaped from table):\n");
    list_jobs();

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
