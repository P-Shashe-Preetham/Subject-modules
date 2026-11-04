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

static int execute_with_redirection(char **argv, const char *input_file, const char *output_file) {
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return -1;
    } else if (pid == 0) {

        if (input_file) {
            int in_fd = open(input_file, O_RDONLY);
            if (in_fd < 0) {
                fprintf(stderr, "  [Redirection Error] Cannot open '%s' for reading\n", input_file);
                exit(EXIT_FAILURE);
            }
            if (dup2(in_fd, STDIN_FILENO) < 0) {
                perror("dup2 stdin failed");
                close(in_fd);
                exit(EXIT_FAILURE);
            }
            close(in_fd);
        }

        if (output_file) {
            int out_fd = open(output_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (out_fd < 0) {
                fprintf(stderr, "  [Redirection Error] Cannot open '%s' for writing\n", output_file);
                exit(EXIT_FAILURE);
            }
            if (dup2(out_fd, STDOUT_FILENO) < 0) {
                perror("dup2 stdout failed");
                close(out_fd);
                exit(EXIT_FAILURE);
            }
            close(out_fd);
        }

        execvp(argv[0], argv);
        perror("execvp failed");
        exit(127);
    } else {
        int status;
        waitpid(pid, &status, 0);
        return WIFEXITED(status) ? WEXITSTATUS(status) : -1;
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 13: Standard I/O Redirection (< and >)\n");
    printf("============================================================\n");

    const char *test_in = "test_input_skill13.txt";
    const char *test_out = "test_output_skill13.txt";

    FILE *fp = fopen(test_in, "w");
    if (fp) {
        fprintf(fp, "hello world from input file\noperating systems and systems programming\n");
        fclose(fp);
        printf("[Setup] Created '%s' with sample text.\n", test_in);
    }

    printf("\n[Test 1] Running: tr a-z A-Z < %s > %s\n", test_in, test_out);
    char *cmd1[] = {"tr", "a-z", "A-Z", NULL};
    execute_with_redirection(cmd1, test_in, test_out);

    printf("  Verifying contents of '%s':\n", test_out);
    FILE *out_fp = fopen(test_out, "r");
    if (out_fp) {
        char line[256];
        while (fgets(line, sizeof(line), out_fp)) {
            printf("    >> %s", line);
        }
        fclose(out_fp);
    }

    printf("\n[Test 2] Testing Error Handling for Missing Input File:\n");
    char *cmd2[] = {"cat", NULL};
    execute_with_redirection(cmd2, "non_existent_file_xyz.txt", NULL);

    unlink(test_in);
    unlink(test_out);
    printf("\n[Cleanup] Removed temporary files.\n");

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
