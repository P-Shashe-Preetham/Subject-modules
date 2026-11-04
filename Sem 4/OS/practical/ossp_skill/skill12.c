#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

static void execute_pipeline(char ***commands, int num_cmds) {
    if (num_cmds < 1) return;

    printf("\n[Pipeline Execution] Initiating %d-stage pipeline...\n", num_cmds);
    for (int i = 0; i < num_cmds; i++) {
        printf("  Stage %d: %s\n", i + 1, commands[i][0]);
    }

    int num_pipes = num_cmds - 1;
    int pipefds[num_pipes][2];

    for (int i = 0; i < num_pipes; i++) {
        if (pipe(pipefds[i]) < 0) {
            perror("pipe creation failed");
            return;
        }
    }

    pid_t pids[num_cmds];

    for (int i = 0; i < num_cmds; i++) {
        pids[i] = fork();

        if (pids[i] < 0) {
            perror("fork failed");
            return;
        } else if (pids[i] == 0) {

            if (i > 0) {

                if (dup2(pipefds[i - 1][0], STDIN_FILENO) < 0) {
                    perror("dup2 stdin failed");
                    exit(EXIT_FAILURE);
                }
            }

            if (i < num_cmds - 1) {

                if (dup2(pipefds[i][1], STDOUT_FILENO) < 0) {
                    perror("dup2 stdout failed");
                    exit(EXIT_FAILURE);
                }
            }

            for (int j = 0; j < num_pipes; j++) {
                close(pipefds[j][0]);
                close(pipefds[j][1]);
            }

            execvp(commands[i][0], commands[i]);
            perror("execvp failed");
            exit(EXIT_FAILURE);
        }
    }

    for (int i = 0; i < num_pipes; i++) {
        close(pipefds[i][0]);
        close(pipefds[i][1]);
    }

    printf("---------------- Pipeline Output ----------------\n");
    for (int i = 0; i < num_cmds; i++) {
        int status;
        waitpid(pids[i], &status, 0);
    }
    printf("-------------------------------------------------\n");
    printf("[Pipeline Completed] All %d child stages reaped successfully.\n", num_cmds);
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 12: Anonymous Multi-Stage Pipeline Coordination\n");
    printf("============================================================\n");

    char *cmd1_stage1[] = {"ls", "-1", "/bin", NULL};
    char *cmd1_stage2[] = {"head", "-n", "5", NULL};
    char **pipeline1[] = {cmd1_stage1, cmd1_stage2};
    execute_pipeline(pipeline1, 2);

    char *cmd2_stage1[] = {"ls", "-la", "/usr/include", NULL};
    char *cmd2_stage2[] = {"grep", "std", NULL};
    char *cmd2_stage3[] = {"wc", "-l", NULL};
    char **pipeline2[] = {cmd2_stage1, cmd2_stage2, cmd2_stage3};
    execute_pipeline(pipeline2, 3);

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
