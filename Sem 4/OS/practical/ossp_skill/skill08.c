#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static int g_last_exit_status = 0;

typedef int (*BuiltinHandler)(int argc, char **argv);

typedef struct {
    const char *name;
    BuiltinHandler handler;
    const char *description;
} BuiltinCommand;

static int builtin_echo(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        printf("%s%s", argv[i], (i == argc - 1) ? "" : " ");
    }
    printf("\n");
    return 0;
}

static int builtin_status(int argc, char **argv) {
    (void)argc;
    (void)argv;
    printf("  [Shell State] Last Exit Status: %d\n", g_last_exit_status);
    return 0;
}

static int builtin_set(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "Usage: set KEY=VALUE\n");
        return 1;
    }
    char *eq = strchr(argv[1], '=');
    if (!eq) {
        fprintf(stderr, "Invalid format. Expected KEY=VALUE\n");
        return 1;
    }
    *eq = '\0';
    setenv(argv[1], eq + 1, 1);
    printf("  [Variable Set] %s = '%s'\n", argv[1], eq + 1);
    return 0;
}

static int builtin_help(int argc, char **argv);

static BuiltinCommand g_dispatch_table[] = {
    {"echo",   builtin_echo,   "Print arguments to standard output"},
    {"help",   builtin_help,   "Display list of available built-in commands"},
    {"status", builtin_status, "Display current internal shell status ($?)"},
    {"set",    builtin_set,    "Define internal environment variable (KEY=VALUE)"},
    {NULL,     NULL,           NULL}
};

static int builtin_help(int argc, char **argv) {
    (void)argc;
    (void)argv;
    printf("  Available Shell Built-in Commands:\n");
    for (int i = 0; g_dispatch_table[i].name != NULL; i++) {
        printf("    %-10s - %s\n", g_dispatch_table[i].name, g_dispatch_table[i].description);
    }
    return 0;
}

static char *expand_variables(const char *input) {
    char buffer[2048];
    size_t b_idx = 0;
    size_t len = strlen(input);

    for (size_t i = 0; i < len; i++) {
        if (input[i] == '$' && i + 1 < len) {
            i++;
            if (input[i] == '?') {

                char status_str[16];
                snprintf(status_str, sizeof(status_str), "%d", g_last_exit_status);
                for (size_t k = 0; status_str[k]; k++) {
                    if (b_idx + 1 < sizeof(buffer)) buffer[b_idx++] = status_str[k];
                }
            } else {
                char var_name[64];
                size_t v_idx = 0;
                while (i < len && (isalnum((unsigned char)input[i]) || input[i] == '_')) {
                    if (v_idx + 1 < sizeof(var_name)) var_name[v_idx++] = input[i];
                    i++;
                }
                var_name[v_idx] = '\0';
                i--;

                const char *val = getenv(var_name);
                if (val) {
                    for (size_t k = 0; val[k]; k++) {
                        if (b_idx + 1 < sizeof(buffer)) buffer[b_idx++] = val[k];
                    }
                }
            }
        } else {
            if (b_idx + 1 < sizeof(buffer)) buffer[b_idx++] = input[i];
        }
    }
    buffer[b_idx] = '\0';
    return strdup(buffer);
}

static int dispatch_command(int argc, char **argv) {
    if (argc == 0 || !argv[0]) return 0;

    for (int i = 0; g_dispatch_table[i].name != NULL; i++) {
        if (strcmp(argv[0], g_dispatch_table[i].name) == 0) {
            printf("[Dispatch Table] Invoking in-process built-in '%s'...\n", argv[0]);
            g_last_exit_status = g_dispatch_table[i].handler(argc, argv);
            return 1;
        }
    }
    return 0;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 08: Variable Expansion & Built-in Dispatch Table\n");
    printf("============================================================\n");

    setenv("ROLE", "Administrator", 1);
    g_last_exit_status = 42;

    const char *raw_inputs[] = {
        "help",
        "echo User role is $ROLE with exit status $?",
        "set APP_ENV=Production",
        "echo New Environment: $APP_ENV",
        "status",
        "external_tool --option"
    };
    size_t n = sizeof(raw_inputs) / sizeof(raw_inputs[0]);

    for (size_t i = 0; i < n; i++) {
        printf("\nInput Line: \"%s\"\n", raw_inputs[i]);
        char *expanded = expand_variables(raw_inputs[i]);
        printf("  Expanded : \"%s\"\n", expanded);

        char *args[16];
        int argc = 0;
        char *tok = strtok(expanded, " ");
        while (tok && argc < 15) {
            args[argc++] = tok;
            tok = strtok(NULL, " ");
        }
        args[argc] = NULL;

        if (!dispatch_command(argc, args)) {
            printf("  [Dispatch Result] '%s' is an external command (not in built-in table).\n", args[0]);
        }

        free(expanded);
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
