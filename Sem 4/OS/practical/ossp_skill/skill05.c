#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_TOKEN_LEN 1024

static int expand_variable(const char *src, char *dest, size_t *dest_idx, size_t max_len) {
    size_t i = 0;
    char var_name[128];
    while (isalnum((unsigned char)src[i]) || src[i] == '_') {
        if (i < sizeof(var_name) - 1) {
            var_name[i] = src[i];
            i++;
        } else {
            break;
        }
    }
    var_name[i] = '\0';

    if (i == 0) {

        if (*dest_idx + 1 < max_len) dest[(*dest_idx)++] = '$';
        return 0;
    }

    const char *val = getenv(var_name);
    if (!val) val = "";

    size_t val_len = strlen(val);
    for (size_t k = 0; k < val_len; k++) {
        if (*dest_idx + 1 < max_len) {
            dest[(*dest_idx)++] = val[k];
        }
    }
    return (int)i;
}

static int parse_quotes(const char *input, char **argv, int max_args) {
    int argc = 0;
    size_t len = strlen(input);
    size_t i = 0;

    char token[MAX_TOKEN_LEN];
    size_t t_idx = 0;

    while (i < len && argc < max_args - 1) {
        while (i < len && isspace((unsigned char)input[i])) i++;
        if (i >= len) break;

        t_idx = 0;
        int in_token = 1;

        while (i < len && in_token) {
            char c = input[i];

            if (c == '\'') {

                i++;
                while (i < len && input[i] != '\'') {
                    if (t_idx + 1 < MAX_TOKEN_LEN) token[t_idx++] = input[i];
                    i++;
                }
                if (i < len && input[i] == '\'') i++;
            } else if (c == '"') {

                i++;
                while (i < len && input[i] != '"') {
                    if (input[i] == '$') {
                        i++;
                        i += expand_variable(&input[i], token, &t_idx, MAX_TOKEN_LEN);
                    } else if (input[i] == '\\' && i + 1 < len &&
                               (input[i + 1] == '"' || input[i + 1] == '$' || input[i + 1] == '\\')) {
                        i++;
                        if (t_idx + 1 < MAX_TOKEN_LEN) token[t_idx++] = input[i++];
                    } else {
                        if (t_idx + 1 < MAX_TOKEN_LEN) token[t_idx++] = input[i++];
                    }
                }
                if (i < len && input[i] == '"') i++;
            } else if (isspace((unsigned char)c)) {

                break;
            } else if (c == '$') {

                i++;
                i += expand_variable(&input[i], token, &t_idx, MAX_TOKEN_LEN);
            } else {
                if (t_idx + 1 < MAX_TOKEN_LEN) token[t_idx++] = c;
                i++;
            }
        }

        token[t_idx] = '\0';
        argv[argc++] = strdup(token);
    }
    argv[argc] = NULL;
    return argc;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 05: Single Quotes vs Double Quotes & Var Expansion\n");
    printf("============================================================\n");

    setenv("TARGET_USER", "student25", 1);
    setenv("PROJECT_NAME", "ossp_shell", 1);

    const char *test_inputs[] = {
        "echo 'Literal: $TARGET_USER and $PROJECT_NAME are unchanged'",
        "echo \"Expanded: $TARGET_USER working on $PROJECT_NAME\"",
        "grep \"multi-word phrase search\" 'file with spaces.txt'",
        "export DESC=\"A test system for $TARGET_USER\""
    };
    size_t num_tests = sizeof(test_inputs) / sizeof(test_inputs[0]);

    for (size_t t = 0; t < num_tests; t++) {
        printf("\nTest Case %zu: %s\n", t + 1, test_inputs[t]);
        char *argv[16];
        int argc = parse_quotes(test_inputs[t], argv, 16);

        printf("  Resulting Arguments (argc = %d):\n", argc);
        for (int a = 0; a < argc; a++) {
            printf("    argv[%d] = \"%s\"\n", a, argv[a]);
            free(argv[a]);
        }
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
