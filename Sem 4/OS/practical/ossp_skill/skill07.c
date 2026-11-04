#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <sys/stat.h>

static char *resolve_path(const char *cmd) {
    if (!cmd || strlen(cmd) == 0) return NULL;

    if (strchr(cmd, '/')) {
        if (access(cmd, X_OK) == 0) {
            return strdup(cmd);
        }
        return NULL;
    }

    const char *path_env = getenv("PATH");
    if (!path_env) return NULL;

    char *path_copy = strdup(path_env);
    char *saveptr = NULL;
    char *dir = strtok_r(path_copy, ":", &saveptr);
    char full_path[1024];

    while (dir != NULL) {
        snprintf(full_path, sizeof(full_path), "%s/%s", dir, cmd);

        struct stat st;
        if (stat(full_path, &st) == 0 && S_ISREG(st.st_mode) && access(full_path, X_OK) == 0) {
            free(path_copy);
            return strdup(full_path);
        }
        dir = strtok_r(NULL, ":", &saveptr);
    }

    free(path_copy);
    return NULL;
}

static void test_execute(const char *cmd_name, char *const argv[]) {
    printf("\n[Testing Command Resolution] Query: '%s'\n", cmd_name);
    char *resolved = resolve_path(cmd_name);

    if (!resolved) {
        printf("  [Path Resolution] NOT FOUND or No Execute Permission: '%s'\n", cmd_name);
        return;
    }

    printf("  [Path Resolution] SUCCESS -> '%s'\n", resolved);
    printf("  [Process Sync] Forking child and monitoring with waitpid()...\n");

    pid_t pid = fork();
    if (pid < 0) {
        perror("fork failed");
        free(resolved);
        return;
    } else if (pid == 0) {

        execv(resolved, argv);
        perror("execv failed");
        exit(127);
    } else {

        int status;
        waitpid(pid, &status, 0);

        if (WIFEXITED(status)) {
            printf("  [waitpid Monitor] Child PID %d exited with code %d\n",
                   pid, WEXITSTATUS(status));
        } else if (WIFSIGNALED(status)) {
            printf("  [waitpid Monitor] Child PID %d terminated by signal %d\n",
                   pid, WTERMSIG(status));
        }
    }

    free(resolved);
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 07: PATH Resolution & Child Monitoring (waitpid)\n");
    printf("============================================================\n");

    char *ls_args[] = {"ls", "-d", "/usr", NULL};
    test_execute("ls", ls_args);

    char *uname_args[] = {"uname", "-s", NULL};
    test_execute("uname", uname_args);

    char *fake_args[] = {"non_existent_tool_404", NULL};
    test_execute("non_existent_tool_404", fake_args);

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
