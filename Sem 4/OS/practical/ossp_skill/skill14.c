#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/types.h>
#include <sys/wait.h>

static void execute_advanced_redirection(char **argv, const char *append_file, const char *stderr_file) {
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return;
    } else if (pid == 0) {

        if (append_file) {
            int out_fd = open(append_file, O_WRONLY | O_CREAT | O_APPEND, 0644);
            if (out_fd < 0) {
                perror("open append failed");
                exit(EXIT_FAILURE);
            }
            dup2(out_fd, STDOUT_FILENO);
            close(out_fd);
        }

        if (stderr_file) {
            int err_fd = open(stderr_file, O_WRONLY | O_CREAT | O_APPEND, 0644);
            if (err_fd < 0) {
                perror("open stderr failed");
                exit(EXIT_FAILURE);
            }
            dup2(err_fd, STDERR_FILENO);
            close(err_fd);
        }

        execvp(argv[0], argv);
        perror("execvp failed");
        exit(127);
    } else {
        int status;
        waitpid(pid, &status, 0);
    }
}

static void print_file_content(const char *filename) {
    printf("  Contents of '%s':\n", filename);
    FILE *fp = fopen(filename, "r");
    if (!fp) {
        printf("    (Could not open file)\n");
        return;
    }
    char line[256];
    while (fgets(line, sizeof(line), fp)) {
        printf("    | %s", line);
    }
    fclose(fp);
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 14: Append Redirection (>>) & Stderr Redirection (2>)\n");
    printf("============================================================\n");

    const char *append_log = "append_log_skill14.txt";
    const char *error_log = "error_log_skill14.txt";

    unlink(append_log);
    unlink(error_log);

    printf("\n[1] Testing Append Operator (>>):\n");
    char *cmd1[] = {"echo", "First entry in log file", NULL};
    execute_advanced_redirection(cmd1, append_log, NULL);

    char *cmd2[] = {"echo", "Second entry appended to existing log file", NULL};
    execute_advanced_redirection(cmd2, append_log, NULL);

    char *cmd3[] = {"echo", "Third entry appended successfully", NULL};
    execute_advanced_redirection(cmd3, append_log, NULL);

    print_file_content(append_log);

    printf("\n[2] Testing Stderr Redirection (2>):\n");
    printf("  Running command that produces stderr: ls /path_that_does_not_exist 2> %s\n", error_log);
    char *err_cmd[] = {"ls", "/path_that_does_not_exist_404", NULL};
    execute_advanced_redirection(err_cmd, NULL, error_log);

    print_file_content(error_log);

    unlink(append_log);
    unlink(error_log);
    printf("\n[Cleanup] Removed test log files.\n");

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
