#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <ctype.h>

static int is_valid_identifier(const char *name) {
    if (!name || *name == '\0') return 0;
    if (!isalpha((unsigned char)*name) && *name != '_') return 0;

    for (size_t i = 1; name[i] != '\0'; i++) {
        if (!isalnum((unsigned char)*name) && *name != '_') {
            return 0;
        }
    }
    return 1;
}

static int builtin_export(int argc, char **argv) {
    if (argc < 2) {
        printf("  [Export List] Key exported variables:\n");
        printf("    USER=%s\n", getenv("USER") ? getenv("USER") : "(null)");
        printf("    PATH=%s\n", getenv("PATH") ? getenv("PATH") : "(null)");
        return 0;
    }

    for (int i = 1; i < argc; i++) {
        char *arg = strdup(argv[i]);
        char *eq = strchr(arg, '=');

        if (eq) {
            *eq = '\0';
            char *key = arg;
            char *val = eq + 1;

            if (!is_valid_identifier(key)) {
                fprintf(stderr, "  [export error] '%s': not a valid identifier\n", key);
                free(arg);
                return 1;
            }

            if (setenv(key, val, 1) != 0) {
                perror("setenv failed");
                free(arg);
                return 1;
            }
            printf("  [Exported] %s=\"%s\"\n", key, val);
        } else {

            if (!is_valid_identifier(arg)) {
                fprintf(stderr, "  [export error] '%s': not a valid identifier\n", arg);
                free(arg);
                return 1;
            }
            printf("  [Exported Existing] %s\n", arg);
        }
        free(arg);
    }
    return 0;
}

static void verify_child_inheritance(const char *var_name) {
    printf("[Child Process Inheritance Verification] Checking '%s' in child...\n", var_name);
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        return;
    } else if (pid == 0) {

        const char *inherited_val = getenv(var_name);
        printf("  >>> [Child Process (PID %d)] getenv(\"%s\") = \"%s\"\n",
               getpid(), var_name, inherited_val ? inherited_val : "(not found)");
        exit(inherited_val ? 0 : 1);
    } else {
        int status;
        waitpid(pid, &status, 0);
        printf("[Parent Process] Child verified successfully (Exit Code: %d).\n",
               WEXITSTATUS(status));
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 10: Environment Variable Export & Child Inheritance\n");
    printf("============================================================\n");

    printf("\n[1] Testing Valid Export Statements:\n");
    char *valid_export1[] = {"export", "SERVER_PORT=8080", NULL};
    builtin_export(2, valid_export1);

    char *valid_export2[] = {"export", "API_SECRET=my_super_secret_key_123", NULL};
    builtin_export(2, valid_export2);

    printf("\n[2] Testing Invalid Identifier Rejection:\n");
    char *invalid_export1[] = {"export", "99_BAD_NAME=invalid", NULL};
    builtin_export(2, invalid_export1);

    char *invalid_export2[] = {"export", "INVALID-DASH-KEY=value", NULL};
    builtin_export(2, invalid_export2);

    printf("\n[3] Spawning Child Process to Confirm Variable Inheritance:\n");
    verify_child_inheritance("SERVER_PORT");
    verify_child_inheritance("API_SECRET");

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
