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
#include <ctype.h>

#define MAX_ARGS 32
#define MAX_TOKEN 512

static int parse_with_escapes(const char *input, char **argv) {
    int argc = 0;
    size_t len = strlen(input);
    size_t i = 0;
    char token[MAX_TOKEN];

    while (i < len && argc < MAX_ARGS - 1) {
        while (i < len && isspace((unsigned char)input[i])) i++;
        if (i >= len) break;

        size_t t_idx = 0;
        while (i < len) {
            if (input[i] == '\\' && i + 1 < len) {

                i++;
                if (t_idx + 1 < MAX_TOKEN) token[t_idx++] = input[i++];
            } else if (isspace((unsigned char)input[i])) {
                break;
            } else {
                if (t_idx + 1 < MAX_TOKEN) token[t_idx++] = input[i++];
            }
        }
        token[t_idx] = '\0';
        argv[argc++] = strdup(token);
    }
    argv[argc] = NULL;
    return argc;
}

static void execute_command(char **argv) {
    if (!argv || !argv[0]) return;

    printf("[Parent Process] Launching command: '%s'...\n", argv[0]);
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return;
    } else if (pid == 0) {

        execvp(argv[0], argv);

        fprintf(stderr, "  [Child Error] Failed to execute '%s': %s (errno: %d)\n",
                argv[0], strerror(errno), errno);
        exit(errno == ENOENT ? 127 : 126);
    } else {

        int status;
        waitpid(pid, &status, 0);
        if (WIFEXITED(status)) {
            printf("[Parent Process] Reaped child (PID %d) with exit code: %d\n",
                   pid, WEXITSTATUS(status));
        }
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 06: Escape Sequences & Command Launching\n");
    printf("============================================================\n");

    const char *commands[] = {
        "echo Hello\\ World!\\ Escaped\\ spaces\\ work.",
        "echo Target:\\$HOME\\Value",
        "invalid_nonexistent_command_xyz --flag"
    };
    size_t count = sizeof(commands) / sizeof(commands[0]);

    for (size_t k = 0; k < count; k++) {
        printf("\nInput Stream: \"%s\"\n", commands[k]);
        char *argv[MAX_ARGS];
        int argc = parse_with_escapes(commands[k], argv);

        printf("  Parsed %d arguments:\n", argc);
        for (int a = 0; a < argc; a++) {
            printf("    arg[%d]: '%s'\n", a, argv[a]);
        }

        execute_command(argv);

        for (int a = 0; a < argc; a++) {
            free(argv[a]);
        }
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
