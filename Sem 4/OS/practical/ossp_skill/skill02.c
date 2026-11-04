#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <ctype.h>

#define MAX_BUFFER 1024

static int process_raw_keystrokes(const char *raw_input, char *clean_output, size_t max_len) {
    size_t out_idx = 0;
    for (size_t i = 0; raw_input[i] != '\0'; i++) {
        char ch = raw_input[i];
        if (ch == '\b' || ch == 127) {
            if (out_idx > 0) {
                out_idx--;
            }
        } else if (ch == '\n' || ch == '\r') {
            break;
        } else {
            if (out_idx + 1 < max_len) {
                clean_output[out_idx++] = ch;
            }
        }
    }
    clean_output[out_idx] = '\0';
    return (int)out_idx;
}

static char *trim_whitespace(char *str) {
    while (isspace((unsigned char)*str)) str++;
    if (*str == 0) return str;

    char *end = str + strlen(str) - 1;
    while (end > str && isspace((unsigned char)*end)) end--;
    end[1] = '\0';
    return str;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 02: Shell REPL Loop & Input Buffer Event Management\n");
    printf("============================================================\n");

    printf("[1] Demonstrating Keystroke Buffer & Backspace Handling:\n");
    const char *raw_sample = "helllo\b\bo World!\b\n";
    char processed[MAX_BUFFER];
    process_raw_keystrokes(raw_sample, processed, sizeof(processed));
    printf("    Raw Keystroke Stream : \"helllo\\b\\bo World!\\b\\n\"\n");
    printf("    Cleaned Buffer Result: \"%s\"\n", processed);
    printf("------------------------------------------------------------\n");

    printf("[2] Starting Shell REPL Simulation:\n");
    const char *prompt = "ossp_shell$ ";

    if (isatty(STDIN_FILENO)) {
        char line[MAX_BUFFER];
        while (1) {
            printf("%s", prompt);
            fflush(stdout);

            if (!fgets(line, sizeof(line), stdin)) {
                printf("\n[EOF Detected (Ctrl+D)] Terminating shell.\n");
                break;
            }

            char *cmd = trim_whitespace(line);
            if (strlen(cmd) == 0) continue;

            if (strcmp(cmd, "exit") == 0 || strcmp(cmd, "quit") == 0) {
                printf("[Exit Condition Triggered] Graceful shell shutdown.\n");
                break;
            }

            printf("  Executed command: '%s'\n", cmd);
        }
    } else {

        const char *simulated_commands[] = {
            "help",
            "status --verbose",
            "echo Hello Multi-Character Command",
            "exit"
        };
        size_t n_cmds = sizeof(simulated_commands) / sizeof(simulated_commands[0]);

        for (size_t i = 0; i < n_cmds; i++) {
            printf("%s%s\n", prompt, simulated_commands[i]);
            char buffer[MAX_BUFFER];
            strncpy(buffer, simulated_commands[i], sizeof(buffer) - 1);
            buffer[sizeof(buffer) - 1] = '\0';

            char *cmd = trim_whitespace(buffer);
            if (strcmp(cmd, "exit") == 0 || strcmp(cmd, "quit") == 0) {
                printf("[Exit Condition Triggered] Shell terminated gracefully.\n");
                break;
            }
            printf("  -> Processed command: '%s'\n", cmd);
        }
    }

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
