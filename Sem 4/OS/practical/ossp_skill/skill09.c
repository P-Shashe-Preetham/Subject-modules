#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <limits.h>
#include <errno.h>

static char g_oldpwd[PATH_MAX] = {0};

static int builtin_pwd(void) {
    char cwd[PATH_MAX];
    if (getcwd(cwd, sizeof(cwd))) {
        printf("Current Working Directory: %s\n", cwd);
        return 0;
    } else {
        perror("getcwd failed");
        return 1;
    }
}

static int builtin_cd(int argc, char **argv) {
    char current_cwd[PATH_MAX];
    if (!getcwd(current_cwd, sizeof(current_cwd))) {
        perror("getcwd error");
        return 1;
    }

    const char *target_dir = NULL;

    if (argc < 2 || strcmp(argv[1], "~") == 0) {

        target_dir = getenv("HOME");
        if (!target_dir) {
            fprintf(stderr, "cd: HOME not set\n");
            return 1;
        }
    } else if (strcmp(argv[1], "-") == 0) {

        if (g_oldpwd[0] == '\0') {
            fprintf(stderr, "cd: OLDPWD not set\n");
            return 1;
        }
        target_dir = g_oldpwd;
        printf("%s\n", target_dir);
    } else {
        target_dir = argv[1];
    }

    if (chdir(target_dir) != 0) {
        fprintf(stderr, "cd: %s: %s\n", target_dir, strerror(errno));
        return 1;
    }

    strncpy(g_oldpwd, current_cwd, sizeof(g_oldpwd) - 1);
    g_oldpwd[sizeof(g_oldpwd) - 1] = '\0';
    setenv("OLDPWD", g_oldpwd, 1);

    char new_cwd[PATH_MAX];
    if (getcwd(new_cwd, sizeof(new_cwd))) {
        setenv("PWD", new_cwd, 1);
    }

    return 0;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 09: Built-in Directory Navigation & State Tracking\n");
    printf("============================================================\n");

    printf("[Initial State]:\n  ");
    builtin_pwd();

    printf("\n[Step 1] Navigate to /tmp:\n");
    char *args_tmp[] = {"cd", "/tmp", NULL};
    builtin_cd(2, args_tmp);
    printf("  ");
    builtin_pwd();

    printf("\n[Step 2] Navigate up one level (..):\n");
    char *args_up[] = {"cd", "..", NULL};
    builtin_cd(2, args_up);
    printf("  ");
    builtin_pwd();

    printf("\n[Step 3] Navigate back using 'cd -' (OLDPWD):\n");
    char *args_prev[] = {"cd", "-", NULL};
    builtin_cd(2, args_prev);
    printf("  ");
    builtin_pwd();

    printf("\n[Step 4] Test Navigation Error (Non-existent directory):\n");
    char *args_err[] = {"cd", "/directory_that_does_not_exist_404", NULL};
    builtin_cd(2, args_err);
    printf("  ");
    builtin_pwd();

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
