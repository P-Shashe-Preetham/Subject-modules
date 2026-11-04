#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <errno.h>

#define MAX_JOBS 32

typedef enum {
    JOB_RUNNING,
    JOB_STOPPED,
    JOB_DONE
} JobState;

typedef struct {
    int job_id;
    pid_t pid;
    pid_t pgid;
    JobState state;
    char command[128];
} Job;

typedef struct {
    Job jobs[MAX_JOBS];
    int count;
    int next_job_id;
} JobTable;

static JobTable g_table = {.count = 0, .next_job_id = 1};

static const char *state_to_str(JobState s) {
    switch (s) {
        case JOB_RUNNING: return "Running";
        case JOB_STOPPED: return "Stopped";
        case JOB_DONE:    return "Done";
        default:          return "Unknown";
    }
}

static void job_table_print(void) {
    printf("--- Active Job Table (%d active) ---\n", g_table.count);
    for (int i = 0; i < g_table.count; i++) {
        printf("  [%d] PID: %-6d PGID: %-6d State: %-10s Command: %s\n",
               g_table.jobs[i].job_id,
               g_table.jobs[i].pid,
               g_table.jobs[i].pgid,
               state_to_str(g_table.jobs[i].state),
               g_table.jobs[i].command);
    }
    printf("------------------------------------\n");
}

static void check_background_jobs(void) {
    int status;
    pid_t pid;

    while ((pid = waitpid(-1, &status, WNOHANG | WUNTRACED | WCONTINUED)) > 0) {
        for (int i = 0; i < g_table.count; i++) {
            if (g_table.jobs[i].pid == pid) {
                if (WIFEXITED(status) || WIFSIGNALED(status)) {
                    printf("\n[Background Job Completed] [%d] %s (PID %d)\n",
                           g_table.jobs[i].job_id, g_table.jobs[i].command, pid);

                    for (int j = i; j < g_table.count - 1; j++) {
                        g_table.jobs[j] = g_table.jobs[j + 1];
                    }
                    g_table.count--;
                    i--;
                }
                break;
            }
        }
    }
}

static void launch_background_job(char **argv, const char *cmd_str) {
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return;
    } else if (pid == 0) {

        setpgid(0, 0);
        execvp(argv[0], argv);
        perror("execvp failed");
        exit(127);
    } else {

        setpgid(pid, pid);

        if (g_table.count < MAX_JOBS) {
            Job *j = &g_table.jobs[g_table.count++];
            j->job_id = g_table.next_job_id++;
            j->pid = pid;
            j->pgid = pid;
            j->state = JOB_RUNNING;
            strncpy(j->command, cmd_str, sizeof(j->command) - 1);
            j->command[sizeof(j->command) - 1] = '\0';

            printf("[Background Job Started] [%d] PID: %d\n", j->job_id, pid);
        }
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 16: Background Execution (&) & Job Table Management\n");
    printf("============================================================\n");

    printf("\n[1] Launching Background Jobs:\n");
    char *cmd1[] = {"sleep", "1", NULL};
    launch_background_job(cmd1, "sleep 1 &");

    char *cmd2[] = {"sleep", "2", NULL};
    launch_background_job(cmd2, "sleep 2 &");

    printf("\n[2] Shell prompt returned immediately! Inspecting Job Table:\n");
    job_table_print();

    printf("\n[3] Simulating Shell Activity & Waiting for Jobs to Complete...\n");
    for (int t = 1; t <= 3; t++) {
        sleep(1);
        printf("  [Shell Tick %d] Checking background job updates...\n", t);
        check_background_jobs();
    }

    printf("\n[4] Final Job Table Verification:\n");
    job_table_print();

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
