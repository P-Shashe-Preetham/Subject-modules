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

static void execute_merged_streams(char **argv, const char *dest_file) {
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return;
    } else if (pid == 0) {
        int fd = open(dest_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (fd < 0) {
            perror("open destination file failed");
            exit(EXIT_FAILURE);
        }

        if (dup2(fd, STDOUT_FILENO) < 0) {
            perror("dup2 stdout failed");
            exit(EXIT_FAILURE);
        }

        if (dup2(STDOUT_FILENO, STDERR_FILENO) < 0) {
            perror("dup2 stderr merge failed");
            exit(EXIT_FAILURE);
        }

        close(fd);

        execvp(argv[0], argv);
        perror("execvp failed");
        exit(127);
    } else {
        int status;
        waitpid(pid, &status, 0);
    }
}

static void execute_pipeline_with_redirection(char **cmd1, const char *infile,
                                              char **cmd2, const char *outfile) {
    int pipefd[2];
    if (pipe(pipefd) < 0) {
        perror("pipe failed");
        return;
    }

    pid_t p1 = fork();
    if (p1 == 0) {

        int in_fd = open(infile, O_RDONLY);
        if (in_fd >= 0) {
            dup2(in_fd, STDIN_FILENO);
            close(in_fd);
        }
        dup2(pipefd[1], STDOUT_FILENO);
        close(pipefd[0]);
        close(pipefd[1]);
        execvp(cmd1[0], cmd1);
        exit(127);
    }

    pid_t p2 = fork();
    if (p2 == 0) {

        dup2(pipefd[0], STDIN_FILENO);
        close(pipefd[0]);
        close(pipefd[1]);

        int out_fd = open(outfile, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (out_fd >= 0) {
            dup2(out_fd, STDOUT_FILENO);
            dup2(STDOUT_FILENO, STDERR_FILENO);
            close(out_fd);
        }
        execvp(cmd2[0], cmd2);
        exit(127);
    }

    close(pipefd[0]);
    close(pipefd[1]);

    waitpid(p1, NULL, 0);
    waitpid(p2, NULL, 0);
}

static void print_file_content(const char *filename) {
    printf("  Contents of '%s':\n", filename);
    FILE *fp = fopen(filename, "r");
    if (!fp) return;
    char line[256];
    while (fgets(line, sizeof(line), fp)) {
        printf("    | %s", line);
    }
    fclose(fp);
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 15: Merged Streams (2>&1) & Pipeline Integration\n");
    printf("============================================================\n");

    const char *merged_file = "merged_output_skill15.txt";
    const char *infile = "input_skill15.txt";
    const char *pipe_outfile = "pipe_output_skill15.txt";

    FILE *fp = fopen(infile, "w");
    if (fp) {
        fprintf(fp, "system programming\noperating systems\ncloud computing\n");
        fclose(fp);
    }

    printf("\n[1] Testing Merged Redirection (&> or 2>&1):\n");

    char *cmd_merged[] = {"ls", "-d", "/usr", "/nonexistent_folder_xyz", NULL};
    execute_merged_streams(cmd_merged, merged_file);
    print_file_content(merged_file);

    printf("\n[2] Testing Pipeline with Combined Redirection:\n");
    printf("  Running: grep system < %s | tr a-z A-Z > %s 2>&1\n", infile, pipe_outfile);
    char *cmd1[] = {"grep", "system", NULL};
    char *cmd2[] = {"tr", "a-z", "A-Z", NULL};
    execute_pipeline_with_redirection(cmd1, infile, cmd2, pipe_outfile);
    print_file_content(pipe_outfile);

    unlink(merged_file);
    unlink(infile);
    unlink(pipe_outfile);
    printf("\n[Cleanup] Removed test files.\n");

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
